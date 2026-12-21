"""A fake Core (Rails) for the firmware tests: the device API (STANDALONE.md) on a local
http.server, with the contract 2.1 event batch validated by contract/validate.py itself."""
import json
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import validate


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + "%03dZ" % (dt.microsecond // 1000)


class FakeCore:
    def __init__(self):
        self.codes = {}              # code → "ok" | "expired"
        self.owned_elsewhere = set()
        self.tokens = {}             # token → device_id
        self.claims = []
        self.kinds = set(validate.SCHEMAS["claim"]["properties"]["kind"]["enum"])   # kinds accepted at claim (contract claim schema)
        self.events = {}             # id → event
        self.batches = []
        self.protocols, self.schedules, self.commands = [], [], []
        self.acks = {}
        self.fail_acks = False       # tests: the ack endpoint answers 503
        self.rate_limited = False    # tests: claim answers 429
        self.drop_upload_responses = 0   # tests: the next N batches are stored but the response never leaves
        self.send_server_time = True     # tests: False = config without server_time
        self.uploads = []            # (token, [ids]) of every batch received
        self.duplicates = 0          # events received again (already stored)
        self.poll_s = 60
        self.read_every_s = None     # periodic readings of probes / power box battery (None = not in the config)
        self.firmware_seen = None
        self.config_hits = 0
        self.server_time = None      # None = now
        self.lock = threading.Lock()
        core = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _send(self, status, obj):
                data = json.dumps(obj).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def _json(self):
                n = int(self.headers.get("Content-Length") or 0)
                return json.loads(self.rfile.read(n) or b"null")

            def _token(self):
                a = self.headers.get("Authorization") or ""
                return a[7:] if a.startswith("Bearer ") else None

            def _device(self):
                return core.tokens.get(self._token())

            def do_POST(self):
                body = self._json()
                with core.lock:
                    if self.path == "/api/device/claim":
                        return self._send(*core.claim(body))
                    dev = self._device()
                    if dev is None:
                        return self._send(401, {"error": "unauthorized"})
                    if self.path == "/api/device/events":
                        status, answer = core.upload(dev, body, self._token())
                        if status == 200 and core.drop_upload_responses > 0:
                            core.drop_upload_responses -= 1
                            self.close_connection = True    # stored, but the answer is lost on the way back
                            return None
                        return self._send(status, answer)
                    if self.path.startswith("/api/device/commands/") and self.path.endswith("/ack"):
                        cid = self.path.split("/")[4]
                        if core.fail_acks:
                            return self._send(503, {"error": "unavailable"})
                        if cid not in [str(c["id"]) for c in core.commands] and cid not in core.acks:
                            return self._send(404, {"error": "not_found"})
                        core.acks[cid] = body
                        core.commands = [c for c in core.commands if str(c["id"]) != cid]
                        return self._send(200, {})
                return self._send(404, {"error": "not_found"})

            def do_GET(self):
                with core.lock:
                    dev = self._device()
                    if dev is None:
                        return self._send(401, {"error": "unauthorized"})
                    if self.path == "/api/device/config":
                        core.config_hits += 1
                        core.firmware_seen = self.headers.get("X-Firmware")
                        data = {"poll_s": core.poll_s, "protocols": core.protocols, "schedules": core.schedules,
                                "commands": core.commands}
                        if core.read_every_s is not None:
                            data["read_every_s"] = core.read_every_s
                        if core.send_server_time:
                            data["server_time"] = core.server_time or iso(datetime.now(timezone.utc))
                        return self._send(200, data)
                return self._send(404, {"error": "not_found"})

        self.handler = H
        self.srv = None
        self.up(0)
        self.url = "http://127.0.0.1:%d" % self.port

    def up(self, port=None):
        """(re)starts listening, on the same port by default (the Core is back)"""
        if self.srv is None:
            self.srv = ThreadingHTTPServer(("127.0.0.1", self.port if port is None else port), self.handler)
            self.port = self.srv.server_address[1]
            threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def down(self):
        """stops listening: connections are refused (the internet or the Core went down)"""
        if self.srv is not None:
            self.srv.shutdown()
            self.srv.server_close()
            self.srv = None

    def close(self):
        self.down()

    # ------------------------------------------------------------------ API
    def claim(self, body):
        self.claims.append(body)
        if self.rate_limited:
            return 429, {"error": "rate_limited"}
        if validate.errors("claim", body) or body.get("kind") not in self.kinds:
            return 422, {"error": "invalid_request"}
        state = self.codes.get(body.get("code"))
        if state is None:
            return 404, {"error": "invalid_code"}
        if state == "expired":
            return 410, {"error": "expired_code"}
        if body.get("device_id") in self.owned_elsewhere:
            return 409, {"error": "device_owned"}
        del self.codes[body["code"]]
        for t, d in list(self.tokens.items()):
            if d == body["device_id"]:
                del self.tokens[t]              # re-pairing revokes the old token
        token = "tok-%d" % (len(self.claims))
        self.tokens[token] = body["device_id"]
        return 201, {"token": token, "device_id": body["device_id"], "poll_s": self.poll_s}

    def upload(self, dev, batch, token=None):
        e = validate.errors("event", batch)
        if e:
            return 422, {"error": "batch outside the contract", "errors": e[:5]}
        if batch["edge"] != dev:
            return 403, {"error": "wrong_edge"}
        self.batches.append(len(batch["events"]))
        new = 0
        for ev in batch["events"]:
            if ev["id"] not in self.events:
                self.events[ev["id"]] = ev
                new += 1
        ids = [ev["id"] for ev in batch["events"]]
        self.uploads.append((token, ids))
        self.duplicates += len(ids) - new
        return 200, {"ids": ids, "new": new, "duplicates": len(ids) - new}

    def revoke(self):
        with self.lock:
            self.tokens.clear()

    def all_events(self):
        return sorted(self.events.values(), key=lambda e: e["seq"])

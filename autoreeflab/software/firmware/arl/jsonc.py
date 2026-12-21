# jsonc.py — canonical JSON and CRC-32 of the contract, in the subset that runs on MicroPython (RP2040) and CPython.
#
# Contract rule (contract/README.md, validate.py): CRC-32 (IEEE 802.3, reflected polynomial 0xEDB88320, the zlib one)
# of the UTF-8 bytes of the message as canonical JSON WITHOUT the `crc` field: sorted keys, no-space separators, raw
# UTF-8 (Python's ensure_ascii=False). Result as 8 lowercase hex digits.
#
# Why a parser of our own: the RP2040 runs MicroPython with 32-bit floats. A number that arrives (e.g. 0.0204) and is
# rewritten from the float32 may turn into another text, and the CRC would not match. Here each received number keeps
# its ORIGINAL text for the canonical form; the value (int/float) is for use. Python (the contract tools) writes numbers with
# repr, which is the same text on the wire and in its canonical form.
#
# On output, `number()` writes floats in the format Python reads and rewrites identically (shortest repr: no trailing
# zeros, exponent below 1e-4), with at most SIG significant digits: the RP2040 float32 has ~7.

SIG = 6

_TAB = []
for _n in range(256):
    _c = _n
    for _ in range(8):
        _c = (_c >> 1) ^ 0xEDB88320 if _c & 1 else _c >> 1
    _TAB.append(_c)


def crc32(data, c=0):
    c ^= 0xFFFFFFFF
    for b in data:
        c = _TAB[(c ^ b) & 0xFF] ^ (c >> 8)
    return c ^ 0xFFFFFFFF


def hex8(n):
    s = "%x" % n
    return "0" * (8 - len(s)) + s


def crc_text(s):
    return hex8(crc32(s.encode("utf-8")))


# ------------------------------------------------------------------------------------------------------ output
_ESC = {'"': '\\"', "\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t", "\b": "\\b", "\f": "\\f"}


def text(s):
    """JSON string like Python's json.dumps(ensure_ascii=False): only escapes quotes, backslash and controls"""
    parts = ['"']
    for ch in s:
        e = _ESC.get(ch)
        if e is not None:
            parts.append(e)
        elif ord(ch) < 0x20:
            parts.append("\\u00" + "0123456789abcdef"[ord(ch) >> 4] + "0123456789abcdef"[ord(ch) & 15])
        else:
            parts.append(ch)
    parts.append('"')
    return "".join(parts)


def _exponent10(x):
    e = 0
    while x >= 10:
        x /= 10
        e += 1
    while x < 1:
        x *= 10
        e -= 1
    return e


def number(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, int):
        return str(x)
    if x != x or x in (float("inf"), float("-inf")):
        raise ValueError("invalid number in JSON")
    if x == 0:
        return "0.0"
    sign_ = "-" if x < 0 else ""
    a = -x if x < 0 else x
    e = _exponent10(a)
    d = SIG - 1 - e                      # decimal places for SIG significant digits
    if d < 1:
        d = 1 if e < 15 else 0
    n = int(a * 10 ** d + 0.5)
    if n == 0:
        return "0.0"
    dig = str(n)
    if len(dig) <= d:
        dig = "0" * (d - len(dig) + 1) + dig
    integer, frac = dig[:len(dig) - d], dig[len(dig) - d:]
    frac = frac.rstrip("0")
    if integer == "0" and frac[:4] == "0000":
        # Python's repr uses an exponent below 1e-4: 5e-05, 1.25e-05
        zeros = len(frac) - len(frac.lstrip("0"))
        sig = frac.lstrip("0")
        exp = zeros + 1
        return sign_ + sig[0] + ("." + sig[1:] if len(sig) > 1 else "") + "e-" + ("0" if exp < 10 else "") + str(exp)
    return sign_ + integer + "." + (frac or "0")


def canon(v):
    """canonical JSON: sorted keys, no spaces, raw UTF-8"""
    if v is None:
        return "null"
    if isinstance(v, (bool, int, float)):
        return number(v)
    if isinstance(v, str):
        return text(v)
    if isinstance(v, (list, tuple)):
        return "[" + ",".join(canon(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ",".join(text(k) + ":" + canon(v[k]) for k in sorted(v)) + "}"
    raise ValueError("type without JSON: %s" % type(v))


def sign(msg):
    """message (dict) → canonical JSON line with the right `crc` (without the \\n)"""
    without = {}
    for k in msg:
        if k != "crc":
            without[k] = msg[k]
    without["crc"] = crc_text(canon({k: without[k] for k in without if k != "crc"}))
    return canon(without)


# ------------------------------------------------------------------------------------------------------ input
class JSONError(ValueError):
    pass


_WHITESPACE = " \t\r\n"
_NUM = "0123456789+-.eE"


class _Reader:
    def __init__(self, s):
        self.s, self.i = s, 0

    def skip(self):
        s, i = self.s, self.i
        while i < len(s) and s[i] in _WHITESPACE:
            i += 1
        self.i = i

    def value(self, top=False):
        """returns (value, canonical text). For the top object the canonical form comes WITHOUT the crc field."""
        self.skip()
        if self.i >= len(self.s):
            raise JSONError("unexpected end")
        ch = self.s[self.i]
        if ch == "{":
            return self.object(top)
        if ch == "[":
            return self.array()
        if ch == '"':
            v = self.string()
            return v, text(v)
        if ch in "-0123456789":
            return self.number()
        for lit, v in (("true", True), ("false", False), ("null", None)):
            if self.s.startswith(lit, self.i):
                self.i += len(lit)
                return v, lit
        raise JSONError("unexpected character at position %d" % self.i)

    def object(self, top):
        self.i += 1
        d, pairs = {}, []
        self.skip()
        if self.s[self.i:self.i + 1] == "}":
            self.i += 1
            return d, "{}"
        while True:
            self.skip()
            if self.s[self.i:self.i + 1] != '"':
                raise JSONError("key expected at position %d" % self.i)
            k = self.string()
            self.skip()
            if self.s[self.i:self.i + 1] != ":":
                raise JSONError("':' expected at position %d" % self.i)
            self.i += 1
            v, c = self.value()
            if k in d:
                raise JSONError("repeated key: %s" % k)
            d[k] = v
            if not (top and k == "crc"):
                pairs.append((k, c))
            self.skip()
            ch = self.s[self.i:self.i + 1]
            self.i += 1
            if ch == "}":
                break
            if ch != ",":
                raise JSONError("',' or '}' expected at position %d" % (self.i - 1))
        pairs.sort(key=lambda p: p[0])
        return d, "{" + ",".join(text(k) + ":" + c for k, c in pairs) + "}"

    def array(self):
        self.i += 1
        xs, cs = [], []
        self.skip()
        if self.s[self.i:self.i + 1] == "]":
            self.i += 1
            return xs, "[]"
        while True:
            v, c = self.value()
            xs.append(v)
            cs.append(c)
            self.skip()
            ch = self.s[self.i:self.i + 1]
            self.i += 1
            if ch == "]":
                break
            if ch != ",":
                raise JSONError("',' or ']' expected at position %d" % (self.i - 1))
        return xs, "[" + ",".join(cs) + "]"

    def string(self):
        s, i = self.s, self.i + 1
        parts = []
        while True:
            j = i
            while j < len(s) and s[j] != '"' and s[j] != "\\":
                if ord(s[j]) < 0x20:
                    raise JSONError("raw control character inside string")
                j += 1
            if j >= len(s):
                raise JSONError("unterminated string")
            parts.append(s[i:j])
            if s[j] == '"':
                self.i = j + 1
                return "".join(parts)
            e = s[j + 1:j + 2]
            if e == "u":
                cp = int(s[j + 2:j + 6], 16)
                i = j + 6
                if 0xD800 <= cp < 0xDC00 and s[i:i + 2] == "\\u":          # surrogate pair
                    low = int(s[i + 2:i + 6], 16)
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00)
                    i += 6
                parts.append(chr(cp))
            else:
                m = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}.get(e)
                if m is None:
                    raise JSONError("invalid escape")
                parts.append(m)
                i = j + 2

    def number(self):
        s, i = self.s, self.i
        j = i
        while j < len(s) and s[j] in _NUM:
            j += 1
        lex = s[i:j]
        self.i = j
        try:
            if "." in lex or "e" in lex or "E" in lex:
                return float(lex), lex
            return int(lex), lex
        except ValueError:
            raise JSONError("invalid number: %s" % lex)


def parse(line):
    """JSON line → (value, canonical form without the top-level `crc`). Raises JSONError."""
    if isinstance(line, (bytes, bytearray)):
        try:
            line = line.decode("utf-8")
        except Exception:
            raise JSONError("not UTF-8")
    r = _Reader(line)
    v, c = r.value(top=True)
    r.skip()
    if r.i != len(line):
        raise JSONError("trailing data after the JSON")
    return v, c

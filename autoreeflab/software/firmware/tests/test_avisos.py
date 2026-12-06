# test_avisos.py — T209: o Pico dos avisos da central (arl/avisos.py) com pinos, rede e relógio falsos.
from arl.avisos import Avisador
from arl.config_avisos import Avisos


class Mundo:
    def __init__(self):
        self.t = 0
        self.pinos = {2: 0, 3: 0, 4: 0, 5: 1, 6: 0}          # tudo normal (veja config_avisos.py)
        self.tela_ok = True
        self.nuvem_ok = True
        self.na_tela, self.na_nuvem, self.redes = [], [], []

    def av(self):
        return Avisador(Avisos, ler=lambda p: self.pinos[p], para_tela=self._tela, para_nuvem=self._nuvem,
                        rede=self.redes.append, agora=lambda: self.t, desde=lambda t0: self.t - t0)

    def _tela(self, avs):
        if self.tela_ok:
            self.na_tela.extend(avs)
        return self.tela_ok

    def _nuvem(self, avs):
        if self.nuvem_ok:
            self.na_nuvem.extend(avs)
        return self.nuvem_ok

    def rodar(self, a, ms):
        for _ in range(ms // Avisos.LEITURA_MS):
            self.t += Avisos.LEITURA_MS
            a.passo()


def test_nada_acontece_com_tudo_normal():
    m = Mundo(); a = m.av(); m.rodar(a, 10000)
    assert m.na_tela == [] and m.na_nuvem == [] and m.redes == []


def test_vazamento_e_alarme_em_zero_e_os_outros_em_um():
    m = Mundo(); a = m.av()
    m.pinos[5] = 0; m.pinos[2] = 1
    m.rodar(a, 1000)
    assert {(x["sinal"], x["ativo"]) for x in m.na_tela} == {("vazamento", True), ("falta_de_luz", True)}


def test_repique_curto_nao_vira_aviso():
    m = Mundo(); a = m.av()
    for _ in range(5):                                   # 1 leitura em alarme, 1 normal, ... (nunca 3 seguidas)
        m.pinos[5] = 0; m.rodar(a, 100)
        m.pinos[5] = 1; m.rodar(a, 100)
    assert m.na_tela == []


def test_volta_ao_normal_tambem_e_avisada_em_ordem():
    m = Mundo(); a = m.av()
    m.pinos[4] = 1; m.rodar(a, 1000)
    m.pinos[4] = 0; m.rodar(a, 6000)
    assert [(x["sinal"], x["ativo"]) for x in m.na_tela] == [("rele_cortado", True), ("rele_cortado", False)]
    assert [x["seq"] for x in m.na_tela] == [1, 2]


def test_tela_calada_com_alarme_vai_para_a_nuvem_pela_rede_da_casa():
    m = Mundo(); a = m.av(); m.tela_ok = False
    m.pinos[5] = 0
    m.rodar(a, Avisos.TELA_CALADA_MS - 2000)
    assert m.redes == [] and m.na_nuvem == []          # ainda tentando a tela
    m.rodar(a, 3000)
    assert m.redes == ["casa"]
    assert [(x["sinal"], x["ativo"]) for x in m.na_nuvem] == [("vazamento", True)]


def test_depois_da_nuvem_volta_para_a_tela():
    m = Mundo(); a = m.av(); m.tela_ok = False
    m.pinos[2] = 1
    m.rodar(a, Avisos.TELA_CALADA_MS + 1000)
    m.rodar(a, Avisos.VOLTA_LAB_MS + 1000)
    assert m.redes == ["casa", "lab"]


def test_nuvem_fora_continua_tentando_ate_aceitar():
    m = Mundo(); a = m.av(); m.tela_ok = False; m.nuvem_ok = False
    m.pinos[5] = 0
    m.rodar(a, Avisos.TELA_CALADA_MS + 5000)
    assert m.na_nuvem == []
    m.nuvem_ok = True; m.rodar(a, 200)
    assert [(x["sinal"], x["ativo"]) for x in m.na_nuvem] == [("vazamento", True)]


def test_aviso_que_ja_passou_nao_troca_de_rede():
    m = Mundo(); a = m.av(); m.tela_ok = False
    m.pinos[3] = 1; m.rodar(a, 1000)
    m.pinos[3] = 0; m.rodar(a, Avisos.TELA_CALADA_MS + 5000)
    # a fila tem "bateria_baixa" ativo e depois normal: ainda há um ATIVO não confirmado, então vai para a nuvem
    assert m.redes == ["casa"]
    assert [(x["sinal"], x["ativo"]) for x in m.na_nuvem] == [("bateria_baixa", True), ("bateria_baixa", False)]


# ---- T210: as funções de rede de verdade (arl/avisos_rede.py) ----
import json as _json, socket as _socket, threading as _th
from arl import avisos_rede as R


def _servidor(resposta):
    srv = _socket.socket(); srv.setsockopt(_socket.SOL_SOCKET, _socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0)); srv.listen(1); recebido = []
    def atender():
        c, _ = srv.accept(); buf = b""
        while not buf.endswith(b"\n"):
            buf += c.recv(64)
        recebido.append(_json.loads(buf))
        if resposta is not None:
            c.send(resposta)
        c.close(); srv.close()
    _th.Thread(target=atender, daemon=True).start()
    return srv.getsockname()[1], recebido


def test_tela_confirma_com_ok():
    porta, rec = _servidor(b'{"ok":true}\n')
    assert R.para_tela("127.0.0.1", porta, "avisos")([{"sinal": "vazamento", "ativo": True, "seq": 1}])
    assert rec[0] == {"tipo": "avisos", "dev": "avisos", "boot": R.BOOT, "itens": [{"sinal": "vazamento", "ativo": True, "seq": 1}]}
    assert len(R.BOOT) == 8


def test_tela_sem_ok_ou_fora_nao_confirma():
    porta, _ = _servidor(b'{"ok":false}\n')
    assert not R.para_tela("127.0.0.1", porta, "avisos")([{"sinal": "vazamento", "ativo": True, "seq": 1}])
    s = _socket.socket(); s.bind(("127.0.0.1", 0)); livre = s.getsockname()[1]; s.close()
    assert not R.para_tela("127.0.0.1", livre, "avisos", timeout=0.5)([{"sinal": "x", "ativo": True, "seq": 1}])


class _Resp:
    def __init__(self, c): self.status_code = c
    def close(self): pass


def test_nuvem_aceita_so_2xx_e_manda_o_token():
    vistos = []
    def post(url, data=None, headers=None):
        vistos.append((url, _json.loads(data), headers["Authorization"])); return _Resp(201)
    assert R.para_nuvem("https://core.exemplo/api/avisos", "abc", "avisos", post=post)([{"sinal": "falta_de_luz", "ativo": True, "seq": 3}])
    assert vistos[0][2] == "Bearer abc" and vistos[0][1]["itens"][0]["sinal"] == "falta_de_luz"
    assert not R.para_nuvem("u", "t", "avisos", post=lambda *a, **k: _Resp(503))([])
    def cai(*a, **k): raise OSError("sem rede")
    assert not R.para_nuvem("u", "t", "avisos", post=cai)([])


class _Wlan:
    def __init__(self, conecta): self.conecta, self.ssid, self.ok = conecta, None, False
    def disconnect(self): self.ok = False
    def connect(self, ssid, senha): self.ssid = ssid; self.ok = self.conecta
    def isconnected(self): return self.ok


def test_troca_de_rede_e_tempo_limite():
    t = [0]
    def dormir(ms): t[0] += ms
    w = _Wlan(True); rede = R.trocar_rede(w, {"lab": ("arl-lab", "a"), "casa": ("casa", "b")}, lambda: t[0], lambda t0: t[0] - t0, dormir)
    assert rede("casa") and w.ssid == "casa"
    w2 = _Wlan(False); rede2 = R.trocar_rede(w2, {"lab": ("arl-lab", "a"), "casa": ("casa", "b")}, lambda: t[0], lambda t0: t[0] - t0, dormir)
    t0 = t[0]; assert not rede2("lab") and t[0] - t0 >= R.CONECTA_MS


# ---- T218: bateria (Modbus da DRS) junto dos avisos -------------------------------------------------------------
class MundoBat(Mundo):
    def __init__(self):
        super().__init__(); self.lidas = 0; self.bats = []; self.drs_ok = True

    def av(self):
        return Avisador(Avisos, ler=lambda p: self.pinos[p], para_tela=self._tela2, para_nuvem=self._nuvem,
                        rede=self.redes.append, agora=lambda: self.t, desde=lambda t0: self.t - t0, bateria=self._drs)

    def _drs(self):
        self.lidas += 1
        if not self.drs_ok:
            raise OSError("sem resposta")
        return {"vbat_V": 26.5, "iout_A": 2.9, "falhas": []}

    def _tela2(self, avs, bateria=None):
        if self.tela_ok:
            self.na_tela.extend(avs)
            if bateria:
                self.bats.append(bateria)
        return self.tela_ok


def test_bateria_vai_para_a_tela_a_cada_minuto():
    m = MundoBat(); a = m.av(); m.rodar(a, 180000)
    assert m.lidas == 3 and len(m.bats) == 3 and m.na_tela == [] and m.redes == []


def test_tela_fora_a_bateria_nao_vira_conexao_a_cada_volta_nem_vai_para_a_casa():
    m = MundoBat(); m.tela_ok = False; a = m.av()
    tentativas = []
    orig = m._tela2
    a.para_tela = lambda avs, bateria=None: (tentativas.append(1), orig(avs, bateria))[1]
    m.rodar(a, 120000)
    assert len(tentativas) <= 120000 // Avisos.REENVIO_MS + 1
    assert m.redes == []                                   # só bateria não é alarme: não troca de rede
    m.tela_ok = True; m.rodar(a, 10000)
    assert len(m.bats) == 1                                # a mais nova, uma vez


def test_drs_calada_nao_atrapalha_os_avisos():
    m = MundoBat(); m.drs_ok = False; a = m.av()
    m.pinos[5] = 0; m.rodar(a, 1000)
    assert [(x["sinal"], x["ativo"]) for x in m.na_tela] == [("vazamento", True)] and m.bats == []


def test_alarme_e_bateria_na_mesma_mensagem():
    m = MundoBat(); a = m.av()
    m.pinos[2] = 1; m.rodar(a, 500)
    assert m.na_tela[0]["sinal"] == "falta_de_luz" and len(m.bats) == 1


def test_fonte_parada_e_alarme_quando_o_contato_do_drdn_abre():
    m = Mundo(); a = m.av()
    m.pinos[6] = 1; m.rodar(a, 1000)
    assert [(x["sinal"], x["ativo"]) for x in m.na_tela] == [("fonte_parada", True)]

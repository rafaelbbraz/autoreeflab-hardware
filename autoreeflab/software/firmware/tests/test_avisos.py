# test_avisos.py — T209: o Pico dos avisos da central (arl/avisos.py) com pinos, rede e relógio falsos.
from arl.avisos import Avisador
from arl.config_avisos import Avisos


class Mundo:
    def __init__(self):
        self.t = 0
        self.pinos = {2: 0, 3: 0, 4: 0, 5: 1}          # tudo normal (veja config_avisos.py)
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

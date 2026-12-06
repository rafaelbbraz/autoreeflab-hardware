# jsonc.py — JSON canônico e CRC-32 do contrato, no subconjunto que roda no MicroPython (RP2040) e no CPython.
#
# Regra do contrato (contrato/README.md, validar.py): CRC-32 (IEEE 802.3, polinômio refletido 0xEDB88320, o do zlib)
# dos bytes UTF-8 da mensagem em JSON canônico SEM o campo `crc`: chaves em ordem, separadores sem espaço, UTF-8 cru
# (ensure_ascii=False do Python). Resultado em 8 hex minúsculos.
#
# Por que um parser próprio: o RP2040 roda o MicroPython com float de 32 bits. Um número que chega (ex.: 0.0204) e é
# reescrito a partir do float32 pode virar outro texto, e o CRC não bateria. Aqui cada número recebido guarda o TEXTO
# original para o canônico; o valor (int/float) vai para o uso. O Edge escreve os números com o repr do Python, que é o
# mesmo texto no fio e no canônico dele.
#
# Na saída, `numero()` escreve floats no formato que o Python lê e reescreve igual (repr mais curto: sem zeros no fim,
# expoente abaixo de 1e-4), com no máximo SIG algarismos significativos: o float32 do RP2040 tem ~7.

SIG = 6

_TAB = []
for _n in range(256):
    _c = _n
    for _ in range(8):
        _c = (_c >> 1) ^ 0xEDB88320 if _c & 1 else _c >> 1
    _TAB.append(_c)


def crc32(dados, c=0):
    c ^= 0xFFFFFFFF
    for b in dados:
        c = _TAB[(c ^ b) & 0xFF] ^ (c >> 8)
    return c ^ 0xFFFFFFFF


def hex8(n):
    s = "%x" % n
    return "0" * (8 - len(s)) + s


def crc_texto(texto):
    return hex8(crc32(texto.encode("utf-8")))


# ------------------------------------------------------------------------------------------------------ saída
_ESC = {'"': '\\"', "\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t", "\b": "\\b", "\f": "\\f"}


def texto(s):
    """string JSON como o json.dumps(ensure_ascii=False) do Python: só escapa aspas, barra e controles"""
    partes = ['"']
    for ch in s:
        e = _ESC.get(ch)
        if e is not None:
            partes.append(e)
        elif ord(ch) < 0x20:
            partes.append("\\u00" + "0123456789abcdef"[ord(ch) >> 4] + "0123456789abcdef"[ord(ch) & 15])
        else:
            partes.append(ch)
    partes.append('"')
    return "".join(partes)


def _expoente10(x):
    e = 0
    while x >= 10:
        x /= 10
        e += 1
    while x < 1:
        x *= 10
        e -= 1
    return e


def numero(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, int):
        return str(x)
    if x != x or x in (float("inf"), float("-inf")):
        raise ValueError("número inválido no JSON")
    if x == 0:
        return "0.0"
    sinal = "-" if x < 0 else ""
    a = -x if x < 0 else x
    e = _expoente10(a)
    d = SIG - 1 - e                      # casas decimais para SIG significativos
    if d < 1:
        d = 1 if e < 15 else 0
    n = int(a * 10 ** d + 0.5)
    if n == 0:
        return "0.0"
    dig = str(n)
    if len(dig) <= d:
        dig = "0" * (d - len(dig) + 1) + dig
    inteiro, frac = dig[:len(dig) - d], dig[len(dig) - d:]
    frac = frac.rstrip("0")
    if inteiro == "0" and frac[:4] == "0000":
        # o repr do Python usa expoente abaixo de 1e-4: 5e-05, 1.25e-05
        zeros = len(frac) - len(frac.lstrip("0"))
        sig = frac.lstrip("0")
        exp = zeros + 1
        return sinal + sig[0] + ("." + sig[1:] if len(sig) > 1 else "") + "e-" + ("0" if exp < 10 else "") + str(exp)
    return sinal + inteiro + "." + (frac or "0")


def canon(v):
    """JSON canônico: chaves em ordem, sem espaços, UTF-8 cru"""
    if v is None:
        return "null"
    if isinstance(v, (bool, int, float)):
        return numero(v)
    if isinstance(v, str):
        return texto(v)
    if isinstance(v, (list, tuple)):
        return "[" + ",".join(canon(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ",".join(texto(k) + ":" + canon(v[k]) for k in sorted(v)) + "}"
    raise ValueError("tipo sem JSON: %s" % type(v))


def assinar(msg):
    """mensagem (dict) → linha JSON canônica com o `crc` certo (sem o \\n)"""
    sem = {}
    for k in msg:
        if k != "crc":
            sem[k] = msg[k]
    sem["crc"] = crc_texto(canon({k: sem[k] for k in sem if k != "crc"}))
    return canon(sem)


# ------------------------------------------------------------------------------------------------------ entrada
class ErroJSON(ValueError):
    pass


_BRANCO = " \t\r\n"
_NUM = "0123456789+-.eE"


class _Leitor:
    def __init__(self, s):
        self.s, self.i = s, 0

    def pular(self):
        s, i = self.s, self.i
        while i < len(s) and s[i] in _BRANCO:
            i += 1
        self.i = i

    def valor(self, topo=False):
        """devolve (valor, texto canônico). No objeto do topo o canônico sai SEM o campo crc."""
        self.pular()
        if self.i >= len(self.s):
            raise ErroJSON("fim inesperado")
        ch = self.s[self.i]
        if ch == "{":
            return self.objeto(topo)
        if ch == "[":
            return self.lista()
        if ch == '"':
            v = self.texto()
            return v, texto(v)
        if ch in "-0123456789":
            return self.numero()
        for lit, v in (("true", True), ("false", False), ("null", None)):
            if self.s.startswith(lit, self.i):
                self.i += len(lit)
                return v, lit
        raise ErroJSON("caractere inesperado na posição %d" % self.i)

    def objeto(self, topo):
        self.i += 1
        d, pares = {}, []
        self.pular()
        if self.s[self.i:self.i + 1] == "}":
            self.i += 1
            return d, "{}"
        while True:
            self.pular()
            if self.s[self.i:self.i + 1] != '"':
                raise ErroJSON("chave esperada na posição %d" % self.i)
            k = self.texto()
            self.pular()
            if self.s[self.i:self.i + 1] != ":":
                raise ErroJSON("':' esperado na posição %d" % self.i)
            self.i += 1
            v, c = self.valor()
            if k in d:
                raise ErroJSON("chave repetida: %s" % k)
            d[k] = v
            if not (topo and k == "crc"):
                pares.append((k, c))
            self.pular()
            ch = self.s[self.i:self.i + 1]
            self.i += 1
            if ch == "}":
                break
            if ch != ",":
                raise ErroJSON("',' ou '}' esperado na posição %d" % (self.i - 1))
        pares.sort(key=lambda p: p[0])
        return d, "{" + ",".join(texto(k) + ":" + c for k, c in pares) + "}"

    def lista(self):
        self.i += 1
        xs, cs = [], []
        self.pular()
        if self.s[self.i:self.i + 1] == "]":
            self.i += 1
            return xs, "[]"
        while True:
            v, c = self.valor()
            xs.append(v)
            cs.append(c)
            self.pular()
            ch = self.s[self.i:self.i + 1]
            self.i += 1
            if ch == "]":
                break
            if ch != ",":
                raise ErroJSON("',' ou ']' esperado na posição %d" % (self.i - 1))
        return xs, "[" + ",".join(cs) + "]"

    def texto(self):
        s, i = self.s, self.i + 1
        partes = []
        while True:
            j = i
            while j < len(s) and s[j] != '"' and s[j] != "\\":
                if ord(s[j]) < 0x20:
                    raise ErroJSON("controle cru dentro de string")
                j += 1
            if j >= len(s):
                raise ErroJSON("string sem fim")
            partes.append(s[i:j])
            if s[j] == '"':
                self.i = j + 1
                return "".join(partes)
            e = s[j + 1:j + 2]
            if e == "u":
                cp = int(s[j + 2:j + 6], 16)
                i = j + 6
                if 0xD800 <= cp < 0xDC00 and s[i:i + 2] == "\\u":          # par substituto
                    baixo = int(s[i + 2:i + 6], 16)
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (baixo - 0xDC00)
                    i += 6
                partes.append(chr(cp))
            else:
                m = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}.get(e)
                if m is None:
                    raise ErroJSON("escape inválido")
                partes.append(m)
                i = j + 2

    def numero(self):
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
            raise ErroJSON("número inválido: %s" % lex)


def ler(linha):
    """linha JSON → (valor, canônico sem o `crc` do topo). Levanta ErroJSON."""
    if isinstance(linha, (bytes, bytearray)):
        try:
            linha = linha.decode("utf-8")
        except Exception:
            raise ErroJSON("não é UTF-8")
    r = _Leitor(linha)
    v, c = r.valor(topo=True)
    r.pular()
    if r.i != len(linha):
        raise ErroJSON("sobra depois do JSON")
    return v, c

# portal_text.py — the user-facing text of the setup portal (data only). The visible words are Brazilian Portuguese;
# this table is the ONLY place in the firmware where Portuguese is allowed (GLOSSARY.md rule: UI text lives in locale
# data, code stays in English). Keys are English. One table per device kind (`kinds`: what differs from the tower).
TEXT = {
    "lang": "pt-BR",
    "title": "Configurar a torre AutoReefLab",
    "intro": "Escolha a Wi-Fi da sua casa, digite a senha e o código de pareamento que aparece no app.",
    "ssid": "Rede Wi-Fi",
    "password": "Senha da Wi-Fi",
    "code": "Código de pareamento (8 caracteres)",
    "core_url": "Endereço do servidor (opcional)",
    "submit": "Conectar",
    "rescan": "Procurar redes de novo",
    "no_networks": "Nenhuma rede encontrada. Digite o nome da rede.",
    "device": "Torre",
    "done_title": "Torre conectada!",
    "done_body": "A torre vai reiniciar e aparecer no app em alguns segundos. Você já pode voltar para a Wi-Fi de casa.",
    "errors": {
        "wifi_failed": "Não consegui entrar na Wi-Fi. Confira o nome da rede e a senha.",
        "invalid_code": "Código inválido ou já usado. Gere um novo código no app.",
        "expired_code": "O código venceu (vale 15 minutos). Gere um novo código no app.",
        "device_owned": "Esta torre já pertence a outra conta. Peça ao dono para removê-la no app.",
        "no_internet": "A Wi-Fi conectou, mas o servidor não respondeu. Confira a internet e tente de novo.",
        "invalid_request": "Não foi possível configurar a torre. Tente de novo; se repetir, fale com o suporte.",
        "rate_limited": "Muitas tentativas seguidas. Espere um minuto e tente de novo.",
        "tls_failed": "Não foi possível confirmar a identidade do servidor (certificado). Confira o endereço e tente de novo.",
    },
    # the other standalone devices: only what changes from the tower text above
    "kinds": {
        "probes": {"title": "Configurar as sondas AutoReefLab", "device": "Sondas", "done_title": "Sondas conectadas!",
                   "done_body": "As sondas vão reiniciar e aparecer no app em alguns segundos. Você já pode voltar para a Wi-Fi de casa.",
                   "device_owned": "Estas sondas já pertencem a outra conta. Peça ao dono para removê-las no app.",
                   "invalid_request": "Não foi possível configurar as sondas. Tente de novo; se repetir, fale com o suporte."},
        "fluorometer": {"title": "Configurar o fluorímetro AutoReefLab", "device": "Fluorímetro",
                        "done_title": "Fluorímetro conectado!",
                        "done_body": "O fluorímetro vai reiniciar e aparecer no app em alguns segundos. Você já pode voltar para a Wi-Fi de casa.",
                        "device_owned": "Este fluorímetro já pertence a outra conta. Peça ao dono para removê-lo no app.",
                        "invalid_request": "Não foi possível configurar o fluorímetro. Tente de novo; se repetir, fale com o suporte."},
        "power-box": {"title": "Configurar a caixa de energia AutoReefLab", "device": "Caixa de energia",
                      "done_title": "Caixa de energia conectada!",
                      "done_body": "A caixa de energia vai reiniciar e aparecer no app em alguns segundos. Você já pode voltar para a Wi-Fi de casa.",
                      "device_owned": "Esta caixa de energia já pertence a outra conta. Peça ao dono para removê-la no app.",
                      "invalid_request": "Não foi possível configurar a caixa de energia. Tente de novo; se repetir, fale com o suporte."},
    },
}


def text_for(kind):
    """the portal text of one device kind: the tower text with that kind's overrides (error messages included)"""
    over = TEXT["kinds"].get(kind, {})
    t = {}
    for k in TEXT:
        if k != "kinds":
            t[k] = TEXT[k]
    errors = dict(TEXT["errors"])
    for k in over:
        if k in errors:
            errors[k] = over[k]
        else:
            t[k] = over[k]
    t["errors"] = errors
    return t

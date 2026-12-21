# portal_text.py — the user-facing text of the setup portal (data only). The visible words are Brazilian Portuguese;
# this table is the ONLY place in the firmware where Portuguese is allowed (GLOSSARY.md rule: UI text lives in locale
# data, code stays in English). Keys are English.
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
    },
}

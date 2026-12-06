# config_local_exemplo.py — copiar como config_local.py no Pico (um por placa). NÃO versionar a senha.
INSTRUMENTO = "torre"          # torre | sondas | fluorimetro | avisos (o Pico da central de energia)
WIFI_SSID = "minha-rede"
WIFI_SENHA = "minha-senha"
NOME = "arl-torre"             # nome do host (a central conecta em arl-torre.local:7070)
PORTA = 7070
# só para INSTRUMENTO = "avisos" (T210): a rede de cima é a da tela (ponto de acesso do laboratório); esta é a da casa,
# usada só quando há alarme e a tela não responde há 60 s
TELA_HOST = "10.42.0.1"        # IP da tela no ponto de acesso dela (o padrão do NetworkManager no Raspberry Pi OS; conferir)
PORTA_AVISOS = 7071
CASA_SSID = "rede-da-casa"
CASA_SENHA = "senha-da-casa"
NUVEM_URL = "https://<core>/api/avisos"
NUVEM_TOKEN = "token-do-aparelho"

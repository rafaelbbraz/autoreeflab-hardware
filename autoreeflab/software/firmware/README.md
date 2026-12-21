# Firmware base do AutoReefLab (G4)

MicroPython para o **Raspberry Pi Pico W** (RP2040): é o controlador da **torre dupla** (`tower`), das **sondas** do
sump (`probes`), do **fluorímetro** (`fluorometer`) e da **caixa de energia** (`power-box`). Cada aparelho é
**standalone** (`arl/standalone.py`): pareia com a conta pelo próprio portal (rede `AutoReefLab-XXXX`), guarda os
eventos na flash, acerta a hora por NTP e envia direto para a API do Core por HTTPS **com o certificado do Core
verificado** (`ca.der`). A torre e o fluorímetro executam protocolos; as sondas leem o sump de tempos em tempos; a caixa
de energia envia os avisos e a bateria (`arl/duties.py`). Os eventos seguem o **contrato 2.1** (`../contract/`). Todo o código está em
inglês; os nomes seguem `../GLOSSARY.md` (a única exceção é a tabela de textos do portal, `arl/portal_text.py`).
**O instrumento mede, se protege e executa; o Core calcula.** Nada foi gravado em placa: não há placa nesta rodada.

```
firmware/
  main.py                  entrada no Pico: todo aparelho é standalone; sem config_local.py = torre (portal na 1ª vez)
  config_local_example.py  OPCIONAL: INSTRUMENT (tower | probes | fluorometer | power-box), CORE_URL
  ca.der                   as raízes que o HTTPS aceita (ISRG Root X1 + Amazon Root CA 1, DER, 2228 bytes): vai na flash
  pc.py                    o aparelho standalone inteiro no PC (CPython) com a HAL falsa: portal numa porta local → Core real
  arl/
    standalone.py          o laço standalone: modo setup ↔ normal, busca da config, "medir agora", agenda, envio, 401
    duties.py              o trabalho periódico de cada tipo: leituras das sondas, avisos e bateria da caixa de energia
    portal.py · portal_text.py
                           modo configuração: AP aberto, portal HTTP sem bloqueio (/, /scan, /setup, /status), pareamento;
                           portal_text.py = tabela de textos visíveis (pt-BR, só dados)
    settings.py            settings.json / config.json na flash (escrita atômica), device_id, reset de fábrica, botão
    http_client.py         cliente HTTP(S) com socket + ssl (mesmo código no Pico e no PC): chunked, timeout, retry,
                           TLS que verifica o certificado e o nome do Core (`ca.der`) e falha fechado (`TLSError`)
    timebase.py            hora por NTP (válida ou não), ISO 8601, UUID v7
    journal.py             diário de eventos na flash: segmentos, seq que sobrevive a reinício, lote para o Core
    executor.py            executor local de protocolo (eventos do contrato 2.1)
    seawater.py            química do mar (porte de calc/src/seawater.rs) para a HAL falsa
    jsonc.py               JSON canônico + CRC-32 do contrato (parser próprio: guarda o texto dos números)
    core.py                protocolo: cmd/ack/tel/evt/err, memória de 16 ids, boot, state, busy, stop
    safety.py              intertravamentos (valem sempre)
    actions.py             as ações do contrato na torre, nas sondas e no fluorímetro
    hal.py                 HAL abstrata · hal_pico.py (real) · hal_fake.py (PC, física simples + química do mar)
    fake_color.py          (só PC) a química de cor da HAL falsa: AS7341 por Beer–Lambert, métodos de cor, indicador Ca/Mg
    fake_fluor.py          (só PC) a fluorescência da HAL falsa (espelho de calc/src/fluor.rs): OPA/amônia, clorofila, rubi
    drivers/               MCP23017, DRV8833, TCA9548A, NAU7802, AS7341, EZO (pH/EC/ORP), ADS1220, com o datasheet citado
    tower_config.py        pinos, endereços, canais e limites de cada instrumento (com as fontes)
    probes_config.py · fluorometer_config.py · power_box_config.py
    status_led.py          os 4 padrões do LED de estado (D5 + modo configuração)
    board_test.py          teste das placas da coroa na bancada (etapa 2, D5)
    alerts.py · drs_modbus.py
                           a lógica dos avisos da caixa de energia (`Alerter`, T209) e a leitura da DRS por Modbus
                           (T217/T218); quem entrega é o diário (`duties.PowerBoxAlerts`, ver abaixo)
    transport.py           `MemoryTransport`: o caminho de comando do contrato em memória (executor ↔ Core)
    wifi.py                Wi-Fi da casa com reconexão (1, 2, 4 … 30 s)
    clock.py               relógio (ticks_diff) e o uptime que vira o t_ms
    startup.py             monta config + HAL + transporte → núcleo (`Core`)
  shims/                   utime, machine, network, ntptime para o CPython (SÓ no PC; não vão para o Pico)
  tests/                   pytest no PC (366 testes) + fake_core.py (a API do aparelho num http.server local)
```

## Testar no PC

```
cd software/firmware
../.venv/bin/pip install pytest jsonschema mpy-cross     # mpy-cross confere que tudo compila para o MicroPython
../.venv/bin/python -m pytest                            # ~8 min (ponta a ponta e jornadas de falha usam relógio real)
```

| Arquivo | O que prova |
|---|---|
| `test_jsonc.py` | CRC-32 = zlib; o canônico de todos os exemplos válidos do contrato (`examples/valid/msg_*`) = `validate.canon()` e o CRC bate, em qualquer ordem de chaves e com espaços; números saem no formato que o Python relê igual |
| `test_protocol.py` | `hello`/`cap`/`evt restart` ao conectar (seq por conexão); `state` no formato 2.0; boot novo a cada reinício; CRC errado → `err crc` sem id e nada acontece; versão, dev, tipo e JSON errados; **contrato 1.0/1.1 recusado** (`err format`); args ruins; dose por massa; leituras das 3 placas; `rotate`; `busy`, `state` e `stop` no meio de uma ação. **Toda mensagem que sai passa no schema + CRC do `contract/validate.py`** |
| `test_idempotency.py` | mesmo id → mesma resposta sem repetir a ação (inclusive depois de reconectar e quando a resposta foi um `err` depois de mexer); memória dos últimos 16; reinício perde a memória e nasce desligado |
| `test_interlocks.py` | um teste por intertravamento (abaixo), com relógio falso |
| `test_config.py` | canais da torre = `tower.map.json`; canais do fluorímetro = `fluorometer.map.json`; 2 bits por mini sem repetir; a HAL do Pico liga o bit certo num I2C falso e desliga tudo; só módulos que o MicroPython tem; **compila no `mpy-cross` 1.29** (todos os módulos novos também); LED de estado; `board_test` |
| `test_settings.py` | `device_id` = `tower-` + 12 hex do `unique_id`; nome do AP; valores sobrevivem a reinício; escrita atômica (temporário quebrado não estraga; arquivo corrompido = começa limpo); config em arquivo próprio; reset de fábrica apaga Wi-Fi, token e config e mantém o `core_url`; botão só dispara com 10 s seguidos, uma vez |
| `test_http_client.py` | contra um `http.server` local: Content-Length, chunked, até fechar, POST JSON, corpo em fluxo com tamanho conhecido, retry com backoff em 5xx (4xx não repete), timeout, conexão recusada, resposta grande demais recusada, **HTTPS** com certificado local (openssl) |
| `test_portal.py` | AP aberto `AutoReefLab-6677`; formulário com a lista de redes (escapada); `/scan` em JSON; `/setup` entra na Wi-Fi, pareia (corpo exato do `claim`), grava e responde sucesso; cada erro (`wifi_failed`, `invalid_code`, `expired_code`, `device_owned`, `no_internet`, `invalid_request`, `rate_limited`) volta ao formulário com a mensagem; `/status`; redireciona o resto; tudo de novo por **socket de verdade**; LED lento-duplo |
| `test_time_journal.py` | ISO ida e volta (fuso, sem fração); hora inválida até o NTP responder; `server_time` como reserva; NTP 1×/dia (1×/min enquanto inválida); UUID v7 (formato, ordem, únicos); eventos do contrato com `seq` crescente; seq e eventos sobrevivem a reinício; linha cortada por queda de energia é descartada; lotes ≤ 500 que **passam no schema**; só apaga o segmento confirmado pelo Core; offline não perde nada; evento sem hora ganha a hora pelo uptime; flash cheia apaga o segmento mais velho com `alert journal_full` |
| `test_executor.py` | KH completo pelo executor local: estados, `command`/`ack`/`dose`/`reading` com os corpos do contrato, rótulos `titrate.<i>` e `iter`, **todos os eventos validados**; temperatura fora → `abort_with_rinse` (`cleanup.0/1`); `err` do Core → `error` + `retry_step`; `max_steps`; protocolo inválido não começa; outro aparelho aborta na preparação; reinício no meio da titulação → `recovering` → `failed restart` → enxágue; reinício numa etapa retomável → recomeça a etapa e completa |
| `test_standalone.py` | torre nova em modo configuração → portal → modo normal (config com `X-Firmware`, `alert restart` enviado); LED do modo configuração; "medir agora" → ack com `run`, corrida e envio; espera a corrida em curso; protocolo desconhecido → ack `ok: false`; ack perdido não roda duas vezes (nem depois de uma queda de energia, nem se a queda vier entre começar a corrida e guardar o ack); agenda roda uma vez por horário e só com hora válida; offline continua a agenda e guarda o diário, envia quando volta; Core fora: espera 5, 10, 20, 40, 60, 60 s e volta; Wi-Fi caída: a corrida segue sem chamar a rede e envia quando volta; "medir agora" espera a hora do Core quando o NTP falha; 401 → modo configuração; comando e botão de reset de fábrica (inclusive segurado no meio de uma ação longa: para em 10 s, tudo desligado) |
| `test_seawater.py` | constantes iguais aos testes do Rust (K1, K2, KB, Kw, Nernst, Tris, dKH); `dic_from` ida e volta; ácido em excesso → pH 3,14; a célula da HAL falsa segue o modelo; ruído pequeno e repetível pela semente; **KH completo no PC dá curva realista** (começa perto de −79 mV, sobe, equivalência a menos de 8 % do esperado, termina perto de pH 3) |
| `test_hal_fake.py` | HAL falsa: o PC travado (0,5 s) não faz a bomba simulada passar da dose (passo máximo `MAX_STEP_S` = 40 ms, 2 × `PERIOD_MS`); uma volta normal do laço (~26–30 ms: o `sleep(0.02)` do macOS atrasa) entra inteira na bomba simulada (com o teto antigo de 20 ms as bombas andavam a 50–70 % do fluxo e os testes de relógio real ficavam lentos na proporção da folga do relógio do PC) |
| `test_alerts.py` · `test_drs_modbus.py` | a lógica dos avisos da caixa de energia (repique, ordem, reenvio, bateria junto) e o Modbus da DRS conferido contra os quadros do manual |
| `test_tls.py` | **TLS verificado** (etapa 9): o `ca.der` enviado é exatamente ISRG Root X1 + Amazon Root CA 1 (SHA-256); com um servidor HTTPS local e uma CA de teste (openssl): aceito com a CA configurada (sozinha ou junto das outras), **recusado** com outra CA (nada sai do aparelho, não repete), recusado com o nome errado (certificado de `localhost`, conexão em `127.0.0.1`), recusado sem `ca.der` (falha fechado); caminho do MicroPython com um `ssl` falso: `CERT_REQUIRED`, uma raiz por `load_verify_locations(cadata=…)`, `server_hostname`, o erro −0x2700 do mbedtls vira `TLSError`, contexto montado uma vez |
| `test_devices.py` | etapa 7 com relógio falso: cada tipo (`probes`, `fluorometer`, `power-box`) tem o `device_id` próprio e pareia pelo portal (corpo do `claim` passa no schema); sondas leem logo e a cada `read_every_s` (padrão 300 s, mínimo 10 s, vem da config do Core), sensor que falha vira `error`, offline guarda e envia depois; fluorímetro roda `nh3-opa` e `chl-in-vivo` (exemplos do contrato) até `completed` e o `abort_with_rinse` esvazia e enxágua a cubeta; caixa de energia: aviso e volta ao normal com `seq`, repique não vira aviso, bateria a cada `read_every_s`, DRS calada não atrapalha, aviso novo sai mesmo depois do Core fora (pula a espera), watchdog alimentado |
| `test_devices_end_to_end.py` | o `pc.py` em outro processo como sondas, fluorímetro e caixa de energia (`--signals` liga e desliga a falta de luz) contra o `fake_core.py`: portal por HTTP → `claim` com o `kind` → modo normal → eventos válidos com o `edge` do aparelho |
| `test_failure_journeys.py` | as jornadas de falha (etapa 13) com o `pc.py` em outro processo e o `fake_core.py`: senha da Wi-Fi errada (fica no modo configuração, não gasta o código; a certa funciona); código vencido, usado, inexistente e limite de tentativas (mensagem certa, nada gravado; um código novo funciona); internet cai no meio da corrida (termina local, o diário espera, a resposta perdida reenvia e o Core guarda cada evento uma vez); Core fora no boot (a agenda roda com a hora do NTP e envia quando o Core volta); token revogado no meio da corrida (apaga token, diário, corrida e config; o novo dono começa limpo); queda de energia (SIGKILL) numa etapa retomável (recomeça e conclui) e numa não retomável (`failed restart` → enxágue → `aborted`), sem evento repetido e com a cadeia de estados sem buraco; sem NTP (a agenda espera a hora do `server_time`; eventos com hora de verdade) |
| `test_color_methods.py` | etapas 5 e 6 pelo executor local com os **protocolos de exemplo do contrato**: cada método de cor (`po4-color`, `no3-color`, `si-color`, `k-turbidity`, `iodine-color`) completa, doses dentro da tolerância, 3 brancos que concordam, sem analito só a cor do reagente (A < 0,05) e com o "sump" a cor sobe, LED apagado depois de cada leitura; A do PO₄ linear (Beer–Lambert, ~0,29/ppm em 680 nm); ler antes do tempo de reação dá menos cor; Ca e Mg viram de vinho para azul, a pré-dose para antes do ponto final e o `repeat` para `after_steps` depois da virada; sem metal nunca vira → `limit` → enxágue; `times` lê 3 vezes; `color_change` sem `ratio` não começa. **Com o Rust compilado**, os eventos do firmware passam pelo `arl-calc`: padrões → `color-curve` → `color` recupera o PO₄; `ca` e `mg` recuperam 440 e 1350 ppm |
| `test_fluor_methods.py` | etapa 12 pelo executor local com os **protocolos do fluorímetro do contrato** (`nh3-opa`, `chl-in-vivo`): o `calc` deles é `fluor` com `nh4`/`chlorophyll` e as calibrações `curve-<parameter>`; as leituras saem como o cálculo lê (3 `blank.0` + 3 `signal.0` com `iter`, `<m>_V` − `<m>_dark_V` = `<m>_signal_V`, doses por `volume_uL`); a amônia só brilha depois do OPA e cresce com o NH₄; o branco da clorofila é o rubi (0,31 V) e o sinal soma as células. **Com o Rust compilado**: padrões → `fluor-curve` → `fluor` recupera NH₄ 0,037 ppm e clorofila 1,3 µg/L dentro de k·u |
| `test_color_end_to_end.py` | o `pc.py` em outro processo (relógio real, `--fast` acelera as reações) pareado com o `fake_core.py`: "medir agora" de um PO₄ curto (célula C) e de um Ca curto (célula T), derivados dos exemplos do contrato; todos os eventos válidos; A ≈ 0,027 em 680 nm; razão F5/F7 vira; com o Rust compilado, `arl-calc ca` dá 420 ppm |
| `test_standard.py` | etapa 11, o padrão ARL-P1 no **canal 30** (K8 j = 0 → U2, porta B, bits 0/1): o 30 nunca doseia na célula T (`format`), dose acima de 2,5 g recusada (`limit`, nada liga), purga da linha gasta 0,5 g (a da amostra segue 2 g), mini travada para no teto (`pump_time`), uma bomba por célula também com o 30. Os 5 protocolos `<parâmetro>-curve` do contrato completam pelo executor: doses do 30 só nos pontos `p1`…`p5`, `source: "standard"`, ±5 mg; `tare` ≤ 0,25 g (RO); A − A(branco) ∝ massa de padrão (desvio < 8 %); o meio repetido a < 3 %. **Com o Rust compilado:** `color-curve` aceita as 5 curvas; `po4-check` passa contra a curva (recuperação a < 3 %) e reprova com o padrão a 85 % (`out_of_tolerance`) |
| `test_standard_end_to_end.py` | o `pc.py` em outro processo pareado com o `fake_core.py`: "medir agora" de uma curva de iodo curta (branco, 1,0 g, 2,0 g e o meio repetido; enxágues de 1 ciclo, esperas de 1 s; ~3 min de relógio real) e da checagem semanal de iodo; eventos válidos no Core; com o Rust compilado, `color-curve` aceita a curva dos eventos enviados e `color-check` passa |
| `test_end_to_end.py` | o `pc.py` em outro processo, relógio real, contra o `fake_core.py`: portal por HTTP → pareia → modo normal → "medir agora" → KH curto (titulante com tolerância de 20 mg: ~15 s de corrida, orçamento de 120 s) → eventos válidos no Core; reinicia e volta direto ao modo normal; token revogado → modo configuração |

### Fluorescência da HAL falsa (`arl/fake_fluor.py`, espelho de `calc/src/fluor.rs`, etapa 12)
Com o LED do método aceso, o OPT101 vê 5 mV de escuro + o brilho da cubeta: fundo (luz parasita 4 mV no `opa`; a esfera
de rubi 0,31 V no `chl`) + matriz da amostra × fração de amostra + reagente (OPA 30 mV) × fração de OPA + v_por_unidade ×
analito na cubeta × extensão (OPA: 1 − exp(−t/τ) desde o canal 3, τ = 1800 s × `tau_scale`; clorofila instantânea).
`water` traz `nh4` 0,03 ppm e `chlorophyll` 0,8 µg/L; o canal 4 (padrão de amônio) traz 1 ppm (ESTIMADO); ruído
relativo `fluor_noise` 0,2 %. As minis do fluorímetro (dose por tempo, sem balança) integram o intervalo inteiro do
relógio falso; o teto de 20 ms por passo fica só na torre (protege a conferência da balança). Tudo ESTIMADO.

### Química de cor da HAL falsa (`arl/fake_color.py`, espelho de `calc/src/chem.rs`)
- **AS7341:** com o LED apagado = escuro (3 contagens); com a célula vazia = exatamente as contagens de base; com
  líquido, contagem = base · 10^(−A(λ)) em cada canal (F1 415 … F8 680, NIR 910; `clear` = média de F1–F8), ruído
  relativo `color_noise` (0,1 %). A `read` de `as7341` acende o LED da célula só durante a leitura (`AS7341_LED_MS` =
  50 ms de aquecimento, ESTIMADO) e apaga no fim, também na HAL do Pico.
- **Célula C:** a amostra traz o "sump" (`hal.water`: PO₄ 0,06, NO₃ 8, Si 0,3, K 400, I 0,06, Ca 420, Mg 1300 ppm). Quando
  todos os reagentes de um método estão na célula, o produto se forma com extensão 1 − exp(−t/τ) desde o último
  reagente (τ × `tau_scale`; o `pc.py --fast` usa 0,002) e absorve numa banda gaussiana proporcional ao analito na
  célula; os reagentes têm cor própria pequena (branco do reagente).
- **Célula T:** EDTA (canal 8 = 0,05 mol/kg, canal 11 = 0,1 mol/kg) e indicador (canal 7 = Ca, só Ca; canal 10 = Mg,
  Ca + Mg): metal livre pelo equilíbrio M + Y ⇌ MY e fração do indicador ligada (M + In ⇌ MIn); ligado = vinho (~550
  nm), livre = azul (~620 nm). Constantes condicionais ESTIMADAS (Ca pH 12,5: log K' 10,7 e 5,0; Mg pH 10: 8,3 e 5,4).
- **Resíduo da purga:** o esvaziamento para a 0,2 g do alvo, então 0,2–0,4 g ficam no frasco; os protocolos de cor e
  titulação purgam 2 vezes e leem a massa (`tare`) antes da amostra, e o Rust conta esse resíduo como amostra (sem isso o
  Ca saía 7 % alto). O KH (`kh-gran`) tem o mesmo efeito e ainda não tem `tare`. Nas corridas do padrão o `tare` vem
  depois de um enxágue com RO: o resíduo é RO (o Rust o conta só no total).
- **Padrão ARL-P1 (canal 30, etapa 11):** `hal.standard` = PO₄ 2,00 · NO₃ 10,0 · Si 10,0 · K 125 · I 0,60 mg/kg em RO
  (`fake_color.STANDARD`; sem alcalinidade nem boro); um teste pode degradar (`hal.standard["po4"] *= 0.85`). Vazão
  falsa 0,2 g/s (a tolerância das doses do padrão é 5 mg). Um reagente só conta (cor e branco de reagente) acima de
  1 mg na célula (`REAGENT_MIN_KG`): o que os enxágues deixam de um ponto (~10⁻⁸ kg) não pinta o próximo.
  `hal.pumped[canal]` soma os gramas movidos (testes).

## Rodar no PC (a torre inteira, falando com um Core de verdade)

```
../.venv/bin/python pc.py --setup --core-url http://127.0.0.1:3000 --portal-port 8080 --fast
```
Abra `http://127.0.0.1:8080` (é o portal que no Pico fica em `http://192.168.4.1`), escolha a rede, a senha e o
código de pareamento do app. Opções: `--instrument tower|probes|fluorometer|power-box`, `--setup` (reset de fábrica antes: começa no modo configuração), `--core-url`,
`--portal-port` (0 = o sistema escolhe), `--data-dir` (a "flash": `settings.json`, `config.json`, `journal/`,
`run.json`; padrão na pasta temporária), `--unique-id` (hex; várias torres no mesmo PC), `--fake-wifi SSID:SENHA`
(redes em volta: senha errada falha; sem isso qualquer rede conecta), `--no-ntp` (o NTP nunca responde: a hora vem
só do `server_time` do Core), `--fast` (no fluorímetro: minis a 1000 µL/s e esvaziamento de 1 s), `--seed`, `--ca ARQUIVO`
(as raízes do HTTPS; padrão o `ca.der`: um Core local com certificado próprio passa a CA dele), `--signals ARQUIVO`
(caixa de energia: lista JSON dos sinais em alarme, relida enquanto roda, ex.: `["leak"]`)
(`--standalone` é aceito e não muda nada: é o único modo). Escreve uma linha por evento: `DEVICE <device_id>`,
`PORTAL <porta>`, `MODE setup` / `MODE normal`.

## Modo standalone (`arl/standalone.py`)

- **Identidade:** `device_id` = `"<kind>-"` + os últimos 12 hex de `machine.unique_id()` (minúsculo; `kind` = `tower`,
  `probes`, `fluorometer` ou `power-box`). É o `edge` de todo lote e o `serial` no Core. AP = `AutoReefLab-` + os 4
  últimos hex. O portal mostra o nome do aparelho (`portal_text.TEXT["kinds"]`).
- **Flash:** `settings.json` (`wifi_ssid`, `wifi_password`, `core_url`, `token`, `poll_s`, `device_id`, `handled`,
  `schedule_done`), `config.json` (última config: `poll_s`, `protocols`, `schedules`; só regrava se mudou),
  `journal/<seq>.jl` (diário), `run.json` (estado da corrida). Toda escrita é temporário + `os.rename` (atômica).
- **Modo configuração** (sem Wi-Fi ou sem token): AP aberto + portal (`GET /`, `GET /scan`, `POST /setup`,
  `GET /status`; o resto → 302 para `/`). `POST /setup` entra na Wi-Fi (AP e estação juntos, até 20 s), faz
  `POST /api/device/claim` `{code, device_id, kind, model, firmware}`, grava Wi-Fi + token + `core_url` e mostra a página
  de sucesso; 3 s depois passa ao modo normal (no Pico sem reiniciar). Erros: senha/rede → `wifi_failed`; 404
  `invalid_code`; 410 `expired_code`; 409 `device_owned`; 422 `invalid_request` (mensagem genérica); 429
  `rate_limited` ("espere um minuto"); certificado do Core não verificado → `tls_failed`; sem resposta ou outro
  status → `no_internet`. Antes do `claim` acerta o relógio (NTP): o HTTPS confere as datas do certificado. LED: duas
  piscadas curtas a cada 2 s.
- **Modo normal:** cada volta do laço = uma unidade do executor (ou ~100 ms parado) + Wi-Fi (1 … 30 s), NTP (1×/dia;
  sem NTP vale o `server_time` do Core), `GET /api/device/config` a cada `poll_s` com `Authorization: Bearer` e
  `X-Firmware`, envio do diário (parado: logo; em corrida: a cada 30 s; lotes de 100, no máximo 5 por volta).
  Comandos: `run_now` → começa e responde `{"ok": true, "run"}` (com outra corrida em curso o comando espera no Core;
  protocolo que não está na config → `{"ok": false, "error"}`); `factory_reset` → ack e reset. Os últimos 16 acks
  ficam guardados: um comando cujo ack se perdeu recebe o mesmo ack de novo e **não roda duas vezes**; o `run.json`
  guarda o id do comando (`command`), então uma queda de energia entre começar a corrida e guardar o ack também não
  repete a corrida. Agenda: um
  horário (`next_at` + k·`every_h`) vencido roda uma vez, **só com hora válida**, mesmo offline. Rede caída: tudo
  continua local, chamadas de rede esperam 5 … 60 s. **401** em qualquer chamada → apaga o token e o que é do dono
  (diário, corrida, config) e volta ao modo configuração.
- **Trabalho de cada tipo (`arl/duties.py`), a cada volta do modo normal:**
  - **Sondas** (`PeriodicReadings`): a cada `read_every_s` (campo da config do Core; sem ele `READ_EVERY_S` = 300 s,
    ESTIMADO; nunca menos de 10 s) um `read` de `ph`, `orp` e `temperature` pelo mesmo caminho de comando do executor →
    evento `reading` sem corrida: `{"source": "periodic", "data": {"ph_mV", "orp_mV", "temperature_C"}, "t_ms", "raw":
    true}`. Leitura que falha → `error` `{"reason": "periodic reading failed", "response": {"code", "msg"}}`. Não lê
    durante uma corrida (um protocolo como o `cal-ph-tris` lê as sondas ele mesmo).
  - **Fluorímetro:** nada a mais; roda os protocolos pelo executor como a torre (`nh3-opa`, `chl-in-vivo`; dose por
    `volume_uL`). Falha com `abort_with_rinse` esvazia e enxágua a cubeta (sem `cell`).
  - **Caixa de energia** (`PowerBoxAlerts`): o `Alerter` lê os 5 sinais a cada volta (~100 ms; 3 iguais seguidos
    aceitam a mudança) e a DRS a cada `read_every_s` (sem ele `BATTERY_MS` = 60 s). Aviso → `alert` `{"event":
    "mains_failure"|"battery_low"|"relay_cut"|"leak"|"supply_stopped", "active", "seq"}` (o `seq` recomeça a cada boot;
    o `alert restart` diz o boot); bateria → `reading` `{"source": "battery", "data": {"vbat_V", "ibat_A", "tbat_C",
    "vout_V", "iout_A"}, "faults": [...]}`. Um aviso novo pede envio na hora (`Standalone.upload_now`: pula a espera
    de rede). Watchdog de 8 s e laço sem bloqueio como na torre.
- **TLS (etapa 9):** todo `https://` verifica o certificado do Core e o nome (`http_client.tls_context`):
  `ssl.SSLContext(PROTOCOL_TLS_CLIENT)` com `CERT_REQUIRED`, uma raiz por `load_verify_locations(cadata=…)` (o mbedtls do
  MicroPython aceita um DER por chamada e acumula), `server_hostname` = o host da URL (no Pico o mbedtls confere o nome;
  no PC, `check_hostname`). As raízes vêm do `ca.der` na raiz da flash (lido na 1ª chamada HTTPS): ISRG Root X1 (Let's
  Encrypt, o certificado do Kamal) e Amazon Root CA 1 (ACM/ALB). **Falha fechado:** sem `ca.der`, cadeia que não chega
  a uma das raízes ou nome errado → `http_client.TLSError` (um `OSError`: o laço trata como rede fora e espera); nada é
  enviado e não repete. `http://` (Core na rede local) continua sem TLS. O mbedtls confere as datas do certificado pelo
  RTC: por isso o NTP vem antes do `claim` e de toda chamada no modo normal.
- **Reset de fábrica:** botão no `PIN_RESET_BUTTON` (GP17, ESTIMADO; pull-up, apertado = 0) segurado 10 s
  (`RESET_HOLD_MS`; vigiado também dentro das ações pelo `Core.watch_hook`: a ação em curso para na hora com tudo
  desligado) ou o comando `factory_reset` → apaga Wi-Fi, token, config, diário e corrida; no Pico,
  `machine.reset()` e volta no modo configuração.
- **Executor local (`arl/executor.py`):** estados,
  "grava antes de agir", `repeat` até `end_of_curve` (`delta_mV`), `times` (exatamente `max_steps` vezes: branco e cor)
  ou `color_change` (a razão `ratio` de 2 canais do AS7341 mudou `delta_rel` desde a 1ª leitura; depois mais
  `after_steps` iterações; sem `ratio` o protocolo nem começa), `limits`, `failures` (`retry_step` só em etapa
  retomável; `abort_with_rinse` esvazia e enxágua cada célula usada, `cleanup.<i>`). Os comandos vão ao `Core` do
  firmware como linhas assinadas por um `MemoryTransport` (mesmo caminho, mesmos intertravamentos e memória de ids).
  Eventos do contrato 2.0, com `device: "tower"` em todos (inclusive `state`). Reinício no meio: a torre sempre reinicia
  junto (bombas desligadas, memória de ids perdida) → etapa retomável recomeça, não retomável falha (→ `failures`).
  O `recovering` sai de `running`/`finishing` (nunca de `awaiting_ack`, que não é evento): a cadeia de estados não tem
  buraco.
- **Diário (`arl/journal.py`):** segmentos de até 100 eventos; o `seq` continua depois de reiniciar; envio por fluxo
  (o corpo do lote nunca fica inteiro na RAM); apaga o segmento quando todos os ids voltam em `ids`; 400/422 (fora do
  contrato) apagam o lote e gravam um `error` (senão travaria a fila); limite de 256 KB: passa disso, apaga o segmento
  mais velho e grava `alert journal_full {dropped, first_seq, last_seq}`. Evento sem hora válida é gravado com `t`
  nulo e recebe a hora pelo uptime no envio (de um boot anterior: a hora do envio).
- **Travamento:** quem manda os comandos é o executor no mesmo programa; um travamento dele (ou do núcleo) é pego
  pelo watchdog de hardware (8 s).
- **RAM (estimativa, não medida):** o Pico W tem ~190 KB de heap livre depois do driver da Wi-Fi. Código como `.mpy`
  na RAM ≈ 80 KB (núcleo + drivers ≈ 40 KB, standalone/executor/diário/portal/HTTP ≈ 40 KB); objetos do núcleo ≈ 15 KB;
  config com protocolos + estado da corrida ≈ 15–25 KB; uma conexão TLS (mbedTLS) ≈ 30–45 KB enquanto dura; resposta
  HTTP ≤ 64 KB (normalmente < 8 KB; a do lote de 100 ids ≈ 5 KB). Pico ≈ 160–175 KB: cabe, mas apertado. Recomendado
  **congelar os módulos no firmware** (frozen `.mpy`: o bytecode fica na flash e libera ~80 KB).
- **RAM da verificação TLS (estimativa, não medida):** `ca.der` tem 2228 bytes (ISRG X1 1391 + Amazon 837). Na 1ª
  chamada HTTPS o arquivo é lido (2,2 KB, temporário), o mbedtls guarda a sua cópia analisada das 2 raízes (DER + ~0,6 KB
  de estrutura cada ≈ **3,5 KB fixos** enquanto o contexto existir; o contexto é montado uma vez e a cópia em Python é
  solta). Durante o aperto de mão, a conferência da cadeia soma **~4–6 KB temporários** (a assinatura RSA-4096 da ISRG X1
  sobre o intermediário: números de 512 bytes) além dos 30–45 KB da conexão TLS, que já existiam sem verificação (o
  mbedtls analisa a cadeia do servidor de qualquer jeito). Tempo: a conferência RSA-4096 (expoente 65537) no RP2040 a
  125 MHz deve levar ~0,1–0,3 s por conexão (ESTIMADO). Total novo ≈ 4 KB fixos + ~5 KB no pico: cabe na folga acima.
  Medir com `gc.mem_free()` antes/depois do 1º `request` na placa.

## Gravar no Pico W (quando houver placa)

1. MicroPython no Pico W: segure o BOOTSEL, ligue o USB e copie o `.uf2` do **Pico W** (micropython.org/download/RPI_PICO_W).
2. No PC:
   ```
   ../.venv/bin/pip install mpremote
   # torre: NÃO precisa de config_local.py (configura pelo portal). Pico dos avisos: cp config_local_example.py config_local.py
   ../.venv/bin/mpremote mkdir :arl
   ../.venv/bin/mpremote mkdir :arl/drivers
   ../.venv/bin/mpremote cp arl/*.py :arl/          # hal_fake.py pode ir junto: o Pico não a importa
   ../.venv/bin/mpremote cp arl/drivers/*.py :arl/drivers/
   ../.venv/bin/mpremote cp main.py :
   ../.venv/bin/mpremote cp ca.der :                # as raízes do HTTPS: sem ele todo https:// é recusado
   ../.venv/bin/mpremote reset && ../.venv/bin/mpremote repl      # mostra "AutoReefLab tower-… setup boot-…"
   ```
   Sondas, fluorímetro e caixa de energia: o mesmo, com um `config_local.py` de uma linha (`INSTRUMENT = "probes"`,
   `"fluorometer"` ou `"power-box"`). Para economizar RAM: compilar antes com `mpy-cross` e copiar os `.mpy` (menos
   `main.py`), ou congelar no firmware. Core com outra CA (ex.: certificado próprio na rede local por HTTPS): acrescente
   o DER dela ao fim do `ca.der` (`cat ca.der minha_ca.der > ca.der.novo`).
3. **Balança** (por célula, uma vez; o contrato não tem ação de calibração, ver pendências), no REPL com `Ctrl-C`:
   ```
   from arl.hal_pico import HalPico; from arl import startup
   h = HalPico(startup.config("tower"))
   h.calibrate_scale("t")           # célula vazia: zero
   h.calibrate_scale("t", 20.0)     # com um peso de 20,0 g → grava cal.json ({"t": {"zero", "g_per_count"}})
   ```
   Sem `cal.json` a torre responde `err sensor` em vez de inventar massa.
4. A torre liga em modo configuração (LED com duas piscadas a cada 2 s): conecte o celular na rede
   `AutoReefLab-XXXX`, abra `http://192.168.4.1` e siga o portal.

## Protocolo (núcleo comum, `arl/core.py`)

No modo standalone as linhas abaixo vão e vêm em memória entre o executor e o núcleo (`MemoryTransport`); o
formato e as regras continuam os do contrato.

- Linha JSON, `\n` no fim, UTF-8. CRC-32 (zlib) do canônico sem `crc`, 8 hex minúsculos. O parser guarda o **texto**
  de cada número para o canônico: o RP2040 tem float de 32 bits e reescrever `0.0204` a partir dele mudaria o CRC.
  Na saída, os floats saem com até 6 algarismos no formato que o Python relê igual.
- Ao conectar: `hello` (`model`, `serial` = `machine.unique_id`, `firmware` 0.5.0, `contract` 2.1), `cap` (`actions`,
  `cells`, `channels`, `read_channels`, `limits`) e, só na 1ª conexão depois de ligar, `evt restart` com o `boot` e a
  `cause` (`power_on`, `watchdog`…). O `seq` recomeça a cada conexão. Só aceita `v` = `"2.1"`.
- Linha com CRC, JSON, versão, dev ou tipo errado → `err` **sem id**.
- Um comando por vez. Outro durante uma ação → `err busy` (com id). `state` responde na hora, mesmo ocupado.
  `stop` responde `ack` (`res.stopped` = id parado) e a ação em curso termina com `err interlock` (motivo `stop`).
- **Memória de 16 ids** com a resposta inteira (tel/evt + ack, ou err). O mesmo id devolve a mesma resposta com `seq`
  e `crc` novos, **sem repetir a ação**. Não entram: `state` e os erros de linha/`busy`/`unknown_action`.
- `state` → `res = {boot, firmware, contract, last_ids, busy, safe}`. `boot` = `boot-` + 32 bits aleatórios
  (`os.urandom`), novo a cada reinício.

## Intertravamentos (`arl/safety.py`)

| # | Intertravamento | Como | Valor (fonte) |
|---|---|---|---|
| 1 | **Vigia de hardware** | `machine.WDT` alimentado a cada volta do laço e de cada espera dentro das ações (≤ 20 ms). Travou → o RP2040 reinicia e as saídas nascem em 0 (pull-down, doc 04 §4); o `evt restart` traz a causa `watchdog` | 8000 ms (rp2: máximo 8388 ms) |
| 2 | **Tempo máximo por bomba** | cada bomba ligada tem teto: o do tipo e, numa dose, 3 × o tempo previsto pela vazão nominal + 10 s. Passou → desliga tudo, `err interlock` (`pump_time`) | sample/ro 1200 s, waste 2400 s, hcl 600 s, reagent 120 s; vazão nominal 12 µL/s (ESTIMADO, do monitor-diy) |
| 3 | **Dose limitada pela balança** | dose gravimétrica (contínua até 80 % do alvo, depois pulsos de 80 ms lendo a balança). Durante a dose a segurança arma um teto = massa inicial + alvo + tolerância: passou → desliga na hora (`mass`). Dose acima da tolerância ou incompleta → `err limit`. Célula passaria de 40 g → recusa antes | tolerância = max(5 mg, 5 %) (ESTIMADO) |
| 4 | **Vazamento** | laço NC em série no GP10 (pull-up: aberto = vazamento). Abriu → desliga tudo, `evt leak {loop: open}` + `evt safe_state {reason: leak}`; nada liga enquanto estiver aberto; fechou → `evt leak {loop: closed}` | doc 04 §1 |
| 5 | **Uma bomba por célula** | `tower.map.json` `"pumps_per_cell": 1`: recusa ligar a 2ª bomba da mesma célula (`cell_busy`); células diferentes podem. Testado numa sessão inteira: nunca 2 | contrato |
| 6 | **Encaixe da torre** | reed no GP11: fora do encaixe não dosa nem pesa (`dock`); saiu com bomba ligada → desliga | REQUISITOS G4 |
| — | Sensor que falha (I2C) | `err sensor` e desliga tudo | — |

O relé de segurança corta os atuadores **por fio** de qualquer jeito (doc 04); isto é a camada do firmware.

## Torre: pinos e endereços (`arl/tower_config.py`)

| O quê | Onde | Fonte |
|---|---|---|
| I2C0 | GP4 SDA, GP5 SCL, 100 kHz | `monitor-diy/circuito_simples/LEIAME.md` |
| 4 × MCP23017 → 16 DRV8833 → 30 minis (D6: + o padrão no K8 j = 0) | 0x20–0x23, uma placa de par por 2 cassetes (`BOARD_OF_CASSETTE`, `mcp_of_channel`): porta A = cassete anti-horário, B = horário; bits 2j/2j+1 | `torre_dupla/placas.html` (D5) |
| DRV8833 | IN1/IN2 = 1/0 frente, 0/1 ré, 0/0 solta, 1/1 freio | TI SLVSAR1 |
| TCA9548A | 0x70; canal 0 = célula T, 7 = célula C (AS7341 0x39 + NAU7802 0x2A em cada) | TI SCPS207, ams DS000504, Nuvoton NAU7802 |
| EZO-pH / EZO-EC | 0x63 / 0x64, comando `R` (900 / 600 ms) | Atlas Scientific |
| DS18B20 × 2 | GP9 (1-Wire), 750 ms a 12 bits | Maxim DS18B20 |
| Vazamento / encaixe | GP10 / GP11, pull-up | placa principal (D5) |
| Agitadores | GP14 (célula T), GP15 (célula C), PWM 200 Hz | placa principal (D5) |
| LED de estado | GP16 (`status_led.py`: fixo = pronta, 1 s = trabalhando/corrida, 0,2 s = seguro/alarme, 2 piscadas curtas a cada 2 s = modo configuração) | D5 |
| Botão de reset de fábrica | GP17 para o GND, pull-up, 10 s (`PIN_RESET_BUTTON`, `RESET_HOLD_MS`) | ESTIMADO (GPIO livre) |

Sondas e fluorímetro ainda não têm placa desenhada: `probes_config.py` (EZO-pH 0x63, EZO-ORP 0x62, EZO-RTD 0x66) e
`fluorometer_config.py` (5 minis em DRV8833 direto no Pico, ADS1220 + 2 OPT101, LEDs `uv` e `blue`) são
**ESTIMADOS/PROPOSTA**.

## Decisões

| Decisão | Por quê |
|---|---|
| Parser JSON próprio | o CRC é do canônico; o float32 do RP2040 mudaria o texto dos números. O parser devolve o valor e o canônico do texto original numa passada só |
| Standalone: a torre executa e envia direto ao Core (20/12) | cada aparelho é autônomo; não há servidor TCP: o executor fala com o núcleo em memória |
| Executor manda pelo caminho do contrato (linhas assinadas) | intertravamentos, memória de ids e respostas idênticos aos de antes; custa pouco (uma linha JSON por comando) |
| `step()` do executor = uma unidade | entre unidades o laço busca config, envia o diário e vigia o botão; uma espera longa (`wait`) devolve o laço a cada 1 s |
| Lote do diário em fluxo + 100 eventos por POST | o corpo de 500 eventos (~150 KB) não cabe na RAM; a resposta lista todos os ids, por isso lotes menores no Pico |
| 401 apaga diário, corrida e config | aparelho removido da conta (ou revendido): o próximo dono começa limpo, como no Core |
| Laço único, socket sem bloqueio | MicroPython sem threads no rp2. Toda espera de uma ação é `Core.wait()`, que continua vigiando e alimentando o watchdog; o portal é um servidor HTTP sem bloqueio no mesmo laço |
| Respostas do comando saem juntas no fim (tel/evt e depois ack/err) | a mesma lista vai para a memória do id: o reenvio devolve exatamente o mesmo |
| `err` depois de mexer também fica na memória | reenviar uma dose cortada por intertravamento não pode dosar de novo |
| `rotate` só se a HAL tiver motor | a torre D4 gira à mão (lazy susan + pino de esfera); a HAL real responde `unknown_action` e o `cap` não anuncia `rotate`. A HAL falsa tem giro (testes) |
| Contrato 2.1 (nomes em inglês) | firmware 0.2.0 (contrato 2.0) → 0.3.0 (standalone, 20/12) → 0.4.0 (todos os aparelhos standalone + TLS verificado, 20/12) → **0.5.0** (contrato 2.1: canal 30 do padrão ARL-P1, modelo `dual-tower-D6`, 21/12); mensagens 2.0 e 1.x são recusadas com `err format` |
| Canal 30 (padrão) com teto de dose e purga própria | `MAX_DOSE_G = {"standard": 2.5}`: um protocolo errado não esvazia o frasco de 500 mL na célula (pontos de 0,25 a 2,0 g); `PURGE_G_OF = {"standard": 0.5}`: a linha de PTFE 1/16" do padrão gasta 0,5 g, não os 2 g da amostra; `MAX_TIME_S["standard"]` 300 s. O 30 pertence à célula C: nunca doseia na T |
| HTTPS falha fechado (`TLSError`) | sem verificar, qualquer rede no caminho leria o token e os dados e poderia mandar comandos; o aparelho espera (e guarda tudo no diário) em vez de falar com quem não é o Core |
| Raízes em DER, uma por chamada | DER é o menor formato (2,2 KB as duas) e o `load_verify_locations(cadata=…)` do MicroPython lê um certificado por vez; o `split_der` separa pelo tamanho do ASN.1 |
| Caixa de energia pelo diário | mesma API, mesmo token e mesma fila offline dos outros aparelhos; o aviso novo pede envio na hora para não esperar a volta da rede |
| Sondas: leitura periódica sem protocolo | o pH/ORP/temperatura do sump é uma série contínua; um evento `reading` sem corrida (`source: periodic`) basta e o Core escolhe o intervalo (`read_every_s`) |

## Pendências para o usuário

- **pH em mV:** o EZO-pH entrega pH (já calibrado nele), não mV. O firmware converte com a inclinação de Nernst a 25 °C
  (ESTIMADO). Decidir: frente de pH com ADC isolado que dê mV, ou usar o EZO sem calibração e corrigir no Core.
- **Calibração da balança** pelo contrato: hoje é pelo REPL (`calibrate_scale`). Falta uma ação no contrato (ex.:
  `calibrate` com `cell` e `mass_g`) para ser 100 % automática.
- **ROM dos 2 DS18B20** (`DS18B20_ROM`): hoje pela ordem do scan; gravar os códigos de cada célula na montagem.
- **Tempos e limites ESTIMADOS:** vazão nominal das minis, tetos por tipo, tolerância da dose, 40 g de célula,
  `RINSE_G`, `PURGE_G`, `PURGE_G_OF` (0,5 g do padrão: o volume morto do PTFE é ~0,75 mL em 1,5 m), `MAX_DOSE_G`, 1 mL = 1 g. Medir na bancada; calibrar a mini 30.
- **TLS no Pico:** feito no firmware (verifica e falha fechado); falta conferir na placa que o mbedtls do MicroPython
  do rp2 confere as datas pelo RTC e medir a RAM. Sem NTP o HTTPS não funciona (as datas do certificado): o
  `server_time` do Core só serve de reserva para a hora dos eventos. Se o Core trocar de CA (ex.: Let's Encrypt
  passar a ECDSA com ISRG Root X2), acrescentar a raiz nova ao `ca.der` antes.
- **Core:** ainda aceita só `kind: "tower"` no pareamento (`invalid_request`, o código não é gasto) e não mostra
  sondas, fluorímetro nem caixa de energia; JSON exato combinado em `../NEXT.md` (Registro, etapa 7).
- **Botão de reset (GP17)** e **RAM** do modo standalone: ESTIMADOS até a placa (medir com `gc.mem_free()`).
- **Hora de eventos de um boot anterior sem NTP:** recebem a hora do envio (raro: corrida agendada só com hora válida).
- **Sondas, fluorímetro e caixa de energia:** pinos e canais ESTIMADOS até o hardware existir (botão de reset e LED
  de estado: GP17/GP16 nas sondas e na caixa, GP15/GP14 no fluorímetro). Volumes e tempos do `nh3-opa` (amostra 800 µL
  + OPA 200 µL, 2 h no escuro) e do `chl-in-vivo`: ESTIMADOS.
- **SMUX do AS7341:** bytes da biblioteca Adafruit_AS7341; conferir na nota de aplicação da ams.
- Não testado em placa: `hal_pico.py`, `wifi.py`, o portal (AP + estação juntos), `ntptime`, TLS e os drivers só foram
  importados, compilados (`mpy-cross`) e exercitados no PC.

## Caixa de energia (`power-box`, standalone)
`INSTRUMENT = "power-box"` no `config_local.py`: o Pico W da caixa é um aparelho standalone como a torre (portal,
`claim` com `kind: "power-box"`, diário, HTTPS verificado). A HAL do Pico lê os pinos dos sinais (`SIGNALS` em
`power_box_config.py`: `mains_failure`, `battery_low`, `relay_cut`, `leak`, `supply_stopped`, GP2–GP6, pull-up externo;
não abre I²C: GP4/GP5 são sinais) e a DRS (`battery()`); `arl/duties.py` (`PowerBoxAlerts`) passa tudo ao `Alerter`
(`arl/alerts.py`, a lógica sem rede) e grava os eventos `alert` e `reading` no diário, que sobe por
`POST /api/device/events`. A rota antiga (`to_cloud`, `CLOUD_URL`/`CLOUD_TOKEN`, `alerts_net.py`) saiu. Watchdog de 8 s,
laço sem bloqueio (cada volta lê os sinais; uma chamada de rede tem 5 s de prazo). Um aviso novo sai na hora; com o
Core fora fica no diário e sai quando ele voltar (o aviso novo pula a espera de 5 … 60 s).
**Bateria (T217/T218):** `arl/drs_modbus.py` (`DRS.read`) lê a DRS-480-24 por Modbus RTU (conversor isolado Waveshare
TTL TO RS485 (B) na UART1: GP8 TX, GP9 RX, sem pino de direção; 115 200 8N1; pinos ESTIMADOS até a placa): tensão,
corrente e temperatura da bateria, tensão e corrente de saída e as falhas (`faults`: `mains_failure`, `overload`…).
Uma leitura a cada `read_every_s` (padrão 60 s) vira um evento `reading`; a DRS calada não atrapalha os avisos.
Testes: `test_drs_modbus.py` (conferidos contra os quadros do manual), `test_alerts.py`, `test_devices.py`,
`test_devices_end_to_end.py`.

## Teste das placas da coroa (etapa 2 da bancada, D5)

Com as 5 placas da torre dupla ligadas na mesa (antes de montar): no REPL do Pico, `from arl import board_test; board_test.on_pico()`. Confere os endereços I²C (4 MCP23017, TCA9548A, EZO-pH/EC), os canais 0 e 7 do TCA (NAU7802 + AS7341 de cada célula), gira cada uma das 30 minis nos 2 sentidos, lê as 2 balanças (bruto) e os 2 DS18B20, mostra os 3 padrões do LED e confere vazamento e encaixe. Termina com ALL GOOD ou a lista de falhas (FAIL).

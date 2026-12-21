# Firmware base do AutoReefLab (G4)

MicroPython para o **Raspberry Pi Pico W** (RP2040): é o controlador da **torre dupla** (`tower`), das **sondas** do
sump (`probes`) e do **fluorímetro** (`fluorometer`). Cada aparelho é
**standalone** (`arl/standalone.py`). A torre executa os protocolos sozinha, guarda os
eventos na flash, acerta a hora por NTP e envia direto para a API do Core por HTTPS; a configuração é pelo portal da
própria torre (rede `AutoReefLab-XXXX`). Os eventos seguem o **contrato 2.0** (`../contract/`). Todo o código está em
inglês; os nomes seguem `../GLOSSARY.md` (a única exceção é a tabela de textos do portal, `arl/portal_text.py`).
**O instrumento mede, se protege e executa; o Core calcula.** Nada foi gravado em placa: não há placa nesta rodada.

```
firmware/
  main.py                  entrada no Pico: sem config_local.py = torre standalone (portal na 1ª vez); "alerts" = Pico dos avisos
  config_local_example.py  OPCIONAL: INSTRUMENT, CORE_URL (e a rede/nuvem do Pico dos avisos)
  pc.py                    a torre standalone inteira no PC (CPython) com a HAL falsa: portal numa porta local → Core real
  arl/
    standalone.py          o laço standalone: modo setup ↔ normal, busca da config, "medir agora", agenda, envio, 401
    portal.py · portal_text.py
                           modo configuração: AP aberto, portal HTTP sem bloqueio (/, /scan, /setup, /status), pareamento;
                           portal_text.py = tabela de textos visíveis (pt-BR, só dados)
    settings.py            settings.json / config.json na flash (escrita atômica), device_id, reset de fábrica, botão
    http_client.py         cliente HTTP(S) com socket + ssl (mesmo código no Pico e no PC): chunked, timeout, retry
    timebase.py            hora por NTP (válida ou não), ISO 8601, UUID v7
    journal.py             diário de eventos na flash: segmentos, seq que sobrevive a reinício, lote para o Core
    executor.py            executor local de protocolo (eventos do contrato 2.0)
    seawater.py            química do mar (porte de calc/src/seawater.rs) para a HAL falsa
    jsonc.py               JSON canônico + CRC-32 do contrato (parser próprio: guarda o texto dos números)
    core.py                protocolo: cmd/ack/tel/evt/err, memória de 16 ids, boot, state, busy, stop
    safety.py              intertravamentos (valem sempre)
    actions.py             as ações do contrato na torre, nas sondas e no fluorímetro
    hal.py                 HAL abstrata · hal_pico.py (real) · hal_fake.py (PC, física simples + química do mar)
    drivers/               MCP23017, DRV8833, TCA9548A, NAU7802, AS7341, EZO (pH/EC/ORP), ADS1220, com o datasheet citado
    tower_config.py        pinos, endereços, canais e limites de cada instrumento (com as fontes)
    probes_config.py · fluorometer_config.py
    status_led.py          os 4 padrões do LED de estado (D5 + modo configuração)
    board_test.py          teste das placas da coroa na bancada (etapa 2, D5)
    alerts.py · alerts_config.py · alerts_net.py · drs_modbus.py
                           o Pico W dos avisos da caixa de energia (T209/T210/T217/T218); envia à nuvem
                           (`to_cloud`) (ver abaixo)
    transport.py           `MemoryTransport`: o caminho de comando do contrato em memória (executor ↔ Core)
    wifi.py                Wi-Fi da casa com reconexão (1, 2, 4 … 30 s)
    clock.py               relógio (ticks_diff) e o uptime que vira o t_ms
    startup.py             monta config + HAL + transporte → núcleo (`Core`)
  shims/                   utime, machine, network, ntptime para o CPython (SÓ no PC; não vão para o Pico)
  tests/                   pytest no PC (275 testes) + fake_core.py (a API do aparelho num http.server local)
```

## Testar no PC

```
cd software/firmware
../.venv/bin/pip install pytest jsonschema mpy-cross     # mpy-cross confere que tudo compila para o MicroPython
../.venv/bin/python -m pytest                            # ~4 min (ponta a ponta e jornadas de falha usam relógio real)
```

| Arquivo | O que prova |
|---|---|
| `test_jsonc.py` | CRC-32 = zlib; o canônico de todos os exemplos válidos do contrato (`examples/valid/msg_*`) = `validate.canon()` e o CRC bate, em qualquer ordem de chaves e com espaços; números saem no formato que o Python relê igual |
| `test_protocol.py` | `hello`/`cap`/`evt restart` ao conectar (seq por conexão); `state` no formato 2.0; boot novo a cada reinício; CRC errado → `err crc` sem id e nada acontece; versão, dev, tipo e JSON errados; **contrato 1.0/1.1 recusado** (`err format`); args ruins; dose por massa; leituras das 3 placas; `rotate`; `busy`, `state` e `stop` no meio de uma ação. **Toda mensagem que sai passa no schema + CRC do `contract/validate.py`** |
| `test_idempotency.py` | mesmo id → mesma resposta sem repetir a ação (inclusive depois de reconectar e quando a resposta foi um `err` depois de mexer); memória dos últimos 16; reinício perde a memória e nasce desligado |
| `test_interlocks.py` | um teste por intertravamento (abaixo), com relógio falso |
| `test_config.py` | canais da torre = `tower.map.json`; 2 bits por mini sem repetir; a HAL do Pico liga o bit certo num I2C falso e desliga tudo; só módulos que o MicroPython tem; **compila no `mpy-cross` 1.29** (todos os módulos novos também); LED de estado; `board_test` |
| `test_settings.py` | `device_id` = `tower-` + 12 hex do `unique_id`; nome do AP; valores sobrevivem a reinício; escrita atômica (temporário quebrado não estraga; arquivo corrompido = começa limpo); config em arquivo próprio; reset de fábrica apaga Wi-Fi, token e config e mantém o `core_url`; botão só dispara com 10 s seguidos, uma vez |
| `test_http_client.py` | contra um `http.server` local: Content-Length, chunked, até fechar, POST JSON, corpo em fluxo com tamanho conhecido, retry com backoff em 5xx (4xx não repete), timeout, conexão recusada, resposta grande demais recusada, **HTTPS** com certificado local (openssl) |
| `test_portal.py` | AP aberto `AutoReefLab-6677`; formulário com a lista de redes (escapada); `/scan` em JSON; `/setup` entra na Wi-Fi, pareia (corpo exato do `claim`), grava e responde sucesso; cada erro (`wifi_failed`, `invalid_code`, `expired_code`, `device_owned`, `no_internet`, `invalid_request`, `rate_limited`) volta ao formulário com a mensagem; `/status`; redireciona o resto; tudo de novo por **socket de verdade**; LED lento-duplo |
| `test_time_journal.py` | ISO ida e volta (fuso, sem fração); hora inválida até o NTP responder; `server_time` como reserva; NTP 1×/dia (1×/min enquanto inválida); UUID v7 (formato, ordem, únicos); eventos do contrato com `seq` crescente; seq e eventos sobrevivem a reinício; linha cortada por queda de energia é descartada; lotes ≤ 500 que **passam no schema**; só apaga o segmento confirmado pelo Core; offline não perde nada; evento sem hora ganha a hora pelo uptime; flash cheia apaga o segmento mais velho com `alert journal_full` |
| `test_executor.py` | KH completo pelo executor local: estados, `command`/`ack`/`dose`/`reading` com os corpos do contrato, rótulos `titrate.<i>` e `iter`, **todos os eventos validados**; temperatura fora → `abort_with_rinse` (`cleanup.0/1`); `err` do Core → `error` + `retry_step`; `max_steps`; protocolo inválido não começa; outro aparelho aborta na preparação; reinício no meio da titulação → `recovering` → `failed restart` → enxágue; reinício numa etapa retomável → recomeça a etapa e completa |
| `test_standalone.py` | torre nova em modo configuração → portal → modo normal (config com `X-Firmware`, `alert restart` enviado); LED do modo configuração; "medir agora" → ack com `run`, corrida e envio; espera a corrida em curso; protocolo desconhecido → ack `ok: false`; ack perdido não roda duas vezes (nem depois de uma queda de energia, nem se a queda vier entre começar a corrida e guardar o ack); agenda roda uma vez por horário e só com hora válida; offline continua a agenda e guarda o diário, envia quando volta; Core fora: espera 5, 10, 20, 40, 60, 60 s e volta; Wi-Fi caída: a corrida segue sem chamar a rede e envia quando volta; "medir agora" espera a hora do Core quando o NTP falha; 401 → modo configuração; comando e botão de reset de fábrica (inclusive segurado no meio de uma ação longa: para em 10 s, tudo desligado) |
| `test_seawater.py` | constantes iguais aos testes do Rust (K1, K2, KB, Kw, Nernst, Tris, dKH); `dic_from` ida e volta; ácido em excesso → pH 3,14; a célula da HAL falsa segue o modelo; ruído pequeno e repetível pela semente; **KH completo no PC dá curva realista** (começa perto de −79 mV, sobe, equivalência a menos de 8 % do esperado, termina perto de pH 3) |
| `test_hal_fake.py` | HAL falsa: o PC travado (0,5 s) não faz a bomba simulada passar da dose (passo máximo `MAX_STEP_S`) |
| `test_alerts.py` · `test_drs_modbus.py` | Pico dos avisos (lógica + `to_cloud` com a bateria) e Modbus da DRS conferido contra os quadros do manual |
| `test_failure_journeys.py` | as jornadas de falha (etapa 13) com o `pc.py` em outro processo e o `fake_core.py`: senha da Wi-Fi errada (fica no modo configuração, não gasta o código; a certa funciona); código vencido, usado, inexistente e limite de tentativas (mensagem certa, nada gravado; um código novo funciona); internet cai no meio da corrida (termina local, o diário espera, a resposta perdida reenvia e o Core guarda cada evento uma vez); Core fora no boot (a agenda roda com a hora do NTP e envia quando o Core volta); token revogado no meio da corrida (apaga token, diário, corrida e config; o novo dono começa limpo); queda de energia (SIGKILL) numa etapa retomável (recomeça e conclui) e numa não retomável (`failed restart` → enxágue → `aborted`), sem evento repetido e com a cadeia de estados sem buraco; sem NTP (a agenda espera a hora do `server_time`; eventos com hora de verdade) |
| `test_end_to_end.py` | o `pc.py` em outro processo, relógio real, contra o `fake_core.py`: portal por HTTP → pareia → modo normal → "medir agora" → KH curto → eventos válidos no Core; reinicia e volta direto ao modo normal; token revogado → modo configuração |

## Rodar no PC (a torre inteira, falando com um Core de verdade)

```
../.venv/bin/python pc.py --setup --core-url http://127.0.0.1:3000 --portal-port 8080 --fast
```
Abra `http://127.0.0.1:8080` (é o portal que no Pico fica em `http://192.168.4.1`), escolha a rede, a senha e o
código de pareamento do app. Opções: `--setup` (reset de fábrica antes: começa no modo configuração), `--core-url`,
`--portal-port` (0 = o sistema escolhe), `--data-dir` (a "flash": `settings.json`, `config.json`, `journal/`,
`run.json`; padrão na pasta temporária), `--unique-id` (hex; várias torres no mesmo PC), `--fake-wifi SSID:SENHA`
(redes em volta: senha errada falha; sem isso qualquer rede conecta), `--no-ntp` (o NTP nunca responde: a hora vem
só do `server_time` do Core), `--fast`, `--seed`, `--instrument`
(`--standalone` é aceito e não muda nada: é o único modo). Escreve uma linha por evento: `DEVICE <device_id>`,
`PORTAL <porta>`, `MODE setup` / `MODE normal`.

## Modo standalone (`arl/standalone.py`)

- **Identidade:** `device_id` = `"tower-"` + os últimos 12 hex de `machine.unique_id()` (minúsculo). É o `edge` de todo
  lote e o `serial` no Core. AP = `AutoReefLab-` + os 4 últimos hex.
- **Flash:** `settings.json` (`wifi_ssid`, `wifi_password`, `core_url`, `token`, `poll_s`, `device_id`, `handled`,
  `schedule_done`), `config.json` (última config: `poll_s`, `protocols`, `schedules`; só regrava se mudou),
  `journal/<seq>.jl` (diário), `run.json` (estado da corrida). Toda escrita é temporário + `os.rename` (atômica).
- **Modo configuração** (sem Wi-Fi ou sem token): AP aberto + portal (`GET /`, `GET /scan`, `POST /setup`,
  `GET /status`; o resto → 302 para `/`). `POST /setup` entra na Wi-Fi (AP e estação juntos, até 20 s), faz
  `POST /api/device/claim` `{code, device_id, kind, model, firmware}`, grava Wi-Fi + token + `core_url` e mostra a página
  de sucesso; 3 s depois passa ao modo normal (no Pico sem reiniciar). Erros: senha/rede → `wifi_failed`; 404
  `invalid_code`; 410 `expired_code`; 409 `device_owned`; 422 `invalid_request` (mensagem genérica); 429
  `rate_limited` ("espere um minuto"); sem resposta ou outro status → `no_internet`. LED: duas piscadas curtas a cada 2 s.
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
- **Reset de fábrica:** botão no `PIN_RESET_BUTTON` (GP17, ESTIMADO; pull-up, apertado = 0) segurado 10 s
  (`RESET_HOLD_MS`; vigiado também dentro das ações pelo `Core.watch_hook`: a ação em curso para na hora com tudo
  desligado) ou o comando `factory_reset` → apaga Wi-Fi, token, config, diário e corrida; no Pico,
  `machine.reset()` e volta no modo configuração.
- **Executor local (`arl/executor.py`):** estados,
  "grava antes de agir", `repeat` até `end_of_curve` (`delta_mV`), `limits`, `failures` (`retry_step` só em etapa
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
   ../.venv/bin/mpremote reset && ../.venv/bin/mpremote repl      # mostra "AutoReefLab tower-… setup boot-…"
   ```
   Para economizar RAM: compilar antes com `mpy-cross` e copiar os `.mpy` (menos `main.py`), ou congelar no firmware.
   Opcional: o certificado da CA do Core em DER como `ca.der` na raiz (o cliente HTTPS passa a verificar o Core).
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
- Ao conectar: `hello` (`model`, `serial` = `machine.unique_id`, `firmware` 0.3.0, `contract` 2.0), `cap` (`actions`,
  `cells`, `channels`, `read_channels`, `limits`) e, só na 1ª conexão depois de ligar, `evt restart` com o `boot` e a
  `cause` (`power_on`, `watchdog`…). O `seq` recomeça a cada conexão. Só aceita `v` = `"2.0"`.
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
| 4 × MCP23017 → 16 DRV8833 → 29 minis | 0x20–0x23, uma placa de par por 2 cassetes (`BOARD_OF_CASSETTE`, `mcp_of_channel`): porta A = cassete anti-horário, B = horário; bits 2j/2j+1 | `torre_dupla/placas.html` (D5) |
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
| Contrato 2.0 (nomes em inglês) | firmware 0.2.0 (contrato 2.0) → **0.3.0** (standalone, 20/12); mensagens 1.x são recusadas com `err format` |

## Pendências para o usuário

- **pH em mV:** o EZO-pH entrega pH (já calibrado nele), não mV. O firmware converte com a inclinação de Nernst a 25 °C
  (ESTIMADO). Decidir: frente de pH com ADC isolado que dê mV, ou usar o EZO sem calibração e corrigir no Core.
- **Calibração da balança** pelo contrato: hoje é pelo REPL (`calibrate_scale`). Falta uma ação no contrato (ex.:
  `calibrate` com `cell` e `mass_g`) para ser 100 % automática.
- **ROM dos 2 DS18B20** (`DS18B20_ROM`): hoje pela ordem do scan; gravar os códigos de cada célula na montagem.
- **Tempos e limites ESTIMADOS:** vazão nominal das minis, tetos por tipo, tolerância da dose, 40 g de célula,
  `RINSE_G`, `PURGE_G`, 1 mL = 1 g. Medir na bancada.
- **TLS no Pico:** sem `ca.der` a conexão é cifrada mas não autentica o Core (o MicroPython não tem lista de CAs).
  Gravar o certificado da CA do Core na fábrica.
- **Sondas e fluorímetro standalone:** o `Standalone` é genérico, mas o Core hoje só aceita `kind: "tower"` no
  pareamento (`invalid_request`).
- **Botão de reset (GP17)** e **RAM** do modo standalone: ESTIMADOS até a placa (medir com `gc.mem_free()`).
- **Hora de eventos de um boot anterior sem NTP:** recebem a hora do envio (raro: corrida agendada só com hora válida).
- **Sondas e fluorímetro:** pinos e canais ESTIMADOS até o hardware existir.
- **SMUX do AS7341:** bytes da biblioteca Adafruit_AS7341; conferir na nota de aplicação da ams.
- Não testado em placa: `hal_pico.py`, `wifi.py`, o portal (AP + estação juntos), `ntptime`, TLS e os drivers só foram
  importados, compilados (`mpy-cross`) e exercitados no PC.

## Pico dos avisos (caixa de energia)
`INSTRUMENT = "alerts"` no `config_local.py` (com `WIFI_SSID`/`WIFI_PASSWORD` da casa, `CLOUD_URL`, `CLOUD_TOKEN`; ver
o exemplo): o `main.py` lê os pinos dos sinais (`SIGNALS` em `alerts_config.py`: `mains_failure`, `battery_low`,
`relay_cut`, `leak`, `supply_stopped`, GP2–GP6, pull-up externo) a cada 100 ms com watchdog de 8 s e usa
`arl/alerts.py` (`Alerter`, a lógica) + `arl/alerts_net.py` (`to_cloud` por HTTPS, `connect_wifi`). O `Alerter` fala
só com a nuvem: um aviso novo sai na hora; sem resposta 2xx, a fila inteira é reenviada a cada `RESEND_MS` (5 s) até a
nuvem aceitar. A Wi-Fi da casa caída é religada pelo laço do `main.py` (sem esperar, por causa do watchdog). Corpo:
`{"type":"alerts","dev":"alerts","boot","items":[{"signal","active","seq"}],"battery":{…}}`; aceito = HTTP 2xx.
PENDENTE: combinar a rota com o Core. Compila no `mpy-cross`.
**Bateria (T217/T218):** `arl/drs_modbus.py` (`DRS.read`) lê a DRS-480-24 por Modbus RTU (conversor isolado Waveshare
TTL TO RS485 (B) na UART1: GP8 TX, GP9 RX, sem pino de direção; 115 200 8N1; pinos ESTIMADOS até a placa): tensão,
corrente e temperatura da bateria, tensão e corrente de saída e as falhas (`faults`: `mains_failure`, `overload`…). A
cada 60 s a leitura vai junto na mesma mensagem dos avisos (campo `battery`). Um aviso novo sai na hora, mesmo logo depois de uma leitura; a DRS calada não atrapalha os avisos; com a
nuvem fora, só a leitura da bateria não vira uma conexão a cada volta. Testes: `test_drs_modbus.py` (conferidos contra os quadros do manual)
e mais 4 em `test_alerts.py`.

## Teste das placas da coroa (etapa 2 da bancada, D5)

Com as 5 placas da torre dupla ligadas na mesa (antes de montar): no REPL do Pico, `from arl import board_test; board_test.on_pico()`. Confere os endereços I²C (4 MCP23017, TCA9548A, EZO-pH/EC), os canais 0 e 7 do TCA (NAU7802 + AS7341 de cada célula), gira cada uma das 29 minis nos 2 sentidos, lê as 2 balanças (bruto) e os 2 DS18B20, mostra os 3 padrões do LED e confere vazamento e encaixe. Termina com ALL GOOD ou a lista de falhas (FAIL).

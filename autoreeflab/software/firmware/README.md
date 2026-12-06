# Firmware base do AutoReefLab (G4)

MicroPython para o **Raspberry Pi Pico W** (RP2040): é o controlador da **torre dupla**, das **sondas** do sump e do
**fluorímetro**. Fala o **contrato 1.1** (`../contrato/`) com a central (Edge) por Wi-Fi, uma linha JSON por mensagem.
**O instrumento mede e se protege; o Edge executa; o Core calcula.** Nada foi gravado em placa: não há placa nesta rodada.

```
firmware/
  main.py                  entrada no Pico (lê config_local.py, liga Wi-Fi, HAL real, roda o laço)
  config_local_exemplo.py  copiar como config_local.py no Pico: INSTRUMENTO, WIFI_SSID, WIFI_SENHA, NOME, PORTA
  pc.py                    o mesmo firmware no PC (CPython) com a HAL falsa, escutando TCP (testes e Edge)
  arl/
    jsonc.py               JSON canônico + CRC-32 do contrato (parser próprio: guarda o texto dos números)
    nucleo.py              protocolo: ola/cap/cmd/ack/tel/evt/err/vida, memória de 16 ids, boot, estado, ocupado, parar
    seguranca.py           intertravamentos (valem sem a central)
    acoes.py               as ações do contrato na torre, nas sondas e no fluorímetro
    hal.py                 HAL abstrata · hal_pico.py (real) · hal_falsa.py (PC, com física simples)
    drivers/               MCP23017, DRV8833, TCA9548A, NAU7802, AS7341, EZO (pH/EC/ORP), com o datasheet citado
    config_torre.py        pinos, endereços, canais e limites de cada instrumento (com as fontes)
    config_sondas.py · config_fluorimetro.py
    avisos.py · config_avisos.py  o Pico W dos avisos da central de energia (T209): 4 sinais com repique, fila até a
                           tela confirmar; tela calada com alarme ativo → Wi-Fi da casa → direto para a nuvem
    transporte.py          servidor TCP linha a linha (mesmo código no Pico e no PC) + transporte em memória
    wifi.py                Wi-Fi do Pico com reconexão (1, 2, 4 … 30 s) e o servidor por cima
    inicio.py              monta config + HAL + transporte → núcleo
  shims/                   utime, machine, network para o CPython (SÓ no PC; não vão para o Pico)
  tests/                   pytest no PC (125 testes)
```

## Testar no PC

```
cd software/firmware
../.venv/bin/pip install pytest jsonschema mpy-cross     # mpy-cross confere que tudo compila para o MicroPython
../.venv/bin/python -m pytest                            # ~30 s (o ponta a ponta usa relógio real)
```

| Arquivo | O que prova |
|---|---|
| `test_jsonc.py` | CRC-32 = zlib; o canônico de todos os exemplos válidos do contrato = `validar.canon()` e o CRC bate, em qualquer ordem de chaves e com espaços; números saem no formato que o Python relê igual |
| `test_protocolo.py` | `ola`/`cap`/`evt reinicio` ao conectar (seq por conexão); `estado` no formato 1.1; boot novo a cada reinício; CRC errado → `err crc` sem id e nada acontece; versão, dev, tipo e JSON errados; contrato 1.0 aceito; args ruins; dose por massa; leituras das 3 placas; giro; `ocupado`, `estado` e `parar` no meio de uma ação. **Toda mensagem que sai passa no schema + CRC do `validar.py`** |
| `test_idempotencia.py` | mesmo id → mesma resposta sem repetir a ação (inclusive depois de reconectar e quando a resposta foi um `err` depois de mexer); memória dos últimos 16; reinício perde a memória e nasce desligado |
| `test_intertravamentos.py` | um teste por intertravamento (abaixo), com relógio falso |
| `test_config.py` | canais da torre = `torre.mapa.json`; 2 bits por mini sem repetir; a HAL do Pico liga o bit certo num I2C falso e desliga tudo; só módulos que o MicroPython tem; **compila no `mpy-cross` 1.29** |
| `test_avisos.py` | o Pico dos avisos: o vazamento é alarme em 0 e os outros em 1; repique de 1 leitura não vira aviso; a volta ao normal também é avisada, em ordem; tela calada 60 s com alarme ativo → troca para a rede da casa e entrega na nuvem; nuvem fora → tenta até aceitar; depois volta para a tela |
| `test_ponta_a_ponta.py` | o **Edge de verdade** (`TransporteWiFi`, `Executor`, `Banco`) fala por TCP com o firmware rodando em outro processo (`pc.py`): dosar/ler/estado e reenvio do mesmo id; **um KH curto completo** (lavar, purgar, amostra 2 g, agitar, aguardar, titular até `delta_mV` 150, esvaziar) termina `concluida` com eventos válidos; o firmware reinicia → boot novo e o Edge reconecta sozinho; sem `vida` do Edge → `evt estado_seguro` |

## Rodar no PC e falar com o Edge

```
../.venv/bin/python pc.py --instrumento torre --porta 7070 --rapido        # HAL falsa, TCP em 127.0.0.1:7070
cd ../edge && ../.venv/bin/python -m edge --banco /tmp/e.db executar proto.json --wifi torre=127.0.0.1:7070
```

## Gravar no Pico W (quando houver placa)

1. MicroPython no Pico W: segure o BOOTSEL, ligue o USB e copie o `.uf2` do **Pico W** (micropython.org/download/RPI_PICO_W).
2. No PC:
   ```
   ../.venv/bin/pip install mpremote
   cp config_local_exemplo.py config_local.py      # escolha o INSTRUMENTO e ponha a rede (não versionar)
   ../.venv/bin/mpremote mkdir :arl
   ../.venv/bin/mpremote mkdir :arl/drivers
   ../.venv/bin/mpremote cp arl/*.py :arl/          # hal_falsa.py pode ir junto: o Pico não a importa
   ../.venv/bin/mpremote cp arl/drivers/*.py :arl/drivers/
   ../.venv/bin/mpremote cp main.py config_local.py :
   ../.venv/bin/mpremote reset && ../.venv/bin/mpremote repl      # mostra "AutoReefLab torre boot-…"
   ```
   Opcional, para economizar RAM: compilar antes com `mpy-cross` e copiar os `.mpy` (menos `main.py`).
3. **Balança** (por célula, uma vez; o contrato não tem ação de calibração, ver pendências), no REPL com `Ctrl-C`:
   ```
   from arl.hal_pico import HalPico; from arl import inicio
   h = HalPico(inicio.config("torre"))
   h.calibrar_balanca("t")          # célula vazia: zero
   h.calibrar_balanca("t", 20.0)    # com um peso de 20,0 g → grava cal.json
   ```
   Sem `cal.json` a torre responde `err sensor` em vez de inventar massa.
4. A central conecta em `arl-torre.local:7070` (nome do `config_local.py`) ou no IP fixado no roteador.

## Protocolo (núcleo comum)

- Linha JSON, `\n` no fim, UTF-8. CRC-32 (zlib) do canônico sem `crc`, 8 hex minúsculos. O parser guarda o **texto**
  de cada número para o canônico: o RP2040 tem float de 32 bits e reescrever `0.0204` a partir dele mudaria o CRC.
  Na saída, os floats saem com até 6 algarismos no formato que o Python relê igual (o Edge recalcula o CRC dele).
- Ao conectar: `ola` (modelo, série = `machine.unique_id`, firmware 0.1.0, contrato 1.1), `cap` (ações, células,
  canais, leituras, limites) e, só na 1ª conexão depois de ligar, `evt reinicio` com o `boot` e a causa (`ligou`,
  `vigia`…). O `seq` recomeça a cada conexão. Aceita `v` 1.0 e 1.1.
- Linha com CRC, JSON, versão, dev ou tipo errado → `err` **sem id** (o Edge espera e reenvia o mesmo id).
- Um comando por vez. Outro durante uma ação → `err ocupado` (com id). `estado` responde na hora, mesmo ocupado.
  `parar` responde `ack` e a ação em curso termina com `err intertravamento` (motivo `parar`).
- **Memória de 16 ids** com a resposta inteira (tel/evt + ack, ou err). O mesmo id devolve a mesma resposta com `seq`
  e `crc` novos, **sem repetir a ação**. Não entram: `estado` e os erros de linha/ocupado/ação desconhecida.
- `estado` → `res = {boot, firmware, contrato, ultimos_ids, ocupado, seguro}` (contrato 1.1). `boot` = `boot-` + 32 bits
  aleatórios (`os.urandom`), novo a cada reinício.

## Intertravamentos (valem sem a central)

| # | Intertravamento | Como | Valor (fonte) |
|---|---|---|---|
| 1 | **Vigia de hardware** | `machine.WDT` alimentado a cada volta do laço e de cada espera dentro das ações (≤ 20 ms). Travou → o RP2040 reinicia e as saídas nascem em 0 (pull-down, doc 04 §4); o `evt reinicio` traz a causa `vigia` | 8000 ms (rp2: máximo 8388 ms) |
| 2 | **Tempo máximo por bomba** | cada bomba ligada tem teto: o do tipo e, numa dose, 3 × o tempo previsto pela vazão nominal + 10 s. Passou → desliga tudo, `err intertravamento` | amostra/RO 1200 s, descarte 2400 s, HCl 600 s, reagente 120 s; vazão nominal 12 µL/s (ESTIMADO, `UL_S_PADRAO` do monitor-diy) |
| 3 | **Dose limitada pela balança** | dose gravimétrica (contínua até 80 % do alvo, depois pulsos de 80 ms lendo a balança). Durante a dose a segurança arma um teto = massa inicial + alvo + tolerância: passou → desliga na hora. Dose acima da tolerância ou incompleta → `err limite`. Célula passaria de 40 g → recusa antes | tolerância = max(5 mg, 5 %) (ESTIMADO) |
| 4 | **Vazamento** | laço NC em série no GP7 (pull-up: aberto = vazamento). Abriu → desliga tudo, `evt vazamento` + `evt estado_seguro`; nada liga enquanto estiver aberto; fechou → `evt vazamento {laco: fechado}` | doc 04 §1 |
| 5 | **Sinal de vida** | toda mensagem válida da central conta. Sem nada por 5 s (depois de uma central ter conectado) → desliga tudo, `evt estado_seguro {motivo: vida}`; a ação em curso termina em `err intertravamento`. Ao voltar, **não religa nada sozinho**: a central decide | 5 s (doc 04 §4, ESTIMADO) |
| 6 | **Uma bomba por célula** | `torre.mapa.json` `"bombas_por_celula": 1` (contrato 1.1): recusa ligar a 2ª bomba da mesma célula; células diferentes podem. Testado numa sessão inteira: nunca 2 | contrato 1.1 |
| 7 | **Encaixe da torre** | reed no GP15: fora do encaixe não dosa nem pesa; saiu com bomba ligada → desliga | REQUISITOS G4 |
| — | Sensor que falha (I2C) | `err sensor` e desliga tudo | — |

O relé de segurança corta os atuadores **por fio** de qualquer jeito (doc 04); isto é a camada do firmware.

## Torre: pinos e endereços (`arl/config_torre.py`)

| O quê | Onde | Fonte |
|---|---|---|
| I2C0 | GP4 SDA, GP5 SCL, 100 kHz | `monitor-diy/circuito_simples/LEIAME.md` |
| 4 × MCP23017 → 16 DRV8833 → 29 minis | 0x20–0x23; mini k: chip (k−1)/8, porta A (1ª metade) ou B, bits 2j/2j+1 | `torre_dupla/VERSOES.md` D3; ordem dos bits **ESTIMADA** até a placa |
| DRV8833 | IN1/IN2 = 1/0 frente, 0/1 ré, 0/0 solta, 1/1 freio | TI SLVSAR1 |
| TCA9548A | 0x70; canal 0 = célula T, 1 = célula C (AS7341 0x39 + NAU7802 0x2A em cada) | TI SCPS207, ams DS000504, Nuvoton NAU7802 |
| EZO-pH / EZO-EC | 0x63 / 0x64, comando `R` (900 / 600 ms) | Atlas Scientific |
| DS18B20 × 2 | GP6 (1-Wire), 750 ms a 12 bits | Maxim DS18B20 |
| Vazamento / encaixe | GP7 / GP15, pull-up | circuito_simples, REQUISITOS G4 |
| Agitadores | GP10 (célula T), GP22 (célula C, **ESTIMADO**), PWM 200 Hz | circuito_simples |

Sondas e fluorímetro ainda não têm hardware desenhado: `config_sondas.py` (EZO-pH 0x63, EZO-ORP 0x62, DS18B20) e
`config_fluorimetro.py` (5 minis num MCP23017, AS7341 + LED UV no GP14) são **ESTIMADOS** no padrão da torre.

## Decisões

| Decisão | Por quê |
|---|---|
| Parser JSON próprio | o CRC é do canônico; o float32 do RP2040 mudaria o texto dos números. O parser devolve o valor e o canônico do texto original numa passada só |
| Instrumento é **servidor** TCP (7070), o Edge conecta | é o plano do Edge (G3); o Pico não precisa saber o IP da central. Uma conexão por vez: a nova derruba a velha |
| Socket sem bloqueio, laço único | MicroPython sem threads no rp2 (o 2º núcleo fica livre). Toda espera de uma ação é `nucleo.esperar()`, que continua atendendo a rede (vida, estado, parar) e vigiando |
| Respostas do comando saem juntas no fim (tel/evt e depois ack/err) | a mesma lista vai para a memória do id: o reenvio devolve exatamente o mesmo |
| `err` depois de mexer também fica na memória | reenviar uma dose cortada por intertravamento não pode dosar de novo |
| Vida perdida não religa nada | doc 04 §4: a central decide pela regra de recuperação do protocolo |
| `girar` só se a HAL tiver motor | a torre D4 gira à mão (lazy susan + pino de esfera); a HAL real responde `acao_desconhecida` e o `cap` não anuncia `girar`. A HAL falsa tem giro, para o Edge simulado |
| Edge: `TransporteWiFi` implementado (TCP + `vida` a cada 1 s + reconexão) e `--wifi dev=host:porta` na linha de comando | era a pendência do G3 que dependia deste firmware |

## Pendências para o usuário

- **pH em mV:** o EZO-pH entrega pH (já calibrado nele), não mV. O firmware converte com a inclinação de Nernst a 25 °C
  (ESTIMADO). Decidir: frente de pH com ADC isolado que dê mV, ou usar o EZO sem calibração e corrigir no Core.
- **Calibração da balança** pelo contrato: hoje é pelo REPL (`calibrar_balanca`). Falta uma ação no contrato (ex.:
  `calibrar` com `celula` e `massa_g`) se for para ser 100 % automática pela central.
- **Ordem dos bits das minis** nos MCP23017 (e qual DRV8833 por cassete) e o **pino do agitador da célula C** (GP22):
  confirmar quando a placa em anel for desenhada.
- **ROM dos 2 DS18B20** (`DS18B20_ROM`): hoje pela ordem do scan; gravar os códigos de cada célula na montagem.
- **Tempos e limites ESTIMADOS:** vazão nominal das minis, tetos por tipo, tolerância da dose, 40 g de célula, 5 s de
  vida, LAVAR_G, PURGA_G, 1 mL = 1 g. Medir na bancada.
- **mDNS do serviço** `_autoreeflab._tcp`: o MicroPython responde o nome do host, mas não anuncia serviço. A central usa
  o nome (`arl-torre.local`) ou IP fixo.
- **Sondas e fluorímetro:** pinos e canais ESTIMADOS até o hardware existir.
- **SMUX do AS7341:** bytes da biblioteca Adafruit_AS7341; conferir na nota de aplicação da ams.
- Não testado em placa: `hal_pico.py`, `wifi.py` e os drivers só foram importados, compilados (`mpy-cross`) e exercitados
  com um I2C falso.

## Pico dos avisos (central de energia)
`INSTRUMENTO = "avisos"` no `config_local.py` (com `TELA_HOST`, `PORTA_AVISOS`, `CASA_SSID`/`CASA_SENHA`, `NUVEM_URL`,
`NUVEM_TOKEN`; ver o exemplo): o `main.py` lê os 4 pinos (GP2–GP5, pull-up externo) a cada 100 ms com watchdog de 8 s e
usa `arl/avisos.py` (lógica) + `arl/avisos_rede.py` (TCP até a tela, HTTPS até a nuvem, troca de Wi-Fi), tudo com
tempo-limite curto. Testado no PC (`test_avisos.py`, 12 testes, com servidor TCP de verdade); compila no `mpy-cross`.
**Bateria (T217/T218):** `arl/drs_modbus.py` lê a DRS-480-24 por Modbus RTU (conversor isolado Waveshare TTL TO RS485 (B)
na UART1: GP8 TX, GP9 RX, sem pino de direção; 115 200 8N1; pinos ESTIMADOS até a placa): tensão, corrente e temperatura da bateria, tensão e corrente de saída e
as falhas. A cada 60 s a leitura vai para a tela na mesma mensagem dos avisos (campo `bateria`); a tela conta a carga e
o tempo restante (`edge/bateria.py`). Um aviso novo sai na hora, mesmo logo depois de uma leitura; a DRS calada não
atrapalha os avisos; só bateria nunca troca o Pico para a rede da casa. Testes: `test_drs_modbus.py` (10, conferidos
contra os quadros do manual) e mais 4 em `test_avisos.py`.
**Falta:** o lado da tela (o Edge ouvir em 7071 e responder `{"ok":true}`), o endpoint no Core e o `evt aviso` no
contrato 1.2 (hoje a forma `{tipo:"avisos", dev, itens:[{sinal, ativo, seq}]}` é só destes módulos).

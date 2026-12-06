# C8 · Gabinete da central local (rodada C8, 05/12/2026)

Modelo: `central.scad`. Verificação: `python3 ../../_controle/verificar_scad.py .`. Imagem: `../../img/c8_central.png`.

![C8](../../img/c8_central.png)

## Onde e o quê
**Onde fica:** no gabinete de 650 × 650 × 800 sob o tampo, no canto da bancada úmida (planta B3, item 9). Dali todos
os instrumentos da bancada ficam a até 3 m de cabo.

**O que entra:** tudo vem do doc 04 e do catálogo B7.

| Altura | O quê | Por quê |
|---|---|---|
| piso | 2 baterias VRLA 12 V 7 Ah (151 × 65 × 94, tamanho padrão) | peso embaixo; longe da Pi |
| trilho TS35 de baixo (potência) | fonte com UPS **DRC-180B**, **DDR-30G-5** (Pi), **DDR-30G-12** (torre, T1), **relé de segurança**, 12 bornes | calor e corrente juntos, num trilho só |
| trilho TS35 de cima (sinais) | **Raspberry Pi 5 + M.2 HAT+ + SSD** na caixa impressa; **hub USB** e 2 **isoladores ADuM3160** no suporte | sinais longe da potência |

**Regra de água:** o gabinete fica atrás da bandeja de gota da bancada e **nenhum cabo sobe por cima do tampo**. Tudo
sai pelas costas do gabinete e corre por baixo do tampo até cada instrumento (doc 03).

## Peças impressas (cabem na A1)
| Peça | Medidas | Material |
|---|---|---|
| caixa da Pi (com clipe TS35 e ventilação em cima e embaixo) | 100 × 71 × 58 | PETG |
| tampa da Pi (janela das portas USB e Ethernet) | 100 × 71 × 3 | PETG |
| suporte do hub e dos isoladores (2 ganchos de trilho) | 250 × 70 × 60 | PETG |

## Verificação (05/12)
```
50 pares conferidos (5 encostos de projeto: trilhos na placa e módulos nos trilhos) · tudo ok
```

**O que ela achou:** os isoladores empilhados invadiam a parede do suporte. Agora o suporte tem 250 mm (ainda cabe na
A1) e os 2 isoladores ficam lado a lado.

## ESTIMADO
- **Larguras, profundidades e alturas da DRC-180B (125), das DDR (35) e do relé (36)**: envelopes até ter os datasheets
  da Mean Well. As DDR-30 podem ser mais estreitas; nesse caso sobra trilho.
- A altura da Pi 5 com o M.2 HAT+ e o cooler (40).
- O gabinete de MDF ou compensado naval de 18 mm e a placa de montagem de PP de 6 mm.

## Falta
- **Ventilação do gabinete** (entrada embaixo, saída em cima atrás). A DRC carregando a bateria esquenta; medir no
  protótipo.
- O **botão de emergência** fica na frente da bancada, à mão. O cabo dele e o do laço de vazamento chegam aos bornes do
  relé.

## V8 decidida e dados dos datasheets (T164, 06/12/2026)
**Arquitetura (decidida no T161):** tudo por Wi-Fi com um ponto de acesso na central; **saem o hub USB, os 2 isoladores
ADuM3160 e o RS-485** (os instrumentos já falam Wi-Fi: Pico W nas sondas, na torre e no fluorímetro; Pi 4 e Pi Zero 2 W na
microscopia e nas câmeras). O suporte do hub e dos isoladores sai do gabinete.

**Datasheets baixados** (`datasheets/`), substituindo os envelopes ESTIMADO:
| Peça | Medidas (L × A × P) | Elétrico | Fonte |
|---|---|---|---|
| Mean Well **DRC-180B** (fonte com UPS) | **63 × 125,2 × 115** (o envelope era 125 de largura: quase o dobro) | 27,6 V, 4,5 A + carregador 2 A (bateria de 24 V = 2 × 12 V em série); alarmes *AC OK* e *Bat. Low* por relé (30 V / 1 A) | DRC-180-SPEC p. 2 e 5 |
| Mean Well **DDR-30G-5** (Pi) | **35 × 90 × 54,5** (58,4 com o clipe) | entrada 9–36 V, 5 V 6 A (a Pi 5 pede 5 A) | DDR-30-SPEC p. 2 e 4 |
| Mean Well **DDR-30G-12** (torre) | 35 × 90 × 54,5 | entrada 9–36 V, 12 V 2,5 A (a torre usa 2 A) | idem |

**Falta para o nível da torre:** escolher o ponto de acesso pelo datasheet; Pi 5 + M.2 HAT+ + SSD e o relé com medidas de
datasheet; refazer o `central.scad` com LISTA_PECAS / FIXADORES / montada(n) / peca(n) (as convenções da torre) para os
verificadores rodarem; caixa da Pi impressa no nível da torre (insertos M3, sem suporte); render, explodida, corte, circuito.

## Ponto de acesso, Pi 5 e relé (T165)
**Ponto de acesso: a própria Pi 5 em modo hotspot** (decisão): ela tem Wi-Fi 802.11ac de banda dupla (product brief p. 2) e
serve 2,4 GHz, que os Pico W exigem. São ~7 instrumentos a até 3 m, todos no mesmo UPS. Não entra mais uma caixa nem mais
uma fonte. Se o tráfego de imagens (câmeras e microscopia) não couber, um ponto de acesso dedicado entra depois, no
trilho de cima.

| Peça | Medidas | Elétrico | Fonte |
|---|---|---|---|
| **Raspberry Pi 5** | placa 85 × 56; furos Ø2,7 em 58 × 49, a 3,5 da borda | 5 V / 5 A pela USB-C; Wi-Fi 802.11ac banda dupla; Ethernet gigabit; 0–70 °C | product brief p. 2–3 |
| **M.2 HAT+** (padrão) | 65 × 56,5; mesmos furos 58 × 49; barra de pinos e espaçadores de **16 mm** (cabe o Active Cooler por baixo) | PCIe 2.0 × 1; até 3 A para o SSD; SSD M.2 2230 ou 2242; 0–50 °C | product brief p. 3–4 |
| **Finder 38.51** (relé de interface, borne de parafuso) | **6,2 × 87,8 × 72,1** (o rascunho reservava 36 de largura) | 1 contato reversível 6 A; corta **6 A em 24 V DC** (DC1); bobina 24 V DC; trilho TS35 | catálogo série 38, p. 1 e 13 |

O relé é o do laço de segurança (doc 04): emergência e vazamento em série, normalmente fechado, cortando o trilho de 24 V
dos atuadores (a carga estimada fica perto de 2 a 3 A). O código completo da versão de 24 V DC sai da tabela de códigos
do catálogo na hora de comprar.

## Baterias (T166)
| Peça | Medidas | Elétrico | Fonte |
|---|---|---|---|
| **2 × Yuasa NP7-12** (VRLA 12 V 7 Ah, em série = 24 V) | **151 × 65 × 97,5** com os bornes (o rascunho usava 94, só o corpo); 2,2 kg cada; bornes Faston 4,75 | flutuação **13,65 V ± 1 % por bateria**; carga cíclica até 1,75 A; 1 min: 48 A | ficha técnica Yuasa (26/02/2019), `datasheets/yuasa-np7-12.pdf` |

**Achados:**
- **Tensão de flutuação:** a DRC-180B sai de fábrica com 27,6 V (13,8 V por bateria), acima da faixa da Yuasa (13,51–13,79 V).
  A saída dela é ajustável (24–29 V): regular para **27,3 V** (2 × 13,65) no potenciômetro, com multímetro, antes de ligar as
  baterias. O carregador da DRC (2 A) fica acima do limite de carga cíclica (1,75 A), mas em flutuação a Yuasa não tem limite.
- **Ventilação é obrigatória:** "VRLA batteries release hydrogen gas which can form explosive mixtures in the air. Do not place
  inside a sealed container" (mesma ficha). O gabinete precisa de entrada de ar embaixo e saída em cima; deixa de ser "medir
  no protótipo".

## Autonomia com o aquário (T192, 06/12/2026 · ESTIMADO até ter os watts das bombas)
Pedido do usuário: "caixa de energia para manter tudo ligado mesmo sem energia". Dados do artifact do aquário (coleção
`equipment`): 2 × Maxspect Razor R420R 180 W; 1 aquecedor (potência a confirmar, ~250–300 W para ~465 L); 3 circulações e a bomba
de retorno sem marca (a confirmar na etiqueta); skimmer genérico (vai ser trocado pelo Reefer DC 600); ventoinha; 2 Kamoer.
**No modo falta de luz ficam ligados:** laboratório 25 W (doc 04) + tela 8 W + retorno a ~50 % (~20 W) + 2 circulações em
modo baixo (~16 W) = **~69 W**. Desligados: luzes, aquecedor, skimmer, ventoinha, dosadoras (o aquário perde ~1 °C a cada
poucas horas sem aquecedor: não ligar aquecedor na bateria).

| Bateria (24 V) | Energia | Útil | Autonomia a 69 W |
|---|---|---|---|
| 2 × Yuasa NP7-12 (hoje) | 168 Wh | 84 Wh (50 %, VRLA) | **~1,2 h** |
| 2 × VRLA 12 V 18 Ah | 432 Wh | 216 Wh | ~3,1 h |
| LiFePO4 24 V 50 Ah | 1 280 Wh | 1 024 Wh (80 %) | ~15 h |
| LiFePO4 24 V 100 Ah | 2 560 Wh | 2 048 Wh | **~30 h** |

**Consequências para o projeto (a decidir com o usuário):** (1) as bombas só rodam da bateria sem inversor se forem DC de 24 V
(as atuais são genéricas e provavelmente de tomada: com inversor somam ~10 W de consumo do próprio inversor); (2) LiFePO4 não
usa a mesma curva de carga do chumbo: a DRC-180B (carga de 2 A, para VRLA) levaria ~50 h para recarregar 100 Ah, então entra
um carregador próprio de LiFePO4 ou um nobreak/estação de energia pronta; (3) o projeto do sump (artifact do aquário) já
previa um nobreak na tomada P1 e uma Powerbar V8 da Aquarino na P2: a régua com Shelly Pro 4PM substituiria essa Powerbar, ou
a central conversa com ela.

## Decidido: nobreak de lítio e régua no lugar da Powerbar (T193, 06/12/2026)
O usuário delegou ("pode aplicar da melhor forma e achar q faz sentido") e a Fila ficou parada 3 ticks esperando; decidido
pelas recomendações do T192, revisável quando chegarem as etiquetas das bombas:
- **Fonte com nobreak: Mean Well DRS-480-24** no lugar da DRC-180B (`datasheets/DRS-480-SPEC.pdf`): 480 W (a carga tem
  prioridade sobre a bateria), 24 V 0–20 A, carga até **15,4 A** ajustável de 20 a 100 %, bateria recomendada **20–200 Ah**,
  curva pronta para **LiFePO4** (DIP 2 e 3 em ON: 29,2 V, 2 ou 3 estágios), troca para a bateria em < 10 ms, corte da
  bateria em 20,9 V, aviso de bateria baixa abaixo de 22 V; relés de **AC fail, DC OK, bateria baixa e falha do carregador**
  (30 V / 1 A: os 38.81 continuam servindo, agora 4 avisos); **110 × 125,2 × 150,7 mm**, trilho DIN; 92,5 % de eficiência.
- **Bateria: Eco-Worthy 24 V 100 Ah LiFePO4** (`datasheets/eco-worthy-24v-100ah.pdf`): 25,6 V, 2 560 Wh, BMS com
  100 A contínuos, carga até 29,2 V (igual à curva da DRS), descarga até 20 V, 3 000–5 000 ciclos; **384 × 194 × 254 mm,
  20,3 kg**. No lugar das 2 Yuasa NP7-12.
- **Conta:** ~69 W no modo falta de luz (T192) → 2 560 × 0,8 ÷ 69 ≈ **30 h**; recarga de 80 % a 15,4 A ≈ 5,5 h.
- **Bombas do aquário:** saída de 24 V própria do aquário (fusível próprio), **fora** do relé do laço do laboratório; se as
  bombas forem de tomada, um inversor de onda senoidal pura de 24 V entra só para elas (ESTIMADO até as etiquetas).
- **Régua:** 2 × Shelly Pro 4PM em caixa própria de 127/220 V com DR **substituem a Powerbar V8 da Aquarino** prevista no
  projeto do sump (a central e a tela já fazem o papel de controlador); a bomba de retorno fica fora da Shelly (T193: a
  documentação não garante o estado da saída num travamento).
- **Modelo:** a bateria nova (254 de altura) não cabe sob o trilho de potência em z = 200: os trilhos sobem (próximo tick).

## Sensores de vazamento do laço (T206, 06/12/2026 · dados; modelo no próximo tick)
O laço de segurança (botão de emergência + vazamento em série, normalmente fechado) tinha os sensores sem peça definida.
Escolha, pela ficha oficial da Finder série 72 (`datasheets/finder-serie72.pdf`):
- **Sensor de piso Finder 072.11** (×3: no piso do móvel sob o sump, sob a torre e sob a caixa de energia / régua):
  eletrodos de inox AISI 301 a **1 mm do chão**, fixação por parafuso até M5, cabo até 200 m, até +100 °C.
- **Relé de nível Finder 72.01** de 24 V DC (sensibilidade 5–150 kΩ ajustável; funções FL/FS/ES/EL por chave; trilho de
  35 mm): os eletrodos trabalham com **4 V AC e 0,2 mA** (corrente alternada: não eletrolisa a água salgada). Os 3 sensores
  em paralelo nos bornes B1–B3: qualquer um molhado dispara.
- **À prova de falha:** função **FS (enchimento, 0,5 s)** com 2 eletrodos: com o piso seco o relé fica energizado; quando
  molha, desenergiza; sem alimentação, desenergiza na hora (ficha, "Filling functions"). O contato **NA (11-14)** entra
  no laço: abre quando molha **e** quando o relé fica sem energia. (A Finder sugere a função E para inundação de piso,
  mas nela o contato que abre o laço é o NF, que **fecha** sem alimentação: não é à prova de falha.) Limite: um cabo de
  sensor rompido parece "seco" e não dispara; o 4º aviso abaixo e um teste mensal (molhar o sensor) cobrem isso.
- **Isolamento:** nos tipos de 24 V DC **não há isolamento** entre eletrodos e alimentação (ficha: "There is no electrical
  isolation between electrodes and supply voltage for the 24 V DC types"); com água do mar no piso (que pode tocar a água
  do aquário, aterrada pelos aparelhos) isso não serve no barramento comum. Solução: o 72.01 alimentado por uma fonte
  **isolada** só dele (Mean Well DDR-15G-24, a mesma família da DDR-15G-5, 9–36 V → 24 V isolado), com o 0 V dela solto.
- **Carga mínima do contato:** o contato padrão (AgNi) pede 500 mW (10 V / 5 mA); o laço passa ~7 mA da bobina do 38.51 +
  10,5 mA do 38.81 de estado a 24 V (~420 mW): no limite. Usar a versão **para cargas baixas (5 V / 1 mA)** que a ficha
  oferece ("Available also for contact loads down to 5 V, 1 mA").
- **4º aviso:** o contato NF (11-12) do 72.01 alimenta um 4º Finder 38.81 → Pico W (GP5): a tela distingue **vazamento**
  de **botão de emergência**.
- ESTIMADO: a largura do 72.01 no trilho (desenho da ficha em imagem; 35 mm pelo texto do resumo da série) e a do sensor.

## Aviso local que não depende da tela (T208, 06/12/2026)
Na porta do móvel, junto do botão de emergência (todos Schneider Harmony XB5, furo de 22 mm), **ligados só por fio**:
- **Vazamento:** cigarra **XB5KSB** (90 dB, 24 V AC/DC, som contínuo ou intermitente pelo borne) + luz vermelha
  **XB5AVB4** (LED 24 V, 18 mA pelos distribuidores), em paralelo com a entrada do 4º 38.81, no contato **NF (11-12) do
  72.01**: tocam quando um sensor molha, com o Pico, a tela ou a internet fora. (Também tocariam com o 72.01 sem energia:
  aí o laço já abriu e o relé de segurança já cortou; a cigarra avisa que algo está errado.)
- **Falta de luz:** luz âmbar **XB5AVB5** no lado que fecha na falha do relé **AC fail** da DRS-480-24 (relés reversíveis,
  ficha DRS-480: "AC fail … Relay contact output"); o outro lado continua indo ao 38.81. Acende sem programa.
- O consumo extra cabe nos contatos (16 A no 72.01; 30 V / 1 A nos relés da DRS) e na fonte isolada do 72.01 não passa
  (a cigarra e a luz ficam no barramento comum, alimentadas pelo +24 V que o contato do 72.01 chaveia; ESTIMADO da corrente
  da cigarra: ~20 mA, a ficha não traz).

## Saber a carga real da bateria (T215 levantamento; T216 mapa lido no manual)
- **Confirmado na ficha da DRS-480 (`datasheets/DRS-480-SPEC.pdf`):** o modelo padrão tem comunicação **Modbus** ("MODBus
  Communication (CANBus optional)"), por um conector de 10 pinos HRS DF11-10DS com UART_TX / UART_RX (também PMBus), GND,
  3,3 V e 5 V; a versão `DRS-480-24CAN` acrescenta CAN (RJ45) e o programador SBP-001 da Mean Well.
- **Confirmado no manual completo (`datasheets/DRS-240-480-manual.pdf`, 38 p., da Mean Well):** Modbus RTU com função 3
  (ler registradores), endereço de escravo a partir de 0x83 e um exemplo de leitura do registrador 0x0020; CAN ISO 11898 a
  250 kbit/s nas versões CAN. **Não confirmado:** a extração do texto sai embaralhada (o PDF é do manual em chinês com
  fontes que não extraem), então o mapa de registradores (qual é a tensão, a corrente e o estado da bateria) e o nível
  elétrico da porta (UART de 3,3 V direto ou RS-485 com transceptor) ficam **por ler nas páginas do manual em imagem**.
- **Lido nas páginas do manual em imagem (T216, `datasheets/DRS-240-480-manual.pdf`, p. 37–44 do manual):**
  - **Porta:** Modbus RTU em **RS-485** pelo RJ45 da DRS: **DA = pino 7, DB = pino 6, GND_AUX = pino 8**; **115 200 bit/s,
    8 bits, 1 parada, sem paridade**, sem controle de fluxo; resistor de **120 Ω** nas duas pontas (p. 40). Não é UART
    de 3,3 V: o Pico precisa de um **transceptor RS-485 de 3,3 V** (half-duplex; ex. TI SN65HVD72) na UART0 (GP0 TX,
    GP1 RX) com o pino de direção num GPIO livre (GP6).
  - **Endereço:** 0x80 + A1A0 (A0/A1 abertos = 1, em curto com o GND = 0): sem nada ligado, **0x83** (p. 40).
  - **Registradores** (o mesmo mapa do CAN, p. 41–43; valor real = lido × fator, `SCALING_FACTOR` 0x00C0):
    `READ_VOUT` 0x0060 (×0,01 V), `READ_IOUT` 0x0061 (×0,01 A), `READ_TEMPERATURE_1` 0x0062 (×0,1 °C),
    `CHG_STATUS` 0x00B8, `SYSTEM_STATUS` 0x00C1, **`READ_VBAT` 0x00D3 (×0,01 V), `READ_IBAT` 0x00D4 (×0,01 A, carga e
    descarga), `READ_BAT_TEMPERATURE` 0x00D5 (×0,1 °C)**, `FAULT_STATUS` 0x0040 (bits: ventoinha, temperatura, sobretensão,
    sobrecarga, curto, **AC_FAIL**, saída desligada). Leitura por **função 4** (exemplo do manual: 0x83 04 0060 0001 → 0x157C
    = 5 500 × 0,01 = 55,00 V numa DRS-240-48); `CHARGE CYCLES` e `AH CHARGED` estão marcados "não suportado".
  - **Plano:** o Pico dos avisos lê VBAT, IBAT, a temperatura e o FAULT_STATUS a cada 10 s e manda para a tela; a tela
    conta a carga (Ah entrando e saindo) e mostra quanto tempo resta com o consumo do momento. Nada muda no laço de
    segurança nem nos avisos por relé.

## Conversor RS-485 no trilho (T219)
- **Peça:** Waveshare **TTL TO RS485 (B)**, conversor isolado de trilho (ficha do produto, cópia lida em PDF):
  **91,6 × 58,7 × 23,3 mm** (87,3 sem o clipe; painel de 47,3), caixa ABS para trilho de 35 mm; alimentação e sinal TTL de
  **3,3 a 5 V** com proteção contra inversão; isolação de alimentação e de sinal na placa; TVS, 600 W contra surto e 15 kV
  ESD no lado RS-485; resistor de **120 Ω ligado por chave** (vem ligado). Bornes: **VCC, GND, TXD, RXD em cima** e **B−, A+,
  SGND embaixo**. **Sem pino de direção** (o lado TTL só tem TXD e RXD): o conversor vira sozinho, então o firmware não usa
  pino de direção (`RS485_DIR = None`).
- **Onde:** no trilho de sinais, 10 mm à esquerda da caixa do Pico (`X_RS`). O cabo TTL (VCC no 3V3 do Pico, GND, RXD ← GP8,
  TXD → GP9) sobe, passa por cima da caixa e entra pela ponta aberta, entre o cabo dos 38.81 e o micro-USB. O cabo RS-485
  (par trançado) desce até a pista da frente (y 230) e chega na frente da DRS. **O ponto do RJ45 na DRS está ESTIMADO.**
  O cabo de 5 V do Pico passou a entrar por cima (z 700), para liberar a passagem do cabo TTL.
- **Ligação à DRS:** RJ45 pino 7 (DA) → A+, pino 6 (DB) → B−, pino 8 (GND_AUX) → SGND (manual da DRS, T216). Deixar a
  chave de 120 Ω ligada: são só 2 nós no barramento.
- **Verificadores:** juntas TUDO PRESO (o conversor preso no trilho de sinais pelo clipe TS35), folga dos cabos OK (todos
  ≥ 0,5 mm), chave TODOS ALCANÇÁVEIS, imprimibilidade sem mudança.

## Gabinete: Fibox ARCA 806030 (T220)
- **Peça:** Fibox **ARCA 806030** (ficha da Fibox, impressa em 13/03/2014): gabinete de **policarbonato** cinza RAL 7035,
  **800 × 600 × 300** (303 com a porta), **IP66**, **IK10**, UV pela **UL 508**, −40…80 °C contínuo, totalmente isolante,
  sem halogênio; vem com a **placa de montagem** (MPS ARCA 8060, **730 × 530 × 2**), os parafusos dela e fechadura de 2
  pontos. Desenho: abertura de **748,5 × 548,5**, furos de parede **Ø8 a 690 × 490**, fundo de 8,5 + 4,5 até a placa,
  porta de 50. **Por que policarbonato:** nada de metal pintado perto do aquário (o ar salgado enferruja aço; o
  policarbonato não corrói e isola).
- **O que mudou no modelo:** a placa de PP de 560 × 700 × 6 saiu; os trilhos começam em x = 5 (antes 20) para caberem
  nos 530 da placa; os trilhos vão na placa com **M3 e porca autotravante atrás** (a chapa de 2 mm não segura inserto
  nem porca rebite: o corpo dela passaria dos 4,5 mm que sobram até o fundo); o cabo de rede sai por um **prensa-cabo M20
  no piso**. O validador ganhou o fim `porca_livre` (porca solta atrás de chapa: confere o apoio na chapa e o espaço livre
  da porca); o autoteste continua acusando peça solta sem os parafusos.
- **Cabe:** tudo dentro da abertura (x 0…530, z 9…739); da placa até o ponto mais à frente (cabos a y 232) sobram
  **51 mm** até a porta, para as luzes e a cigarra da porta (T208).
- **Calor sem ventilador (ESTIMADO, a medir no protótipo):** a DRS-480 rende 92,5–93,5 % (ficha) e aceita **50 °C** em
  volta. Recarga máxima (15,4 A × ~28 V + ~69 W da carga ≈ 500 W) → ~40 W de perda; parado (~69 W) → ~8 W. Com ~3,5 W/m²K
  de troca do policarbonato (valor típico de guia de gabinete, ESTIMADO) e ~1,1 m² livres (frente, topo e lados) → **~10 K**
  acima da sala na recarga e **~2 K** parado. Com a sala a 28 °C, ~38 °C na recarga: dentro dos 50 °C. A bateria de lítio
  não solta gás (a regra de ventilação era das Yuasa de chumbo). Fechado, o gabinete mantém o IP66 contra o ar salgado.
- **Onde fica:** com 800 de altura ele **não entra** no gabinete de 650 × 650 × 800 sob o tampo (B3). Fica em pé no piso,
  ao lado da bancada, preso na parede pelos 4 furos de Ø8 (a bateria de 20,3 kg apoia no fundo dele). **ESTIMADO** até
  conferir o lugar na planta.

## Fonte reserva: a bateria assume sozinha se a DRS quebrar (T223, projeto; o modelo entra no T224)
**Problema:** a DRS-480 é ao mesmo tempo a fonte e o carregador. Se ela queimar, a bateria fica presa nos bornes dela e o
laboratório apaga, com bateria cheia ao lado. **Regra do projeto:** nada manual (o usuário quer tudo automático).
- **Peça:** Mean Well **DRDN40-24**, módulo de redundância de trilho (`datasheets/DRDN40-SPEC.pdf`, 31/03/2026): **2 entradas**
  de 19–29 V, **40 A por entrada**, queda **≤ 0,3 V**, corrente reversa ≤ 1 mA (MOSFET: uma entrada não alimenta a outra),
  98 %, 1,5 W parado, contato **DC OK por entrada** (30 V / 1 A, fechado com a entrada boa), convecção natural, −40…+80 °C,
  **55 × 125,2 × 100 mm**, 0,5 kg, no trilho de 35 mm.
- **Ligação:**
  - **entrada 1:** saída +V/−V da DRS;
  - **entrada 2:** Bat+ por um **fusível de 7,5 A** e pelo **contato NF de um relé Finder 38.51** cuja bobina é alimentada
    pela própria saída da DRS. Com a DRS boa a bobina está energizada e o NF aberto: a bateria só carrega pela DRS (sem
    ficar trocando carga e descarga, o que aconteceria com a bateria cheia, 26–29 V, ligada direto acima dos 24 V da DRS).
    **Se a DRS para, a bobina cai, o NF fecha e a bateria alimenta o barramento pelo DRDN40**, sem programa nenhum;
  - **saída:** o barramento de 24 V (bornes WAGO) que hoje vem direto da DRS.
- **Faixa:** a bateria vai de 29,2 V (cheia) a 20 V (corte do BMS); o DRDN40 aceita 19–29 V e as DDR da central aceitam
  essa faixa na entrada. **ESTIMADO:** a troca leva o tempo de queda do relé (≤ ~10 ms) e os 320 µF da saída do DRDN40
  seguram parte disso; conferir no protótipo se o Pico e a torre atravessam a troca sem reiniciar.
- **Aviso:** o contato **DC OK da entrada 1** vai ao **GP6** do Pico dos avisos (contato seco com o mesmo pull-up dos
  outros): aberto = sinal **`fonte_parada`**, que chega à tela como os outros avisos (firmware e Edge já conhecem o sinal).
- **Cabe:** o trilho de potência usa 379,8 de 520 mm; o DRDN40 (55) e o 2º 38.51 (15,8) cabem nos ~140 que sobram.
- **Limite:** com a DRS parada, a bateria não recarrega; a tela avisa e o tempo restante segue a conta da bateria (T218).
- **No modelo (T224):** no trilho de potência, depois dos bornes: 2º 38.51 (`rele#1`), porta-fusível **WAGO 2006-1681**
  (ficha `datasheets/wago-2006-1681.pdf`: 7,5 × 96,3 mm, 32,9 acima do trilho, 6 mm², fusível de lâmina 19,1 × 5,1 × 18,5;
  aqui de 7,5 A) e o DRDN40-24; o trilho passa a ocupar **463,5 de 520 mm**. 9 cabos novos ou refeitos: +V da DRS → Vin1
  (não vai mais direto aos bornes), 0 V da DRS → −Vin, Vout → bornes +24 V, Bat+ → fusível → 11 do 38.51, NF 12 → Vin2,
  bobina A1 no +V da DRS e A2 no 0 V, e o DC OK 1 até o GP6 do Pico (pela pista de dentro da caixa, entre o cabo TTL e o de
  5 V). **Bornes do DRDN40 em cima, ESTIMADO** (a ficha não traz o desenho dos bornes). Verificadores: TUDO PRESO,
  FOLGA OK, TODOS ALCANÇÁVEIS, IMPRIME SEM SUPORTE.

## Avisos na porta da Fibox (T231)
- Com o gabinete novo, a luz vermelha **XB5AVB4** (vazamento), a âmbar **XB5AVB5** (falta de luz) e a cigarra **XB5KSB**
  (T208) vão na **porta da Fibox**, no alto (z 690), a 60 mm uma da outra. O botão de emergência continua na frente da
  bancada, à mão.
- **Dados:** ficha da XB5AVB4 (Schneider, 25/09/2024, p. 5; `datasheets/xb5avb4.pdf`): furo **Ø22,5** (22,3 a 22,7),
  **11 mm para fora** da porta, **43 mm para dentro**, corpo de **30 × 41,5**, aperto de 1 a 6 mm (a porta tem 4,5 ESTIMADO).
  XB5KSB: **29 × 29 × 55** (RS Components; o desenho da Schneider não foi lido, a divisão 12 fora + 43 dentro é ESTIMADA).
  **Atenção:** um distribuidor (Octopart) marca a XB5KSB como fora de linha; a Schneider ainda a mostra em estoque. Conferir
  na compra.
- **Cabe:** com a porta fechada, os corpos chegam a y 245; o ponto mais à frente de dentro (cabos) fica em y 232: 13 mm.
  Os fios da porta precisam de um laço de flexão na dobradiça (a porta abre).
- Verificadores com a porta e os 3 avisos na lista: TUDO PRESO (sem interferência com a porta fechada), FOLGA OK, TODOS
  ALCANÇÁVEIS, IMPRIME SEM SUPORTE.

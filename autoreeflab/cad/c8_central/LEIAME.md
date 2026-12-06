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

# C4 · Eletroquímica · modelo detalhado (rodada C4b, 05/12/2026)

Modelo: `c4.scad` (substitui o rascunho de blocos `../eletroquimica.scad`, que continua lá; o `mod_c4()` dele agora
chama `c4_modelo()` daqui, então a cena C9 já usa este modelo). Mesmo sistema de coordenadas do rascunho: origem na
borda de cima do vidro do sump, na face de fora; x para dentro do sump, y ao longo do vidro, z para cima.

![montado](../../../img/c4_modelo.png)
![explodido](../../../img/c4_modelo_explodido.png)
![caixa aberta](../../../img/c4_modelo_caixa.png)

## O que é (decisão do usuário)
Só **sondas fixas no sump** (pH, ORP, temperatura) num suporte pendurado no vidro, e uma **caixa de eletrônica**
pendurada **por fora** do vidro, ao lado: Raspberry Pi Pico W (Wi-Fi da casa, direto para a nuvem) + Atlas EZO-pH, EZO-ORP e
EZO-RTD, cada uma no seu carrier isolado ISCCB-2. Sem calibração aqui (outro equipamento calibra).

**Mudança em relação ao pedido:** a sonda de temperatura escolhida é a **Atlas Micro PT-1000**, a única das opções
pesquisadas sem metal comum na água (Delrin, resina, vidro, silicone, PE, TiN). Ela precisa da **EZO-RTD**, então a caixa
tem **3** ISCCB-2 (o datasheet do ISCCB-2 lista a RTD como compatível). Rejeitadas: PT-1000 de laboratório (inox 304 e
430), PT-1000 industrial (inox 304), DS18B20 "à prova d'água" (tubo de inox comum, sem desenho de fabricante).

## Peças impressas (PETG, todas na A1, nenhuma precisa de suporte)
| Peça | Medidas na mesa (mm) | ~g | Como imprime | O que faz |
|---|---|---|---|---|
| `gancho_sondas` | 49 × 96 × 80 | 59 | de lado (face y = 0 na mesa: o U fica em cada camada) | U no vidro (vão 13: vidro 6–12), 2 travas de nylon M4, prateleira da presilha, pé da régua, mão-francesa |
| `regua_sondas` | 37 × 80 × 8 | 13 | deitada | 3 furos (Ø12,6, Ø12,6, Ø18,6) com rebaixo do anel de silicone |
| `tampa_regua` | 37 × 80 × 6 | 5 | deitada, ressaltos para cima | prende os anéis; 2 ressaltos com a porca de nylon da régua; gravado "ORP · pH · T" |
| `presilha_cabos` | 22 × 72 × 12 | 12 | em pé (como montada) | 3 canais de pressão (entrada 2,4 → assento Ø3,4) por fora da prateleira: o cabo desce até abaixo da caixa (laço de gotejamento) |
| `haste_temp` | 24 × 24 × 108 | 9 | de cabeça para baixo (aba na mesa) | tubo Ø18 que leva a Micro PT-1000 até 51 mm abaixo da água |
| `gancho_caixa` | 27 × 94 × 60 | 44 | de lado | U no vidro, 2 travas de nylon M4 acima da caixa, 2 insertos M3 para a caixa |
| `caixa` | 120 × 178 × 44 | 114 | de costas na mesa (boca para cima; aba com chanfro 45°) | bandeja com aba de 8 e 7 insertos M3, colunas M2,5 dos ISCCB-2, colunas + pinos do Pico W, trilho do regulador, 3 furos M16 + 1 M12 (gota truncada), dreno em labirinto |
| `tampa_caixa` | 120 × 178 × 4 | 58 | face de fora na mesa | canal da junta de silicone (cordão Ø2) por dentro da linha dos parafusos |

8 peças, ~315 g de PETG. Maior: a caixa (178 mm). Paredes ≥ 2 mm em tudo (o `imprimibilidade.py` confere), menos os
2 pinos de posição do Pico W (Ø1,8, entram nos furos Ø2,1 da placa).

## Materiais (regra do recife)
- **Na água / respingo / névoa (suporte das sondas):** PETG, silicone, nylon PA 6.6 (parafusos, porcas, porca 1/4"-28) e
  os materiais que a Atlas declara para cada sonda. **Nenhum metal** (as travas no vidro são parafusos de nylon M4).
- **Caixa (por fora do vidro, fechada com junta):** insertos de latão e parafusos de inox **A4 (316)** só aqui: na tampa
  (por fora, longe da água), nas colunas (dentro da caixa) e entre a costa da caixa e o gancho (presos entre as peças).
- **Antena do Pico W:** do lado da antena o Pico é preso com **parafusos e porcas de nylon M2**; o metal mais perto do
  centro da área livre da antena está a **26 mm** (echo `DIST_ANT`). Do lado do USB entram 2 pinos impressos (a cabeça
  de um M2 encostaria no conector: furo a 5,7 do centro, USB de 8).

## Fontes (medidas usadas)
| Peça | Medidas | Fonte |
|---|---|---|
| Sonda de pH Atlas Lab Grade Gen 3 (ENV-40-pH) | tubo Ø12 × 115, capa 36,2, total 153, cabo Ø2,8 × 1 m, SMA macho Ø8, materiais | [pH_probe.pdf](https://files.atlas-scientific.com/pH_probe.pdf) (V5.1, p. 3–5) |
| Sonda de ORP Atlas Lab Grade (ENV-40-ORP) | tubo Ø12 × 115, capa 35, alívio 26, total 150,6, cabo Ø2,8 × 1 m, SMA Ø8, materiais | [orp_probe.pdf](https://files.atlas-scientific.com/orp_probe.pdf) (p. 3–5) |
| Atlas Micro PT-1000 (ENV-10-TMP) | cone 10, sextavado 16,5, rosca 1/4"-28 UNF × 10, ponta 5, cabo Ø2,7, SMA Ø8, materiais sem inox | [Micro_PT-1000_probe.pdf](https://files.atlas-scientific.com/Micro_PT-1000_probe.pdf) (Gen 3 V1.5, p. 2–4) |
| (rejeitadas) PT-1000 de laboratório / industrial | inox 304 + 430 / inox 304 | [PT-1000-probe.pdf](https://files.atlas-scientific.com/PT-1000-probe.pdf), [Industrial-pt-1000-probe.pdf](https://files.atlas-scientific.com/Industrial-pt-1000-probe.pdf) |
| EZO-pH, EZO-ORP, EZO-RTD | 13,97 × 20,16 | [pH_EZO_Datasheet.pdf](https://files.atlas-scientific.com/pH_EZO_Datasheet.pdf), [ORP_EZO_Datasheet.pdf](https://files.atlas-scientific.com/ORP_EZO_Datasheet.pdf), [EZO_RTD_Datasheet.pdf](https://files.atlas-scientific.com/EZO_RTD_Datasheet.pdf) |
| ISCCB-2 (Electrically Isolated EZO Carrier Board Gen 2) | placa 32 × 42, furos 24 × 34 (#4-40), SMA fêmea 1/4"-36 UNS Ø6,2 saindo 14,2 (56,2 − 42), espaçador 11, consumo 5 V: pH 57, ORP 58, RTD 59 mA | [electrically-isolated-ezo-carrier-board.pdf](https://files.atlas-scientific.com/electrically-isolated-ezo-carrier-board.pdf) (V1.6, p. 2–3) |
| Raspberry Pi Pico W | 51 × 21 × 1, furos Ø2,1 a 47 × 11,4 (2 das pontas), USB 8 saindo 1,3, antena na ponta oposta ao USB (recorte 14 × 9, "nada deve invadir") | [pico-w-datasheet.pdf](https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf) (cap. 2, fig. 3; 2.2.1) |
| Regulador **Pololu D24V10F5** (5 V, 1 A, entrada até 36 V) | 18 × 13 × 3,5; 5 pinos a 2,54; sem furos de fixação | [pololu.com/product/2831](https://www.pololu.com/product/2831) (o D24V5F5 de 500 mA, [2843](https://www.pololu.com/product/2843), daria só ~40 % de folga sobre os 174 mA dos 3 carriers + o Pico W) |
| Prensa-cabo **Lapp SKINTOP ST-M** (poliamida, vedação CR, IP68) | M16 × 1,5: aperta 4–10, chave 19, comprimento 34, rosca 8; M12 × 1,5: 3,5–7, chave 15, 30, rosca 8 | [Lapp ST-M (PDF)](https://products.lappgroup.com/artno=53111010PDF) |
| Contraporca **Lapp SKINTOP GMP-GL-M** | M16 chave 22; M12 chave 17 | [Lapp GMP-GL-M (PDF)](https://products.lappgroup.com/artno=53119000PDF) |
| Inserto de latão ruthex | M3: furo Ø4,0 × 5,7 (o da torre); M2,5: broca 4 mm, RX-M2,5x5,7 | [ruthex M2,5](https://www.3djake.ch/de-CH/ruthex/gewindeeinsatz-m25-70-stueck), [brocas ruthex](https://www.3djake.ch/de-CH/ruthex/hss-bohrerset-fuer-gewindeeinsaetze) |
| Parafusos e porcas | ISO 7045 / DIN 7985 (panela), ISO 10642 (escareado), ISO 4032 (porca); 1/4"-28: ASME B18.2.2 (7/16" × 7/32") | normas |

## ESTIMADO (sem fonte; o código marca cada um)
- **Sump:** `VIDRO` = 10 (o gancho aceita 6–12) e `ALT_AGUA` = 140 abaixo da borda. A ponta das sondas fica a 191 mm
  abaixo da borda: o sump precisa ter fundo abaixo disso (medir).
- **Sondas:** Ø da capa do pH (17), da capa do ORP (15) e do alívio do ORP (8 → 5): a Atlas não cota; tirei da proporção
  do desenho. O SMA macho com alívio: 20 de comprimento, rosca 5 na fêmea.
- **Micro PT-1000:** sextavado 11,1 entre faces (7/16", proporção do desenho) e Ø da ponta 5. **Cabo:** a p. 2 diz 1 m e a
  p. 4 diz 61 cm; usei 610 mm (o caminho tem 484 mm).
- **ISCCB-2:** espessura da placa 1,6, Ø dos furos 3,0, altura da EZO sobre a placa 7 (cota "7mm" do desenho), pinos 8
  acima da borda, eixo do SMA no meio da espessura da placa.
- **Regulador:** espessura da placa 1,0 e altura dos componentes.
- **Prensa-cabos:** altura do sextavado (6/5), da contraporca (5) e forma da cúpula; o diâmetro de passagem do SMA
  (o SMA de Ø8 passa pela vedação aberta do M16, que vai até 10).
- **Luva de silicone 3 × 5 mm** em volta do cabo Ø2,8 no prensa M16 (o mínimo de aperto do M16 é 4).
- **Cabo de 24 V:** 2 × 0,5 mm², Ø5.
- **Arruela de silicone** da PT-1000 (Ø12 × Ø6,35 × 1) e o **cordão** da tampa (Ø2 num canal 2,4 × 1,6).
- **Insertos M2,5:** furo Ø4,0 × 5,7 (broca ruthex de 4 mm; a tabela completa do M2,5 não foi achada: conferir).
- **Porca de nylon 1/4"-28 UNF:** a medida é da norma; a existência em nylon desse tamanho deve ser conferida na compra.

## Ordem de montagem (a mesma do `acesso_chave.py`)
0. Na caixa e no gancho da caixa: insertos de latão com ferro de solda (7 na aba da caixa, 12 M2,5 nas colunas, 2 no
   gancho). Porca de nylon M4 de pressão no rebaixo de cada trava (do lado do vidro). Porcas de nylon M3 nos rebaixos.
1. Bancada: presilha dos cabos na prateleira do gancho das sondas (2 × nylon M3 × 12, porca por baixo).
2. Bancada: anéis 11 × 2 (×2) e 17 × 2 nos rebaixos da régua, tampa da régua por cima, régua no pé do gancho
   (2 × nylon M3 × 20 **por baixo**, porca no ressalto da tampa).
3. Gancho das sondas no vidro; apertar as 2 travas de nylon M4 × 16 (por fora).
4. Gancho da caixa no vidro, ao lado; apertar as 2 travas (por fora, acima da caixa).
5. Bancada (caixa de costas): 3 prensa-cabos M16 + 1 M12 com contraporca; Pico W (2 × nylon M2 × 12, porca de nylon por
   trás da caixa; pinos do lado do USB); 3 ISCCB-2 com as EZO (12 × inox M2,5 × 6); regulador desliza no trilho de cima.
6. Caixa no gancho: 2 × inox M3 × 8 por dentro da caixa (cabeça dentro, inserto no gancho).
7. Sondas: pH e ORP descem pelos anéis até a capa apoiar na tampa da régua (ajuste de altura: subir no anel);
   a PT-1000 desce pela haste, arruela, porca de nylon 1/4"-28 por baixo; a haste entra no anel 17 × 2.
   Cabos: por cima da ponte, pela presilha, até abaixo da caixa (laço de gotejamento: ponto mais baixo 12–24 mm abaixo
   da entrada), luva de silicone, SMA passa pelo prensa M16 aberto e rosqueia no ISCCB-2; apertar o prensa.
   **Sobra:** pH 553 mm, ORP 504 mm, temperatura 126 mm: enrolar no laço com abraçadeira de nylon.
   Cordão de silicone no canal da tampa; tampa com 7 × inox M3 × 10 escareado.

## Verificação (05/12/2026, rodada do zero, `--sem-cache`)
Venv: `../../../../monitor-diy/torre_tc/.venv/bin/python`. OpenSCAD 2026.10.11, `--backend=Manifold --render`.
Os 5 verificadores são cópias adaptadas dos da torre (`monitor-diy/torre_tc`, que não foram mexidos); cada um explica no
cabeçalho o que mudou.

```
./exportar.sh                → RESULTADO: TODAS NA A1            (8 peças · ~315 g de PETG · maior: caixa (178 mm))
validar_juntas.py --sem-cache→ RESULTADO: TUDO PRESO
                               interferência 0 · parafusos com problema 0 · soltos 0 · cabo dentro de peça 0 · uso 0
                               sondas submersas (mm): ORP 50, pH 50, temperatura 51 (mínimo 40)
validar_juntas.py --autoteste→ AUTOTESTE: ok (sem cada um dos 6 grupos de parafusos, ele acusa peça solta)
acesso_chave.py              → RESULTADO: TODOS ALCANÇÁVEIS
                               31 parafusos (27 de junta + 4 travas no vidro): 31 com chave reta
imprimibilidade.py           → RESULTADO: IMPRIME SEM SUPORTE (4 avisos: balanço curto ou ponte longa; -v mostra)
                               avisos = teto de 1 mm dos furos deitados de Ø3,4 e dos rebaixos das porcas no gancho
                               insertos e porcas: 23 em furo em pé, 4 deitados (gancho_sondas 2, gancho_caixa 2)
folga_cabos.py               → RESULTADO: FOLGA OK (todos ≥ 0,5 mm)
                               menor folga 3,20 mm (ORP × pH, embaixo da caixa)
```
Movimentos livres de projeto (o `validar_juntas.py` exige que só esses fiquem livres): os 2 ganchos sobem e escorregam
ao longo do vidro (presos por atrito das travas de nylon); cada sonda e a haste sobem e giram no anel de silicone
(ajuste de altura); o regulador sobe pelo trilho (preso pelos fios soldados).

**O que a verificação achou e foi corrigido nesta rodada:** o oco da caixa apagava as colunas e o trilho (as placas
ficavam soltas); a cabeça do M2 do lado do USB do Pico batia no conector (virou pino + parafusos de nylon do lado da
antena); o rebaixo da porca era conferido como cilindro (agora sextavado, como a porca); os 2 parafusos da régua só
saíam com chave L (a ponte do gancho tapava: agora entram por baixo); paredes de 1,2–1,8 mm atrás dos insertos do
gancho da caixa, atrás do rebaixo da presilha e na ponta da mão-francesa (perna de fora foi para 9 mm, presilha e
prateleira mudaram).

Uso dos verificadores: `./exportar.sh` primeiro (gera `stl/`), depois `validar_juntas.py`, `acesso_chave.py`,
`imprimibilidade.py`, `folga_cabos.py`. Cache em `_validar/`.

## Lista de compras
| Item | Fabricante | Modelo | Qtd | Link |
|---|---|---|---|---|
| Sonda de pH de laboratório Gen 3 | Atlas Scientific | ENV-40-pH (SMA) | 1 | [datasheet](https://files.atlas-scientific.com/pH_probe.pdf) |
| Sonda de ORP de laboratório | Atlas Scientific | ENV-40-ORP (SMA) | 1 | [datasheet](https://files.atlas-scientific.com/orp_probe.pdf) |
| Sonda de temperatura Micro PT-1000 | Atlas Scientific | ENV-10-TMP (SMA) | 1 | [datasheet](https://files.atlas-scientific.com/Micro_PT-1000_probe.pdf) |
| Circuito EZO-pH | Atlas Scientific | EZO-pH | 1 | [datasheet](https://files.atlas-scientific.com/pH_EZO_Datasheet.pdf) |
| Circuito EZO-ORP | Atlas Scientific | EZO-ORP | 1 | [datasheet](https://files.atlas-scientific.com/ORP_EZO_Datasheet.pdf) |
| Circuito EZO-RTD | Atlas Scientific | EZO-RTD | 1 | [datasheet](https://files.atlas-scientific.com/EZO_RTD_Datasheet.pdf) |
| Carrier isolado Gen 2 | Atlas Scientific | ISCCB-2 | 3 | [datasheet](https://files.atlas-scientific.com/electrically-isolated-ezo-carrier-board.pdf) |
| Microcontrolador Wi-Fi | Raspberry Pi | Pico W | 1 | [datasheet](https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf) |
| Regulador 24 → 5 V, 1 A | Pololu | D24V10F5 (#2831) | 1 | [produto](https://www.pololu.com/product/2831) |
| Prensa-cabo M16 × 1,5 | Lapp | SKINTOP ST-M 16x1,5 (53111010) | 3 | [PDF](https://products.lappgroup.com/artno=53111010PDF) |
| Contraporca M16 × 1,5 | Lapp | SKINTOP GMP-GL-M 16x1,5 (53119010) | 3 | [PDF](https://products.lappgroup.com/artno=53119000PDF) |
| Prensa-cabo M12 × 1,5 | Lapp | SKINTOP ST-M 12x1,5 (53111000) | 1 | [PDF](https://products.lappgroup.com/artno=53111010PDF) |
| Contraporca M12 × 1,5 | Lapp | SKINTOP GMP-GL-M 12x1,5 (53119000) | 1 | [PDF](https://products.lappgroup.com/artno=53119000PDF) |
| Inserto de latão M3 | ruthex | RX-M3x5,7 | 9 | (o mesmo da torre) |
| Inserto de latão M2,5 | ruthex | RX-M2,5x5,7 | 12 | [3DJake](https://www.3djake.ch/de-CH/ruthex/gewindeeinsatz-m25-70-stueck) |
| Parafuso inox A4 M3 × 10 escareado | — | ISO 10642 | 7 | norma |
| Parafuso inox A4 M3 × 8 panela | — | ISO 7045 | 2 | norma |
| Parafuso inox A4 M2,5 × 6 panela | — | ISO 7045 | 12 | norma |
| Parafuso nylon PA 6.6 M4 × 16 panela | — | DIN 7985 | 4 | norma |
| Parafuso nylon M3 × 20 / M3 × 12 panela | — | DIN 7985 | 2 + 2 | norma |
| Parafuso nylon M2 × 12 panela | — | DIN 7985 | 2 | norma |
| Porca nylon M4 / M3 / M2 | — | ISO 4032 | 4 / 4 / 2 | norma |
| Porca nylon 1/4"-28 UNF | — | ASME B18.2.2 (7/16" × 7/32") | 1 | norma (conferir em nylon) |
| Anel de silicone 11 × 2 | — | O-ring métrico | 2 | — |
| Anel de silicone 17 × 2 | — | O-ring métrico | 1 | — |
| Cordão de silicone Ø2 | — | — | 0,6 m | ESTIMADO |
| Tubo de silicone 3 × 5 (luvas) | — | — | 3 × 30 mm | ESTIMADO |
| Arruela de silicone Ø12 × Ø6,35 × 1 | — | cortar de folha | 1 | ESTIMADO |
| Cabo 2 × 0,5 mm² (24 V, até a fonte) | — | Ø5 | ~3,5 m | ESTIMADO |
| PETG | — | — | ~315 g | — |

Não comprado nada; não instalado nada.

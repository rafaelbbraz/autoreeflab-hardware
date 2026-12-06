# C8 · Central local · modelo detalhado (V8, T167–T168, 06/12/2026)

Modelo: `c8.scad` (padrão da torre: LISTA_PECAS, FIXADORES, montada/peca, `PECA="LISTA"` para os verificadores).
Dados das peças compradas e decisões: `../LEIAME.md` (seções T164–T166) e `../datasheets/`.

## O que tem
- Placa de montagem de PP 6 mm (ESTIMADO 560 × 700) com 2 trilhos TS35 × 7,5 presos por 12 M3 em **porcas rebite M3**
  cravadas na placa (a rosca fica na placa: não precisa de acesso por trás).
- **Trilho de potência:** DRC-180B · DDR-30G-5 · DDR-30G-12 · relé Finder 38.51 · 12 bornes WAGO 2002-1201 (236,6 de 520 mm).
- **Piso:** 2 baterias Yuasa NP7-12.
- **Trilho de sinais:** caixa impressa da Pi 5 + M.2 HAT+ (espaçador de 16 mm do kit), que também é o ponto de acesso Wi-Fi.

## Peças impressas (PETG, Bambu A1)
| Peça | Medidas | Volume | Impressão |
|---|---|---|---|
| `caixa_pi` | 91,5 × 37,1 × 81 | 51 914,8 mm³ | **em pé, ponta fechada na mesa**: o clipe de trilho, os rasgos e os ressaltos viram prismas verticais |
| `tampa_pi` | 91,5 × 81 × 3 | 19 824,5 mm³ | deitada, face de fora na mesa |

Detalhes da caixa: 4 colunas M2,5 (insertos ruthex) com o lado de baixo em cone de 45° até a parede de trás; 4 ressaltos
M3 da tampa com chanfro de 45° terminando numa faixa de 2 mm; ventilação (rasgos de 3 mm ao longo de x) em cima, embaixo e
na tampa; USB-C e micro HDMI pela parede de baixo (telhado a 41° da vertical); portas USB/Ethernet pela ponta aberta;
clipe de trilho impresso (gancho fixo em cima, trava flexível de 1,4 mm embaixo).

## Verificação (T168)
```
validar_juntas.py             → RESULTADO: TUDO PRESO (0 em todos os testes; 20 parafusos)
validar_juntas.py --autoteste → AUTOTESTE: ok (sem cada grupo — Pi, tampa, trilhos — ele acusa peça solta)
acesso_chave.py               → RESULTADO: TODOS ALCANÇÁVEIS (20 parafusos: 20 com chave reta)
imprimibilidade.py            → RESULTADO: IMPRIME SEM SUPORTE (0 avisos)
folga_cabos.py                → RESULTADO: FOLGA OK (todos ≥ 0,5 mm; o mais justo: os 2 fios da bobina do relé, 0,6 mm)
```
**O que a verificação achou e foi corrigido:** HAT+ desenhado sem os 4 furos; placa sem furos para os parafusos do trilho e
porca sem parede (virou porca rebite); relé 3,5 mm dentro do trilho; os 4 espaçadores como 4 sólidos soltos numa peça só;
na impressão, colunas e ressaltos com o lado de baixo no ar, rasgos de ventilação com topo de 30 mm, parede de 0,5 mm atrás
dos insertos M2,5 (colunas de 4 → 6 mm), telhado do rasgo da USB-C a 45° exatos e um rasgo de ar colado nele.

## Exceções de parede < 2 mm (de propósito)
- Gancho de cima e trava de baixo do clipe de trilho: 1,4 mm (a aba do TS35 tem 1 mm; a trava precisa flexionar).

## Cabos (T169)
13 trechos em `CABOS()`, com os bornes nas posições dos datasheets (DRC TB1 embaixo, TB2 em cima; DDR entrada embaixo e saída
em cima; bobina do relé embaixo; WAGO em cima e embaixo, pela frente): rede (Ø7), +24 V e 0 V da DRC para os bornes, Bat+ e
Bat− até as baterias e a série entre elas, entradas das 2 DDR, bobina do relé, saída de 12 V da torre e o 5 V da DDR até a
USB-C da Pi. Rotas em pistas: cada fio tem o seu nível de z e a sua pista y, e os destinos foram ordenados para nenhuma
horizontal cruzar a descida de outro fio. Diâmetros por fora ESTIMADO (1,5 mm² Ø3; 0,75 mm² Ø2,4; USB-C Ø4).
**Achados:** com todos os fios no mesmo plano, 13 pares se cruzavam; as pontas dos fios afundavam 0,5 mm nos bornes; e o
cabo USB-C entrava na caixa da Pi bem onde ficava o ressalto da tampa (x = 20): os ressaltos foram para x = 30 e 70 e o
rasgo de baixo ficou só para a USB-C (a central não usa HDMI).

## Alarmes e estado do relé: 3 × Finder 38.81 (T170)
**Por que não ligar os contatos direto no GPIO:** os alarmes *AC OK* e *Bat. Low* da DRC-180 são contatos de relé (30 V / 1 A,
DRC-180-SPEC p. 2) e o 38.51 só tem um contato (já usado para cortar os atuadores). Ligar um contato de AgNi direto no
GPIO (pull-up de 3,3 V) passaria microampères, e a Finder especifica carga mínima de **300 mW (5 V / 5 mA)** para esses
contatos (série 38 p. 4): não é confiável. O doc 04 já pedia optoacoplador; a forma de trilho pronta é o **Finder 38.81**.
| Peça | Medidas | Elétrico | Fonte |
|---|---|---|---|
| **3 × Finder 38.81** (relé de estado sólido 6,2 mm), entrada 24 V DC, saída **6 A / 24 V DC** | 6,2 × 87,8 × 72,1 (mesmo contorno do 38.51) | entrada 16,8–30 V, **10,5 mA** (a DRC regulada em 27,3 V e a bateria até ~22 V ficam na faixa); isolamento 2 500 V AC; saída: corrente mínima 1 mA, queda máxima **0,4 V** | série 38 p. 2, 10, 13 |
A saída de 0,1 A / 48 V foi descartada: queda de até 1 V, acima do nível baixo que a Pi lê com segurança (~0,8 V). Com
pull-up de 2,2 kΩ a 3,3 V passam 1,5 mA (≥ 1 mA).
**Ligação:** +24 V (bornes 11 e 12) → pino 1 (3) do TB3 → pino 2 (4) → A1 do 38.81 de *AC OK* (*Bat. Low*): os contatos da
DRC passam os 10,5 mA da entrada; o 3º 38.81 fica em paralelo com a bobina do relé de segurança (ponto de cima, livre, do
borne 6): ligado = atuadores com energia. A2 dos três → bornes de 0 V (13–15). Bornes: 12 → 16. Baterias 40 mm para a
direita (as descidas dos bornes passavam por cima delas).
**Verificação:** os 4 passam (validar_juntas TUDO PRESO, acesso_chave TODOS ALCANÇÁVEIS, imprimibilidade sem suporte,
folga_cabos OK).

## Cabo do GPIO e caixa mais funda (T171)
**Achado:** com o M.2 HAT+, os pinos do GPIO ficam acima dele (a barra empilhável de 16 mm do kit atravessa o HAT+), e o
conector Dupont tem ~14 mm (ESTIMADO): a cavidade de 32 mm deixava ~4 mm acima do HAT+, o conector não cabia. A cavidade foi
para **44 mm** (caixa 91,5 × 49,1 × 81 com a tampa).
**Cabo:** 4 vias (0,25 mm², Ø5 ESTIMADO): os 3 sinais (terminal 13 de cada 38.81) e o comum (terminais 14 em ponte). Sai do
38.81 do meio, avança à frente das voltas de +24 V dos alarmes (y = 84), sobe entre os trilhos, passa à direita da caixa e
entra pela ponta aberta, acima das portas USB/Ethernet e abaixo dos ressaltos da tampa, até a barra de pinos.
Na Pi: GPIO com pull-up de 2,2 kΩ a 3,3 V (1,5 mA ≥ 1 mA mínimo do 38.81; nível baixo ≤ 0,4 V).
**Verificação:** folga_cabos OK, validar_juntas TUDO PRESO (sem cabo dentro de peça), autoteste ok, acesso_chave TODOS
ALCANÇÁVEIS, imprimibilidade sem suporte. Achados no caminho: o cabo subia na mesma faixa da volta do +24 V (y 69,6 → 84) e
dentro da caixa passava 0,7 mm na tampa.

## Sem a Pi: caixa de energia (T186, central dividida)
A Raspberry Pi 5 com o M.2 HAT+ e o SSD foi para a **tela touch** (`../../c9_tela/`), e a DDR-30G-5 que a alimentava saiu.
- **Entra:** **Raspberry Pi Pico W** (51 × 21 × 1, furos Ø 2,1 a 47 × 11,4; datasheet `../datasheets/pico-w-datasheet.pdf`) que lê os
  3 Finder 38.81 (AC OK, bateria baixa, relé cortado) e manda os avisos pela rede Wi-Fi da tela; alimentado pela **Mean Well
  DDR-15G-5** (9–36 V → 5 V 3 A, 84 %, **17,5 × 90 × 54,5**; `../datasheets/ddr-15-spec.pdf`) no trilho de potência, no lugar da
  DDR-30G-5 (35 de largura): o trilho de potência passou a 263,9 de 520 mm.
- **Caixa do Pico (impressa):** 66,5 × 23,1 × 65 (28 621,8 mm³) com tampa 66,5 × 65 × 3 (12 015,5 mm³); o mesmo clipe de trilho
  impresso da V8 (por isso 65 de altura); o Pico preso por 2 M2 na ponta fechada (na ponta do micro-USB a cabeça de um M2
  encostaria no conector, como achado no C4: lá ele só apoia nas colunas); micro-USB e os cabos pela ponta aberta.
- **Cabos:** o 5 V da DDR-15G-5 vai ao VSYS do Pico (par de 0,5 mm²); o cabo de 4 vias dos 38.81 é soldado nos GP2–GP4
  (pull-up de 2,2 kΩ a 3,3 V, como era na Pi). Bornes da DDR-15 na posição da família DDR (ESTIMADO).
- **Verificação:** `validar_juntas.py` TUDO PRESO (32 peças, 18 parafusos; uso: a tampa sai 20 mm e o Pico 15 mm sem os
  parafusos; autoteste ok), `acesso_chave.py` TODOS ALCANÇÁVEIS, `imprimibilidade.py` IMPRIME SEM SUPORTE, `folga_cabos.py`
  FOLGA OK. **Achados:** a coluna do Pico a 0,4 mm da ponta fechada ficava como ilha na impressão (agora desce até a ponta); as
  2 exceções de parede fina do clipe mudaram de lugar com a caixa menor.
- **Falta:** a bateria (o usuário quer manter tudo ligado na falta de luz: dimensionar pelas bombas do aquário) e a régua do
  aquário (2 × Shelly Pro 4PM, caixa de 127/220 V própria).

## Nobreak de lítio (T194)
`c8.scad`: `DRC` = DRS-480-24 (110 × 125,2 × 150,7; bornes na posição dos da DRC, ESTIMADO), `BAT` = Eco-Worthy 24 V 100 Ah
(384 × 194 × 254) no piso à frente da placa, sob o trilho de potência; os trilhos subiram 160 mm (Z_T1 = 360, Z_T2 = 630; a
caixa do Pico vai a 662 de 700). Cabos da bateria de 4 mm² (Ø5, a DRS carrega com até 15,4 A); a faixa de 400 mm do cabo do
GPIO virou Z_T1 + 200. Verificação: TUDO PRESO (31 peças, 18 parafusos), autoteste ok, TODOS ALCANÇÁVEIS, FOLGA OK (as peças
impressas não mudaram). Cópia de antes em `../_antes/c8.antes_T194.scad`.

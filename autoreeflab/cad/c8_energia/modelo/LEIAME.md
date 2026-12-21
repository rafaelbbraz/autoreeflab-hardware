# C8 · Caixa de energia · modelo detalhado

Modelo: `c8.scad` (padrão da torre: LISTA_PECAS, FIXADORES, montada/peca, `PECA="LISTA"` para os verificadores).
Dados das peças compradas e decisões: `../LEIAME.md` e `../datasheets/`.

## O que tem
- Gabinete **Fibox ARCA 806030** (policarbonato, IP66, 800 × 600 × 300) com a placa de montagem dele (730 × 530 × 2) e 2
  trilhos TS35 × 7,5 presos com **M3 e porca autotravante** atrás da chapa; na porta, as luzes de vazamento e de falta de
  luz e a cigarra (`../LEIAME.md`).
- **Trilho de potência** (da esquerda para a direita; posições do `c8.scad`): DRS-480-24 (fonte com nobreak; substituiu a DRC-180B) · DDR-15G-5 (5 V do Pico W; substituiu a DDR-30G-5) · DDR-30G-12 · DDR-15G-24 isolada (só para o 72.01) · relé de nível Finder 72.01 · relé Finder 38.51 · 4 × Finder 38.81 (AC OK, bateria baixa, estado do relé de segurança e vazamento) · 16 bornes WAGO 2002-1201 (até 379,8 mm) · reserva automática: 2º Finder 38.51, porta-fusível WAGO 2006-1681 e Mean Well DRDN40-24 (463,5 de 520 mm no total).
- **Piso:** 1 bateria Eco-Worthy 24 V 100 Ah LiFePO4 (384 × 194 × 254 mm, 20,3 kg; ficha em `../datasheets/`), no lugar das 2 Yuasa NP7-12.
- **Trilho de sinais:** caixa impressa do Raspberry Pi Pico W (66,5 × 23,1 × 65), que lê os 4 Finder 38.81 (AC OK, bateria baixa, relé cortado e vazamento) e o DC OK da fonte reserva, é pareado à conta e manda os avisos pelo Wi-Fi da casa direto ao Core.

## Peças impressas (PETG, Bambu A1)
| Peça | Medidas | Volume | Impressão |
|---|---|---|---|
| `caixa_pico` | 66,5 × 23,1 × 65 | 28 621,8 mm³ | em pé: o clipe de trilho e os rasgos viram prismas verticais, sem suporte |
| `tampa_pico` | 66,5 × 65 × 3 | 12 015,5 mm³ | deitada, face de fora na mesa |

## Exceções de parede < 2 mm (de propósito)
- Gancho de cima e trava de baixo do clipe de trilho: 1,4 mm (a aba do TS35 tem 1 mm; a trava precisa flexionar).

## Alarmes e estado do relé: 3 × Finder 38.81 (T170)
**Por que não ligar os contatos direto no GPIO:** os alarmes *AC OK* e *Battery Low* da DRS-480-24 são contatos de relé (30 Vdc / 1 A,
DRS-480-SPEC p. 2; a DRC-180 de antes tinha os mesmos) e o 38.51 só tem um contato (já usado para cortar os atuadores). Ligar um contato de AgNi direto no
GPIO (pull-up de 3,3 V) passaria microampères, e a Finder especifica carga mínima de **300 mW (5 V / 5 mA)** para esses
contatos (série 38 p. 4): não é confiável. O doc 04 já pedia optoacoplador; a forma de trilho pronta é o **Finder 38.81**.
| Peça | Medidas | Elétrico | Fonte |
|---|---|---|---|
| **3 × Finder 38.81** (relé de estado sólido 6,2 mm), entrada 24 V DC, saída **6 A / 24 V DC** | 6,2 × 87,8 × 72,1 (mesmo contorno do 38.51) | entrada 16,8–30 V, **10,5 mA** (a DRC regulada em 27,3 V e a bateria até ~22 V ficam na faixa); isolamento 2 500 V AC; saída: corrente mínima 1 mA, queda máxima **0,4 V** | série 38 p. 2, 10, 13 |
A saída de 0,1 A / 48 V foi descartada: queda de até 1 V, acima do nível baixo que o Pico lê com segurança (~0,8 V). Com
pull-up de 2,2 kΩ a 3,3 V passam 1,5 mA (≥ 1 mA).
**Ligação:** +24 V (bornes 11 e 12) → pino 1 (3) do TB3 → pino 2 (4) → A1 do 38.81 de *AC OK* (*Bat. Low*): os contatos da
DRC passam os 10,5 mA da entrada; o 3º 38.81 fica em paralelo com a bobina do relé de segurança (ponto de cima, livre, do
borne 6): ligado = atuadores com energia. A2 dos três → bornes de 0 V (13–15). Bornes: 12 → 16. Baterias 40 mm para a
direita (as descidas dos bornes passavam por cima delas).
**Verificação:** os 4 passam (validar_juntas TUDO PRESO, acesso_chave TODOS ALCANÇÁVEIS, imprimibilidade sem suporte,
folga_cabos OK).

## Pico W dos avisos (T186)
- **Peça:** **Raspberry Pi Pico W** (51 × 21 × 1, furos Ø 2,1 a 47 × 11,4; datasheet `../datasheets/pico-w-datasheet.pdf`) que lê os
  3 Finder 38.81 (AC OK, bateria baixa, relé cortado) e manda os avisos pelo Wi-Fi da casa direto ao Core; alimentado pela **Mean Well
  DDR-15G-5** (9–36 V → 5 V 3 A, 84 %, **17,5 × 90 × 54,5**; `../datasheets/ddr-15-spec.pdf`) no trilho de potência.
- **Caixa do Pico (impressa):** 66,5 × 23,1 × 65 (28 621,8 mm³) com tampa 66,5 × 65 × 3 (12 015,5 mm³); o mesmo clipe de trilho
  impresso da V8 (por isso 65 de altura); o Pico preso por 2 M2 na ponta fechada (na ponta do micro-USB a cabeça de um M2
  encostaria no conector, como achado no C4: lá ele só apoia nas colunas); micro-USB e os cabos pela ponta aberta.
- **Cabos:** o 5 V da DDR-15G-5 vai ao VSYS do Pico (par de 0,5 mm²); o cabo de 4 vias dos 38.81 é soldado nos GP2–GP4
  (pull-up de 2,2 kΩ a 3,3 V). Bornes da DDR-15 na posição da família DDR (ESTIMADO).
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
impressas não mudaram).

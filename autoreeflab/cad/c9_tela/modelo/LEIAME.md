# C9 · Tela touch · modelo detalhado (T180, 06/12/2026)

Modelo: `c9.scad` (padrão da torre: LISTA_PECAS, FIXADORES, montada/peça, `PECA="LISTA"` para os verificadores).
Dados das peças compradas: `../LEIAME.md` e `../datasheets/` (desenho do 7" da Touch Display 2).

## O que tem
- **Touch Display 2 de 7"** (120,24 × 189,32 × 14,92) com a **Pi 5** nas 4 colunas de trás (49 × 58; portas USB/Ethernet
  para baixo), espaçadores de 16 do kit, **M.2 HAT+** e SSD 2230; conectores nos pinos 2–6 do GPIO (5 V do conversor e da tela).
- **Caixa impressa** do tamanho da tela (cantos R 8), 51,9 de fundo: **tela + caixa = 55,1 mm** na parede.
  - 4 tubos com os parafusos M2,5 escareados até as abas da tela, a chave entra pela costa;
  - 2 ressaltos com inserto M2 para o **Pololu D36V50F5** (24 → 5 V), ao lado da Pi;
  - embaixo: rasgo das portas (o cabo de rede sai para baixo) e rasgo do cabo de 24 V, os dois abertos até a borda da
    frente (sem ponte na impressão);
  - ventilação: 8 rasgos em cima e 2 embaixo (o ar entra por baixo e sai por cima);
  - 2 **buracos de fechadura** na costa (70 entre eles, a 150 do pé): pendura em 2 parafusos de parede.

## Peça impressa (PETG, Bambu A1)
| Peça | Medidas | Volume | Impressão |
|---|---|---|---|
| `caixa` | 120,2 × 189,3 × 52,9 | 136 065,6 mm³ | **de costas na mesa**: tubos e ressaltos sobem, os rasgos de baixo abrem para a borda de cima |

## Parafusos (6)
| Grupo | Qtd | Onde |
|---|---|---|
| caixa-tela | 4 × inox **M2,5 × 8 escareado** (ESTIMADO: pega de 4 + rosca da aba) | pelos tubos da costa até as abas da tela |
| conversor-caixa | 2 × inox **M2 × 6** cabeça panela | nos insertos M2 dos ressaltos |
| (de fábrica) | Pi, espaçadores e HAT+ com os parafusos do kit nas colunas da tela | — |
| parede | 2 parafusos de cabeça ≤ Ø 8 (bucha da parede) | buracos de fechadura |

## Ordem de montagem (a que o `acesso_chave.py` confere)
1. Conversor na caixa (caixa de costas na bancada): 2 M2.
2. Pi 5 + espaçadores + HAT+ + SSD nas colunas da tela (kit); flat DSI e cabo de energia da tela.
3. Tela de vidro para baixo na bancada, a caixa por cima: 4 M2,5 pelos tubos da costa.
4. Cabo de 24 V pelo rasgo de baixo até o conversor; pendurar na parede pelos buracos de fechadura; cabo de rede.

## Verificação (T180)
- `validar_juntas.py`: 13 peças, 6 parafusos, **TUDO PRESO**, 0 interferência, 0 cabo dentro de peça; uso: a tela com a Pi
  sai 30 mm para a frente sem os 4 M2,5, o conversor sai 12 mm sem os 2 M2; `--autoteste` ok (tirar cada grupo acusa).
- `acesso_chave.py`: **TODOS ALCANÇÁVEIS** (6 com chave reta).
- `imprimibilidade.py`: **IMPRIME SEM SUPORTE**; os 2 insertos M2 em furo em pé.
- `folga_cabos.py`: **FOLGA OK** (3 cabos, todos ≥ 0,5 mm).
**Achados no caminho:** o SSD e os conectores do GPIO estavam na mesma peça (2 corpos: separados); o 24 V e o 5 V passavam
pela placa do conversor e o 5 V afundava no conector do GPIO (caixa 1 mm mais funda, pista dos cabos acima dos conectores);
uma parede de 1,5 mm entre um rasgo de ar e o rasgo do 24 V (rasgo tirado); a peça impressa não passava pelo marco de
orientação (os insertos ficavam "sem orientação").

## ESTIMADO
Degraus atrás da tela fora da chapa; rosca das abas (tratada como inserto de 5,7); altura das portas (16) e dos conectores
do GPIO (16 acima do HAT+); furos do D36V50F5; SSD 2,4; diâmetros dos cabos.

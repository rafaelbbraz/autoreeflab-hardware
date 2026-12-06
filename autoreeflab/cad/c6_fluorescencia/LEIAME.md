# C6 · Fluorescência (rodada C6, 05/12/2026)

> **Rascunho histórico.** O modelo detalhado (nível da torre, 5 minis, referência de rubi, verificadores) está em
> [`modelo/`](modelo/LEIAME.md) (rodada C6b, 05/12/2026). O `mod_c6()` deste arquivo já chama o modelo novo.

Modelo: `fluorescencia.scad` (`MOSTRAR="corte"` corta na altura do feixe). Verificação:
`python3 ../../_controle/verificar_scad.py .`. Imagens: `../../img/c6_fluorescencia.png` e `../../img/c6_fluorescencia_corte.png`.

![corte](../../img/c6_fluorescencia_corte.png)

## Só o que a torre não faz (regra 13)
| Método | Excitação | Emissão | Fonte |
|---|---|---|---|
| **Amônia** por OPA (o-ftaldialdeído) | LED UV ~365 nm | filtro ~420 nm | Holmes et al. 1999 (excitação perto de 350–360, emissão perto de 410–420) |
| **Clorofila a** | LED azul ~436 nm | passa-longa ≥ 650 nm (pico em 680) | Welschmeyer 1994 (436 / 680) |

## Geometria sem peça móvel
A câmara tem uma cruz de 4 furos no plano do feixe, em volta da cubeta:
- os LEDs ficam a 0° e 180°;
- os detectores ficam a 90° e 270°, cada um atrás do seu filtro fixo;
- cada detector está a 90° dos dois LEDs, por isso não vê a luz direta, só a fluorescência;
- liga-se um LED por vez.

A cubeta é de fluxo, enchida pela C2, e tem de ser **de quartzo**, porque o PS absorve no UV. A eletrônica é a mesma
**placa óptica A** da C3 (ADS1220 + OPT101 + driver de LED), na bandeja de baixo.

## Peças impressas (cabem na A1)
| Peça | Medidas | Material |
|---|---|---|
| corpo da câmara | 66 × 66 × 62 | PETG **preto** |
| tampa | 66 × 66 × 10 | PETG preto |
| bandeja da placa | 66 × 66 × 12 | PETG |

## Verificação (05/12)
```
65 pares conferidos · tudo ok
```

**O que ela achou:**
- a aba de 5,8 mm dos LEDs não tinha rebaixo;
- o detector invadia o filtro. Agora o filtro fica no fundo do bolso e o OPT101 atrás dele.

## ESTIMADO
- Filtros redondos de Ø12,5 × 2 mm (tamanho comum; conferir os comprados).
- O comprimento de onda exato de cada LED e de cada filtro: a validação com padrão de amônia e de clorofila decide.
- A placa de 50 × 40.

## Limites (doc 08)
- A clorofila in vivo é **relativa**: o valor absoluto pede extração com acetona.
- A **fluorometria PAM** é outro instrumento e não está aqui.
- **C10, a fluídica própria** (regra 15: cada equipamento com a sua fluídica; a C2 de seringas foi arquivada).
  - **Painel:** `painel_minis()`, PETG preto, 116 × 101 × 85, cabe na A1.
  - **Minis:** 3 mini DC M20 (as mesmas das torres, `mini8()` de `../../../monitor-diy/modulo_bombas.scad`), a 40 mm
    uma da outra. De baixo para cima: **descarte** (puxa da cubeta), **amostra** (puxa do copo da coleta) e **OPA**
    (puxa do frasco âmbar de 30 mL na frente).
  - **Mistura:** o OPA entra na linha da amostra por um T logo antes do bico de entrada e reage na cubeta, no escuro,
    pelo tempo do método [Holmes 1999] (o protocolo espera antes de ler).
  - **Eletrônica:** atrás do painel ficam o Pico W (51 × 21, datasheet) e 2 módulos DRV8833 (ESTIMADO 18,5 × 16; no
    modelo, 1 desenhado).
  - **Mangueiras:** cada uma no seu nível (104/112/120/128 mm). O verificador passa e a folga mínima de 0,5 mm foi
    conferida engordando as mangueiras em 1 mm.
  - **ESTIMADO:** a divisão cabeça/motor da mini (12 + 19,8; medir quando chegar).

## Fontes
- R. M. Holmes et al., Can. J. Fish. Aquat. Sci. 56:1801 (1999), https://doi.org/10.1139/f99-128
- N. A. Welschmeyer, Limnol. Oceanogr. 39:1985 (1994), https://doi.org/10.4319/lo.1994.39.8.1985

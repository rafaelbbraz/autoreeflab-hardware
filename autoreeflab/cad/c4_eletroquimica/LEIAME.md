# C4 · Eletroquímica (rodada C4, 05/12/2026)

> **C4b (05/12/2026): o modelo para imprimir está em [`modelo/`](modelo/LEIAME.md)** (`modelo/c4.scad`, no nível da torre,
> com 5 verificadores). O `eletroquimica.scad` abaixo é o rascunho de blocos, mantido como histórico; o `mod_c4()` dele
> já chama o modelo novo, então a cena C9 usa o novo.

Modelo: `eletroquimica.scad`. Verificação: `python3 ../../_controle/verificar_scad.py .`. Imagem:
`../../img/c4_eletroquimica.png`.

![C4](../../img/c4_eletroquimica.png)

## Só o que falta (regra 13)
A torre **já** tem sondas de pH e EC na célula dela, e é dali que vem o pH da titulação do KH. A C4 só acrescenta:

| Parte | Para quê | Onde |
|---|---|---|
| **Suporte de sondas no sump** | pH do aquário na escala total, ORP e temperatura, sempre submersos | pendurado no vidro do sump, por dentro |
| **Estação de calibração** | 3 copos: Tris em água do mar sintética, 2º tampão e RO/DI (doc 08: o pH do mar se calibra com Tris) | bancada |
| **Célula de 3 eletrodos** | trabalho, referência e auxiliar, para o potenciostato Rodeostat (doc 07, permissivo) | bancada |

**Eletrônica sem controlador novo:** o EZO-pH e o EZO-ORP, cada um no seu carrier isolado ISCCB-2 (catálogo B7), vão
**dentro da caixa da coleta (C1)**. Ela já fica ao lado do sump, com o ESP32-S3 e o RS-485, e o cabo BNC da sonda até
ela tem ~1 m.

## Peças impressas (cabem na A1)
| Peça | Medidas | Material |
|---|---|---|
| suporte do sump | 126 × 70 × 50 | PETG; trava no vidro com parafuso de **nylon** |
| estação de calibração | 208 × 76 × 30 | PETG, com janela de etiqueta em cada copo |
| tampa da célula | 60 × 60 × 13 | PETG; furos Ø12 (referência), 2 × Ø6 (trabalho, auxiliar) e Ø4 (amostra/gás) |
| base da célula | 68 × 68 × 6 | PETG |

## Verificação (05/12)
```
36 pares conferidos · tudo ok
sondas submersas: pH 51 mm · ORP 51 mm · temperatura 46 mm
```

**O que a verificação achou:** no primeiro desenho a ponta da sonda de temperatura ficava acima da água. Agora a altura
de cada sonda é conferida contra o nível (`agua_ok()`).

## ESTIMADO
- **Vidro do sump** de 10 mm e **nível da água** 140 mm abaixo da borda (`VIDRO`, `ALT_AGUA`). Medir o sump real; é a
  mesma pergunta das medidas da sala.
- **Sondas:** corpo de Ø12 × 120 (padrão comum de eletrodo de laboratório; conferir a escolhida).
- **Temperatura:** DS18B20 de Ø6 em inox. **No aquário, só se o inox for 316** (regra de materiais); a alternativa é
  uma capa de PP/epóxi.
- **Copos:** béquer de PP de 100 mL (Ø52 × 70). Os eletrodos da célula dependem do kit do potenciostato.

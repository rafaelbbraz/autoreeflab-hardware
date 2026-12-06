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

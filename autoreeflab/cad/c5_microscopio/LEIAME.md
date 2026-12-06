# C5 · Microscopia (rodada C5, 05/12/2026)

Modelo: `microscopio.scad` (`MOSTRAR="com_capa"` mostra a capa). Verificação:
`python3 ../../_controle/verificar_scad.py .`. Imagens: `../../img/c5_microscopio.png` e `../../img/c5_microscopio_capa.png`.

![C5](../../img/c5_microscopio.png)

## Base: OpenFlexure Microscope (CERN-OHL-S-2.0 · servidor GPL-3.0)
- **Origem:** projeto em `../../_referencias/openflexure/` (clone raso de 05/12/2026). As três peças principais foram
  geradas **pelos arquivos OpenSCAD do próprio projeto, sem mudança**, em `of_stl/`:
  - `main_body.stl` (corpo com a mesa XY por flexão);
  - `stand.stl` (suporte);
  - `optics_rms.stl` (módulo óptico RMS, `CAMERA="picamera_2"`, `OPTICS="rms_f50d13"`, os padrões do projeto).
- **Montagem pelos parâmetros do projeto:**
  - o corpo afunda `microscope_depth()` = 3 mm no suporte de 78, então a base do corpo fica a 75;
  - o módulo óptico fica no quadro do corpo: topo a 30 + parfocal 45 = `sample_z` 75;
  - corpo × suporte e corpo × óptica: interseção zero.
- **Por que não a cena pronta deles:** o `complete_microscope_rms.scad` deu erro de sintaxe nesta versão do OpenSCAD, e
  os STL de parafusos e placas estão em Git LFS, que não foi baixado. Para gerar o corpo, rodei o
  `librender/rendered_main_body.scad`, que a própria cena pede. Isso deixou um STL de cache dentro de `_referencias`. Ele
  é gerado; o fonte deles não foi mudado.
- **Câmera:** a versão RMS usa a **Raspberry Pi Camera v2**. O catálogo B7 dizia HQ Camera e foi corrigido (o orçamento
  da fase 4 caiu para R$ 2.720–5.550).

## O que o AutoReefLab acrescenta
| Peça | Para quê | Medidas | Material |
|---|---|---|---|
| **adaptador da câmara de contagem** | o palco do OpenFlexure foi feito para lâmina de 76 × 26; a câmara Sedgewick-Rafter é maior. O adaptador assenta no palco, tem bolso da câmara e janela para a luz | 88 × 52 × 5 | PETG |
| **capa de luz e pó** (2 metades) | escurece e protege entre as varreduras | 212 × 195 × 102 cada | PETG preto |
| base antivibração | placa de 300 × 250 em 4 pés de elastômero, separando da bancada (doc 03: 3,6 m da bomba mais perto) | | compra |

**Altura do palco:** achada por varredura contra o STL real. Em 150 o adaptador invade o palco; em **151** assenta.

## Verificação (05/12)
```
adaptador     88.0 ×  52.0 ×   5.0 mm  cabe na A1
meia_capa    212.4 × 194.8 × 102.4 mm  cabe na A1
15 pares conferidos · tudo ok
```

## Limites e o que falta
- **Câmara de contagem × foco:**
  - A Sedgewick-Rafter guarda 1 mL num campo de 50 × 20 × 1 mm (padrão do método). O fundo do campo fica alguns mm
    acima do plano de uma lâmina, e o OpenFlexure foi feito para lâmina.
  - **Conferir o curso de foco no protótipo.** A alternativa é uma câmara mais fina (Palmer-Maloney, 0,4 mm) ou baixar o
    bolso do adaptador.
  - As medidas externas da SR (76 × 40 × 6) são ESTIMADAS.
- **Ainda não montados no modelo:**
  - a **iluminação** (condensador com LED, que o OpenFlexure tem);
  - os **motores** 28BYJ-48 e a gaveta da eletrônica.

  Ficam para a cena do laboratório montado (C9), com as peças do próprio projeto.
- **Classificação só morfológica** (doc 08): gênero pela forma; espécie pede especialista ou DNA.

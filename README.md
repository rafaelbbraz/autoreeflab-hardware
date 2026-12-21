# AutoReefLab · hardware

Laboratório autônomo e aberto para aquários de recife. Este repositório tem o **hardware**: modelos paramétricos, peças
prontas para imprimir, projetos do SolidCraft e o firmware dos instrumentos.

Site com a explicação de cada instrumento (modelo 3D, vista explodida, circuito, montagem, lista de compras e folha técnica):
https://ddpp5w7a9pa7e.cloudfront.net

## Instrumentos

| Pasta | Instrumento | O que mede |
|---|---|---|
| `monitor-diy/torre_dupla/` | Torre dupla (modelo D6) | titulação (alcalinidade, cálcio, magnésio) e cor dos kits (fosfato, nitrato, silício, potássio, iodo); salinidade. **30 minis** em 8 cassetes e 20 gavetas; HCl e Tris em frascos externos de 1 L e o **frasco padrão** (ARL-P1, 500 mL, canal 30) para a torre refazer sozinha as curvas de cor a cada lote novo (suporte em `stl_D/suporte_frascos_padrao.stl`, desenho em `img/d6_padrao.svg`) |
| `autoreeflab/cad/c4_eletroquimica/` | Sondas no sump | pH, ORP e temperatura |
| `autoreeflab/cad/c6_fluorescencia/` | Fluorímetro | amônia (OPA) e clorofila |
| `autoreeflab/cad/c5_microscopio/` | Microscopia de fluxo | plâncton e microalgas (OpenFlexure + lâmina de fluxo) |
| `autoreeflab/cad/c7_cameras/` | Câmeras | fotos dos corais sempre com a mesma luz e o mesmo cartão de cor |
| `autoreeflab/cad/c8_energia/` | Caixa de energia | nobreak de 24 V (DRS-480-24) com bateria LiFePO4 de 100 Ah, fonte reserva, relé de segurança por fio, laço de vazamento e o Pico W dos avisos; modelo em `modelo/c8.scad` |
| `autoreeflab/software/firmware/` | Firmware 0.5.0 | MicroPython dos instrumentos (Raspberry Pi Pico W). Torre, sondas, fluorímetro e caixa de energia são **standalone**: portal de configuração próprio (rede `AutoReefLab-XXXX`), protocolos executados no próprio aparelho, diário na flash e envio direto à nuvem por **HTTPS com o certificado verificado** (`ca.der`: ISRG Root X1 + Amazon Root CA 1; falha fechado) |

Cada pasta de instrumento tem um `LEIAME.md` com as peças, os parafusos, a ordem de montagem, a lista de compras e o que foi
conferido. As pastas mantêm os mesmos caminhos relativos do projeto original, então os `.scad` abrem direto.

## Como usar

- **Modelos:** OpenSCAD 2025 ou mais novo, com `--backend=Manifold`. Torre: abrir `monitor-diy/ver_3d_D.scad`; instrumentos:
  o `cN.scad` da pasta `modelo/`.
- **Peças para imprimir:** `stl_D/` (torre) e `stl/` (instrumentos), já na orientação de impressão, para PETG numa Bambu Lab A1
  (mesa de 256 mm), sem suporte salvo onde o LEIAME indica. A torre se regera com `monitor-diy/torre_dupla/modelo/exportar.sh`.
- **SolidCraft:** `solidcraft*/` têm as peças refeitas como modelos paramétricos (`.sc`), com `.step` para qualquer CAD.
  Os `.sc` maiores que 3 MB estão no pacote de download do site.
- **Verificadores da torre** (Python com numpy e manifold3d): `validar_juntas.py` (peças presas, interferência, parafusos,
  mangueiras, giro), `acesso_chave.py` (a chave alcança cada parafuso) e `imprimibilidade.py` (imprime sem suporte).
- **Firmware:** ver `autoreeflab/software/firmware/README.md`. `pc.py` roda a torre inteira no PC (CPython, HAL falsa).
  Os testes (`pytest`) conferem cada mensagem e evento com o contrato 2.1 (`autoreeflab/software/contract/`, schemas,
  mapas da torre e do fluorímetro e `validate.py`), que não está neste repositório; sem ele os testes não rodam daqui.

## Licenças

- **Hardware** (modelos, STL, STEP, projetos do SolidCraft, desenhos): **CERN-OHL-S-2.0**, ver `LICENSE-CERN-OHL-S-2.0.txt`.
- **Firmware** (`autoreeflab/software/firmware/`): **GPL-3.0**, ver o `LICENSE` da pasta.
- **OpenFlexure:** as peças da microscopia em `autoreeflab/cad/c5_microscopio/modelo/of_montado/` foram geradas, sem mudança,
  a partir do OpenFlexure Microscope v7 (https://gitlab.com/openflexure/openflexure-microscope, CERN-OHL-S-2.0). Para regerá-las,
  clone esse repositório em `autoreeflab/_referencias/openflexure/` e rode `gerar_of.sh`.

Os números marcados como **ESTIMADO** nos LEIAME ainda precisam ser medidos na peça comprada antes de imprimir.

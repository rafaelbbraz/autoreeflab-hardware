# C5 · Microscopia de fluxo automática · modelo detalhado (rodada C5b, 05/12/2026)

Modelo: `c5.scad`. Ele substitui o rascunho `../microscopio.scad`, que continua lá. O `mod_c5()` do rascunho agora chama
`c5_modelo()` daqui, então a cena C9 já usa este modelo. A bancada fica em z = 0 e o eixo óptico em x = y = 0, como no
rascunho.

Sistema de coordenadas: o do OpenFlexure, subido 4 mm (a base). x para a direita (lado da gaveta do Pi), y para trás
(motores e caixa das minis), z para cima.

Vistas: `-D vista="explodida"`; `-D vista="corte"` (corte em y = 0, pelo eixo óptico; renderizar com
`--backend=Manifold --render`).

![montado](../../../img/c5_modelo.png)
![explodido](../../../img/c5_modelo_explodido.png)
![corte pelo eixo óptico](../../../img/c5_modelo_corte.png)

## O que é (decisão do usuário, V6)
Microscopia de **fluxo**, 100 % automática:
1. A mini da **amostra** puxa água do sump (PTFE 1/16") e enche a célula de fluxo pelo coletor.
2. A mini **para**. A peristáltica fecha a mangueira, então o fluxo para na hora.
3. O OpenFlexure **foca sozinho** (autofoco do software dele) e fotografa campos ao longo do canal.
4. Volume de cada campo = área do campo × altura do canal (conhecida) → **células/mL**. A IA roda no Core, na nuvem.
5. O **RO** lava a célula; a mini do **descarte** puxa tudo para a bombona. Nada volta ao sump.

Saíram a câmara de Utermöhl e a Sedgewick-Rafter do rascunho (e o adaptador e a capa dele).

### Óptica
| Item | Valor | De onde vem |
|---|---|---|
| Objetiva | RMS **plano 20×/0,40**, 160 mm, parfocal 45 | O OF pede plano, parfocal 45 e ≥ 20× (com menos a iluminação não enche o campo) |
| Lente de tubo | acromática f 50 Ø12,7 (Thorlabs AC127-050-A ou equivalente) | lista do OF (`rms_f50d13`) |
| Câmera | Raspberry Pi Camera v2 (IMX219, área ativa 3,68 × 2,76 mm) | lista do OF |
| Aumento no sensor | 20 × 50/160 = 6,25 | |
| **Campo na amostra** | **0,589 × 0,442 mm** | |
| Canal (µ-Slide I **0.2** Luer) | 50 × 5,0 × **0,2 mm** (50 µL) | manual ibidi |
| **Volume por campo** | 0,589 × 0,442 × 0,2 = **52 nL** | |
| Foco | fundo da lâmina = sample_z do OF; o meio do canal fica 0,28 mm acima (curso do foco do OF: ±2,05) | parâmetros do OF |

O canal escolhido é o de 0,2 mm (e não o de 0,4): a 20× a profundidade de campo é de poucos µm, então o autofoco faz
pilha em z. Quanto mais raso o canal, menos fatias por campo.

## O que vem do OpenFlexure (sem mudar nada no projeto dele)
OpenFlexure Microscope v7, versão **RMS motorizada** (CERN-OHL-S-2.0), clone raso em `../../../_referencias/openflexure/`.

- **Para imprimir:** `../of_stl/` tem as peças na orientação de impressão. Foram geradas pelos `.scad` oficiais, com os
  parâmetros do `build.py` deles:
  - `main_body`, `stand`, `optics_rms` (rodada C5);
  - `condenser`, `condenser_lid`, `condenser_board_spacer`, `illumination_dovetail`, `illumination_thumbscrew`;
  - `feet`, `small_gears`, `large_gears` (`RATIO=1`);
  - `electronics_drawer-pi4_sanga_stack_11mm` (Pi 4 + Sangaboard v0.5 com barra de 11 mm, a do fornecedor que eles indicam).
- **Montado:** `of_montado/` tem os grupos já no lugar: suporte, corpo + óptica, iluminação, motores, atuadores, gaveta.
  - Saem do `of_montado/gerar_of.scad` (rodar `./gerar_of.sh`), que chama os módulos de montagem do próprio OF
    (`rendering/`).
  - A cena `complete_microscope_rms.scad` deles não abre nesta versão do OpenSCAD: erro de sintaxe na linha 68 de
    `mount_illumination.scad`. O gerador chama os mesmos módulos que ela chama, menos esse arquivo.
  - Os STL de parafusos, porcas e da Sangaboard deles estão em Git LFS (não baixados) e saem vazios.
- **Medidas tiradas do OF** (echo do `gerar_of.scad` e STL):

  | Medida | Valor | Origem |
  |---|---|---|
  | Topo da mesa XY | z 150 | sample_z 75 + corpo a 75 no suporte; conferido no STL |
  | Mesa | 51 × 51, furo Ø40 | STL |
  | 4 alojamentos de porca M3 da mesa | (±17,32, ±17,32); vão da porca z 141–145 | `xy_stage_with_nut_traps`; sondado no STL |
  | Lente do condensador | z 157,5 | condenser_z 110 + 75 − 27,5 |
  | LED | ~z 187 | topo do condensador + difusor + espaçador |
  | Ombro da objetiva | z 105 | parfocal 45 → foco em 150 |
  | Sensor | z 59,55 | `rms_camera_sensor_z` |
  | Curso do foco | ±2,05 | `z_actuator_travel` |
  | Curso do atuador XY | 3,6 | `xy_actuator_travel` |

- **Material:** as peças do OF seguem o manual dele: **PLA**, por causa das flexões; é o material que o projeto testou.
  São da cor osso da paleta. A gaveta e o resto podem ir em PETG, mas o corpo fica em PLA.

## O que o AutoReefLab acrescenta
### Peças impressas (PETG osso, todas na A1, nenhuma precisa de suporte)
| Peça | Qtd | Na mesa (mm) | ~g | Como imprime | O que faz |
|---|---|---|---|---|---|
| `base` | 1 | 228 × 234 × 14 | 165 | deitada | Bandeja de gota com borda de 10, anel do frasco de RO, escareados por baixo. Na saída da gaveta do Pi (lado +x) a borda baixa para 1,5 (a gaveta passa a 2 mm da base) |
| `trava_fd`, `trava_ef` | 1 + 1 | ~24 × 22 × 62 / 21 × 30 × 62 | 13 + 13 | em pé | Travas **de quina** do suporte do OF: abraçam as 2 faces da quina, e é isso que o impede de girar. A língua de cima assenta no chanfro do suporte, e ele não sobe |
| `trava_et`, `trava_t` | 1 + 1 | ~22 × 22 × 62 / 16 × 20 × 62 | 10 + 10 | em pé, brim de 5 mm | Travas de face (lado de trás-esquerdo e de trás) |
| `berco` | 1 | 92 × 48 × 10 | 11 | de cabeça para baixo | Placa de 2,5 com bolso vazado da lâmina, presa por 4 M3 nas **porcas que a mesa do OF já tem**. Saias de 8 mm nas pontas (onde não há corpo do OF embaixo) levam os insertos dos grampos |
| `grampo` | 2 | 14 × 44 × 3 | 1 | deitado | Aperta a ponta da lâmina, depois do ressalto Luer |
| `caixa` | 1 | 184 × 114 × 48 | 142 | frente na mesa | Painel das 3 minis (berço de 2 mm + abraçadeira, como a torre e a C6) e caixa fechada da placa de potência; 2 prensa-cabos M12 |
| `tampa_caixa` | 1 | 184 × 114 × 3 | 44 | deitada | Fecha a caixa por trás (5 M3 escareados) |
| `presilha_te` | 1 | 32 × 20 × 12 | 4 | frente na mesa | Prende o tê; o RO e a amostra entram pelos lados, o coletor sai por cima |

11 peças, ~414 g de PETG. A maior é a base (234 mm). O suporte do OF **não é furado**: fica preso pelas travas.

### Peças compradas
| Peça | Medidas | Fonte |
|---|---|---|
| **Célula de fluxo ibidi µ-Slide I 0.2 Luer** (#80166, ibiTreat) | 25,5 × 75,5 (ISO 8037/1); canal 50 × 5,0 × 0,2 (50 µL); centro do canal a 37,75 da ponta e 12,75 da borda; Luer fêmea nas 2 pontas do canal, a 50,00 uma da outra; fundo ibidi Polymer Coverslip nº 1,5 (180 µm, n 1,52) | [manual IN_801XX_I_luer v6.3, p. 1–2](https://ibidi.com/img/cms/downloads/in/IN_801XX_I_luer.pdf) |
| Conector Luer macho com trava → barb 1/16" | Nordson MTLL210-1, nylon branco | [Nordson](https://fluid-components.nordsonmedical.com/shop/fluid-components/Luer%20Fitting/MTLL210-1) (página da família; sem desenho baixado) |
| Tê barbado 1/16" | Nordson T210-1, nylon; barb "210": OD 2,39 | [barb-styles.pdf](https://fluid-components.nordsonmedical.com/files/fluid-components-nordsonmedical-com/Technical%20Information/Barb%20Information/barb-styles.pdf) (o mesmo da C6) |
| Objetiva RMS plano 20×/0,40, 160/0,17, parfocal 45 | especificação do OF | [microscope-objective.md](../../../_referencias/openflexure/docs/parts/optics/microscope-objective.md) |
| Lente de tubo f 50 Ø12,7 | Thorlabs AC127-050-A | [Thorlabs](https://www.thorlabs.com/thorproduct.cfm?partnumber=AC127-050-A) |
| Lente do condensador PMMA Ø13 f ~5 | lista do OF | [condenser_lens.md](../../../_referencias/openflexure/docs/parts/optics/condenser_lens.md) |
| Placa de iluminação do OF (LED) | Taulab, OFMv7 Illumination Kit | [illumination_pcb.md](../../../_referencias/openflexure/docs/parts/electronics/illumination_pcb.md) |
| Câmera Raspberry Pi v2.1 (IMX219) | área ativa 3,68 × 2,76 mm | [Raspberry Pi: camera](https://www.raspberrypi.com/documentation/accessories/camera.html) |
| Raspberry Pi 4B | 85 × 56 (modelo do OF) | [desenho mecânico](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf) |
| Sangaboard v0.5 (RP2040, HAT do Pi; 3 motores de passo + LED) | barra empilhável de 11 mm | [sangaboard.md](../../../_referencias/openflexure/docs/parts/electronics/sangaboard.md), [Taulab](https://taulab.eu/openflexure/5-sangaboard-v5.html) |
| 3 × motor de passo 28BYJ-48 5 V | modelo do OF (`motor28BYJ48`) | [datasheet 28BYJ-48](https://www.raspberrypi-spy.co.uk/wp-content/uploads/2012/07/Stepper-Motor-28BJY-48-Datasheet.pdf) |
| 3 × mini DC peristáltica | `mini8()` de `monitor-diy/` (a mesma das torres e da C6), 3–3,7 V, 30–38 mA | `modulo_bombas.scad` r17 |
| Frasco âmbar Boston 60 mL (RO) | Ø42 × 95 | `monitor-diy/frascos.scad` |
| 2 × Pololu DRV8833 #2130 | 12,7 × 20,3 × 1,57, VM 2,7–10,8 V | [desenho](https://www.pololu.com/file/0J1615/drv8833-dual-motor-driver-carrier-dimensions.pdf), [specs](https://www.pololu.com/product/2130/specs) |
| Pololu D24V5F3 #2842 (24 → 3,3 V, 0,5 A: VM das minis) | 10,2 × 12,7 × 1,8 | [desenho](https://www.pololu.com/file/0J1498/d24v5fx-step-down-voltage-regulator-dimensions.pdf) |
| **Pololu D24V50F5 #2851 (24 → 5 V, 5 A: Pi + Sangaboard + motores + LED)** | 17,8 × 20,3 × 8,9 (0,7 × 0,8 × 0,35"), entrada 6–38 V | [specs](https://www.pololu.com/product/2851/specs) |
| 2 × Lapp SKINTOP ST-M M12 × 1,5 + contraporca | aperta 3,5–7, chave 15, comprimento 30, rosca 8 | [Lapp PDF](https://products.lappgroup.com/artno=53111000PDF) |

## Eletrônica e por que assim
- **Controlador = o Raspberry Pi 4 do próprio OpenFlexure.** Não há Pico W. Motivos:
  - o Pi já está lá: ele roda a câmera e o servidor do OF;
  - a sequência inteira (bomba → para → foca → fotografa → próxima bomba) roda numa máquina só, sem sincronizar 2
    controladores pela rede;
  - um nó de rede e um firmware a menos.
- **Sangaboard v0.5** (HAT do Pi, a placa oficial do OF) move os 3 motores de passo e acende o LED. A barra de 40 pinos dela
  é empilhável: os GPIO do Pi continuam disponíveis em cima dela.
  - O manual dela proíbe GPIO14/15 (serial com a Sangaboard) e GPIO23–25 (atualização de firmware).
  - Os 2 DRV8833 usam 6 GPIO livres (sugestão: GPIO12, 13, 18, 19 com PWM de hardware, mais 2 comuns).
- **Minis:** 2 DRV8833 dão 4 canais para as 3 minis (1 de reserva). VM = 3,3 V do D24V5F3, como na C6.
- **Alimentação:** 24 V do trilho de atuadores entram pelo prensa-cabo de baixo.
  - **D24V50F5** (5 V, 5 A) alimenta o Pi, a Sangaboard, os motores e o LED. O manual do OF pede fonte de ≥ 3 A. O
    **D24V10F5 do padrão (1 A) não aguenta o Pi 4**, por isso o de 5 A.
  - Os 5 V entram pelo **conector de 40 pinos** (pinos 2/4 = 5 V, 6 = GND), no mesmo cabo dos sinais. Esse cabo sai
    pelo prensa-cabo de cima e entra na gaveta pela abertura das portas USB do Pi.
  - Alimentar o Pi pelos pinos de 5 V pula o fusível da entrada USB-C: o regulador da Pololu tem proteção de corrente e
    de temperatura.

## Materiais (regra do recife)
- **Tocam a água** (só amostra, RO e descarte; **nada volta ao sump**):
  - PTFE da amostra;
  - silicone 1,6 × 3,2;
  - mangueira da mini;
  - tê e conectores Luer de **nylon**;
  - célula ibidi (polímero + fundo de polímero, sem metal);
  - frasco de vidro.
- **Metal:** parafusos inox **A4 (316)**, porcas M3 inox A4 nos alojamentos da mesa do OF e insertos de latão. Nada
  disso fica no caminho da água:
  - **Tampinha de silicone** nas cabeças perto da célula: 4 do berço + 4 dos grampos.
  - Também nas 2 da presilha do tê, na frente do painel, onde pode pingar.
  - Os outros parafusos ficam por baixo da base ou dentro da caixa.
- **Prensa-cabos:** vedam os 2 cabos na caixa. Os fios das minis passam pelos passa-fios do painel, como na C6.
- **Gota:** a base é uma bandeja com borda de 10. No trecho da saída da gaveta, a borda é de 1,5. O volume de água no
  módulo é pequeno: célula de 50 µL, mangueiras de poucos mL e o frasco de RO de 60 mL.

## ESTIMADO (sem cota na fonte; o código marca cada um)
- **µ-Slide I Luer:**
  - **espessura da placa: 2,5** (o manual não traz a altura);
  - **ressalto Luer: Ø7,5 × 6,5**.

  Antes de imprimir o berço, conferir na lâmina comprada e ajustar `H_LAM` e `LUER_F`. O bolso do berço e as saias
  acompanham. O grampo fica a 2,25 mm do ressalto e a 0,75 mm do colar do Luer (Ø10,5, também ESTIMADO).
- **Conector Luer MTLL210-1:** colar Ø10,5 × 6, corpo sextavado Ø7 × 4, barb de 7. O desenho não baixou.
- **Tê T210-1:** corpo 5. **União mini → silicone:** Ø4 × 8, como a torre. **Mini DC:** divisão cabeça/motor, como na C6.
- **Placa perfurada:** 60 × 36, furos a 55 × 30, cortada de placa padrão. Os DRV8833 e os reguladores não têm furo e
  vão soldados por barra de pino.
- **Cabos:**
  - 24 V Ø5;
  - cabo da gaveta Ø6,5 (2 × 0,5 mm² + 8 × 26 AWG);
  - o caminho dentro da gaveta, até a barra da Sangaboard, não foi modelado.
- **LED do OF:** z ~187, pela pilha do condensador (topo + difusor 0,5 + espaçador 1,5).
- **Prensa-cabo:** altura da contraporca.

## Ordem de montagem (a mesma do `acesso_chave.py`)
0. **Imprimir e montar o OpenFlexure pelo manual dele:**
   - corpo, atuadores, óptica com a objetiva 20×, iluminação, motores;
   - Pi + Sangaboard na gaveta;
   - **não** pôr as presilhas de lâmina dele. As 4 porcas M3 da mesa (os alojamentos das presilhas) vão no lugar e
     recebem o berço.

   **Insertos de latão** com ferro de solda:
   - 2 por trava (8);
   - 4 no berço;
   - na caixa: 4 ressaltos da base, 5 colunas da tampa, 4 colunas da placa e 2 ressaltos da presilha.
1. **Bancada, caixa de frente para baixo:**
   - 2 prensa-cabos com contraporca;
   - placa perfurada (2 DRV8833 + D24V5F3 + D24V50F5): 4 × M3 × 6.
2. **Bancada:**
   - minis nos berços, cada uma com abraçadeira de nylon de 2,5 pelos 2 rasgos, fechada atrás da parede;
   - presilha do tê com o tê: 2 × M3 × 20;
   - mangueiras do RO e da amostra nos barbs.
3. **Na base:**
   - OpenFlexure no lugar;
   - 4 travas: 8 × M3 × 8 escareados por baixo;
   - caixa: 4 × M3 × 8 escareados por baixo.
4. **Na mesa XY:**
   - berço: 4 × M3 × 10 nas porcas da mesa;
   - lâmina no bolso, com os 2 conectores Luer;
   - 2 grampos: 4 × M3 × 8;
   - tampinhas de silicone nas 8 cabeças;
   - coletor no Luer de entrada (−x) e descarte no de saída (+x).
5. **Frasco de RO** no anel. Cabo da gaveta até a barra de 40 pinos da Sangaboard. Tampa de trás: 5 × M3 × 8
   escareados.

**Trocar a lâmina:**
1. Soltar os 2 Luer e os 4 parafusos dos grampos.
2. Subir o condensador no rabo de andorinha do OF (parafuso de aperto dele).
3. A lâmina sai por cima. O `validar_juntas.py` confere esse caminho.

## Verificação (05/12/2026, do zero, `--sem-cache`)
- **Venv:** `../../../../monitor-diy/torre_tc/.venv/bin/python`.
- **OpenSCAD:** 2026.10.11, `--backend=Manifold --render`.
- **Os 5 verificadores** foram copiados da C6 (que veio da C4 e da torre) e adaptados; cada um explica no cabeçalho o que
  mudou. Os originais não foram mexidos.
- **`optica.py`** é novo para a microscopia (a ideia é a do da C6).

```
./exportar.sh                 → RESULTADO: TODAS NA A1  (11 peças · ~414 g de PETG · maior: base (234 mm);
                                as 12 peças impressas do OF em ../of_stl também cabem: maior o stand, 171 × 134 × 78)
validar_juntas.py --sem-cache → RESULTADO: TUDO PRESO
                                erros 0 · pedaços 0 · furo fechado 0 · interferência 0 · parafusos com problema 0 ·
                                soltos 0 · movimento de projeto impedido 0 · uso 0 · mangueira/cabo dentro de peça 0
validar_juntas.py --autoteste → AUTOTESTE: ok (sem cada um dos 10 grupos de parafusos, ele acusa peça solta)
acesso_chave.py               → RESULTADO: TODOS ALCANÇÁVEIS (31 parafusos: 31 com chave reta)
imprimibilidade.py            → RESULTADO: IMPRIME SEM SUPORTE (2 avisos: trava_et e trava_t com pouca área na mesa
                                para 62 de altura → brim de 5 mm); insertos: 23 em pé, 4 deitados (caixa, aviso)
folga_cabos.py                → RESULTADO: FOLGA OK (11 linhas; menor folga 2,80 mm: as 2 linhas do descarte, na descida
                                atrás do motor do OF)
optica.py                     → RESULTADO: ÓPTICA OK
                                LED, lente do condensador, canal e sensor a 0,00 mm do eixo; lâmina e berço centrados;
                                foco: o meio do canal fica 0,28 mm acima do plano focal (curso ±2,05);
                                campo 0,589 × 0,442 dentro do canal 50 × 5; 30/30 raios livres;
                                controles negativos: bloco no eixo (13 raios bloqueados), canal deslocado 5 mm,
                                lâmina fora do bolso (+2,78 mm de foco): os 3 acusaram
```

### Movimentos livres de projeto
- **Frasco:** sai por cima e gira.

**Uso conferido:**
- o frasco sai 130 mm por cima;
- a tampa da caixa sai 30 mm para trás sem os parafusos;
- a lâmina sai 40 mm por cima sem os grampos (com o condensador do OF levantado);
- a gaveta do Pi sai 100 mm em +x sem bater em peça do AutoReefLab.

### O que a verificação achou e foi corrigido nesta rodada
- **Suporte do OF:** subia e girava.
  - A folga das travas caiu de 0,3 para 0,15.
  - 2 travas passaram para as quinas, abraçando 2 faces.
  - As travas viraram a casca de 2 metades, cada uma alinhada com a sua face, sem aresta viva fina no recorte.
- **Placa perfurada:** batia no fio das minis, que sai do passa-fio até y 128. As colunas subiram de 8 para 12.
- **Base:** a gaveta do Pi batia na borda ao sair. A borda baixou para 1,5 nesse trecho.
- **Tampa da caixa:** os parafusos de baixo só davam com chave L, por causa da borda da base. Subiram para z 28.
- **Presilha do tê:** paredes de 1,3 mm; a presilha foi alargada.
- **Cabos:** o cabo atravessava o prensa-cabo (passagem aberta para Ø7, o máximo do SKINTOP); a sucção do RO passava pela
  tampa do frasco; as mangueiras terminavam dentro do barb.

## Lista de compras (além da lista do OpenFlexure RMS motorizado)
| Item | Fabricante | Modelo | Qtd | Link |
|---|---|---|---|---|
| Célula de fluxo, canal 0,2 mm, Luer | ibidi | µ-Slide I 0.2 Luer #80166 | 1 (+ reserva) | [manual](https://ibidi.com/img/cms/downloads/in/IN_801XX_I_luer.pdf) |
| Conector Luer macho com trava → barb 1/16" | Nordson | MTLL210-1 (nylon) | 2 | [Nordson](https://fluid-components.nordsonmedical.com/shop/fluid-components/Luer%20Fitting/MTLL210-1) |
| Tê barbado 1/16" | Nordson | T210-1 (nylon) | 1 | [barb-styles.pdf](https://fluid-components.nordsonmedical.com/files/fluid-components-nordsonmedical-com/Technical%20Information/Barb%20Information/barb-styles.pdf) |
| Objetiva RMS plano 20×/0,40, 160/0,17, parfocal 45 (conferir no anúncio: "160/0,17", **não** "∞"; rosca RMS 20,32 mm; conjugada 195, não 185; Plan ou Semi-Plan) | — | (especificação do OF) | 1 | [ML](https://lista.mercadolivre.com.br/objetiva-microscopio-20x-160-plan) · [AE](https://pt.aliexpress.com/w/wholesale-plan-achromatic-objective-20x-160-rms.html) · [OF](../../../_referencias/openflexure/docs/parts/optics/microscope-objective.md) |
| Lente de tubo: dupla acromática colada, f 50 mm, Ø12,7 (aceita 12,5–13) | Thorlabs ou equivalente | AC127-050-A | 1 | [AE](https://pt.aliexpress.com/w/wholesale-achromatic-doublet-lens-12.7mm-50mm.html) · [Thorlabs](https://www.thorlabs.com/thorproduct.cfm?partnumber=AC127-050-A) · [OF](https://build.openflexure.org/openflexure-microscope/master/parts/optics/tube_lens.html) |
| Mini DC peristáltica | (a das torres) | mini8, AliExpress | 3 | `monitor-diy/modulo_bombas.scad` |
| Frasco âmbar Boston 60 mL | — | — | 1 | `monitor-diy/frascos.scad` |
| Ponte H dupla | Pololu | DRV8833 #2130 | 2 | [specs](https://www.pololu.com/product/2130/specs) |
| Regulador 24 → 3,3 V 0,5 A | Pololu | D24V5F3 #2842 | 1 | [desenho](https://www.pololu.com/file/0J1498/d24v5fx-step-down-voltage-regulator-dimensions.pdf) |
| Regulador 24 → 5 V 5 A | Pololu | D24V50F5 #2851 | 1 | [specs](https://www.pololu.com/product/2851/specs) |
| Prensa-cabo M12 + contraporca | Lapp | SKINTOP ST-M 12x1,5 + GMP-GL-M | 2 | [PDF](https://products.lappgroup.com/artno=53111000PDF) |
| União reta barbada | — | ESTIMADO (como a torre) | 6 | — |
| Mangueira de silicone 1,6 × 3,2 | — | — | ~1,2 m | — |
| Tubo PTFE 1/16" × 0,8 (amostra) | — | — | até o sump | — |
| Cabo 2 × 0,5 mm² (24 V) | — | — | até a fonte de 24 V | ESTIMADO |
| Cabo da gaveta (2 × 0,5 mm² + 8 × 26 AWG) + conector fêmea 2 × 20 | — | — | ~0,4 m | ESTIMADO |
| Placa perfurada 60 × 36 + barras de pino | — | — | 1 | — |
| Inserto de latão M3 | ruthex | RX-M3x5,7 | 27 | (o da torre) |
| Parafuso inox A4 M3 escareado | — | ISO 10642: × 8 | 17 | norma |
| Parafuso inox A4 M3 panela | — | ISO 7045: × 6 (4), × 8 (4), × 10 (4), × 20 (2) | 14 | norma |
| Porca M3 inox A4 (mesa do OF) | — | ISO 4032 | 4 | norma |
| Tampinha de silicone para cabeça M3 | — | (a da torre) | 10 | — |
| Abraçadeira de nylon 2,5 mm | — | — | 3 | — |
| PETG osso | — | — | ~420 g | — |

Não comprei nem instalei nada, e não fiz push.

## Arquivos
- `c5.scad`: o modelo.
- `of_montado/gerar_of.scad` + `gerar_of.sh` (gera os 6 grupos do OF já montados).
- `../of_stl/`: as peças do OF para imprimir.
- Verificadores: `exportar.sh`, `validar_juntas.py`, `acesso_chave.py`, `imprimibilidade.py`, `folga_cabos.py`,
  `optica.py`.
- `stl/`: as peças do AutoReefLab para imprimir.
- `_validar/`: cache.

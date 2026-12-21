# C6 · Fluorímetro + C10 minis próprias · modelo detalhado (C6b, 05/12/2026; **C6d, 06/12/2026: fechado e compacto**)

> **Versão atual: C6d.** O miolo foi reorganizado e um casco osso fecha tudo (203 × 108,5 × 120 mm). O OPA e o padrão
> ficam num berço de fora, e o RO vem da linha do laboratório. Os porquês estão na seção "C6d", no fim deste arquivo.
> As tabelas de peças, a ordem de montagem e a lista de compras abaixo já são da C6d. As seções de verificação
> anteriores ficam como histórico.

Modelo: `c6.scad`. Ele substitui o rascunho `../fluorescencia.scad`, que continua lá. O `mod_c6()` do rascunho agora chama
`c6_modelo()` daqui, então a cena C9 já usa este modelo. O modelo novo tem a bancada em z = 0, e o `mod_c6()` desce 12 mm,
como no rascunho.

Sistema de coordenadas: origem no canto da frente-esquerda-embaixo da base; x para a direita, y para trás (para a caixa),
z para cima.

Vistas: `-D vista="explodida"`; `-D vista="corte"` (corte no plano do feixe, só a câmara; renderizar com
`--backend=Manifold --render`).

![montado](../../../img/c6_modelo.png)
![explodido](../../../img/c6_modelo_explodido.png)
![corte no plano do feixe](../../../img/c6_modelo_corte.png)

## O que é (decisões do usuário, 05/12)
- **Mede:** amônia pelo método OPA (excitação ~365 nm, emissão ~420 nm; Holmes et al. 1999) e clorofila a in vivo
  (excitação ~436 nm, emissão ~680 nm; Welschmeyer 1994). 100 % automático.
- **5 minis DC** (a `mini8()` das torres), da esquerda para a direita:
  1. **descarte**: puxa da saída da cubeta e manda para a bombona;
  2. **amostra**: puxa do sump por PTFE 1/16" × 0,8 mm;
  3. **OPA**;
  4. **padrão de amônio**: frasco próprio, para calibrar sozinho;
  5. **RO**: enxágue e branco.
- **2 frascos âmbar Boston num berço de fora** (C6d): OPA 60 mL e padrão 30 mL. O **RO vem da linha do laboratório**, como
  na torre (~8 mL por teste não caberiam 30 dias num frasco).
- **Referência sólida fixa** num encaixe da câmara.
- **Materiais seguros para recife.**

### Fluxo
- **Amostra, OPA e padrão** entram no coletor, cada um por um tê.
- **RO** entra na **ponta** do coletor, antes de todos os tês. Assim ele lava o coletor inteiro e a cubeta.
- O **coletor** desce na entrada da cubeta.
- A mini de **descarte** puxa da saída da cubeta.
- **Nada volta ao sump:** tudo o que passa na cubeta vai para o descarte.
- **Mistura:** a mistura amostra + OPA reage na própria cubeta, no escuro, pelo tempo do método, e a leitura sai depois.
  A proporção e o tempo ficam no firmware; não estão no modelo.

### Óptica: um plano só, Z = 15 mm da cubeta (o "Z" da Hellma)
| Braço | O que tem | Para quê |
|---|---|---|
| +x | LED UV 365 (Roithner XSL-365-5E) atrás do passa-banda 365/10 OD4 | excita o OPA |
| −x | LED azul 437 (Roithner LED430-01) atrás do passa-banda 440/10 OD4 | excita a clorofila |
| +y | OPT101 atrás do passa-banda 420/10 OD4 | canal da amônia (OPA) |
| −y | OPT101 atrás do passa-longa RG665 | canal da clorofila |

- **Detectores:** cada detector está a 90° dos dois LEDs. Liga-se um LED por vez.
- **LEDs frente a frente:** os dois LEDs se olham, mas cada um está atrás de um passa-banda OD4 que corta a luz do outro:
  365 não passa no 440/10, e 437 não passa no 365/10. O reflexo volta pelo eixo, longe dos detectores.
- **Mudança em relação ao rascunho:** a Starna 583F tem **3** janelas polidas. Escolhi a **Hellma 176.766-QS**, de 4 janelas.
  Os filtros de excitação também são novos.

### Referência sólida: esfera de RUBI Ø3,0 (Edmund #43-645)
**Por que rubi:**
- Os candidatos sem cota não serviram. A Turner 8000-952 não tem dimensões publicadas. Nenhum vidro Sumita Lumilass emite
  em ~680 com excitação em 436 (R7: 610 nm; G9: 540; B: 405).
- O rubi (Cr:Al₂O₃) absorve na banda azul do Cr³⁺ e emite na linha R, em 694 nm, que passa no RG665. A esfera da Edmund tem
  Ø3,0 ±0,0025.

**Como funciona:**
- A esfera fica num poço vertical no quadrante (−x, −y), presa pelo pino da tampa da câmara.
- Dois furinhos de Ø1,0 a ligam à abertura do LED azul e à abertura do detector da clorofila.
- Com o LED azul aceso, o rubi soma um sinal **fixo** à leitura da clorofila. A cada ciclo, a leitura do **branco** (cubeta
  com RO) mede esse sinal.
- A razão branco/branco₀ acompanha a deriva do LED, do filtro, do detector e do ADS1220. A leitura da clorofila é
  normalizada por ela.
- Não há peça móvel.

**O que fica de fora e os limites:**
- O canal OPA não usa o rubi: o rubi emite em 694 nm, que o 420/10 corta. Esse canal se calibra sozinho com o padrão de
  amônio.
- A intensidade do rubi varia um pouco com a temperatura. Pode-se compensar com a temperatura da C4 ou com um sensor na
  placa A.
- O sinal fixo do rubi entra como fundo no canal da clorofila e é subtraído com o branco. O tamanho dos furinhos (Ø1,0)
  define esse fundo e deve ser ajustado na validação.

## Peças impressas (PETG, todas na A1, nenhuma precisa de suporte) — C6d
| Peça | Qtd | Na mesa (mm) | ~g | Como imprime | O que faz |
|---|---|---|---|---|---|
| `casco` | 1 | 203 × 108 × 116 | 136 | de cabeça para baixo, **osso** + filete verde-água (AMS) | Capa justa de tudo: visor em U (acrílico por dentro), passagens das linhas, rasgo do prensa-cabo, 4 ressaltos com inserto |
| `base` | 1 | 227 × 108 × 14 | 73 | deitada, **grafite** | Bandeja de gota (borda de 10), cantos R14, 2 abas do berço, parafusos escareados por baixo |
| `suporte_frascos` | 1 | 52 × 101 × 18 | 31 | deitado, **osso** | Berço de fora: 2 anéis (OPA 60 mL, padrão 30 mL), bolsos das abas, 2 insertos |
| `camara` | 1 | 50 × 50 × 36 | 51 | em pé, PETG **preto** | Poço da cubeta (13 × 13), cruz de braços no plano do feixe, poço do rubi, 2 furinhos, 12 insertos |
| `tampa_camara` | 1 | 54 × 54 × 27 | 25 | de cabeça para baixo, **preto** | Fecha a cubeta e o rubi, saia de 3 (labirinto de luz), pino do rubi, 2 furos Ø1,8 dos tubos FEP |
| `bucha_led` | 2 | 13 × 13 × 10 | 1 | ponta de fora na mesa, **preto** | Segura o LED (rebaixo da aba) contra o filtro de excitação |
| `espacador_opa` / `_chl` | 1 + 1 | 15 × 15 × 10 / 12 | 1 | janela na mesa, **preto** | Aperta o filtro de emissão; janela do OPT101 |
| `tampa_led` | 2 | 16 × 38 × 3 | 1 | deitada, **preto** | Aperta a pilha do LED; furo dos terminais |
| `cobertura_det` | 2 | 35 × 22 × 10 | 4 | topo na mesa, **preto** | Prende a placa do detector e tapa a luz (o FR4 deixa passar luz) |
| `caixa` | 1 | 114 × 108 × 42 | 85 | frente na mesa, **preto** | Painel das 5 minis giradas (berço de 2 + passagem do motor), 4 colunas da tampa, ressaltos da régua, da presilha e da base, 4 furos dos cabos da câmara |
| `tampa_caixa` | 1 | 114 × 108 × 12 | 27 | face de fora na mesa, **preto** | Fecha a caixa por trás (4 M3 escareados) e leva a eletrônica: colunas da placa A e da perfurada, Pico W em pé, prensa-cabo |
| `regua_minis` | 1 | 102 × 8 × 14 | 4 | frente na mesa, **preto** | Aperta as 5 cabeças nos berços (4 M3 entre as minis) |
| `presilha_coletor` | 1 | 74 × 16 × 18 | 13 | frente na mesa, **preto** | Canal de pressão do coletor e bolsos dos 3 tês |

17 peças, ~459 g de PETG: ~219 g preto, ~167 g osso e ~73 g grafite, mais o filete verde-água. A maior é a base
(227 mm). Todas as paredes têm ≥ 2 mm, menos os 2 pinos de posição do Pico W (Ø1,8).

## Materiais (regra do recife)
- **Tocam a água (só amostra e reagentes, e nada volta ao sump):**
  - linha de amostra em PTFE;
  - mangueiras de silicone;
  - mangueira da própria mini;
  - tês Nordson T210-1 de **nylon**;
  - cubeta de quartzo com tubo FEP;
  - frascos de vidro âmbar.
- **Metal:** só parafusos inox **A4 (316)** e insertos de latão, todos fora do caminho da água:
  - na câmara: fechados entre as peças;
  - na caixa: por dentro;
  - por baixo da base;
  - nas presilhas e na tampa da câmara: na frente do painel, onde pode pingar. Aqui as cabeças levam **tampinha de
    silicone**, como na torre.
- **Vedação:** os 4 furos dos cabos da câmara na parede da caixa são vedados com silicone neutro de aquário.
- **Antena do Pico W:** o metal mais perto do centro da área livre da antena fica a **39 mm** (echo do `c6.scad`). Do lado
  da antena, o Pico é preso com parafusos e porcas de **nylon** M2.

## Fontes (medidas usadas)
| Peça | Medidas | Fonte |
|---|---|---|
| OPT101P (TI), PDIP-8 | Corpo 9,14–9,91 × 6,05–6,99, topo → assento 3,05–3,43, fotodiodo 2,29 □ centrado (±0,25), 2,7–36 V | [opt101.pdf](https://www.ti.com/lit/ds/symlink/opt101.pdf) (MPDI059, p. 30) |
| ADS1220 (TI), TSSOP-16 | 5 × 4,4, AVDD 2,3–5,5 | [ads1220.pdf](https://www.ti.com/lit/ds/symlink/ads1220.pdf) |
| LED UV Roithner XSL-365-5E | 363–370 nm, 4 mW a 20 mA, 15°, corpo Ø5, aba Ø5,7, ponta → aba 7,7, terminais 0,5 □ × 24, passo 2,5 | [xsl-365-5e.pdf](http://www.roithner-laser.com/datasheets/led_div/xsl-365-5e.pdf) |
| LED azul Roithner LED430-01 | Dominante 437 nm, 27 mW a 20 mA, 16°, corpo Ø5 × 9,0, aba Ø5,8 × 1,0, terminais 0,5 □ × 21 | [led430-01.pdf](http://www.roithner-laser.com/datasheets/led_div/led430-01.pdf) |
| Filtro de excitação 365/10 OD4 | Edmund #65-069, Ø12,5, aro 5,0 | [Edmund 19728](https://www.edmundoptics.com/p/365nm-cwl-125mm-dia-hard-coated-od-4-10nm-bandpass-filter/19728/) |
| Filtro de excitação 440/10 OD4 | Edmund #88-567, Ø12,50 +0/−0,1, abertura 8,5, aro 5,0 | [Edmund 30826](https://www.edmundoptics.com/p/440nm-cwl-125mm-dia-hard-coated-od-4-10nm-bandpass-filter/30826/) |
| Filtro de emissão 420/10 OD4 | Ø12,5, abertura 8,5, aro 5,0 (o nº de estoque não apareceu na página) | [Edmund 19732](https://www.edmundoptics.com/p/420nm-cwl-125mm-dia-hard-coated-od-4-10nm-bandpass-filter/19732/) |
| Passa-longa RG665 | Edmund #54-659, Ø12,5 × 3,00 ±0,2, corte em 665 ±6 | [Edmund 11328](https://www.edmundoptics.com/p/rg-665-125mm-dia-longpass-filter/11328/) |
| Cubeta de fluxo Hellma 176.766-QS | Quartzo, **4 janelas**, caminho 10 × 2, Z = 15, 220 µL, 35 × 12,5 × 12,5, 2 conexões de rosca com tubo FEP | [analytics-shop](https://www.analytics-shop.com/us/hl176-766-15-40) |
| (rejeitada) Starna 583.4.2F-Q-10/Z15 | Só **3** janelas polidas; tubo PTFE 1,6 × 1 | [catálogo Starna 2026, p. 32](https://starnacells.com/d_download/2026_Cell_Catalog.pdf) |
| Esfera de rubi | Edmund #43-645, Ø3,0 ±0,00254 | [Edmund 5177](https://www.edmundoptics.com/p/30mm-diameter-ruby-ball-lens/5177/) |
| (sem cota) Turner 8000-952 | Padrão sólido vermelho, casca de Delrin, sem dimensões publicadas | Turner Designs |
| (não serve) Sumita Lumilass | R7 610 nm, G9 540, B 405: nenhum para ex 436 / em 680 | [lumilass.pdf](https://www.sumita-opt.co.jp/download_files/en/product/Q3SEICE-007-1.00_lumilass.pdf) |
| Raspberry Pi Pico W | 51 × 21 × 1, furos Ø2,1 a 47 × 11,4, antena 14 × 9 livre | [pico-w-datasheet.pdf](https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf) (fig. 3, p. 6 e 10) |
| Pololu DRV8833 #2130 | 12,7 × 20,3 × 1,57, sem furo, VM 2,7–10,8 V, 1,2 A por canal | [desenho](https://www.pololu.com/file/0J1615/drv8833-dual-motor-driver-carrier-dimensions.pdf), [specs](https://www.pololu.com/product/2130/specs) |
| Pololu D24V10F5 #2831 (24 → 5 V, 1 A) | 12,7 × 17,8 × 2,8, entrada 5,1–36 V | [desenho](https://www.pololu.com/file/0J1662/d24v10fx-step-down-voltage-regulator-dimensions.pdf) |
| Pololu D24V5F3 #2842 (24 → 3,3 V, 500 mA: VM das minis) | 10,2 × 12,7 × 1,8, entrada 3,4–36 V | [desenho](https://www.pololu.com/file/0J1498/d24v5fx-step-down-voltage-regulator-dimensions.pdf) |
| Lapp SKINTOP ST-M M12 × 1,5 | Aperta 3,5–7, chave 15, comprimento 30, rosca 8; contraporca chave 17 | [Lapp PDF](https://products.lappgroup.com/artno=53111000PDF) |
| Tê Nordson T210-1 (nylon) | Barb "210": OD 2,39, para mangueira de ID 1,6 | [barb-styles.pdf](https://fluid-components.nordsonmedical.com/files/fluid-components-nordsonmedical-com/Technical%20Information/Barb%20Information/barb-styles.pdf) |
| JST PH B4B-PH-K | 9,9 × 4,5 × 6,0 | catálogo JST PH |
| Mini DC, frascos | `mini8()` e `frasco()` de `monitor-diy/` (as mesmas das torres) | `modulo_bombas.scad` r17, `frascos.scad` |
| Insertos ruthex, parafusos | M3 Ø4,0 × 5,7; ISO 7045 / 10642 / 4032 | Os mesmos da torre e da C4 |
| Métodos | Holmes et al. 1999, [10.1139/f99-128](https://doi.org/10.1139/f99-128); Welschmeyer 1994, [10.4319/lo.1994.39.8.1985](https://doi.org/10.4319/lo.1994.39.8.1985) | |

## ESTIMADO (sem cota na fonte; o código marca cada um)
- **Cubeta Hellma 176.766-QS:**
  - posição das 2 conexões no topo (a ±3,5 do centro);
  - Ø6 × 6 dos conectores;
  - Ø1,6 do tubo FEP (usei o da Starna).
  - **Conferir no desenho da Hellma antes de imprimir a tampa da câmara.**
- **Placa A (própria):** 50 × 40 × 1,6, furos M3 a 44 × 34, com ADS1220 + 2 fontes de corrente dos LEDs. Não usei módulo
  pronto porque o breakout da ProtoCentral (21,5 × 21) não tem furo de fixação.
- **Placa do detector (própria):** 30 × 18 × 1,6, furos a ±12, com OPT101 e JST PH de 4 vias. É desenho meu.
- **Placa perfurada:** 70 × 36, furos Ø3,2 a 65 × 30. Corta-se de uma placa padrão e abrem-se os furos. Os DRV8833 e os
  reguladores não têm furo e vão soldados nela por barra de pino.
- **Tê T210-1:** corpo 5 e barb de 7 de comprimento. O desenho não baixou.
- **União reta mini → silicone:** Ø4 × 8, como a torre.
- **Mini DC:** divisão cabeça/motor 12 + 19,8, igual à torre. Medir quando chegar.
- **LED XSL-365-5E:** espessura da aba 1,0. O desenho tem cotas ambíguas nessa região.
- **Filtros com aro:** o Ø do vidro dentro do aro de 5,0 não tem cota; a sede tem Ø12,9 para o aro de 12,5.
- **Cabos:** 2 vias Ø2,5 e 4 vias Ø3,5 (26 AWG); cabo de 24 V Ø5.
- **Prensa-cabo:** altura da contraporca e forma da cúpula.
- **Consumo:** a cubeta tem 220 µL. Enxágue de ~3 × 0,5 mL por ciclo dá ~1,5 mL de RO por ciclo, e o frasco de 60 mL
  rende ~40 ciclos. Repor = trocar o frasco, como na torre.

## Ordem de montagem (a mesma do `acesso_chave.py`) — C6d
0. **Insertos de latão** com ferro de solda (41):
   - 12 na câmara: 4 por baixo, 2 em cima e 8 nas faces;
   - 13 na caixa: 4 colunas da tampa, 2 ressaltos da base, 3 da presilha e 4 da régua;
   - 8 na tampa (colunas da placa A e da perfurada);
   - 4 no casco e 2 no berço.

   Porcas de nylon M2 nos 2 rebaixos da face de fora da tampa.
1. **Bancada, tampa de face para baixo (colunas para cima):**
   - prensa-cabo M12 com contraporca;
   - Pico W em pé, com a antena para cima: 2 nylon M2 × 12 em cima; embaixo, os pinos de posição;
   - placa A: 4 × M3 × 6;
   - placa perfurada com os 3 DRV8833 e os 2 reguladores: 4 × M3 × 6.
2. **Bancada, câmara:**
   - **Cada LED:** filtro de excitação na sede, bucha com o LED (aba no rebaixo) e tampa do LED (2 × M3 × 8).
   - **Cada detector:** filtro de emissão na sede, espaçador, placa do detector (o OPT101 entra na janela) e cobertura
     (2 × M3 × 16).
   - Passar os cabos pelas tampas antes de soldar ou encaixar.
3. **Câmara, caixa e berço na base:** 4 + 2 + 2 × M3 × 10, escareados por baixo.
4. **Minis:**
   - cada mini no seu berço, com o motor entrando pela parede da caixa e os fios para dentro;
   - **régua das minis** na frente das 5 cabeças: 4 × M3 × 25;
   - **presilha do coletor** com os 3 tês: 3 × M3 × 28;
   - **mangueiras** pressionadas nos canais; as 4 entradas descem no canal da direita e correm cada uma na sua trilha.
5. **Cubeta e rubi:**
   - cubeta no poço;
   - rubi no poço dele;
   - tubos FEP pelos furos da tampa;
   - tampa da câmara (2 × M3 × 10);
   - mangas de silicone preto nos tubos, na saída da tampa;
   - uniões FEP → silicone.
6. **Tampa de trás com a eletrônica:**
   - cabos da câmara pelos 4 furos da parede esquerda da caixa (vedar com silicone neutro) até os JST da placa A;
   - fios das minis até a placa perfurada;
   - 4 × M3 × 8 escareados.
7. **Casco** com o acrílico fumê já colado por dentro (silicone neutro): por cima de tudo, 4 × M3 × 10 escareados por
   baixo da base. Depois, os **frascos** no berço (cada sucção pelo furo do casco), a **linha de RO** e a **amostra**
   por trás e o **descarte** pela esquerda.

## Verificação (05/12/2026, do zero, `--sem-cache`)
- **Venv:** `../../../../monitor-diy/torre_tc/.venv/bin/python`.
- **OpenSCAD:** 2026.10.11, `--backend=Manifold --render`.
- **Os 5 verificadores da torre** foram copiados da C4 e adaptados; cada um explica no cabeçalho o que mudou. Os originais
  não foram mexidos.
- **`optica.py` é novo.**

```
./exportar.sh                 → RESULTADO: TODAS NA A1   (15 peças · ~477 g de PETG · maior: base (232 mm))
validar_juntas.py --sem-cache → RESULTADO: TUDO PRESO
                                erros 0 · pedaços 0 · furo fechado 0 · interferência 0 · parafusos com problema 0 ·
                                soltos 0 · movimento de projeto impedido 0 · uso 0 · mangueira/cabo dentro de peça 0
validar_juntas.py --autoteste → AUTOTESTE: ok (sem cada um dos 11 grupos de parafusos, ele acusa peça solta)
acesso_chave.py               → RESULTADO: TODOS ALCANÇÁVEIS
                                39 parafusos: 39 com chave reta
imprimibilidade.py            → RESULTADO: IMPRIME SEM SUPORTE (0 avisos)
                                insertos: 27 em furo em pé, 12 deitados (câmara 8, caixa 4: sai levemente oval, aviso)
folga_cabos.py                → RESULTADO: FOLGA OK (todos ≥ 0,5 mm)
                                18 linhas (12 mangueiras/tubos + 6 cabos); menor folga 1,50 mm (cabo do detector OPA ×
                                cabo do detector da clorofila, na entrada da caixa); entre mangueiras: 2,69 mm (coletor ×
                                descarte, em cima da câmara)
optica.py                     → RESULTADO: ÓPTICA OK (eixos alinhados, caminho livre, sem visada direta)
                                eixos dos 2 LEDs e dos 2 detectores a 0,00 mm do centro da cubeta; feixe a z 25,0, dentro
                                da câmara interna da cubeta (19,5–30,5); LEDs, filtros e placas no eixo (0,00 mm);
                                caminho livre LED → cubeta → detector; caminho do rubi aberto;
                                LED → detector: 117/117 raios bloqueados nos 4 pares
                                controle negativo: sem o corpo, as buchas e os espaçadores, 468 raios livres (acusou)
```

### Movimentos livres de projeto
O `validar_juntas.py` exige que só estes movimentos fiquem livres:
- **Frascos:** saem por cima do anel e giram (troca do frasco).
- **Pilhas dos LEDs:** filtro + bucha + LED giram em volta do próprio eixo.
- **Rubi:** é uma esfera; girar não muda nada.

**Uso conferido:**
- os frascos saem 130 mm por cima;
- a tampa da câmara sobe 40 mm sem os parafusos;
- depois, a cubeta sai 45 mm por cima;
- a tampa da caixa sai 30 mm para trás sem os parafusos.

### Correção T79 (06/12/2026, achada ao refazer a tampa no SolidCraft)
- **Saia da tampa da câmara:** o anel do labirinto de luz (2 mm, de 25,2 a 27,2 do centro) só se ligava ao bloco da tampa
  (que vai até 25) por uma película de 0,01 mm, porque o corte de dentro parava exatamente em z = 36. O fatiador
  descartaria essa camada e a saia sairia solta. O `validar_juntas.py` não acusava: para a malha a película conta como
  ligação. Corrigido com um rebordo de 2 mm (a saia sobe até z 38 e se funde ao bloco). Depois da correção:
  `validar_juntas.py --sem-cache` TUDO PRESO; `imprimibilidade.py` IMPRIME SEM SUPORTE (0 avisos); `folga_cabos.py` FOLGA
  OK; `optica.py` ÓPTICA OK; `exportar.sh` 15 peças, ~477 g, todas na A1.
  Para não passar de novo: o `imprimibilidade.py` ganhou a checagem 6 (T80), que acusa peça que sai em mais de um
  pedaço na impressão; a tampa antiga dá 2 pedaços, a corrigida 1. Versão de antes (só esta linha desfeita): `_antes/c6.antes_T79.scad`.

### O que a verificação achou e foi corrigido nesta rodada
- **Base:** os anéis dos frascos se fechavam uns nos outros. Agora os furos dos anéis são cortados depois de unir, e os
  frascos foram afastados (ficava parede de 1,7 mm entre os anéis).
- **Placa do detector:** estava modelada deitada (30 na vertical) e atravessava a cobertura.
- **Placa perfurada:** batia na coluna da tampa. Os reguladores tapavam um parafuso dela.
- **Caixa:**
  - as presilhas não tinham furo de passagem na parede da frente;
  - os ressaltos da base ficavam no ar na impressão;
  - um inserto da presilha das linhas ficava a 0,5 mm do inserto da placa A.
- **Tampa da câmara:** o pino do rubi ficava solto (cortado pela saia), e a parede entre os 2 conectores da cubeta ficava
  com 0,4 mm.
- **Cabos:** o cabo do detector OPA cruzava o da clorofila (furos trocados).
- **Linha de descarte:** entrava na presilha das linhas fora do canal.

## Lista de compras
| Item | Fabricante | Modelo | Qtd | Link |
|---|---|---|---|---|
| Cubeta de fluxo de quartzo, 4 janelas, Z15 | Hellma | 176.766-QS | 1 | [analytics-shop](https://www.analytics-shop.com/us/hl176-766-15-40) |
| LED UV 365 nm 5 mm | Roithner | XSL-365-5E | 1 (+1 reserva) | [datasheet](http://www.roithner-laser.com/datasheets/led_div/xsl-365-5e.pdf) |
| LED azul 437 nm 5 mm | Roithner | LED430-01 | 1 (+1 reserva) | [datasheet](http://www.roithner-laser.com/datasheets/led_div/led430-01.pdf) |
| Filtro 365/10 OD4 Ø12,5 | Edmund | #65-069 | 1 | [link](https://www.edmundoptics.com/p/365nm-cwl-125mm-dia-hard-coated-od-4-10nm-bandpass-filter/19728/) |
| Filtro 440/10 OD4 Ø12,5 | Edmund | #88-567 | 1 | [link](https://www.edmundoptics.com/p/440nm-cwl-125mm-dia-hard-coated-od-4-10nm-bandpass-filter/30826/) |
| Filtro 420/10 OD4 Ø12,5 | Edmund | (página 19732) | 1 | [link](https://www.edmundoptics.com/p/420nm-cwl-125mm-dia-hard-coated-od-4-10nm-bandpass-filter/19732/) |
| Passa-longa RG665 Ø12,5 × 3 | Edmund | #54-659 | 1 | [link](https://www.edmundoptics.com/p/rg-665-125mm-dia-longpass-filter/11328/) |
| Esfera de rubi Ø3,0 | Edmund | #43-645 | 1 (+1) | [link](https://www.edmundoptics.com/p/30mm-diameter-ruby-ball-lens/5177/) |
| Fotodiodo com amplificador | TI | OPT101P (PDIP-8) | 2 | [datasheet](https://www.ti.com/lit/ds/symlink/opt101.pdf) |
| ADC 24 bits | TI | ADS1220IPW | 1 | [datasheet](https://www.ti.com/lit/ds/symlink/ads1220.pdf) |
| Placa A e 2 placas do detector | Fabricação de PCB | Própria (ESTIMADO) | 1 + 2 | — |
| Microcontrolador Wi-Fi | Raspberry Pi | Pico W | 1 | [datasheet](https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf) |
| Ponte H dupla | Pololu | DRV8833 #2130 | 3 (5 minis; 1 canal de reserva) | [specs](https://www.pololu.com/product/2130/specs) |
| Regulador 24 → 5 V 1 A | Pololu | D24V10F5 #2831 | 1 | [desenho](https://www.pololu.com/file/0J1662/d24v10fx-step-down-voltage-regulator-dimensions.pdf) |
| Regulador 24 → 3,3 V 0,5 A | Pololu | D24V5F3 #2842 | 1 | [desenho](https://www.pololu.com/file/0J1498/d24v5fx-step-down-voltage-regulator-dimensions.pdf) |
| Prensa-cabo M12 + contraporca | Lapp | SKINTOP ST-M 12x1,5 (53111200 preto) + GMP-GL-M | 1 | [PDF](https://products.lappgroup.com/artno=53111000PDF) |
| Mini DC peristáltica | (a das torres) | mini8, AliExpress | 5 | `monitor-diy/modulo_bombas.scad` |
| Frasco âmbar Boston | — | 60 mL (OPA) e 30 mL (padrão) | 2 | `monitor-diy/frascos.scad` |
| Derivação da linha de RO do laboratório para silicone 1,6 | — | ESTIMADO (a mesma da torre) | 1 | `docs/03_arquitetura_fisica.md` §4 |
| Acrílico fumê 2 mm (visor) | — | 174 × 102, cortado sob medida | 1 | — |
| Tê barbado 1/16" | Nordson | T210-1 (nylon) | 3 | [barb-styles.pdf](https://fluid-components.nordsonmedical.com/files/fluid-components-nordsonmedical-com/Technical%20Information/Barb%20Information/barb-styles.pdf) |
| União reta barbada | — | ESTIMADO (como a torre) | 12 | — |
| Mangueira de silicone 1,6 × 3,2 | — | — | ~1,5 m | — |
| Tubo PTFE 1/16" × 0,8 (amostra) | — | — | até o sump (~3 m) | — |
| Manga de silicone preto (tubo FEP na tampa) | — | — | 2 × 10 mm | ESTIMADO |
| Conector JST PH 4 vias (placa + cabo) | JST | B4B-PH-K + PHR-4 | 4 + 4 | catálogo JST |
| Cabo 4 × 26 AWG / 2 × 26 AWG | — | — | 2 × 0,3 m / 2 × 0,3 m | ESTIMADO |
| Cabo 2 × 0,5 mm² (24 V) | — | Ø5 | até a fonte de 24 V | ESTIMADO |
| Inserto de latão M3 | ruthex | RX-M3x5,7 | 41 | (o da torre) |
| Parafuso inox A4 M3 panela | — | ISO 7045: × 6 (8), × 8 (4), × 10 (2), × 16 (4), × 25 (4), × 28 (3) | 25 | norma |
| Parafuso inox A4 M3 escareado | — | ISO 10642: × 10 (12), × 8 (4) | 16 | norma |
| Parafuso nylon M2 × 12 + porca nylon M2 | — | DIN 7985 / ISO 4032 | 2 + 2 | norma |
| Tampinha de silicone para cabeça M3 | — | (a da torre) | 9 | — |
| Silicone neutro de aquário | — | — | 1 bisnaga | — |
| PETG preto + osso + grafite + verde-água (filete) | — | — | ~220 g + ~170 g + ~75 g + pouco | — |

Não comprei nem instalei nada, e não fiz push.

## C6d · fechado e compacto como a torre (06/12/2026)
**Pedidos do usuário:** "algo mais bonito assim como a torre"; "a ideia é que seja ao máximo de compacta possível"; e,
por fim, "deveria ser igual a torre, tudo dentro e fechado e compacto e as garrafas de fora, antes de propor entenda o q
vai fazer e os PQs". As regras de forma estão em [`_controle/DESENHO_EQUIPAMENTOS.md`](../../../_controle/DESENHO_EQUIPAMENTOS.md).

**O que a torre faz e por quê (base da decisão):**
- O mecanismo fica todo dentro e fechado, com o trecho bomba → câmara curto.
- Ficam de fora só os frascos que não duram 30 dias dentro: o HCl (~160 mL/mês) e o Tris (~40 mL/mês) foram para 1 L
  externos (`docs/10_consumo_autonomia.md`).
- O RO e o descarte chegam por linha.

**Na C6:**
- **RO:** cada teste gasta ~8 mL (enxágues de 2 mL e o branco, pelo `config_fluorimetro.py`; ESTIMADO). Com um teste
  por dia, são ~250 mL/mês, e o frasco de 60 mL não durava 8 dias. Agora o RO **vem da linha do laboratório**, como na
  torre.
- **OPA (60 mL) e padrão de amônio (30 mL):** frascos num **berço de fora**, à direita. O volume de OPA por teste ainda
  é ESTIMADO.
- **Dentro, fechado:** a câmara (sem mudança), as 5 minis, a placa A, a placa de potência e o Pico W.

**O que mudou no miolo (e por quê):**
| Peça | Antes | Agora | Por quê |
|---|---|---|---|
| Minis | Deitadas em fila, motor de lado, a 40 mm (fila de 200) | **Giradas 90°**: cabeça na frente do painel, motor dentro da caixa, a 22 mm (fila de ~100) | A fila definia a largura |
| Fixação das minis | Abraçadeiras | **`regua_minis`**: barra impressa na frente das cabeças, com 4 M3 entre as minis | A abraçadeira atravessaria o motor |
| Eletrônica | Na parede da frente, por dentro | Na **tampa de trás** (`tampa_caixa` com as colunas), com o Pico W em pé e a antena para cima | O motor ocupa a frente da caixa |
| Câmara | Na frente da bandeja | À esquerda da caixa, com a cubeta alinhada ao coletor | Mangueiras curtas e retas |
| Linhas que chegam | — | Amostra e RO entram por trás, no canto direito; OPA e padrão vêm do berço. Todas descem no canal da direita e correm na frente das minis, cada uma na sua trilha (y e z próprios) | Nenhuma se cruza |
| Prensa-cabo | Parede direita da caixa | Na tampa, saindo por trás | O canal da direita ficou livre |
| Casco | 232 × 200 × 146 | **203 × 108,5 × 120** (~2,6 L contra ~6,8 L), preso por 4 M3 por baixo da base | Justo no miolo |

**Peças:** 17 peças, ~460 g de PETG, todas cabem na A1. Saíram `presilha_linhas` e as 5 abraçadeiras; entraram
`regua_minis`, `casco` e `suporte_frascos`; o acrílico é comprado.

- **Verificação (06/12):**
  - `validar_juntas`: TUDO PRESO, 43 parafusos; o autoteste acusa os 13 grupos.
  - `folga_cabos`: FOLGA OK.
  - `acesso_chave`: TODOS ALCANÇÁVEIS. As 2 colunas de baixo da tampa subiram (z 40 e 22), porque a chave batia na
    borda da bandeja.
  - `imprimibilidade`: IMPRIME SEM SUPORTE (5 avisos curtos).
  - `optica.py`: ÓPTICA OK.
- **Mini:** o `mini8()` do monitor-diy desenha os 2 fios saindo de lado, e eles batiam na mini vizinha. Aqui há uma
  cópia (`mini8_c6()`) com os fios saindo pela ponta do motor; o original não mudou.
- **Pendente:** os `.sc` do SolidCraft (base, caixa, tampa, casco, régua e berço), o vídeo de giro, o 3D do site, o
  "Como montar" e o desenho técnico. A pinagem das minis no firmware não muda (canais 1–5 na mesma ordem); o canal 5 (RO)
  passa a puxar da linha.

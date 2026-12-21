# torre_tc · versões (cópia de trabalho; a r18g original em `../torre/` não muda)


## Acabamento D (07/12/2026): render no nível de produto

Pedido do usuário: "da pra melhorar muito ainda, evoluir a modelagem" e "aplicar todos os itens". A torre passou a ser
renderizada no Blender (`autoreeflab/video/_e3/render_blender.py`), e de perto apareciam quinas vivas, rasgos crus e um buraco no
lugar da tela. Backups: `_antes/torre.antes_cor_frascos.scad` e `_antes/torre.antes_acabamento.scad`.

| Item | Antes | Agora |
|---|---|---|
| Frente da gaveta | quinas vivas | cantos R1,2 em planta e chanfro de 1 a 45° em cima e embaixo |
| Janela do nível | rasgo retangular (o estádio estava deitado) | estádio de pé 12 × 74 com chanfro de 1,5 por fora |
| Puxador da gaveta | rasgo que vazava (via-se o miolo) | concha para o dedo, 3 de fundo, sem vazar (sobra parede de 3) |
| Número e ponto da cor | placas de 0,6 em cima da frente | embutidos 0,6, rentes (troca de cor no AMS) |
| Puxador da porta | bloco 5 × 8 × 46 | barra redonda Ø6 × 46 com pé a 45° |
| Tela | 2,4 mm para dentro: parecia um buraco | vidro de acrílico fumê 1,5 mm curvo, rente à casca (comprado, cortado a laser); tela com moldura preta 66 × 30 logo atrás |
| Marca | nenhuma | AUTOREEFLAB gravado 0,6 na coroa, à direita da tela (letra 4,5) |
| Frascos de 1 L (Nalgene) | cilindro e cone brancos, tampa branca | forma real (fundo com raio, ombro curvo, rosca, tampa com 30 estrias); corpo de PEAD leitoso, tampa na cor do canal (HCl vermelha, Tris verde-água), líquido visível |
| Tubo dos frascos externos | dobras em ângulo reto | dobras com raio 16 (`curva()`) |

Verificadores: validar_juntas TUDO PRESO (0 interferência, 0 mangueira dentro de peça), acesso_chave TODOS ALCANÇÁVEIS
(207), imprimibilidade IMPRIME (suporte só nos 8 lugares previstos). Comprar a mais: 1 vidro de acrílico fumê 1,5 mm
(70 × 33 mm, curvado a R194).

**Rodada 2 do acabamento (07/12, "seguir com os 4 pontos"):**
- **Nome do reagente** embutido na frente de cada gaveta (letra 3,5, na cor do canal), entre a janela e o número.
- **Passa-fios de borracha nitrílica preta** (comprados) nos furos da EC (Ø20, miolo Ø16,4 para a capa Ø16) e do pH
  (Ø15, miolo Ø12,4): fecham luz e gota, a sonda continua passando. Backup: `_antes/torre.antes_4pontos.scad`.
- **Render (render_blender.py):** acrílico fumê mais claro (o miolo aparece de leve), luz principal mais alta e com
  spread de 110°, câmera deslocada (`--desloca -0.16`) para deixar o espaço do texto do site.
- Verificadores de novo: TUDO PRESO, TODOS ALCANÇÁVEIS (207), IMPRIME (8 lugares previstos).

**Rodada 3 (07/12, "colocar grafite e a fita verde clara do topo colocar grafite tb"):** nomes dos reagentes em grafite
(`C_ESC`; nas cores claras eles sumiam no osso), filete da coroa e anel da tampa das sondas em grafite (o verde-água fica
só no filete da base). Só cor: a geometria não mudou. Render: a luz principal só ilumina o produto (light linking), então
o chão do estúdio não mancha. Backup: `_antes/torre.antes_grafite.scad`.

## T3 · Torre T (titulação), 05/12/2026

Abrir com `../ver_3d_T.scad` (`TIPO = "T"`). A mesma `torre.scad` gera as duas: sem `TIPO`, ou com `TIPO = "r18g"`,
sai a r18g igual à original. Isso foi conferido com os 4 verificadores na cópia: TUDO PRESO, TODOS ALCANÇÁVEIS,
0 pares de tubo < 0,5 mm e IMPRIME SEM SUPORTE.

**O que muda na T:**
- **8 gavetas, a cada 45°:** KH IND, KH TIT, Ca 1, Ca 2 (agitado), HCl, Mg A, Mg B e Mg TIT (`FR_T`).
- **3 cassetes** (−27°, 90°, 149°) de 4 minis, com **11 canais em uso**: amostra, RO, descarte, sucção, os 8 reagentes,
  e o 16 fica de reserva, sem mangueira.

| Item | r18g | Torre T | Por quê |
|---|---|---|---|
| Gavetas / cassetes / canais | 17 / 5 / 20 | 8 / 3 / 12 (11 em uso) | só a titulação (regra 15) |
| Ombro (setores) | 6 | 4 de 90° (249 mm, cabe) | os cortes eram índices da r18g (até 15): com 8 gavetas davam a volta e se sobrepunham |
| Tambor (setores) | 3 | 4: colunas 0, 2, 4, 6 | idem; o pé de cada junta continua numa coluna |
| Parafusos deck-ombro | 8 colunas | 2: colunas 1 e 5 | a coluna 3 caiu na saída dos cabos; os pés do tambor também prendem o deck |
| Feixe (canaleta) | 100,6° | 90° (coluna 3) | os cabos precisam chegar à chaminé (119,5°) pelo lado de baixo; a 135° eles cruzavam a parede dela |
| Montante do acrílico | 128° | 140° | a 128° ele cobria a cabeça do parafuso da junta de 129,8° |
| Nervuras da base | 7,5° + 15n | 0° + 15n | na T toda gaveta cai em 22,5° + 45n, em cima de uma nervura: o fio do agitador passava por dentro dela |
| Agitadores | 2 (canais 8 e 12) | 1 (canal 8), fio a 67,5° com desvio em (−13,5; 7) | sem o desvio o fio raspava no do reed (−0,01 mm) |
| Junta do tambor em −50,2° | (não existe) | espelhada (cabeça do lado de −40°) | do lado da porta a chave batia no batente; assim ela entra pelo vão da faixa, como nas outras juntas |
| Trava de giro | placa −92…−76° | placa até −62,5° | o bloco do pino fica a meia gaveta (−67,5°) e saía solto da placa |

**Parametrizado sem mudar a r18g:**
- `TIPO_`, `N_F`, `ANG_CAS`/`NC`, `FR_T`/`FR_R18G`, `CAS_K` e `CANAIS`;
- `CANAIS_USO`, definido **depois** de `CANAIS`: antes vinha antes, ficava vazio e sumiam os sulcos da r18g;
- `AGITA`, `SOBE_FR`, `PISO_CORTE`, `OMBRO_CORTE`, `TAMBOR_CORTE`, `F_DECK`, `A_AG`, `NERV_A` e `js()`;
- `PORTA[0]` (centro da porta) nas fórmulas;
- a contagem de setores no `LISTA_PECAS`;
- o texto do `echo`.

Nos scripts:
- `solidcraft/gerar.py`: `NC` cassetes;
- `folga_tubos.py`: a lista de cassetes;
- `exportar.sh`: aceita `VER3D=` e `STL=`.

**Verificadores na T:**

| Verificador | Resultado |
|---|---|
| `validar_juntas` | TUDO PRESO (88 peças, 133 parafusos) |
| `acesso_chave` | TODOS ALCANÇÁVEIS |
| `folga_tubos` | 0 pares < 0,5 mm |
| `imprimibilidade` | IMPRIME SEM SUPORTE |
| `exportar.sh` (`VER3D=../ver_3d_T.scad STL=stl_T`) | 83 peças, ~3,34 kg de PETG, todas cabem na A1 (maior: ombro 79 × 249) |

**Ainda não é "menor" no tamanho:**
- O Ø352 e a altura de 394 são os mesmos da r18g. O diâmetro sai do anel das gavetas (R1 = 176) e do tambor (R2 = 140,
  em volta do cilindro da câmara Ø160 + cassetes).
- A T tem 32 peças a menos (83 contra 115), mas o PETG quase não cai (3,34 contra 3,4 kg): a casca domina.
- Encolher a T (só o R1; o R2 é limitado pela câmara e pelas minis) ficou como pergunta T3b no LOOP: troca o rolamento comprado e ~70 medidas fixas.

Imagens:
- `img/torre_T.png`
- `img/torre_T_corte.png`
- `img/comparacao_r18g_T.png` (r18g à esquerda, T à direita, mesma câmera)

## T4 · Torre C (colorimetria), 05/12/2026

Abrir com `../ver_3d_C.scad` (`TIPO = "C"`). A Torre C é a **mesma armação da r18g**: 17 gavetas, 5 cassetes,
as mesmas mangueiras, cortes e peças. Só mudam o conteúdo e os rótulos (`FR_C`).

**Por que a mesma armação:** a colorimetria pede 14 frascos:
- PO₄ A/B;
- NO₃ A/B/C;
- K-1/2/3;
- iodo;
- HCl de limpeza;
- 4 de silício.

Com os 4 fixos (amostra, RO, descarte, sucção) são 18 canais: 5 cassetes de qualquer jeito. Redesenhar para 14
gavetas não economiza cassete e perde a validação da r18g.

| Canais | r18g | Torre C |
|---|---|---|
| 5, 6, 7, 8 | KH IND, KH TIT, Ca 1, Ca 2 | **Si 1a, Si 1b, Si 2, Si RED** (silício) |
| 9–12, 16, 17–20 | PO₄, NO₃, K, iodo | os mesmos |
| 13, 14, 15 | Mg A, Mg B, Mg TIT | **reserva** (com mangueira e mini; frasco vazio) |
| 4 | HCl | HCl |

**Silício:**
- **Kit:** Seachem MultiTest Silicate [instruções 976.043]: amostra, 1 gota de 1a + 1 gota de 1b, espera 4 min,
  1 gota de 2, depois o Reagent 3 (redutor), leitura em 1–2 min; referência de 6 mg/L.
- **O problema:** o Reagent 3 é **pó** (o Salifert Si-3 também é pó, "1 colher rasa"), e a mini não doseia pó.
- **Como ficou:** o canal 8 (Si RED) fica reservado para um redutor **líquido**. A escolha dele está em Perguntas no
  LOOP.
- **Agitador:** o bolso do agitador do canal 8 continua na base (geometria igual à r18g), mas o agitador só é preciso
  no NO₃ B (12).

**Verificadores na C:**

| Verificador | Resultado |
|---|---|
| `validar_juntas` | TUDO PRESO |
| `acesso_chave` | TODOS ALCANÇÁVEIS |
| `folga_tubos` | 0 pares < 0,5 mm |
| `imprimibilidade` | IMPRIME SEM SUPORTE |
| `exportar.sh` (`VER3D=../ver_3d_C.scad STL=stl_C`) | 115 peças, ~3,43 kg de PETG, todas na A1 |

**Ainda não feito (T4b):** a célula da câmara continua a da r18g (AS7341 + pH + EC). Na Torre C ela vira a célula
óptica da C3 (LED + fotodiodo, placa A), sem sonda de pH. A câmara vem do `../camara.scad` (fora desta cópia): mexer
só numa cópia dela.

Imagens:
- `img/torre_C.png`
- `img/torre_C_corte.png`
- `img/comparacao_T_C.png` (T à esquerda, C à direita)

Fontes:
- [976.043] Seachem, *MultiTest Silicate*, instruções 976.043: https://seachem.com/downloads/instructions/0976-Silicate-4.3.pdf
- Salifert *Silicate Test Kit* (passo a passo na loja): https://www.jlaquatics.com/salifert-silicate-test-kit.html

## T4b · câmara da Torre C, 05/12/2026

**Decisão:** a célula da C3 não entra na torre.

| | Câmara da r18g (fica) | Cubeta da C3 |
|---|---|---|
| Caminho | 22 mm (frasco quadrado Ø25, parede 1,5) | 10 mm |
| Detector | AS7341, 11 canais (415–680 nm + NIR) | OPT101 |
| Silício e PO₄ (azul de molibdênio) | lê no canal de 680 nm | 810/880 nm |
| Deriva do LED | branco antes do reagente, no mesmo frasco, a cada corrida | fotodiodo de referência |

A cubeta da C3 só serviria para trocar o caminho mais longo por um mais curto.

**O que muda na Torre C:**
- Sai a sonda de pH: só a titulação usa.
- O furo dela no bloco de bicos (Ø6,4) ganha o **`tampao_ph`**: PETG preto, pino Ø6 × 18 + aba Ø10 × 2, de pressão,
  sai com a unha. Furo aberto deixaria entrar luz na câmara óptica.
- A célula de condutividade (salinidade) continua nas duas torres. Quem reporta a salinidade se decide na T5.

**Validador:**
- O bloco de bicos é do módulo da câmara (`../camara.scad`), fora do `validar_juntas`. Por isso o `tampao_ph` entrou
  em `livre_de()` como exceção documentada: o verificador não tem a peça onde ele encaixa.
- A interferência e a folga dele com o resto continuam verificadas.

**Resultado:**
- **Torre C:** TUDO PRESO, TODOS ALCANÇÁVEIS, 0 tubos < 0,5 mm, sem suporte; 116 peças, todas na A1 (tampão
  10 × 10 × 20).
- **r18g da cópia:** continua TUDO PRESO.

Imagem: `img/camara_r18g_C.png` (r18g à esquerda com a sonda de pH; Torre C à direita, sem).

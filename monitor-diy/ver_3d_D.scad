// monitor-diy — testador automático de água do aquário
// ver_3d.scad = PAINEL DE VARIÁVEIS (rodada 18, 04/12/2026: TORRE RADIAL). Toda a geometria está em torre/torre.scad, incluída
// no fim (o projeto.scad é só um atalho que abre este painel). As versões anteriores (gabinete integrado, rodadas 15–17) estão
// em _controle/ver_3d.r17_integrado.scad + geometria.scad.
//
// A TORRE (Ø352 × 380 mm, requisitos em torre/REQUISITOS.md; alturas do chão):
//   PRATO FIXO (0–15)   pés, rolamento lazy susan Ø300, saia com 17 encaixes; atrás: 12 V e bocais de amostra, RO e descarte (não gira)
//   BASE (14–36)        gira ±172° sobre o prato (pino de esfera em 17 posições; o reed avisa o firmware); agitadores de Ca 2 e NO3 B
//   GAVETAS (36–174)    17 frascos padrão, cada um numa gaveta radial (desliza 70 mm); a tampa com a mangueira fica no braço
//   OMBRO (174)         número e cor de cada canal
//   BOMBAS (174–330)    5 cassetes de 4 minis em volta da câmara; acrílico fumê e porta na frente; bandeja de gota
//   COROA (330–380)     eletrônica (Pico W, 3 MCP23017, 10 DRV8833); sai inteira; tampa das sondas no centro
//   FIOS E TUBOS        calha e poste no prato fixo → coluna central (o feixe torce aqui ao girar) → canaleta sob o deck →
//                       chaminé até a coroa; fendas no deck, anel-guia das saídas, presilha nas gavetas; tudo com fendas
//                       para abraçadeira de nylon 2,5 mm
//
// COMO USAR: abra ESTE arquivo (ou o projeto.scad) e F5. Para imagens bonitas use F6 (render): na pré-visualização rápida o
// acrílico transparente pode esconder o que está atrás. Imagens: torre/img/. Peças para imprimir: torre/exportar.sh.
//
// CORES DOS CANAIS: 1 amostra (azul) · 2 RO (branco) · 3 descarte (cinza) · 4 HCl (vermelho) · 5–6 roxo KH · 7–8 rosa Ca ·
//   9–10 verde PO4 · 11–12 laranja NO3 · 13–15 amarelo Mg · 16 cinza NO3 C · 17–19 verde-água K · 20 violeta iodo

// ======================= VISTA =======================
TIPO = "D";   // TORRE DUPLA (V3, projeto novo): 20 gavetas, 8 cassetes (29 canais), 2 células no centro (D3: T à direita, +x; C à esquerda)
vista         = "torre";   // "torre" · "corte" (um quarto aberto) · "explodida" · "manutencao" (coroa fora, cassete fora, gaveta aberta) · "cima" (corte em z)
gaveta_aberta = -1;        // 0–21 (D): abre uma gaveta (−1 = todas fechadas); 0 = canal 5, à frente, e segue no sentido anti-horário
z_corte_cima  = 314;       // vista "cima": altura do corte (mm, do chão). D3: 336 mostra as 2 células, os 2 blocos de bicos e as saídas
giro          = 0;         // graus: a torre gira sobre o prato fixo (−172 a +172; trava a cada 1/17 de volta, uma gaveta na frente)

// ======================= O QUE MOSTRAR =======================
mostrar_casca      = true;   // base, colunas, ombro, deck, tambor, porta, coroa (as peças impressas por fora)
mostrar_internos   = true;   // tudo o que fica dentro
mostrar_base       = true;   // prato fixo (com rolamento e ligações) + base que gira + piso das gavetas + pente de vazamento
mostrar_gavetas    = true;   // 17 gavetas (berço + braço da tampa) e as colunas
mostrar_frascos    = true;   // frascos âmbar dentro das gavetas
mostrar_cassetes   = true;   // 5 cassetes + trilhos
mostrar_minis      = true;   // as 20 mini bombas nos cassetes
mostrar_camara     = true;   // câmara (frasco, sensores, sondas) + bandeja de gota
mostrar_coroa      = true;   // módulo da coroa (piso, casca, tampa das sondas, tela)
mostrar_eletronica = true;   // placa em anel com o Pico W e os módulos
mostrar_acrilico   = true;   // faixa e porta de acrílico fumê
mostrar_mangueiras = true;   // mangueiras (cor do canal), cabo de 12 V, fios de serviço e chicotes das minis
mostrar_caminhos   = true;   // coluna central, canaleta, chaminé dos fios, anel-guia das saídas (com fendas de abraçadeira)
mostrar_fixadores  = false;  // r18f: os 159 parafusos M3 (cinza) e os insertos de latão (dourado)

// ======================= PEÇA PARA IMPRIMIR =======================
PECA = "";   // "" = montagem; ou o nome de uma peça (base_setor, piso_setor, coluna, berco_30, berco_60, braco_30, braco_60,
             // prato_setor, poste_fixo, coluna_central, canaleta, chamine, guia_saidas, ombro_setor, deck_metade, tambor_setor, cassete, trilho_cassete, coroa_terco, piso_coroa_terco, tampa_sondas, bandeja_gota)
INST = 0;         // cópia da peça (com MONTADA = true: a cópia INST no lugar, para torre/validar_juntas.py)
MONTADA = false;
MARCO = false;    // r18g: com PECA, troca a peça por 4 cubinhos no MUNDO (o imprimibilidade.py acha a orientação de impressão)

include <torre_dupla/modelo/torre.scad>

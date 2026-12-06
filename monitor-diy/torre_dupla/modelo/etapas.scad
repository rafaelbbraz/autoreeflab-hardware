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
mostrar_mangueiras = false;   // mangueiras (cor do canal), cabo de 12 V, fios de serviço e chicotes das minis
mostrar_caminhos   = true;   // coluna central, canaleta, chaminé dos fios, anel-guia das saídas (com fendas de abraçadeira)
mostrar_fixadores  = false;  // r18f: os 159 parafusos M3 (cinza) e os insertos de latão (dourado)

// ======================= PEÇA PARA IMPRIMIR =======================
PECA = "-";   // "" = montagem; ou o nome de uma peça (base_setor, piso_setor, coluna, berco_30, berco_60, braco_30, braco_60,
             // prato_setor, poste_fixo, coluna_central, canaleta, chamine, guia_saidas, ombro_setor, deck_metade, tambor_setor, cassete, trilho_cassete, coroa_terco, piso_coroa_terco, tampa_sondas, bandeja_gota)
INST = 0;         // cópia da peça (com MONTADA = true: a cópia INST no lugar, para torre/validar_juntas.py)
MONTADA = false;
MARCO = false;    // r18g: com PECA, troca a peça por 4 cubinhos no MUNDO (o imprimibilidade.py acha a orientação de impressão)

include <torre.scad>
// etapas.scad — a torre dupla montada só até cada passo de "Como montar" do site (as ETAPAS do acesso_chave.py):
// 2 prato · 3 base, coluna central e piso · 4 ombro e deck · 5 tambor, acrílico e porta · 6 câmaras e cassetes ·
// 7 gavetas · 8 coroa · 9 frascos externos. (Os passos 0 e 1, teste de bancada e insertos, não têm imagem.)
// As chaves acima são as do ver_3d_D.scad, com PECA = "-" (o torre.scad não desenha nada sozinho) e sem mangueiras.
ETAPA = 9;
MARCAS = false;
if (ETAPA >= 2) prato_fixo();
if (ETAPA >= 9) frascos_externos();
translate([0, 0, H_GIRO]) {
  if (ETAPA >= 3) { base(); piso(); colunas(); vazamento_piso(); caminhos(); }
  if (ETAPA >= 4) { ombro(); deck(); bandeja_gota(); for (c = [0:NC - 1]) trilhos_cassete(c); }
  if (ETAPA >= 5) { tambor_bombas(); porta(); }
  if (ETAPA >= 6) { camara_torre(); for (c = [0:NC - 1]) cassete(c); }
  if (ETAPA >= 7) for (i = [0:N_F - 1]) gaveta(i);
  if (ETAPA >= 8) coroa_modulo();
}
if (MARCAS) for (p = [[-205, -205, 0], [320, 210, 400]]) translate(p) cube(0.05, center = true);

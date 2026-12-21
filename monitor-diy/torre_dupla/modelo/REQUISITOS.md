# Requisitos da torre radial (rodada 18)

Status depois da rodada 18b (04/12/2026): **[ok]** atendido no modelo/firmware · **[campo]** depende de medir/testar com as peças.
Modelo: `torre.scad` · peças: `exportar.sh` · firmware: `../firmware_pico/`.

## Decisões do usuário (04/12/2026)
| Pergunta | Resposta | Como ficou |
|---|---|---|
| Lugar | qualquer lugar ao lado do aquário | vista de todos os lados: água e 12 V entram na **traseira da base**, embaixo; o resto é limpo |
| Frascos | **frascos padrão** (âmbar 30/60 mL, Boston) | o reagente do kit é passado para eles |
| Repor | **trocar o frasco** | gaveta radial: a tampa fica no braço da gaveta; o frasco desrosqueia dela |
| Amostra | **tudo vai para o descarte** | nada volta para o aquário |
| Janelas | **acrílico** | faixa e porta em acrílico fumê 2 mm, encaixados em rasgos da casca |
| Bombas | **mini em todos os 20 canais** (as P40 saíram) | teste mais lento (aceito); a amostra é pesada na balança |

## 1. Função
| Código | Requisito | Status |
|---|---|---|
| F1 | 20 canais, todos com a mini DC (5 cassetes de 4) | ok |
| F2 | 17 frascos padrão: 30 mL (Ø33 × 75) e 60 mL (Ø42 × 95) | ok |
| F3 | Mangueira da mini até a câmara curta e igual (≤ 10 cm) | ok (~8 cm, em raio) |
| F4 | Câmara: frasco na balança, cor, pH, EC, temperatura, agitador | ok |
| F5 | Agitador magnético embaixo de **Ca 2** e **NO3 B** | ok (embutido na base; fundo da gaveta fino em cima) |
| F6 | Amostra, RO e descarte entram e saem pela traseira | ok (bocais no prato fixo, que não gira) |
| F7 | Canais de água: teste mais lento aceito (mini ~1 mL/min) | ok (decisão) |
| F8 | Precisão da amostra vem da balança, não da bomba | ok (`pesa`) |

## 2. Reposição dos reagentes
| Código | Requisito | Status |
|---|---|---|
| R1 | Tirar **um** frasco sem mexer nos outros | ok: cada frasco tem a sua gaveta |
| R2 | Sem ferramenta e sem soltar mangueira | ok: puxar a gaveta; a mangueira tem folga em laço |
| R3 | A tampa com a mangueira fica na torre; o frasco desrosqueia dela | ok: garra da tampa no braço da gaveta |
| R4 | Trocar um frasco em menos de 1 minuto | campo (puxa 70 mm, desrosqueia, rosqueia o cheio, empurra) |
| R5 | Ver o nível sem abrir nada | ok: janela na frente de cada gaveta |
| R6 | Número e cor do canal na gaveta e no ombro | ok |
| R7 | Aviso antes de acabar | ok: firmware conta cada dose (`frasco`, `estoque`, aviso < 10 %) |
| R8 | O frasco volta sempre na mesma posição | ok: anel do berço + trilho; a aba da cauda bate na travessa (curso 70, não cai) |
| R9 | Gota da troca não chega à eletrônica nem ao chão | ok: fundo da gaveta com borda; piso com borda no centro |
| R10 | Frascos padrão | ok (decisão) |

## 3. Manutenção das bombas
| Código | Requisito | Status |
|---|---|---|
| B1 | Trocar um cassete de 4 minis sem ferramenta, com 1 conector | ok: tira a coroa, puxa o cassete pela alça (trilhos em C), 1 JST 2 × 4 |
| B2 | Acesso a todos os cassetes | ok: todos saem por cima |
| B3 | Trocar a mangueira de uma mini sem mexer nas outras | ok: engate rápido (Luer) na entrada e na saída de cada mini |
| B4 | (era a P40) | não se aplica: as P40 saíram |
| B5 | Cassete identificado | ok: canais fixos por posição (de trás = 1–4) + faixa de cor; ID elétrico fica para a placa do cassete |

## 4. Câmara
| Código | Requisito | Status |
|---|---|---|
| C1 | Porta na frente para tirar o frasco da câmara e limpar | ok (porta de acrílico com dobradiça) |
| C2 | Bandeja de gota removível, com sensor de vazamento | ok |
| C3 | Sondas de pH e EC saem para calibrar sem desmontar | ok: tira a tampinha do centro da coroa e as sondas sobem |
| C4 | Câmara escura | ok |
| C5 | Bloco de bicos fixo e numerado | ok |
| C6 | **A sonda de pH nunca fica seca** | ok: `esvazia` deixa 6 mL de guarda |
| C7 | **O pH da câmara não é o do aquário** (troca CO₂ com o ar); a sonda serve para a titulação do KH | ok (documentado; pH do aquário = sonda no sump) |

## 5. Eletrônica
| Código | Requisito | Status |
|---|---|---|
| E1 | Acima de todo líquido, com piso fechado | ok (piso da coroa) |
| E2 | USB do Pico sem desmontar | ok: USB-C na traseira da coroa |
| E3 | Ventilação | ok (ranhuras atrás) |
| E4 | Uma entrada de energia, com fusível | ok: **12 V** na traseira da base |
| E5 | Abrir a coroa desligando só os conectores dos cassetes | ok (5 + 1 da câmara) |
| E6 | Tela e luz de status | ok |

## 6. Segurança e materiais
| Código | Requisito | Status |
|---|---|---|
| S1 | Nenhum líquido toca o PETG | ok: mangueira, vidro, tampas |
| S2 | HCl 0,1–0,2 M: tampa e mangueira resistentes; vapor longe da eletrônica | campo (tampa em PP; frasco atrás, embaixo, longe da coroa) |
| S3 | Sensor de vazamento em cada zona molhada | ok: bandeja da câmara + pente no centro do piso das gavetas |
| S4 | Nada volta para o aquário | ok (decisão) |
| T1 | **Temperatura da amostra registrada em cada teste**, aviso fora de 20–28 °C | ok (`temperatura.py`, em `pesa`) |

## 7. Fabricação (A1)
| Código | Requisito | Status |
|---|---|---|
| P1 | Toda peça ≤ 256 mm, sem suporte | ok (r18g): 115 peças, todas cabem (`exportar.sh`); sem suporte, menos em 3 lugares previstos (seção 13) |
| P2 | Juntas desencontradas, M3 + inserto por dentro | ok (r18f/r18g): **toda** junta tem parafuso M3 + inserto (170), validado por script (seção 12). Antes da r18f só a base e o piso tinham; o resto ficava apoiado |
| P3 | Acrílico fumê 2 mm | ok (faixa ~692 × 135 curvada no Ø277,6 + porta ~145 × 134) |
| P4 | Filamento estimado | ok: **~3,4 kg de PETG** (115 peças; cada setor diferente tem o seu STL) + 11 peças de teste das juntas (~30 g) |

## 8. Aparência e lugar
| Código | Requisito | Status |
|---|---|---|
| A1 | Branco + fumê + verde-água, sem parafuso aparente | ok |
| A2 | Ao lado do aquário, compacta | ok: Ø352 × 394 mm (com o prato fixo; r18e: coroa 14 mm mais alta para as saídas entrarem no bloco por cima) |
| A3 | Vista de todos os lados | ok: ligações só na traseira, embaixo |

## 9. Base giratória (rodada 18c, pedido do usuário)
| Código | Requisito | Status |
|---|---|---|
| G1 | A torre gira para trazer qualquer gaveta para a frente | ok: rolamento lazy susan Ø300 entre o prato fixo e a base |
| G2 | Mangueiras e cabo não enrolam | ok: ligações no **prato fixo** (atrás); o feixe sobe pelo centro e torce ao longo da coluna do meio; **batente a ±176°** (meia volta no máximo) |
| G3 | Não gira sozinha e fica sempre com uma gaveta na frente | ok: pino de esfera M4 em **17 encaixes** na saia do prato fixo |
| G4 | Não dosa nem pesa com a torre fora do encaixe | ok: **reed (GP15)** + 17 ímãs; o firmware pausa e aborta depois de 2 min (`giro` mostra o estado) |

## 10. Caminho dos fios e tubos (rodada 18c, pedido do usuário)
Tudo com **pares de fendas para abraçadeira de nylon de 2,5 mm** impressos nas peças.
| Código | Requisito | Status |
|---|---|---|
| M1 | Ligações de trás até o centro, presas | ok: **calha** no prato fixo (2 paredes + 5 pares de fendas) e **poste** do meio |
| M2 | Feixe de serviço da base até o nível das bombas | ok: **coluna do meio** (3 pares de fendas a cada 30 mm) → **canaleta** sob o deck (4 pares) → furo no deck |
| M3 | Fios de 12 V, agitadores e vazamento até a coroa | ok: **chaminé** vertical (U, 5 pares de fendas), entre o cassete de trás e o seguinte; fendas nas nervuras da base para os fios dos agitadores |
| M4 | 17 mangueiras de entrada no deck | ok: pares de fendas no deck em volta (R106) |
| M5 | 20 mangueiras de saída organizadas | ok: **anel-guia** com 20 sulcos em cima da câmara; a mangueira entra de pressão |
| M6 | Fios das 4 minis até o conector do cassete | ok: 2 pares de fendas em cada cassete |
| M7 | Mangueira do frasco presa na gaveta (a folga não enrosca) | ok: **presilha** no braço de cada gaveta |
| M8 | Cabos dos sensores da câmara | ok: 2 pares de fendas atrás do cilindro da câmara, sobem pelo centro da coroa |
| M9 | Fios das minis até a placa | ok (18d): 2 fios por mini, passagem na ponta do motor, chicote preso na face do cassete → JST XH 8 vias → cabo curto pelo furo do piso da coroa → conector na borda da placa, com os 2 DRV8833 do cassete ao lado |
| M10 | Energia na coroa | ok (18d): 12 V pela chaminé → fusível 2 A → step-downs 5 V e 3,6 V → trilho de 3,6 V e GND em anel até os 10 DRV8833 |
| M11 | O cassete não encosta no piso da coroa | ok (18d): minis 12 mm mais baixas, alça até 4 mm abaixo do piso; teste de colisão inclui o piso da coroa |

## 11. Folga das mangueiras e dos fios (rodada 18e, pedido do usuário: "cada um deve ter seu espaço")
Verificado por script: `solidcraft/folga_tubos.py` (distância entre cada par de trechos) e teste de colisão de cada peça contra
todas as mangueiras/cabos (OpenSCAD, Manifold). Resultado: **folga ≥ 0,5 mm entre todas as mangueiras e fios** (r18f: até a r18e, 26 pares estavam abaixo disso: os 4 fios de
serviço lado a lado a 1,5 mm e os fios das minis no cassete; agora a 1,95 e 1,9 mm); nenhuma passa por peça sólida (conferido no
`validar_juntas.py`; só encostam onde encaixam: engate, tampa, porta do bloco, bocal).
| Código | Requisito | Status |
|---|---|---|
| V1 | Nenhuma mangueira encosta ou aperta outra (≥ 0,5 mm) | ok |
| V2 | Entrada e saída das minis não ficam no mesmo lugar | ok: a linha de cima dos cassetes fica **8 mm ao lado** (T_MINI por linha); antes a entrada da mini de cima caía em cima da saída da de baixo |
| V3 | Entradas: cada mangueira na sua via | ok: sobe pelo deck → **arco R101 numa de 4 alturas** (os arcos da mesma altura não se cruzam) → sobe por dentro das cabeças (R96) até o engate; **7 pentes** no deck seguram os arcos |
| V4 | Frascos da frente não passam pela bandeja de gota | ok: canais 5, 6, 19 e 20 vão por baixo do deck e sobem fora dela |
| V5 | Saídas: cada uma na sua porta do bloco de bicos, por cima | ok: 2 alturas (portas pares/ímpares), porta mais perto do ângulo da mini (`PORTA_K`); coroa +14 mm |
| V6 | Feixe do centro (3 águas, 12 V, 4 cabos) na mesma ordem lateral do prato fixo até a chaminé | ok: `O_FEIXE`/`O_FIOS`; coluna Ø31 por dentro; canaleta 25,5 |
| V7 | As ligações de trás passam **por baixo** do rolamento | ok: canal no prato com reforço embaixo (os pés saíram de 90°) |
| V8 | Fios dos cassetes sem cruzar | ok: cada mini sobe no seu ângulo e anda na sua altura; nova ordem dos pinos (ver `circuito_simples/LEIAME.md`) |
| V9 | Descarte | ok: tubo de sucção PVC 2,74 pelo furo do centro do bloco, para acima da barra agitadora; mini 3 gira ao contrário (pinos trocados) |
| V10 | Agitadores dos frascos com energia | ok: cabo de cada bolso por dentro da base até o centro e a chaminé; MOSFET **de nível lógico** + diodo; firmware `agitadores.py` (`agita`, agita antes da dose) |

## O que ainda depende de medir
- Medidas reais da mini (cabeça e motor) → `mini8` em `../modulo_bombas.scad`.
- Rosca e Ø da tampa do frasco padrão (Boston de 30 e 60 mL costuma ser 20-400, tampa ~Ø24) → garra da tampa.
- Folga em laço das mangueiras: ~90 mm por gaveta; conferir que a mangueira de 1,6 × 3,2 não dobra.

## 12. Nada solto: toda peça presa e conferida por script (rodada 18f, pedido do usuário: "validar que tudo se conecte e se encaixe e não fique nada solto")
`validar_juntas.py` (fonte única: `LISTA_PECAS`, `montada()` e `FIXADORES()` no `torre.scad`) recoloca as 120 peças no lugar e
confere por geometria (Manifold). Resultado atual: **TUDO PRESO**. Antes da r18f, o mesmo script achava 191 problemas
(`_controle/validacao_r18e_antes.json`). `--autoteste` tira cada grupo de parafusos e confere que ele acusa.
| Código | Requisito | Status |
|---|---|---|
| F1 | Toda peça impressa sai inteira (sem pedaço solto nem furo fechado por dentro) | ok (o tambor saía em 2: os montantes não estavam na peça; as fendas da chaminé não atravessavam) |
| F2 | Uma peça diferente = um STL (as cópias são iguais) | ok (deck, tambor, coroa, piso da coroa, ombro e os berços com agitador eram 1 STL para peças diferentes) |
| F3 | Nenhuma peça ocupa o lugar de outra | ok (o braço entrava no berço, o poste e a guia do rolamento no prato, o deck no ombro, o cilindro da câmara no deck) |
| F4 | Cada parafuso: furo alinhado, cabeça assenta, inserto com furo e parede, 2 peças diferentes | ok: **170 M3** (cabeça escareada ou panela) |
| F5 | Nada se mexe: cada conjunto empurrado 0,6 mm em ±radial, ±tangencial e ±z e girado nos 3 eixos e no eixo da torre bate em alguma coisa; peça com um parafuso só não gira em volta dele | ok |
| F6 | Só se mexe o que deve: a gaveta abre 70 e para; o cassete sai por cima sem a coroa; a coroa sai **inteira**; a porta abre 90° | ok |
| F7 | Mangueiras e fios não passam por dentro de nenhuma peça | ok |
| F8 | Antes de imprimir a torre: 10 peças de teste das juntas, recortadas das próprias peças | ok: `stl/testes/` (gaveta no trilho, cassete no trilho, insertos Ø3,9/4,0/4,1, junta do tambor, dobradiça) |

Como cada parte se prende (r18f):
- **Prato:** 2 M3 por setor no anel de baixo do rolamento; poste com 3 M3 (antes entrava no prato e subia dentro da base).
- **Base:** 1 M3 por setor no anel de cima do rolamento (por baixo, pelo furo de acesso do prato; antes o furo não tinha onde
  prender), 2 do piso, a trava do giro (agora uma peça só) com 2 M3.
- **Piso:** juntas no meio de uma gaveta (a cauda corre ao longo da junta), 2 M3 por setor na base; um pé embaixo de cada coluna.
- **Colunas:** 1 M3 por baixo, pelo piso, e 1 de dentro para fora, pela orelha do ombro.
- **Gaveta:** cauda 10 × 3,25 entre as nervuras, com **abas por cima** (folga 0,2 de lado, 0,25 em cima e embaixo): fechada,
  não levanta nem tomba; abre 70 e para na travessa. Braço no berço com 2 M3 (o escareado estava do lado errado).
- **Ombro:** 6 setores com as juntas entre o número e a coluna; apoios do deck só nos parafusos (as mangueiras passam entre eles).
- **Deck:** 3 terços, 8 M3 no ombro; embaixo dele (na bancada): trilhos, chaminé, cilindro da câmara e a câmara com a bandeja.
- **Tambor (r18g: 2 anéis):** parte de baixo com juntas de aletas de 4 + 7 mm e 3 M3 de lado + 1 M3 no pé até o ombro;
  montantes por dentro do acrílico; ranhuras nas pontas da faixa; batente e 2 ímãs da porta; dobradiças com pino Ø3. Anel de
  cima (3 setores desencontrados) com 11 M3 de cima nos topos dos montantes, das aletas e dos pilares da porta; 2 furos para
  os pinos da coroa (a coroa não gira).
- **Cassetes:** trilhos com o espelho corrigido (o de um lado ficava 8 mm fora e nem segurava a placa), folga 0,25, pé maciço
  onde o cassete apoia, rebaixo no deck (o trilho não gira no parafuso).
- **Coroa:** aba de dentro na casca, 6 M3 do piso (os terços do piso cobrem as juntas da casca): sai inteira; degrau para a
  tampa das sondas (antes ela caía para dentro).
- **Bandeja de gota:** fica presa no deck (a câmara aparafusa através dela), não sai mais pela porta.
- O validador confere movimento, não força: uma junta apertada conta como rígida.

## 13. Imprime e monta: conferido por script (rodada 18g, pedido do usuário: "próximo passo de maturidade")
Dois verificadores novos, ao lado do `validar_juntas.py`. Rode os 3 depois de qualquer mudança no `torre.scad`.
- `imprimibilidade.py` fatia cada STL de `stl/` em camadas de 0,2 mm, como o fatiador, e compara cada camada com a de baixo.
  `--testes` faz o mesmo nas peças de teste.
- `acesso_chave.py` segue a ordem do `MONTAGEM.md`. Em cada passo só existem as peças já montadas, ou o subconjunto da bancada,
  e a mesa. Ele testa 4 ferramentas: chave reta, toco, bit longo e chave L. A chave L precisa girar 60°.

Na primeira passada (modelo da r18f): **183 problemas de impressão** e **20 parafusos sem acesso**.

| Código | Requisito | Status |
|---|---|---|
| I1 | Nenhum balanço sem apoio maior que 2 mm (preso de um lado) e nenhuma ilha no ar | ok, menos nos 3 lugares de suporte previsto (I5) |
| I2 | Ponte de até 20 mm sem aviso, até 35 mm com aviso; acima, problema | ok (furos e tetos de bolso contam como ponte) |
| I3 | Parede ≥ 0,85 mm (2 linhas do bico de 0,4) em trechos com mais de 1,5 mm de altura | ok (os rasgos do acrílico tinham 0,4–0,6) |
| I4 | Peça estável na mesa: altura / √(área da 1ª camada) ≤ 7; peça pequena e alta pede brim | ok (a coluna em pé dava 14,5: agora deitada; brim em 4 peças de teste) |
| I5 | Suporte só onde sai fácil (decisão do usuário) | 3 lugares: apoios do deck no ombro, topo da janela da porta, borda de baixo da janela da tela |
| I6 | Direção do inserto na impressão | 115 em furo em pé e 55 deitados (colunas, juntas do tambor, chaminé, trilhos): o teste tem os 2 |
| A1 | A chave alcança cada parafuso, no passo dele | ok: 135 chave reta, 17 toco, 6 bit longo, 12 chave L |
| A2 | Ordem de montagem possível | ok: trava na base e juntas do tambor na bancada; base no rolamento com a torre em calços de 40 mm |

O que mudou para chegar lá:
- **Tambor em 2 anéis** (decisão do usuário): parte de baixo + anel de cima de cabeça para baixo, com 11 M3. O vão da faixa e o
  da porta terminam abertos. Rasgos com paredes de 1,0 mm e um friso por dentro, e o acrílico 0,4 mm para dentro (Ø277,6).
  Os pinos da coroa passaram para a coroa.
- **Base de cabeça para baixo:** o tampo atravessava 40 mm no ar entre as nervuras. A gola saiu: agora é a luva da coluna
  do meio, assentada no tampo com silicone. A parede do chanfro tem 3,5 mm até a mesa (antes começava 2,5 mm no ar), e as
  passagens dos cabos dos agitadores são em losango.
- **Gaveta:** a cauda virou rabo de andorinha e as abas do trilho são a 45° (antes era um balanço de 2,2 mm que comia a folga
  de 0,25). A travessa ficou em 2 cunhas. O berço desce rente à cauda (começava 0,25 mm no ar), e a borda do fundo acompanha a cunha.
- **Colunas:** impressas deitadas. Os parafusos da coluna do meio passaram para R24, com orelha de Ø8 (a cabeça cortava a luva).
- **Prato:** o setor de trás desce 2 mm inteiro (era só um reforço, e o resto ficava 2 mm no ar). Saia de 16,5 mm. O encaixe
  do pino de esfera ficou mais raso (deixava 0,1 mm de saia). A calha começa em R23,5.
- **Mísulas a 45°:** dobradiça de baixo, batente da porta, alça e apoio do conector do cassete, presilha do braço, pés dos
  montantes, puxador da porta.
- **Coroa:** a janela da tela tem lados radiais e a borda de baixo a 45°. O USB-C foi para 100°, fora da emenda. O degrau da
  tampa das sondas e a aba da tampa viraram cone de 45°.
- **Ombro:** orelhas com o parafuso 3 mm mais baixo, para a chave toco passar sob os apoios do deck. Antes, 11 de 17 não tinham acesso.
- **Peças de teste:** entra o `teste_inserto_deitado`. O trilho da gaveta não pega mais lascas do vizinho.

## Torre dupla D6 (21/12/2026): padrão ARL-P1 na torre

| Código | Requisito | Status |
|---|---|---|
| P1 | Os métodos de cor se calibram sozinhos com um padrão da própria torre | ok (hardware): mini 30 no K8, frasco externo de 500 mL, saída na célula C. Protocolo e gatilho: software |
| P2 | O padrão tem linha só dele (sem arraste para amostra, RO ou HCl) | ok: PTFE 1/16" do frasco à mini 30 e saída própria até o 17º bico da C |
| P3 | Padrão no escuro, sem vidro, ar de entrada filtrado | ok: frasco PEAD com capa opaca; respiro com filtro de seringa PTFE 0,2 µm |
| P4 | 6 meses de padrão sem trocar o frasco | ok: 500 mL × ~65 g/mês (regra do doc 10) ≈ 7 meses; a validade aberta é 6 |
| P5 | Nada que gira bate no frasco ou no suporte novos | ok: GIRO 20,5 mm (frasco) e 9,5 mm (suporte) |
| P6 | Materiais seguros para o aquário | ok: PEAD, PTFE, PETG, PEEK; sem metal molhado; padrão sem conservante tóxico |
| P7 | Kit de iodo | **PENDENTE**: iodato (KIO3) por enquanto |

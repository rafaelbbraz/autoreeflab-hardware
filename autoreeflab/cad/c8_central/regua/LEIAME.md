# C8 · Régua do aquário (T195, 06/12/2026 · dados e plano; modelo no próximo tick)

Decidido no T193: **2 × Shelly Pro 4PM** em caixa própria de 127/220 V com DR, no lugar da Powerbar V8 da Aquarino do projeto
do sump. **Nada impresso do lado da rede:** PETG não é antichama, então caixa, trilho, tomadas e proteções são peças
comerciais certificadas; a única ligação com o laboratório é por rede (Wi-Fi ou Ethernet dos Shelly até a tela).

## Peças (medidas com fonte)
| Peça | Medidas | Dados | Fonte |
|---|---|---|---|
| 2 × **Shelly Pro 4PM** (V2, SPSW-104PE16EU) | **96 × 53 × 59** (≈ 3 módulos DIN) | 4 canais × 16 A, 40 A no total, até 240 V AC, medição por canal, Ethernet + Wi-Fi, MQTT e API locais; por canal `initial_state`, `auto_on/off` | shelly.com (documentação Pro 4PM / V2); API Gen2 Switch |
| **DR 2P 25 A 30 mA** (Schneider Acti9 iID A9R11225, tipo AC) | **36 × 91** × ~73,5 (profundidade do modelo irmão A9R10225) | protege contra choque (fuga para a terra) | RS Components (listagem A9R11225); datasheet do A9R10225 |
| Disjuntor 1P+N 16 A curva C (Acti9 ou equivalente) | 36 mm de trilho (ESTIMADO) | sobrecorrente do circuito da régua (o DR não protege contra sobrecarga) | a confirmar |
| **Quadro de sobrepor 12/16 disjuntores** (Tigre, sem barramento) | **344,8 × 250 × 78,7** (A × L × P) | trilho DIN; ocupa 106 (Shelly) + 36 (DR) + 36 (disjuntor) = 178 de ~216 mm | listagem do produto (Extra) e portal AECweb; confirmar na ficha da Tigre |
| 4 × conjunto de sobrepor com **2 tomadas 2P+T 20 A NBR 14136** | ESTIMADO (condulete 4 × 2) | 8 tomadas, uma por canal | a escolher (ficha com medidas) |

## Canais (o que vai em cada tomada; pela lista do artifact do aquário)
| Shelly | Canal | Carga | Estado ao ligar / no travamento |
|---|---|---|---|
| 1 | 1 | aquecedor (~250–300 W) | `initial_state` off; termostato de reserva pela temperatura das sondas (C4) |
| 1 | 2 | luz Razor R420R 180 W (1) | off (o horário volta pela tela) |
| 1 | 3 | luz Razor R420R 180 W (2) | off |
| 1 | 4 | escumador | on (volta sozinho; desliga no modo alimentação com `auto_on`) |
| 2 | 1 | UV (36 W, opcional) | on |
| 2 | 2 | ventoinha | on |
| 2 | 3 | dosadoras Kamoer | on |
| 2 | 4 | reposição (ATO) | off até a tela confirmar o nível |
**Fora da régua:** a bomba de retorno e as circulações. Se forem DC de 24 V, vão na saída do aquário da central (no nobreak,
fora do relé do laboratório); se forem de tomada, num inversor de onda senoidal pura só para elas, também no nobreak. A
documentação da Shelly não garante o estado da saída num travamento, então nenhuma bomba essencial depende dela.

## Regras de montagem
- Quadro e tomadas **acima do nível da água do sump** e com laço de gotejamento em todos os cabos.
- Circuito próprio da parede com DR de 30 mA (o projeto do sump já previa as 3 tomadas atrás do móvel: confirmar o DR lá).
- O nobreak da central não alimenta a régua: na falta de luz, luzes, aquecedor e escumador desligam de propósito.

## Programa na tela (T225, `software/edge/edge/regua.py`)
- **API local, sem nuvem:** `POST http://<ip da Shelly>/rpc` com `Switch.Set` e `Switch.SetConfig` (API Gen2 da Shelly;
  `toggle_after` em segundos, com o temporizador rodando na própria Shelly).
- **Estado ao ligar:** `configurar()` grava o `initial_state` da tabela acima em cada um dos 8 canais.
- **Termostato de reserva:** o termostato do aquecedor manda; a tela corta a tomada dele se as sondas (C4) lerem
  **≥ 27,0 °C** (aquecedor travado ligado) e devolve em **≤ 26,5 °C** (ESTIMADOS); cada corte e volta vira alerta de prioridade
  alta. Na falta de luz quem avisa é a regra do aquecedor (T222).
- **Modo alimentação:** desliga o escumador com `toggle_after` de 10 min: a Shelly religa sozinha, mesmo se a tela travar.
- Testado contra uma Shelly falsa por HTTP (5 testes); a régua nunca tem bomba essencial (teste).

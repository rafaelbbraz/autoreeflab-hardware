# torre_tc · cópia de trabalho da torre r18g (05/12/2026)

Pedido do usuário: "se for alterar a torre, pode criar uma cópia para alteração". **A torre original (`../torre/`, r18g,
validada) não é mexida.** Esta pasta é a base das duas torres que saem da regra "forma de análise diferente =
equipamento diferente" (regra 15 do `../../autoreeflab/_controle/LOOP.md`):

| Torre | Forma de análise | Parâmetros | Leitura na célula |
|---|---|---|---|
| **Torre T** | titulação | KH, Ca, Mg (7 reagentes + HCl de limpeza) | eletrodo de pH, agitador, balança |
| **Torre C** | colorimetria (absorbância) | PO₄, NO₃/NO₂, iodo, K, silício | óptica de verdade (LED + fotodiodo, a placa A), balança |

- **O que foi copiado:** `torre.scad` e os scripts. Os verificadores são os mesmos (`validar_juntas`, `imprimibilidade`,
  `acesso_chave`, `folga_tubos`).
- **O que não foi:** `stl/` e `img/` (geradas).
- **Como abrir:** `../ver_3d_tc.scad`, que é o `ver_3d.scad` apontando para esta pasta. O `exportar.sh` daqui já usa o
  `ver_3d_tc.scad`.
- **Rodadas:** T3 (Torre T) e T4 (Torre C), no LOOP do AutoReefLab. Cada mudança roda os 4 verificadores e é registrada
  no `VERSOES.md` desta cópia.

# C7 · Câmeras do aquário (rodada C7, 05/12/2026)

> **Rodada C7b (05/12):** o modelo pronto para imprimir está em [`modelo/`](modelo/LEIAME.md) e a cena C9 já usa ele
> (`mod_c7()` chama `c7_modelo()`). Este rascunho fica como histórico. **A conta abaixo não tem refração:** na água o
> campo fecha (51° → 35,5°). Com refração, 2 Wide cobrem 93 % do fundo e 57 % a 250 mm, não o aquário inteiro (ver
> `modelo/LEIAME.md`).

Modelo: `cameras.scad` (`MOSTRAR="corte"` mostra o corte visto de cima). Verificação:
`python3 ../../_controle/verificar_scad.py .`, mais a conta do campo de visão abaixo. Imagens:
`../../img/c7_cameras.png` e `../../img/c7_cameras_corte.png`.

![corte](../../img/c7_cameras_corte.png)

## Quantas câmeras e de que tipo (conta)
A lente fica a 60 mm do vidro, de 12 mm, e o aquário tem 500 mm de fundo e 1840 de largura.

| Câmera | Quadro no vidro | Quadro a 250 mm | Quadro no fundo (500) | Câmeras para 1840 |
|---|---|---|---|---|
| Camera Module 3 (66° × 41°) | 94 × 54 | 418 × 241 | 743 × 428 | **3** |
| **Camera Module 3 Wide (102° × 67°)** | 178 × 95 | 795 × 426 | 1413 × 757 | **2** |

**Escolha: 2 unidades Wide.** É o número que já está no catálogo; o modelo do catálogo passa a ser a versão Wide. A
250 mm do vidro ficam ~125 mm descobertos em cada ponta do aquário, aceitável para acompanhar corais.

## Cada unidade
- **Câmera + Pi Zero 2 W** numa caixa de PETG. A central de visão fica na bancada seca (B3), longe demais para o cabo de
  fita, então a Zero manda a imagem pela rede.
- **Capuz preto** em pirâmide, da lente até o vidro, com **espuma EPDM** na borda: mata o reflexo da sala no vidro.
- **Abraçadeira** para o tubo de alumínio que desce do teto (braço do teto, planta B3). Nada fica preso no aquário.
- **Cartão de cor submerso** num porta-cartão por dentro do vidro, preso por ímã (como um limpador magnético), no canto
  inferior direito do quadro. A referência de cor fica sob a **mesma luz** dos corais (doc 08). O cartão é de PP
  laminado ou uma cartela subaquática comercial (a definir), sem metal exposto na água.

## Verificação (05/12)
```
capuz          164.2 × 95.4 × 58.0 mm  cabe na A1
caixa           80.8 × 44.8 × 42.4 mm  cabe na A1
abracadeira     30.0 × 26.0 × 24.0 mm  cabe na A1
porta_cartao    34.0 × 24.0 ×  6.0 mm  cabe na A1
44 pares conferidos · tudo ok
```

**Campo de visão:** o capuz não corta a imagem em nenhuma altura. A 4 mm do vidro, por exemplo, o campo tem ±69 × ±37
e o capuz ±82 × ±48. O cartão (x 42–72, z −38 a −18) fica **dentro** do quadro no vidro (±89 × ±48).

## ESTIMADO
- Vidro de 12 mm e tubo do teto de Ø16.
- O tamanho do cartão (30 × 20) e o modelo do cartão de cor.
- A placa da câmera (25 × 24, 12,4 de altura na Wide) e a Zero 2 W (65 × 30) são medidas da Raspberry Pi; conferir as
  peças compradas.

## Limite (doc 08)
A cor é **tendência**. Mesmo com o cartão, a luz do aquário muda ao longo do dia. As fotos de comparação usam sempre o
mesmo horário e o mesmo programa de luz.

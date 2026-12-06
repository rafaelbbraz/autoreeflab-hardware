// frasco_reagente.scad — só para a torre: frascos.scad e camara.scad têm os dois um módulo frasco()
use <../../frascos.scad>
module frasco_reagente(v, cor) frasco(v, cor);
module agitador_reagente() agitador_frasco();

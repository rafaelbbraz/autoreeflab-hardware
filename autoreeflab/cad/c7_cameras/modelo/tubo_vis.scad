// tubo_vis.scad (T143): o tubo de alumínio do teto (Ø19,05 × 1,63, trecho de 250) só para o visualizador 3D da C7; fica parado na explodida, como o tubo() do c7.scad.
translate([-110,-81,36.4]) rotate([0,90,0]) difference(){cylinder(d=19.05,h=250,$fn=96); translate([0,0,-1]) cylinder(d=15.79,h=252,$fn=96);}

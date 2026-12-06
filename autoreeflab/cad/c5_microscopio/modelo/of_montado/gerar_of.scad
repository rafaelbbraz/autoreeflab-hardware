// gerar_of.scad — AutoReefLab C5b: gera as peças do OpenFlexure Microscope (versão RMS motorizada) JÁ MONTADAS,
// no sistema de coordenadas do próprio projeto (suporte em z = 0), usando os módulos de montagem do repositório oficial
// (../../../../_referencias/openflexure/rendering/), SEM mudar nenhum fonte deles. Rodar com ./gerar_of.sh.
// Por que este arquivo existe: a cena complete_microscope_rms.scad deles não abre nesta versão do OpenSCAD (erro de
// sintaxe na linha 68 de mount_illumination.scad: "rendered_upright_z_axis(, manual=manual)"); aqui chamamos direto os
// mesmos módulos que essa cena chama, menos esse arquivo. Os STL de parafusos/porcas deles estão em Git LFS (não baixados)
// e saem vazios: os parafusos do OpenFlexure não entram nos verificadores do AutoReefLab (são do projeto deles).
R = "../../../../_referencias/openflexure/rendering/";
use <../../../../_referencias/openflexure/rendering/mount_microscope.scad>
use <../../../../_referencias/openflexure/rendering/mount_optics.scad>
use <../../../../_referencias/openflexure/rendering/mount_motors.scad>
use <../../../../_referencias/openflexure/rendering/mount_electronics.scad>
use <../../../../_referencias/openflexure/rendering/condenser_assembly.scad>
use <../../../../_referencias/openflexure/rendering/actuator_assembly.scad>
use <../../../../_referencias/openflexure/rendering/prepare_stand.scad>
use <../../../../_referencias/openflexure/rendering/librender/assembly_parameters.scad>
use <../../../../_referencias/openflexure/openscad/libs/illumination.scad>
use <../../../../_referencias/openflexure/openscad/libs/microscope_parameters.scad>
use <../../../../_referencias/openflexure/openscad/libs/lib_microscope_stand.scad>
use <../../../../_referencias/openflexure/openscad/libs/rms_calculations.scad>
use <../../../../_referencias/openflexure/openscad/libs/optics_configurations.scad>
use <../../../../_referencias/openflexure/openscad/libs/libdict.scad>
PARTE = "";
if (PARTE == "suporte") stand_prepared(render_params(), render_stand_params());
if (PARTE == "corpo_optica") mounted_microscope_frame() body_with_optics(optics_version = "rms");
if (PARTE == "iluminacao") mounted_microscope_frame() { illumination_dovetail(render_params(), h = 60); rendered_condenser_assembly(include_led = false); }
if (PARTE == "motores") mounted_microscope_frame() { mirror([1, 0, 0]) y_motor_and_cap(render_params()); y_motor_and_cap(render_params()); z_motor_and_cap(render_params(), optics_version = "rms", cap = true); }
if (PARTE == "atuadores") mounted_microscope_frame() { x_actuator_assembly(); y_actuator_assembly(); z_actuator_assembly(); }
if (PARTE == "gaveta") { render_electronics_drawer(); render_rpi_4b(); render_sangaboard_v0_5(); }
if (PARTE == "ECO") echo(OF = [microscope_on_stand_pos(render_stand_params()), condenser_z(), illumination_dovetail_z(render_params()), leg_height(render_params())]);
if (PARTE == "ECO") let(p = render_params(), oc = rms_f50d13_config()) echo(OPT = [xy_actuator_travel(p), z_actuator_travel(p), key_lookup("xy_lever_ratio", p), key_lookup("z_lever_ratio", p), objective_shoulder_z(p, oc), tube_lens_z(p, oc), rms_camera_sensor_z(p, oc), condenser_lens_z(), condenser_lens_thickness(), condenser_lens_diameter()]);

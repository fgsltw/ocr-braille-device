// 회전날(흰색) + 출력한 레버 끼우는 순서 그림 (출력용 아님). n = 1..4
include <braille_cell.scad>
part = "none";
n = 1;
module horn() color("white") { 
    translate([0, 0, horn_face - horn_t]) linear_extrude(horn_t) difference() { horn_2d(0); circle(d = 2); for (k = [0:5]) translate([7 + k*2.5, 0]) circle(d = 1.1, $fn = 14); }
    translate([0, 0, bump_h + 0.6]) cylinder(d = horn_hub_d, h = horn_face - bump_h - 0.7); }
module dir() rotate([0, 0, -90]) children();   // 레버 방향 = 서보 좌표 -Y
module body() { sg90(); color("orange") servo_mount(); }
// 미리보기 깨짐을 피하려고 실제 출력 STL을 불러온다
module lever_stl() rotate([180, 0, 0]) translate([0, 0, -lever_t/2]) import("stl/cell_lever_a.stl");
module lev() translate([0, 0, -t_body_top]) color([0.25, 0.25, 0.27]) lever_stl();
module screw() color("dimgray") { cylinder(d = 3.4, h = 1.2); translate([0, 0, -4]) cylinder(d = 1.6, h = 4); }
if (n == 1) { body(); dir() translate([0, 0, 14]) horn(); translate([0, 0, 36]) screw(); }
if (n == 2) { color([0.25, 0.25, 0.27]) translate([0, 22, 0]) dir() rotate([180, 0, 0]) lever_stl(); }
if (n == 3) { body(); dir() { horn(); translate([0, 0, 16]) lev(); } }
if (n == 4) { body(); dir() { horn(); lev(); } translate([0, 0, horn_face + 0.1]) screw(); }

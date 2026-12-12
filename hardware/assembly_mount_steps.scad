// 서보를 받침판에 고정하는 순서 그림 (출력용 아님). n = 1..4, 5 = 회전날 종류
include <braille_cell.scad>
part = "none";
n = 1;
module plate() {
    difference() { color("orange") servo_mount();
        translate([body_x0 + servo_L, -2.5, mount_z0 - 1]) cube([clr + 1.5, 5, mount_t + 2]); }
    // 파낸 홈 가장자리를 빨갛게
    color("red") translate([0, 0, mount_z1]) linear_extrude(0.3) difference() {
        translate([6.2, -3.3]) square([2.3, 6.6]); translate([6, -2.5]) square([1.7, 5]); }
}
module wire(pts) for (w = [[-1.3, "saddlebrown"], [0, "red"], [1.3, "orange"]]) color(w[1])
    for (k = [0:len(pts)-2]) hull() { translate([pts[k][0], w[0], pts[k][1]]) sphere(d=1.2, $fn=12); translate([pts[k+1][0], w[0], pts[k+1][1]]) sphere(d=1.2, $fn=12); }
module plug(x, z) color("black") translate([x - 1.3, -3.8, z - 13]) cube([2.6, 7.6, 14]);
module servo(zb) { sg90(); wire([[5.7, -19], [6.9, -20], [6.9, -zb]]); plug(6.9, -zb); }
module screw() color("dimgray") { cylinder(d = 3.8, h = 1.4); translate([0,0,-7]) cylinder(d1 = 0.4, d2 = 1.9, h = 7); }
module screws(h) for (sg = [-1, 1]) translate([body_cx + sg*14, 0, tab_z1 + h]) screw();
if (n == 1) plate();
if (n == 2) { plate(); translate([0, 0, 32]) servo(62); }
if (n == 3) { plate(); servo(38); screws(15); }
if (n == 4) { plate(); servo(38); screws(0); }
module arm() hull() { circle(d = 5); translate([horn_len - 2, 0]) circle(d = 4); }
module horn(as) color("white") { linear_extrude(1.6) difference() { union() { circle(d = 7); for (a = as) rotate(a) arm(); } circle(d = 2.2);
      for (a = as) rotate(a) for (k = [0:4]) translate([7.5 + k*2.6, 0]) circle(d = 1.1, $fn = 14); } }
if (n == 5) { translate([-50, 0, 0]) horn([0]); horn([0, 180]); translate([46, 0, 0]) horn([0, 90, 180, 270]); color("tan") translate([-65,-30,-1]) cube([145,60,0.5]); }

// 받침판을 상자에 꽂는 방향 그림 (출력용 아님). n = 1 위에서, 2 꽂기 전, 3 꽂은 뒤
include <braille_cell.scad>
part = "none";
n = 1;
F = "Malgun Gothic:style=Bold";
module unit(i, up = 0) translate([0, 0, up]) {
    at_servo(i) { sg90(); color("orange") servo_mount(); }
    at_lever(i) color("tomato") lever(i == 1 || i == 4 ? L_b : L_a);
}
module rails(i) at_servo(i) {
    // 긴 레일(몸체 쪽) = 초록, 짧은 레일 2개(축 쪽) = 빨강
    color("limegreen") translate([x_floor, -10.1, mount_z0 - clr - 2.1]) cube([5.1, 20.2, 2.2]);
    color("red") for (y0 = [-10.1, servo_W/2 + 0.9]) translate([x_floor, y0, mount_z1 + clr - 0.1]) cube([5.1, 10 - servo_W/2 - 0.8, 2.2]);
}
if (n == 1) { color("lightgray") base(); for (i = [0:5]) { unit(i);
      a = ang(i); color("black") translate([59*cos(a) + (abs(cos(a)) > 0.9 ? 0 : 4*sign(cos(a))), 59*sin(a), 60]) linear_extrude(0.5) text(str(i+1), size = 9, font = F, halign = "center", valign = "center");
      color("gold") translate([dots[i][0], dots[i][1], z_rest]) pin(); } }
if (n >= 2) { color("lightgray") intersection() { base(); translate([8, -45, 0]) cube([80, 75, 4.2]); }
    color("lightgray") translate([8, -45, 0]) cube([58, 75, floor_t - 0.05]);
    rails(4); unit(4, n == 2 ? 26 : 0); }

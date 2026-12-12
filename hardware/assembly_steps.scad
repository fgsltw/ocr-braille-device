// 조립 안내 그림 (출력용 아님). step = "mount" | "pins" | "stage1"
include <braille_cell.scad>
part = "none";
step = "stage1";
F = "Malgun Gothic:style=Bold";

module label(t, s = 6) color("black") linear_extrude(0.4) text(t, size = s, font = F, halign = "center", valign = "center");
module screws() for (sg = [-1, 1]) translate([body_cx + sg*14, 0, tab_z1]) color("dimgray") { cylinder(d = 3.6, h = 1.4); translate([0,0,-6]) cylinder(d = 1.8, h = 6); }
// 책상 위에 바닥을 대고 선 서보 + 받침판
module servo_done() translate([-body_cx, 0, servo_H]) { sg90(); color("orange") servo_mount(); screws(); }

if (step == "mount") {
    // 왼쪽: 끼우기 전 (서보를 위에서 아래로), 오른쪽: 끼운 뒤
    translate([-34, 0, 0]) {
        translate([-body_cx, 0, servo_H]) color("orange") servo_mount();
        translate([-body_cx, 0, servo_H + 34]) { sg90(); translate([0, 0, 12]) screws(); }
    }
    translate([34, 0, 0]) servo_done();
}
if (step == "pins") {
    // 뒤집은 뚜껑: 안쪽이 위. 핀은 턱이 위로 남게 꽂는다. 하나는 꽂는 중
    translate([0, 0, lid_top]) rotate([180, 0, 0]) {
        color("lightgray") lid();
        for (i = [0:5]) translate([dots[i][0], dots[i][1], z_rest - (i == 3 ? 22 : 0)]) color("gold") pin();
    }
}
if (step == "stage1") {
    for (i = [0:5]) translate([i*46, 0, 0]) { servo_done(); translate([0, -20, 0]) label(str(i + 1), 9); }
    for (k = [0:4]) translate([k*18, -60, lever_t/2]) rotate([0, 0, -90]) rotate([180, 0, 0]) color("tomato") lever(L_a);
    translate([36, -120, 0]) label("a × 5", 8);
    for (k = [0:2]) translate([118 + k*18, -60, lever_t/2]) rotate([0, 0, -90]) rotate([180, 0, 0]) color("firebrick") lever(L_b);
    translate([136, -120, 0]) label("b × 3", 8);
    for (k = [0:5]) translate([184 + k*9, -72, 0]) color("gold") pin();
    translate([206, -86, 0]) label("pin × 6", 7);
}

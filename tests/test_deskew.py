from PIL import Image, ImageDraw
from braille_reader.deskew import correction_angle


def test_skew():
    page = Image.new("L", (640, 360), 255)
    assert correction_angle(page) == 0
    draw = ImageDraw.Draw(page)
    for y in range(90, 280, 42):
        for x in range(120, 510, 18):
            draw.rectangle((x, y, x+11, y+13), outline=0, width=3)
    for angle in (0, 10, -8):
        assert abs(correction_angle(page.rotate(angle, fillcolor=255)) + angle) < 1

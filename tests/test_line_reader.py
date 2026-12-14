from types import SimpleNamespace

from PIL import Image, ImageDraw
from braille_reader import ocr
from braille_reader.line_reader import line_boxes


def test_presentation(monkeypatch):
    page = Image.new("RGB", (800, 500), "white")
    draw = ImageDraw.Draw(page)
    draw.rectangle((40, 30, 760, 470), outline="black", width=6)
    assert not list(line_boxes(page))
    for y in (90, 150, 260, 320):
        for x in range(210, 590, 25):
            draw.rectangle((x, y, x+18, y+18), outline="black", width=3)
    boxes = list(line_boxes(page))
    assert len(boxes) == 4
    assert all(100 < left < 210 and 580 < right < 700 for left, _, right, _ in boxes)
    scores = iter([.95, .50, .96, .98])

    def recognize(array, use_det, use_cls):
        assert not use_det and not use_cls
        return SimpleNamespace(txts=["가"], scores=[next(scores)])

    monkeypatch.setenv("BRAILLE_PRESENTATION", "1")
    monkeypatch.setattr(ocr.config, "PROCESSED_PATH", None)
    monkeypatch.setattr(ocr, "_load_rapidocr", lambda: None)
    monkeypatch.setattr(ocr, "_rapid_engine", recognize)
    assert ocr.image_to_text(page, "rapidocr") == "가 (판독불가) 가 가"

from PIL import Image, ImageFilter


def correction_angle(image):
    """Estimate text skew by maximizing ink concentration along parallel rows."""
    import numpy as np

    gray = image.convert("L")
    gray.thumbnail((720, 720))
    # Ignore outer borders for estimation only. Keep the entire OCR image.
    w, h = gray.size
    gray = gray.crop((w//8, h//6, w-w//8, h-h//6))
    pixels = np.asarray(gray, dtype=np.int16)
    background = np.asarray(gray.filter(ImageFilter.BoxBlur(7)))
    y, x = np.nonzero((background > 80) & (background - pixels > 32))
    if len(x) < 150 or len(x) > pixels.size * .22:
        return 0.0

    def score(angle):
        rows = np.rint(y - x * np.tan(np.deg2rad(angle))).astype(int)
        counts = np.bincount(rows - rows.min()).astype(float)
        return counts @ counts

    angles = range(-16, 17)
    scores = [score(a) for a in angles]
    peak = angles[int(np.argmax(scores))]
    if abs(peak) == 16 or max(scores) < 1.18 * np.median(scores):
        return 0.0
    best = max((peak + i / 5 for i in range(-4, 5)), key=score)
    return best if abs(best) >= 1 and score(best) > score(0) * 1.06 else 0.0


def deskew(image):
    angle = correction_angle(image)
    print(f"[OCR] 기울기 보정 {angle:+.1f}도")
    if not angle:
        return image
    return image.convert("RGB").rotate(angle, resample=getattr(Image, "Resampling", Image).BICUBIC,
                                       expand=True, fillcolor="white")

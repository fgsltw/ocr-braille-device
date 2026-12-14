"""Optional single-column reader for centered, widely spaced presentation text."""
from PIL import ImageFilter


def line_boxes(image):
    import numpy as np

    gray = image.convert("L")
    w, h = gray.size
    a = np.asarray(gray, dtype=np.int16)
    bg = np.asarray(gray.filter(ImageFilter.BoxBlur(max(4, w // 65))))
    ink = (bg > 90) & (bg - a > 38)
    # Count strokes rather than dark pixels so a solid frame cannot create a line.
    core = ink[:, w//6:w-w//6]
    edges = np.count_nonzero(core[:, 1:] != core[:, :-1], axis=1)
    rows = np.flatnonzero(edges >= 10)
    for band in np.split(rows, np.where(np.diff(rows) > max(3, h//100))[0]+1):
        if len(band) < max(4, h//90):
            continue
        top, bottom = int(band[0]), int(band[-1])+1
        height = bottom - top
        if height > h * .25:
            continue
        cols = np.flatnonzero(ink[top:bottom].sum(axis=0) >= max(2, height*.08))
        if not len(cols):
            continue
        groups = np.split(cols, np.where(np.diff(cols) > height*1.5)[0]+1)
        group = max(groups, key=len)
        if group[-1]-group[0] < 2*height:
            continue
        pad = max(3, height//4)
        yield (max(0, int(group[0])-pad), max(0, top-pad),
               min(w, int(group[-1])+1+pad), min(h, bottom+pad))

"""Set each exercise SVG's viewBox to its own ink bbox so the figure fills the card."""
import pathlib, re, subprocess, tempfile
import numpy as np
from PIL import Image

W, H = 960, 720
OFFSETS = ["0s", "-1.9s"]


def render(svg, offset):
    tmp = pathlib.Path(tempfile.mkdtemp())
    html = ('<!doctype html><html><head><meta charset="utf-8"><style>'
            'html,body{margin:0;padding:0;background:#fff}svg{display:block;width:960px;height:720px}'
            f'*{{animation-play-state:paused!important;animation-delay:{offset}!important}}'
            '</style></head><body>' + svg + '</body></html>')
    hp = tmp / "v.html"; hp.write_text(html)
    png = tmp / "v.png"
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
                    "--hide-scrollbars", "--window-size=960,720",
                    "--virtual-time-budget=2200", f"--screenshot={png}", f"file://{hp}"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return np.asarray(Image.open(png).convert("RGB")).astype(int)


def ink_bbox(arrays):
    x0, y0, x1, y1 = W, H, 0, 0
    for a in arrays:
        lum = a.mean(axis=2)
        m = ((a[:, :, 0] - a[:, :, 2]) > 30) & (lum > 110)
        ys, xs = np.where(m)
        if not len(xs):
            continue
        x0, y0 = min(x0, xs.min()), min(y0, ys.min())
        x1, y1 = max(x1, xs.max() + 1), max(y1, ys.max() + 1)
    return x0, y0, x1, y1


def reframe(svg_path, pad=112, aspect=4 / 3):
    svg = pathlib.Path(svg_path).read_text()
    frames = [render(svg, o) for o in OFFSETS]
    x0, y0, x1, y1 = ink_bbox(frames)
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if w / h < aspect:
        w = h * aspect
    else:
        h = w / aspect
    w += 2 * pad; h += 2 * pad
    if w < 640:
        w, h = 640, 480
    if h < 480:
        h, w = 480, 640
    vx = max(0, min(W - w, cx - w / 2)); vy = max(0, min(H - h, cy - h / 2))
    w, h = min(w, W), min(h, H)
    new = re.sub(r'viewBox="[^"]*"', f'viewBox="{vx:.0f} {vy:.0f} {w:.0f} {h:.0f}"', svg, count=1)
    pathlib.Path(svg_path).write_text(new)
    return (vx, vy, w, h)


if __name__ == "__main__":
    import sys
    for p in sorted(pathlib.Path("out").glob("ex*.svg")):
        print(p.name, reframe(p))

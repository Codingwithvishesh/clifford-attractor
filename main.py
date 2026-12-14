"""
Clifford Attractor Silk - two lines of math that weave glowing silk
Millions of points jump around with  x' = sin(a*y) + c*cos(a*x)  and  y' = sin(b*x) + d*cos(b*y).
While the 4 numbers a, b, c, d slowly change, the silk keeps flowing.
Saves ONE vertical video (clifford_silk.mp4) in this same folder.
Run:  python main.py
Needs: pip install numpy pillow imageio imageio-ffmpeg
"""
import os

import numpy as np
from PIL import Image, ImageDraw
import imageio.v2 as imageio

import recorder                         # footer text and font

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:                       # IDLE / Jupyter have no __file__
    HERE = os.getcwd()

# ---------- settings ----------
FPS, SECONDS = 30, 16
FRAMES = FPS * SECONDS
GRID_W, GRID_H = 540, 960               # the picture is calculated at 540 x 960 and shown 2x bigger
POINTS = 260_000                        # points in the cloud
STEPS_PER_FRAME = 6                     # jumps of every point between two frames
BASE = (-1.5, 1.9, -0.7, 1.3)           # a, b, c, d  (try (-1.7, 1.3, -0.1, -1.21) for another family)
rng = np.random.default_rng(2)

X = rng.uniform(-1, 1, POINTS)
Y = rng.uniform(-1, 1, POINTS)


def params(u):
    """a, b, c, d at time u (0..1). After u = 1 they are back at the start, so the video loops."""
    a, b, c, d = BASE
    return (a + 0.15 * np.sin(2 * np.pi * u),
            b + 0.18 * np.sin(2 * np.pi * u + 1.0),
            c + 0.10 * np.sin(4 * np.pi * u + 0.5),
            d + 0.20 * np.sin(2 * np.pi * u + 2.0))


# ---------- colours: deep indigo -> violet -> magenta -> orange -> white ----------
STOPS = [0.0, 0.18, 0.42, 0.72, 1.0]
COLS = np.array([(5, 3, 15), (62, 16, 138), (214, 38, 140), (255, 150, 48), (255, 250, 232)], dtype=float)
LUT = np.stack([np.interp(np.linspace(0, 1, 1024), STOPS, COLS[:, c]) for c in range(3)], axis=1)

lo = hi = None


def frame(f):
    global X, Y, lo, hi
    u = f / FRAMES
    a, b, c, d = params(u)
    pts = []
    for _ in range(STEPS_PER_FRAME):
        X, Y = np.sin(a * Y) + c * np.cos(a * X), np.sin(b * X) + d * np.cos(b * Y)
        pts.append(np.c_[X, Y])
    p = np.concatenate(pts)
    new_lo, new_hi = np.percentile(p, 0.3, axis=0), np.percentile(p, 99.7, axis=0)
    lo = new_lo if lo is None else 0.9 * lo + 0.1 * new_lo           # smooth camera
    hi = new_hi if hi is None else 0.9 * hi + 0.1 * new_hi
    scale = min(GRID_W * 0.90 / (hi[0] - lo[0]), GRID_H * 0.60 / (hi[1] - lo[1]))
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    ix = ((p[:, 0] - cx) * scale + GRID_W / 2).astype(int)
    iy = (GRID_H * 0.47 - (p[:, 1] - cy) * scale).astype(int)
    ok = (ix >= 0) & (ix < GRID_W) & (iy >= 0) & (iy < GRID_H)
    hist = np.bincount(iy[ok] * GRID_W + ix[ok], minlength=GRID_W * GRID_H).reshape(GRID_H, GRID_W).astype(float)
    t = np.log1p(hist)
    t = np.clip(t / max(np.percentile(t[t > 0], 99.6), 1e-6), 0, 1) ** 0.9
    rgb = LUT[(t * 1023).astype(int)].astype(np.uint8)
    img = Image.fromarray(rgb).resize((GRID_W * 2, GRID_H * 2), Image.BICUBIC)
    draw = ImageDraw.Draw(img)
    draw.text((img.width / 2, 120), "C L I F F O R D   A T T R A C T O R", font=recorder._font(40),
              fill=(255, 255, 255), anchor="mm")
    draw.text((img.width / 2, 178), f"a {a:+.2f}   b {b:+.2f}   c {c:+.2f}   d {d:+.2f}", font=recorder._font(30),
              fill=(190, 190, 220), anchor="mm")
    return np.asarray(img)


# warm-up: let the cloud settle on the attractor
for _ in range(40):
    a, b, c, d = params(0)
    X, Y = np.sin(a * Y) + c * np.cos(a * X), np.sin(b * X) + d * np.cos(b * Y)

# ---------- render every frame straight into one mp4 ----------
out = os.path.join(HERE, "clifford_silk.mp4")
writer = imageio.get_writer(out, fps=FPS, codec="libx264", quality=None, macro_block_size=1,
                            pixelformat="yuv420p",
                            ffmpeg_params=["-crf", "22", "-maxrate", "10M", "-bufsize", "20M",
                                           "-preset", "medium", "-movflags", "+faststart"])
try:
    for f in range(FRAMES):
        writer.append_data(recorder.footer_array(frame(f)))
        if f % 30 == 0 or f == FRAMES - 1:
            print(f"Rendering frame {f + 1}/{FRAMES}", flush=True)
finally:
    writer.close()
print("Done ->", out)

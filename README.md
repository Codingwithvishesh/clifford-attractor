# Clifford Attractor Silk

Millions of points, two lines of math and four slowly changing numbers weave glowing silk in Python.

Part of the **100 Days of Code** series by **Coding with Vishesh** (@codingwithvishesh).

## Tech
numpy + pillow

## Setup
```bash
pip install pillow numpy imageio imageio-ffmpeg
```

## Run
```bash
python main.py
```

## Video (auto-saved)
When the run finishes, a vertical 1080x1920 (9:16) video named **clifford_silk.mp4** is saved in this same folder, ready to upload as an Instagram Reel.
The footer "made with ❤️ codingwithvishesh" is already added at the bottom of the video.
No window opens. Rendering takes about 2 to 3 minutes and the terminal shows the progress (`Rendering frame 1/480 ...`).

## How it works
Every point jumps with x' = sin(a·y) + c·cos(a·x) and y' = sin(b·x) + d·cos(b·y). Python draws where the points land, brightest where most of them land, while the four numbers a, b, c, d slowly change. The video loops perfectly.

## Settings (top of main.py)
- `BASE`: the starting a, b, c, d (try `(-1.7, 1.3, -0.1, -1.21)` for another family)
- `params()`: how much each number changes (large changes can make the attractor collapse)
- `POINTS`, `STEPS_PER_FRAME`: how many points and how many jumps per frame
- `COLS`: the 5 colors of the palette
- `SECONDS`, `FPS`: length and smoothness of the video

## Follow
Instagram: @codingwithvishesh

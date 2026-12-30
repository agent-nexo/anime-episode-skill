# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow"]
# ///
"""Check a take or a full cut.   uv run scripts/gate.py takes/A1.mp4 [more.mp4 ...]

Writes next to each video:
  NAME_shots.jpg  one labelled frame per shot (every 3 s in long shots)
  NAME_grid.jpg   two frames per second: look here for merged limbs, frozen people, drifting props
  NAME_open.jpg   the first 16 frames, numbered: shows on which frame the design board is gone
and prints the detected cuts (24 fps frame numbers) and the rhythm of the clip.
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
FPS = 24

def frames(f, vf, w, h, gray=False):
    c = 1 if gray else 3
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-an", "-vf", f"{vf},scale={w}:{h}", "-f", "rawvideo",
                        "-pix_fmt", "gray" if gray else "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, h, w, c)

def sheet(imgs, labels, cols, path):
    if not len(imgs): return
    h, w = imgs[0].shape[:2]
    s = Image.new("RGB", (cols * w, -(-len(imgs) // cols) * h)); d = ImageDraw.Draw(s)
    for k, (im, t) in enumerate(zip(imgs, labels)):
        x, y = k % cols * w, k // cols * h
        s.paste(Image.fromarray(im), (x, y)); d.text((x + 6, y + 4), t, fill="yellow", font_size=20, stroke_width=2, stroke_fill="black")
    s.save(path, quality=86); print("  ", path)

def find_cuts(a):
    d = np.abs(a[1:] - a[:-1]).mean((1, 2)); n = a[0].size
    hist = np.array([np.histogram(x, 32, (0, 256))[0] / n for x in a]); hd = np.abs(hist[1:] - hist[:-1]).sum(1)
    cuts = []
    for i in range(len(d)):
        near = np.median(d[max(0, i - 5):i + 6])
        if ((d[i] > 14 and hd[i] > .45) or (d[i] > 9 and d[i] > 2.2 * near + 3)) and (not cuts or i + 1 - cuts[-1] > 5): cuts.append(i + 1)
    return cuts, d

for f in sys.argv[1:] or sys.exit(__doc__):
    st = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "json", f], capture_output=True, check=True, text=True).stdout)["streams"][0]
    even = lambda x: max(2, round(x / 2) * 2)
    ratio = st["height"] / st["width"]; w = 480 if ratio < 1 else 270; h = even(w * ratio)
    a = frames(f, f"fps={FPS}", 192, even(192 * ratio), True)[..., 0].astype(np.float32)
    cuts, d = find_cuts(a); edges = [0, *cuts, len(a)]; L = np.diff(edges) / FPS
    print(f"{f}: {len(a) / FPS:.1f} s, {len(L)} shots, median {np.median(L):.1f} s, longest {L.max():.1f} s, "
          f"held frames {100 * (d < .25).mean():.0f}%, motion p90 {np.percentile(d, 90):.1f}")
    print("   cuts at frame:", cuts)
    base = f.rsplit(".", 1)[0]; label = lambda n: f"{n / FPS:.1f}s f{n}"
    pick = [int(s + (e - s) * (k + .5) / n) for s, e in zip(edges, edges[1:]) for n in [max(1, round((e - s) / (3 * FPS)))] for k in range(n)]
    sel = "+".join(f"eq(n\\,{p})" for p in pick)
    sheet(frames(f, f"fps={FPS},select='{sel}',setpts=N/{FPS}/TB", w, h), map(label, pick), 4, base + "_shots.jpg")
    if len(a) <= 60 * FPS:   # the dense sheet is for takes, not for whole episodes
        g = frames(f, f"fps={FPS},select='not(mod(n\\,12))',setpts=N/{FPS}/TB", w, h)
        sheet(g, [label(i * 12) for i in range(len(g))], 4, base + "_grid.jpg")
        o = frames(f, f"fps={FPS},trim=end_frame=16", w, h); sheet(o, [f"f{i}" for i in range(len(o))], 4, base + "_open.jpg")

#!/usr/bin/env python3
"""Render an original synthwave-style GTA fan reel (1080x1920 MP4 with original music).

Usage: python3 tools/render.py spec.json OUT_DIR

spec.json:
{
  "beats_per_slide": 6,            # optional, default 6 (about 3.5 s at 104 bpm)
  "handle": "@simple_gamer026",    # optional watermark
  "slides": [
    {"tag": "CONFIRMED", "title": "Hook title, under 8 words", "body": "Up to ~30 words."},
    {"big": "19", "title": "DAYS IN VICE CITY", "body": "..."},
    {"tag": "REPORTED", "title": "PS5 vs Xbox", "chart": {"unit": "%", "items": [["PS5", 74], ["Xbox", 26]]}},
    {"tag": "TIP", "title": "...", "body": "...", "photo": "/abs/path/photo.jpg"},
    {"title": "Follow for more GTA 6 news", "body": "Stay simple."}
  ]
}
"photo" (optional, any slide): full-screen photo background with a slow zoom, from tools/photos.py
(public domain / CC0 only, generic scenes, checked by eye: no people, logos, GTA art or screenshots).
Tags: CONFIRMED, RUMOR, LEAK, VIRAL, REPORTED, TIP, MEME, HIDDEN (a hidden hint the game does not tell you). No emoji on slides (the font has none).

Outputs in OUT_DIR: reel.mp4, cover.jpg (first slide still), slide_NN.jpg.
Graphics are drawn from scratch: no logos, art, screenshots or characters.
"""
import json
import math
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music  # noqa: E402

W, H = 1080, 1920
FPS = 30
HORIZON = 1300
FONT_DIR = "/usr/share/fonts/opentype/inter"
TAG_COLORS = {
    "CONFIRMED": (46, 204, 113),
    "RUMOR": (255, 170, 0),
    "LEAK": (255, 70, 70),
    "VIRAL": (0, 200, 255),
    "REPORTED": (160, 120, 255),
    "TIP": (0, 230, 180),
    "MEME": (255, 90, 200),
    "HIDDEN": (255, 200, 60),
}


def font(weight, size):
    for name in (f"InterDisplay-{weight}.otf", f"Inter-{weight}.otf"):
        p = os.path.join(FONT_DIR, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def wrap(draw, text, fnt, maxw):
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            test = (cur + " " + w).strip()
            if draw.textlength(test, font=fnt) <= maxw:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


# ---------- background ----------
def palm(draw, x, base_y, height, lean, color):
    pts = []
    for i in range(41):
        t = i / 40
        px = x + lean * (t ** 2) * height * 0.35
        py = base_y - t * height
        pts.append((px, py))
    for i, (px, py) in enumerate(pts):
        r = 16 - 7 * (i / 40)
        draw.ellipse([px - r, py - r, px + r, py + r], fill=color)
    tx, ty = pts[-1]
    for ang in range(0, 360, 40):
        a = math.radians(ang + 10)
        length = height * 0.42
        poly = [(tx, ty)]
        for j in range(1, 9):
            s = j / 8
            droop = (s ** 2) * length * 0.55
            px = tx + math.cos(a) * length * s
            py = ty - math.sin(a) * length * s * 0.6 + droop
            poly.append((px, py - 14 * (1 - s)))
        for j in range(8, 0, -1):
            s = j / 8
            droop = (s ** 2) * length * 0.55
            px = tx + math.cos(a) * length * s
            py = ty - math.sin(a) * length * s * 0.6 + droop
            poly.append((px, py + 14 * (1 - s)))
        draw.polygon(poly, fill=color)


def make_sky(seed):
    r = random.Random(seed)
    themes = [
        ((20, 4, 45), (120, 20, 110), (255, 90, 120)),
        ((8, 10, 50), (70, 20, 120), (255, 120, 80)),
        ((30, 0, 40), (160, 20, 90), (255, 160, 60)),
        ((5, 20, 55), (40, 40, 140), (255, 80, 160)),
    ]
    top, mid, low = r.choice(themes)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(HORIZON):
        t = y / HORIZON
        c = lerp(top, mid, t / 0.6) if t < 0.6 else lerp(mid, low, (t - 0.6) / 0.4)
        d.line([(0, y), (W, y)], fill=c)
    for y in range(HORIZON, H):
        t = (y - HORIZON) / (H - HORIZON)
        d.line([(0, y), (W, y)], fill=lerp((25, 5, 45), (8, 2, 18), t))
    # stars
    for _ in range(90):
        x, y = r.randrange(W), r.randrange(int(HORIZON * 0.55))
        b = r.randrange(120, 255)
        d.point((x, y), fill=(b, b, b))
    # sun with stripes
    sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sun)
    cx, cy, rad = W // 2, HORIZON - 120, 330
    for y in range(cy - rad, HORIZON):
        dy = y - cy
        if abs(dy) > rad:
            continue
        half = int(math.sqrt(rad * rad - dy * dy))
        t = (y - (cy - rad)) / (2 * rad)
        col = lerp((255, 230, 90), (255, 40, 140), t)
        band = (y - cy) > 0 and int((y - cy) / 26) % 2 == 1 and (y - cy) % 26 < 4 + (y - cy) // 30
        if not band:
            sd.line([(cx - half, y), (cx + half, y)], fill=col + (255,))
    glow = sun.filter(ImageFilter.GaussianBlur(40))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    img = Image.alpha_composite(img, sun)
    d = ImageDraw.Draw(img)
    # palms
    sil = (12, 2, 24)
    palm(d, r.randint(40, 140), HORIZON + 10, r.randint(620, 760), 1, sil)
    palm(d, r.randint(900, 1030), HORIZON + 10, r.randint(520, 680), -1, sil)
    if r.random() < 0.6:
        palm(d, r.randint(180, 260), HORIZON + 10, r.randint(380, 460), 1, sil)
    return img


def grid_frame(base, phase):
    img = base.copy()
    d = ImageDraw.Draw(img)
    col = (255, 60, 200, 255)
    vx = W // 2
    for i in range(-14, 15):
        x_bottom = vx + i * 160
        d.line([(vx + i * 14, HORIZON), (x_bottom, H)], fill=col, width=3)
    # horizontal lines with perspective, scrolling toward viewer
    for k in range(16):
        z = (k + phase) / 16.0
        y = HORIZON + (H - HORIZON) * (z ** 2.2)
        d.line([(0, y), (W, y)], fill=col, width=2 + int(3 * z))
    d.line([(0, HORIZON), (W, HORIZON)], fill=(255, 140, 230, 255), width=4)
    return img


# ---------- text layer ----------
def text_layer(slide, handle, index, total):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    maxw = W - 2 * 110
    blocks = []  # (kind, payload, height)

    tag = (slide.get("tag") or "").upper()
    if tag:
        f = font("Black", 40)
        tw = d.textlength(tag, font=f)
        blocks.append(("tag", (tag, f, tw), 76))

    if slide.get("big"):
        f = font("Black", 300)
        blocks.append(("big", (str(slide["big"]), f), 300))

    title = slide.get("title", "")
    if title:
        size = 92
        while True:
            f = font("Black", size)
            lines = wrap(d, title.upper(), f, maxw)
            if len(lines) <= 4 or size <= 56:
                break
            size -= 6
        blocks.append(("title", (lines, f, size), len(lines) * int(size * 1.08)))

    chart = slide.get("chart")
    if chart:
        items = chart["items"]
        blocks.append(("chart", chart, len(items) * 120))

    body = slide.get("body", "")
    if body:
        size = 50
        while True:
            f = font("SemiBold", size)
            lines = wrap(d, body, f, maxw)
            if len(lines) <= 7 or size <= 36:
                break
            size -= 4
        blocks.append(("body", (lines, f, size), len(lines) * int(size * 1.3)))

    gap = 40
    total_h = sum(b[2] for b in blocks) + gap * (len(blocks) - 1)
    pad = 70
    card_top = max(200, 640 - total_h // 2)
    card = [60, card_top - pad, W - 60, card_top + total_h + pad]
    d.rounded_rectangle(card, radius=48, fill=(10, 0, 25, 185), outline=(255, 80, 210, 230), width=4)

    y = card_top
    for kind, p, h in blocks:
        if kind == "tag":
            t, f, tw = p
            col = TAG_COLORS.get(t, (255, 255, 255))
            x0 = (W - tw) / 2 - 30
            d.rounded_rectangle([x0, y, x0 + tw + 60, y + 72], radius=36, fill=col)
            d.text((W / 2, y + 36), t, font=f, fill=(10, 0, 25), anchor="mm")
        elif kind == "big":
            t, f = p
            d.text((W / 2 + 6, y + 156), t, font=f, fill=(255, 40, 160), anchor="mm")
            d.text((W / 2, y + 150), t, font=f, fill=(255, 235, 120), anchor="mm")
        elif kind == "title":
            lines, f, size = p
            for i, line in enumerate(lines):
                ly = y + i * int(size * 1.08)
                d.text((W / 2 + 4, ly + 4), line, font=f, fill=(255, 40, 160), anchor="ma")
                d.text((W / 2, ly), line, font=f, fill=(255, 255, 255), anchor="ma")
        elif kind == "chart":
            items = p["items"]
            unit = p.get("unit", "")
            mx = max(v for _, v in items) or 1
            lf = font("Bold", 42)
            vf = font("Black", 46)
            for i, (label, val) in enumerate(items):
                by = y + i * 120
                d.text((110, by + 10), str(label), font=lf, fill=(255, 255, 255))
                bw = int((maxw - 10) * (val / mx))
                d.rounded_rectangle([110, by + 64, 110 + max(bw, 20), by + 104], radius=20,
                                    fill=lerp((255, 200, 80), (255, 50, 170), i / max(1, len(items) - 1)))
                vs = f"{val:g}{unit}"
                d.text((W - 110, by + 10), vs, font=vf, fill=(255, 235, 120), anchor="ra")
        elif kind == "body":
            lines, f, size = p
            for i, line in enumerate(lines):
                d.text((W / 2, y + i * int(size * 1.3)), line, font=f, fill=(235, 225, 255), anchor="ma")
        y += h + gap

    hf = font("Bold", 38)
    d.text((W / 2, H - 120), handle, font=hf, fill=(255, 255, 255, 220), anchor="mm")
    sf = font("Medium", 28)
    d.text((W / 2, H - 72), "fan page - not affiliated with Rockstar Games", font=sf,
           fill=(255, 255, 255, 150), anchor="mm")
    # progress dots
    for i in range(total):
        cx = W / 2 + (i - (total - 1) / 2) * 34
        c = (255, 255, 255, 230) if i == index else (255, 255, 255, 90)
        d.ellipse([cx - 8, 70 - 8, cx + 8, 70 + 8], fill=c)
    return layer


def photo_base(path):
    """Cover-crop a photo to a slightly larger canvas (for slow zoom), tint it neon, darken for text."""
    im = Image.open(path).convert("RGB")
    bw, bh = int(W * 1.12), int(H * 1.12)
    scale = max(bw / im.width, bh / im.height)
    im = im.resize((int(im.width * scale) + 1, int(im.height * scale) + 1), Image.LANCZOS)
    left, top = (im.width - bw) // 2, (im.height - bh) // 2
    im = im.crop((left, top, left + bw, top + bh))
    tint = Image.new("RGB", im.size, (110, 20, 140))
    im = Image.blend(im, tint, 0.22)
    shade = Image.new("L", im.size)
    sd = ImageDraw.Draw(shade)
    for y in range(bh):
        # darker at top and bottom where the text and handle sit
        t = y / bh
        v = int(150 * max(0.0, 1 - t / 0.55) + 170 * max(0.0, (t - 0.75) / 0.25))
        sd.line([(0, y), (bw, y)], fill=min(200, v))
    im.paste((8, 0, 20), mask=shade)
    return im


def photo_frame(base, progress):
    """Ken Burns: zoom from 1.12x to 1.0x across the slide."""
    z = 1.0 + 0.12 * (1 - progress)
    cw, ch = int(W * z), int(H * z)
    left, top = (base.width - cw) // 2, (base.height - ch) // 2
    return base.crop((left, top, left + cw, top + ch)).resize((W, H), Image.BILINEAR).convert("RGBA")


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def render(spec_path, out_dir):
    spec = json.load(open(spec_path))
    os.makedirs(out_dir, exist_ok=True)
    slides = spec["slides"]
    handle = spec.get("handle", "@simple_gamer026")
    seed = spec.get("seed", random.randrange(10 ** 9))
    bps = spec.get("beats_per_slide", 6)

    # music first, to get the beat
    total_guess = len(slides) * 3.6 + 1
    mix, beat = music.make(total_guess, seed=seed)
    slide_sec = beat * bps
    duration = slide_sec * len(slides)
    mix, beat = music.make(duration + 0.6, bpm=round(60 / beat), seed=seed)

    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "music.wav")
    music.write_wav(wav, mix)

    sky = make_sky(seed)
    grids = [grid_frame(sky, i / 24).convert("RGBA") for i in range(24)]
    layers = [text_layer(s, handle, i, len(slides)) for i, s in enumerate(slides)]
    photos = [photo_base(s["photo"]) if s.get("photo") else None for s in slides]

    # stills
    for i, layer in enumerate(layers):
        bg0 = photo_frame(photos[i], 1.0) if photos[i] else grids[0]
        still = Image.alpha_composite(bg0, layer).convert("RGB")
        still.save(os.path.join(out_dir, f"slide_{i + 1:02d}.jpg"), quality=92)
        if i == 0:
            still.save(os.path.join(out_dir, "cover.jpg"), quality=92)

    out = os.path.join(out_dir, "reel.mp4")
    frames = int(duration * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(frames):
        t = fi / FPS
        si = min(len(slides) - 1, int(t / slide_sec))
        local = t - si * slide_sec
        bg = photo_frame(photos[si], local / slide_sec) if photos[si] else grids[fi % 24]
        a = ease(local / 0.35)
        dy = int((1 - a) * 90)
        layer = layers[si]
        if a < 1:
            moved = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            moved.paste(layer, (0, dy))
            alpha = moved.getchannel("A").point(lambda v, a=a: int(v * a))
            moved.putalpha(alpha)
            layer = moved
        frame = Image.alpha_composite(bg, layer)
        # beat flash
        bt = (t % beat) / beat
        if bt < 0.08 and local > 0.35:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.04)
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg failed")
    print(json.dumps({"reel": out, "seconds": round(duration, 2), "slides": len(slides),
                      "cover": os.path.join(out_dir, "cover.jpg")}))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    render(sys.argv[1], sys.argv[2])

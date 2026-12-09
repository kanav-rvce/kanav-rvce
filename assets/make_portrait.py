"""Generate the animated terminal + ASCII portrait GIF for the profile README.
The portrait is converted from source/me_cutout.png (photo with background removed).

Usage:  python3 make_portrait.py          (writes portrait.gif next to this file)
Needs:  Pillow, numpy, and a monospace font (Menlo on macOS; falls back to DejaVu Sans Mono).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).with_name("portrait.gif")
SRC = Path(__file__).with_name("source") / "me_cutout.png"

# ---- layout -----------------------------------------------------------------
W, H = 760, 840
COLS, ROWS = 100, 56
FONT_SIZE = 11
TITLE_H = 34
PROMPT_H = 24
BG, WIN_BG, BORDER = (6, 8, 12), (13, 16, 23), (38, 43, 54)
FG, DIM, ACCENT = (205, 212, 224), (120, 128, 142), (110, 231, 183)
RAMP = " .'`^:;-~=+*cs#%@"


def load_font(size):
    for p in ("/System/Library/Fonts/Menlo.ttc",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONT, FONT_S = load_font(FONT_SIZE), load_font(11)
FONT_B = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 11, index=1)
CW = FONT.getlength("M")
CH = FONT_SIZE + 1.5


# ---- photo -> ASCII ---------------------------------------------------------------
def build_portrait():
    """Convert the background-removed photo (source/me_cutout.png, RGBA) to ASCII rows."""
    import cv2

    src = Image.open(SRC).convert("RGBA")
    rgb = np.asarray(src.convert("RGB"))
    alpha = np.asarray(src.split()[3], dtype=np.float32) / 255.0
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    # local contrast: lifts texture out of the very dark clothing so it survives the ramp
    lab[..., 0] = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(6, 6)).apply(lab[..., 0])
    lum = lab[..., 0].astype(np.float32) / 255.0
    alpha = cv2.erode((alpha > 0.5).astype(np.float32), np.ones((5, 5), np.uint8))  # trim halo
    # equalise brightness *within the person* so dark clothing keeps texture, then blend with local contrast
    inside = alpha > 0.5
    ranks = np.zeros_like(lum)
    ranks[inside] = np.argsort(np.argsort(lum[inside])) / max(inside.sum() - 1, 1)
    lum = np.clip(0.55 * ranks + 0.45 * lum, 0, 1)
    blur = cv2.GaussianBlur(lum, (0, 0), 9)
    lum = np.clip(lum + 1.1 * (lum - blur), 0, 1)  # unsharp: keeps glasses, brows, jawline readable
    lum = 0.15 + 0.85 * lum  # floor: anything inside the figure stays visible
    size = (COLS, ROWS)
    g = cv2.resize(lum * alpha, size, interpolation=cv2.INTER_AREA)
    m = cv2.resize(alpha, size, interpolation=cv2.INTER_AREA)
    idx = (np.clip(g, 0, 1) * (len(RAMP) - 1)).round().astype(int)
    idx[m < 0.5] = 0
    return ["".join(RAMP[i] for i in row).rstrip() for row in idx]


# ---- frame rendering ---------------------------------------------------------------
def window(title="kanav@github: ~$ ./portrait.sh"):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, 14, W - 15, H - 15], 12, fill=WIN_BG, outline=BORDER, width=1)
    d.line([(15, 14 + TITLE_H), (W - 16, 14 + TITLE_H)], fill=BORDER)
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        x = 34 + i * 20
        d.ellipse([x - 6, 31 - 6 + 0, x + 6, 31 + 6], fill=c)
    tw = FONT_S.getlength(title)
    d.text(((W - tw) / 2, 24), title, font=FONT_S, fill=DIM)
    return im, d


def frame(typed=None, lines=0, cursor=True, hot=True, whoami=0, scan=True):
    im, d = window()
    top = 14 + TITLE_H + 16
    left = (W - COLS * CW) / 2
    if typed is not None:
        d.text((34, top), "$ ", font=FONT_S, fill=ACCENT)
        d.text((34 + FONT_S.getlength("$ "), top), typed, font=FONT_S, fill=FG)
        if cursor and lines == 0:
            x = 34 + FONT_S.getlength("$ " + typed)
            d.rectangle([x + 1, top, x + 8, top + 13], fill=FG)
    py = top + 24
    for i in range(min(lines, ROWS)):
        is_head = hot and i == lines - 1 and lines < ROWS
        d.text((left, py + i * CH), PORTRAIT[i], font=FONT, fill=ACCENT if is_head else FG)
    if scan and 0 < lines < ROWS:  # faint scanline under the render head
        y = py + lines * CH
        d.line([(left, y), (left + COLS * CW, y)], fill=(34, 72, 62))
    # prompt
    by = H - 14 - PROMPT_H
    if whoami:
        d.line([(15, by - 8), (W - 16, by - 8)], fill=BORDER)
        p = "kanav@github:~$ "
        d.text((34, by), p, font=FONT_S, fill=ACCENT)
        cmd = "whoami"[: max(0, whoami)]
        x = 34 + FONT_S.getlength(p)
        d.text((x, by), cmd, font=FONT_S, fill=FG)
        x += FONT_S.getlength(cmd)
        if whoami >= 7:
            x += FONT_S.getlength("  ")
            d.text((x, by), "Kanav Bansal", font=FONT_B, fill=(255, 255, 255))
            x += FONT_B.getlength("Kanav Bansal")
        if cursor:
            d.rectangle([x + 3, by, x + 10, by + 13], fill=FG)
    return im


def build_frames():
    F = []  # (image, duration_ms)
    window_only = frame(typed=None, lines=0, scan=False)
    F += [(window_only, 600)]
    cmd = "./portrait.sh"
    for i in range(1, len(cmd) + 1):
        F.append((frame(typed=cmd[:i], cursor=True), 70))
    for blink in (True, False, True):
        F.append((frame(typed=cmd, cursor=blink), 180))
    F.append((frame(typed=cmd, cursor=False), 200))
    n = len(PORTRAIT)
    step = 2
    for ln in range(step, n + step, step):
        F.append((frame(typed=cmd, lines=min(ln, n), cursor=False), 55))
    F.append((frame(typed=cmd, lines=n, cursor=False, hot=False), 500))
    for i in range(1, 7):  # type whoami
        F.append((frame(typed=cmd, lines=n, cursor=False, hot=False, whoami=i), 90))
    F.append((frame(typed=cmd, lines=n, cursor=False, hot=False, whoami=7), 120))
    # final held state: blinking cursor, loops after a long pause
    F.append((frame(typed=cmd, lines=n, cursor=True, hot=False, whoami=7), 900))
    F.append((frame(typed=cmd, lines=n, cursor=False, hot=False, whoami=7), 700))
    F.append((frame(typed=cmd, lines=n, cursor=True, hot=False, whoami=7), 900))
    F.append((frame(typed=cmd, lines=n, cursor=False, hot=False, whoami=7), 3000))
    return F


if __name__ == "__main__":
    PORTRAIT = build_portrait()
    print("\n".join(PORTRAIT))
    frames = build_frames()
    # one shared 32-colour palette keeps the GIF small
    pal = frames[-1][0].quantize(colors=64, method=Image.Quantize.MAXCOVERAGE)
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im, _ in frames]
    q[0].save(OUT, save_all=True, append_images=q[1:], duration=[ms for _, ms in frames],
              loop=0, optimize=True, disposal=1)
    print(f"{len(frames)} frames, {OUT.stat().st_size / 1024:.0f} KB -> {OUT}")

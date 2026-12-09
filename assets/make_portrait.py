"""Generate the animated terminal + ASCII portrait GIF for the profile README.

Usage:  python3 make_portrait.py          (writes portrait.gif next to this file)
Needs:  Pillow, numpy, and a monospace font (Menlo on macOS; falls back to DejaVu Sans Mono).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).with_name("portrait.gif")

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


# ---- procedural developer portrait -> ASCII -----------------------------------
def build_portrait():
    """Draw a stylised bust (hair, glasses, hoodie, headphones) and map it to characters."""
    S = 8  # supersample per cell
    w, h = COLS * S, int(ROWS * S * CH / CW)  # keep cell aspect so the figure isn't squashed
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    cx = w // 2
    u = h / 100.0  # unit = 1% of height

    # shoulders / hoodie
    d.ellipse([cx - 44 * u, 74 * u, cx + 44 * u, 140 * u], fill=95)
    d.polygon([(cx - 14 * u, 74 * u), (cx, 94 * u), (cx + 14 * u, 74 * u)], fill=60)  # hood opening
    d.line([(cx - 5 * u, 86 * u), (cx - 6 * u, 104 * u)], fill=190, width=int(.8 * u))  # drawstrings
    d.line([(cx + 5 * u, 86 * u), (cx + 6 * u, 104 * u)], fill=190, width=int(.8 * u))
    d.arc([cx - 30 * u, 78 * u, cx + 30 * u, 120 * u], 200, 340, fill=150, width=int(1 * u))
    # neck
    d.rectangle([cx - 7 * u, 62 * u, cx + 7 * u, 80 * u], fill=70)
    # head
    d.ellipse([cx - 17 * u, 22 * u, cx + 17 * u, 70 * u], fill=105)
    d.ellipse([cx - 19.5 * u, 41 * u, cx - 15.5 * u, 53 * u], fill=90)  # ears
    d.ellipse([cx + 15.5 * u, 41 * u, cx + 19.5 * u, 53 * u], fill=90)
    # hair (dark mass with highlight strands)
    d.pieslice([cx - 21 * u, 14 * u, cx + 21 * u, 58 * u], 180, 360, fill=235)
    d.rectangle([cx - 21 * u, 36 * u, cx - 16 * u, 44 * u], fill=235)
    d.rectangle([cx + 16 * u, 36 * u, cx + 21 * u, 44 * u], fill=235)
    for k in range(-4, 5):
        d.line([(cx + k * 3.5 * u, 19 * u), (cx + k * 4.2 * u, 33 * u)], fill=120, width=int(.9 * u))
    d.polygon([(cx - 16 * u, 34 * u), (cx + 16 * u, 34 * u), (cx + 12 * u, 40 * u), (cx - 12 * u, 38 * u)], fill=225)
    # glasses
    for sx in (-1, 1):
        x0 = cx + sx * 8.5 * u
        d.rounded_rectangle([x0 - 6.5 * u, 45.5 * u, x0 + 6.5 * u, 56 * u], 2.5 * u, outline=255, width=int(2.1 * u))
        d.ellipse([x0 - 1.4 * u, 49.5 * u, x0 + 1.4 * u, 52.5 * u], fill=0)  # eyes
    d.line([(cx - 2.5 * u, 49 * u), (cx + 2.5 * u, 49 * u)], fill=255, width=int(1 * u))
    # brows, nose, mouth
    for sx in (-1, 1):
        x0 = cx + sx * 8.5 * u
        d.line([(x0 - 5 * u, 43 * u), (x0 + 5 * u, 42.5 * u)], fill=215, width=int(1.4 * u))
    d.line([(cx, 52 * u), (cx - 1.5 * u, 59 * u), (cx + 1.5 * u, 59.5 * u)], fill=200, width=int(1 * u))
    d.arc([cx - 6 * u, 60 * u, cx + 6 * u, 67 * u], 20, 160, fill=210, width=int(1.3 * u))
    # headphones
    d.arc([cx - 24 * u, 12 * u, cx + 24 * u, 66 * u], 190, 350, fill=240, width=int(2.2 * u))
    for sx in (-1, 1):
        d.rounded_rectangle([cx + sx * 22.5 * u - 3.2 * u, 38 * u, cx + sx * 22.5 * u + 3.2 * u, 55 * u],
                            2 * u, fill=250)

    img = img.filter(ImageFilter.GaussianBlur(S * 0.4))
    a = np.asarray(img.resize((COLS, ROWS), Image.LANCZOS), dtype=float) / 255.0
    # shading: light from upper-left + film grain so it reads as rendered, not flat
    yy, xx = np.mgrid[0:ROWS, 0:COLS]
    a = a * (0.82 + 0.18 * (1 - xx / COLS)) + np.random.default_rng(7).normal(0, 0.012, a.shape) * (a > 0.05)
    a = np.clip(a, 0, 1) ** 0.85
    idx = (a * (len(RAMP) - 1)).round().astype(int)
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

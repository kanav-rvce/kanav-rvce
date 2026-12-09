"""Render the name banner and the contact badges (PNG @2x) used by the profile README.

Usage: python3 make_banner.py   (writes banner.png, badge-linkedin.png, badge-email.png next to this file)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
SC = 2  # render at 2x for crisp text on retina screens
BG, BORDER = (13, 16, 23), (38, 43, 54)
ACCENT, WHITE, DIM = (110, 231, 183), (244, 247, 252), (128, 136, 150)


def font(path, size, index=0):
    return ImageFont.truetype(path, size * SC, index=index)


MENLO = "/System/Library/Fonts/Menlo.ttc"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"  # index 0 Bold, 2 Demi Bold on macOS


def spaced(d, xy, text, f, fill, tracking, anchor="l"):
    """Draw text with letter-spacing; anchor 'm' centres it on xy[0]."""
    widths = [f.getlength(c) + tracking * SC for c in text]
    total = sum(widths) - tracking * SC
    x = xy[0] - (total / 2 if anchor == "m" else 0)
    for c, w in zip(text, widths):
        d.text((x, xy[1]), c, font=f, fill=fill)
        x += w
    return total


def banner():
    W, H, GAP = 520, 124, 26  # GAP = transparent space above, separates it from the terminal window
    im = Image.new("RGBA", (W * SC, (H + GAP) * SC), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([SC, (GAP + 1) * SC, (W - 2) * SC, (GAP + H - 2) * SC], 12 * SC, fill=BG + (255,),
                        outline=BORDER + (255,), width=SC)  # closed on all four sides
    cx = W * SC / 2
    spaced(d, (cx, (GAP + 16) * SC), "KANAV BANSAL", font(AVENIR, 32, 0), WHITE, 6, "m")
    spaced(d, (cx, (GAP + 64) * SC), "BACKEND ENGINEER  /  GENERATIVE AI", font(MENLO, 11, 1), ACCENT, 2.6, "m")
    d.line([(cx - 24 * SC, (GAP + 88) * SC), (cx + 24 * SC, (GAP + 88) * SC)], fill=BORDER, width=SC)
    spaced(d, (cx, (GAP + 98) * SC), "B.E. COMPUTER SCIENCE  ·  RV COLLEGE OF ENGINEERING, BANGALORE",
           font(MENLO, 8, 0), DIM, 1.1, "m")
    im.save(HERE / "banner.png", optimize=True)


def badge(name, label, value, color, icon):
    H, pad = 46, 18
    fl, fv = font(MENLO, 15, 1), font(MENLO, 15, 1)
    lw = int(sum(fl.getlength(c) + 2 * SC for c in label) + (pad * 2 + 30) * SC)
    vw = int(sum(fv.getlength(c) + 2 * SC for c in value) + pad * 2 * SC)
    im = Image.new("RGB", (lw + vw, H * SC), color)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, lw, H * SC], fill=(58, 58, 63))
    ix, iy = pad * SC, (H - 20) * SC // 2
    icon(d, ix, iy)
    spaced(d, ((pad + 30) * SC, (H - 17) * SC // 2), label, fl, (235, 235, 240), 1)
    spaced(d, (lw + pad * SC, (H - 17) * SC // 2), value, fv, (255, 255, 255), 1)
    im.save(HERE / name, optimize=True)
    return im.size


def icon_in(d, x, y):
    s = 20 * SC
    d.rounded_rectangle([x, y, x + s, y + s], 3 * SC, fill=(235, 235, 240))
    f = font(MENLO, 14, 1)
    d.text((x + 3.5 * SC, y + 1.5 * SC), "in", font=f, fill=(58, 58, 63))


def icon_mail(d, x, y):
    s = 22 * SC
    h = 16 * SC
    y += 2 * SC
    d.rounded_rectangle([x, y, x + s, y + h], 2 * SC, outline=(235, 235, 240), width=2 * SC)
    d.line([(x + 1.5 * SC, y + 2 * SC), (x + s / 2, y + h * .62), (x + s - 1.5 * SC, y + 2 * SC)],
           fill=(235, 235, 240), width=2 * SC)


if __name__ == "__main__":
    banner()
    print(badge("badge-linkedin.png", "LINKEDIN", "KANAV BANSAL", (47, 95, 191), icon_in))
    print(badge("badge-email.png", "EMAIL", "KANAV.RVCE@GMAIL.COM", (194, 73, 59), icon_mail))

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
    W, H, GAP, PAD = 430, 98, 30, 4  # GAP: clear space above (keeps it off the terminal border); PAD: room so no edge is clipped
    im = Image.new("RGBA", (W * SC, (H + 2 * GAP + PAD) * SC), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top, bot = GAP * SC, (GAP + H) * SC
    d.rounded_rectangle([PAD * SC, top, (W - PAD) * SC, bot], 10 * SC, fill=BG + (255,),
                        outline=(70, 77, 92, 255), width=2 * SC)  # visible border on all four sides
    cx = W * SC / 2
    spaced(d, (cx, top + 13 * SC), "KANAV BANSAL", font(AVENIR, 25, 0), WHITE, 5, "m")
    spaced(d, (cx, top + 50 * SC), "BACKEND ENGINEERING  /  GENERATIVE AI", font(MENLO, 9, 1), ACCENT, 2.2, "m")
    d.line([(cx - 18 * SC, top + 69 * SC), (cx + 18 * SC, top + 69 * SC)], fill=BORDER, width=SC)
    spaced(d, (cx, top + 77 * SC), "B.E. COMPUTER SCIENCE  ·  RV COLLEGE OF ENGINEERING, BANGALORE",
           font(MENLO, 7, 0), DIM, 0.9, "m")
    im.save(HERE / "name-card.png", optimize=True)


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

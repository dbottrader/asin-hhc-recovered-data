#!/usr/bin/env python3
"""Build the corrected still for the BUILD GROW EARN remake.

Adds a third golden infinity-style loop containing EARN below the existing
BUILD/GROW loops, in the same gold glowing serif style. Also builds the
overlay assets (beam glow, orb glow, scrolling particles) for the ffmpeg
animation pass. All text is drawn with PIL (deterministic, exact spelling).
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 784, 1168
BASE = "/home/hatch/workspace/grok-video/frames/f0.png"
WORK = "/home/hatch/workspace/grok-video/work"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

GOLD = (255, 205, 100)
GOLD_BRIGHT = (255, 226, 150)
GOLD_DEEP = (255, 165, 40)


def draw_tracked(draw, center, text, font, fill, tracking=10):
    """Draw text with letter tracking, centered on `center`."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = center[0] - total / 2
    y = center[1]
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking
    return total


def main():
    base = Image.open(BASE).convert("RGB")
    assert base.size == (W, H), base.size

    # --- EARN ring geometry: centered on the beam, below the infinity loops ---
    cx, cy = 392, 648
    rx, ry = 168, 66
    bbox = [cx - rx, cy - ry, cx + rx, cy + ry]

    # Dark backing so the gold reads over the bright beam/trunk — soft-edged:
    # draw a solid dark ellipse, then blur it into a radial fade.
    backing = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(backing)
    bd.ellipse([bbox[0] - 14, bbox[1] - 10, bbox[2] + 14, bbox[3] + 10],
               fill=(6, 8, 24, 150))
    backing = backing.filter(ImageFilter.GaussianBlur(22))
    base = Image.alpha_composite(base.convert("RGBA"), backing)

    # Ring glow (blurred copy) + sharp ring.
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse(bbox, outline=GOLD_DEEP + (255,), width=5)
    rd.ellipse([bbox[0] + 9, bbox[1] + 9, bbox[2] - 9, bbox[3] - 9],
               outline=(255, 235, 170, 220), width=2)
    glow = ring.filter(ImageFilter.GaussianBlur(10))
    base = Image.alpha_composite(base, glow)
    base = Image.alpha_composite(base, ring)

    # Diamond flourishes left/right of the ring.
    fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    for dx in (-rx - 34, rx + 34):
        px, py, s = cx + dx, cy, 9
        fd.polygon([(px, py - s), (px + s, py), (px, py + s), (px - s, py)],
                   fill=GOLD + (255,))
    base = Image.alpha_composite(base, fl)

    # EARN text: glow layer + sharp layer, letterspaced serif gold.
    font = ImageFont.truetype(SERIF, 60)
    tmp = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    tw = sum(tmp.textlength(ch, font=font) for ch in "EARN") + 10 * 3
    ascent, descent = font.getmetrics()
    text_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(text_layer)
    draw_tracked(td, (cx, cy - ascent // 2 - 4), "EARN", font, GOLD_BRIGHT + (255,), 10)
    text_glow = text_layer.filter(ImageFilter.GaussianBlur(7))
    # Tint the glow deeper gold.
    glow_gold = Image.new("RGBA", (W, H), GOLD_DEEP + (0,))
    glow_gold.putalpha(text_glow.split()[3])
    base = Image.alpha_composite(base, glow_gold)
    base = Image.alpha_composite(base, text_layer)

    base.convert("RGB").save(f"{WORK}/still_corrected.png")
    print("saved still_corrected.png")

    # --- Beam glow: vertical soft gold strip, 140x1168 ---
    beam = Image.new("RGBA", (140, H), (0, 0, 0, 0))
    bd2 = ImageDraw.Draw(beam)
    for x in range(140):
        d = abs(x - 70) / 70.0
        a = int(70 * (1 - d) ** 2)
        bd2.line([(x, 0), (x, H)], fill=(255, 195, 90, a))
    beam.save(f"{WORK}/beam.png")

    # --- Orb glow: radial gold gradient, 240x240 ---
    orb = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb)
    for r in range(120, 0, -1):
        a = int(150 * (1 - r / 120) ** 1.6)
        od.ellipse([120 - r, 120 - r, 120 + r, 120 + r], fill=(255, 205, 100, a))
    # Bright core.
    od.ellipse([100, 100, 140, 140], fill=(255, 240, 200, 220))
    orb.save(f"{WORK}/orbglow.png")

    # --- Particles: tileable vertical strip, 784x2336 (pattern repeats each 1168) ---
    rnd = random.Random(7)
    pat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pat)
    for _ in range(70):
        x = rnd.randint(10, W - 10)
        y = rnd.randint(10, H - 10)
        r = rnd.choice([1, 1, 2, 2, 3])
        a = rnd.randint(70, 170)
        pd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 215, 130, a))
    tall = Image.new("RGBA", (W, H * 2), (0, 0, 0, 0))
    tall.paste(pat, (0, 0))
    tall.paste(pat, (0, H))
    tall.save(f"{WORK}/particles_tall.png")
    print("saved overlays")


if __name__ == "__main__":
    main()

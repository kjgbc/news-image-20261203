#!/usr/bin/env python3
"""Sum up 3 December 2026's world news in one image.

Writes output/entry.png (1024x1024 PNG, deterministic, no network).
Stories verified from Dec-3 2026 reporting (10things.news daily brief,
Stovall Report morning brief, BBC/Al Jazeera via daily briefs, KCNA/CSIS):
  1. Russia's massive Dec 2-3 air strikes on Ukraine kill at least 24 and
     damage the German embassy in Kyiv; US Secretary of State Marco Rubio
     warns the war risks widening after Russian missiles hit Poland.
  2. Nvidia scandal: CEO Jensen Huang testifies to the US Senate as
     lawmakers say export-controlled AI chips were diverted to China;
     his top lawyer's testimony contradicted him.
  3. Kim Jong Un wraps his first state visit to China (1-3 Dec), greeted
     with a 21-gun salute; he calls ties with China North Korea's
     "first strategic task".
Ticker: oil Brent $92.11 / WTI $86.60 amid the Iran conflict; yen breaks
160 per dollar as Japan and US finance chiefs plan currency talks.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "entry.png")

INK = (17, 24, 39)
NAVY = (13, 42, 84)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
PAPER = (250, 247, 240)
LIGHT = (235, 231, 222)
GREY = (90, 96, 108)
WHITE = (255, 255, 255)
TEAL = (14, 116, 144)


def font(name, size):
    candidates = {
        "bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"],
        "regular": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"],
        "serif": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
                  "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"],
        "serif_bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                       "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"],
    }
    for path in candidates[name]:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, text, fnt, color, max_w, leading):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ---
    d.rectangle([0, 0, W, 148], fill=NAVY)
    d.rectangle([0, 148, W, 154], fill=GOLD)
    d.text((48, 22), "THE WORLD  •  THURSDAY 3 DECEMBER 2026",
           font=font("bold", 34), fill=WHITE)
    d.text((48, 78), "World news in one image  —  the day in three stories",
           font=font("regular", 28), fill=(205, 214, 232))

    # --- Story 1: Ukraine strikes (lead, with a burst icon) ---
    y = 182
    d.rectangle([40, y, 984, y + 330], fill=WHITE, outline=LIGHT, width=2)
    d.rectangle([40, y, 984, y + 8], fill=RED)
    # explosion burst icon
    cx, cy = 120, y + 115
    pts = []
    import math
    for i in range(16):
        r = 62 if i % 2 == 0 else 30
        a = math.pi * i / 8
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=GOLD, outline=NAVY)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=RED)
    d.text((196, y + 26), "UKRAINE  •  WAR IN EUROPE",
           font=font("bold", 24), fill=RED)
    y2 = draw_text_block(d, 196, y + 62,
                         "Russian strikes kill 24 as Rubio warns war may widen",
                         font("serif_bold", 44), INK, 760, 54)
    draw_text_block(d, 196, y2 + 8,
                    "Massive Dec 2-3 strikes — the deadliest since late "
                    "November — damaged the German embassy in Kyiv.",
                    font("regular", 27), GREY, 760, 36)

    # --- Story 2: Nvidia chip scandal ---
    y = 540
    d.rectangle([40, y, 496, y + 250], fill=WHITE, outline=LIGHT, width=2)
    d.rectangle([40, y, 496, y + 8], fill=TEAL)
    # chip icon
    d.rectangle([76, y + 62, 156, y + 126], fill=NAVY)
    d.rectangle([96, y + 80, 136, y + 108], fill=WHITE)
    for px in (92, 116, 140):
        d.line([(px, y + 52), (px, y + 62)], fill=NAVY, width=5)
        d.line([(px, y + 126), (px, y + 136)], fill=NAVY, width=5)
    for py in (78, 94, 110):
        d.line([(60, py), (76, py)], fill=NAVY, width=5)
        d.line([(156, py), (172, py)], fill=NAVY, width=5)
    d.text((64, y + 26), "TECH  •  UNITED STATES", font=font("bold", 22), fill=TEAL)
    draw_text_block(d, 64, y + 150,
                    "Nvidia grilled as AI chips diverted to China",
                    font("serif_bold", 27), INK, 408, 34)

    # --- Story 3: Kim's state visit to China ---
    x = 528
    d.rectangle([x, y, 984, y + 250], fill=WHITE, outline=LIGHT, width=2)
    d.rectangle([x, y, 984, y + 8], fill=GOLD)
    # train icon
    d.rectangle([x + 56, y + 56, x + 176, y + 126], fill=NAVY)
    d.rectangle([x + 70, y + 70, x + 106, y + 92], fill=WHITE)
    d.rectangle([x + 118, y + 70, x + 162, y + 92], fill=WHITE)
    d.ellipse([x + 76, y + 118, x + 96, y + 138], fill=INK)
    d.ellipse([x + 136, y + 118, x + 156, y + 138], fill=INK)
    d.line([(x + 40, y + 146), (x + 192, y + 146)], fill=NAVY, width=4)
    d.text((x + 24, y + 26), "ASIA  •  DIPLOMACY", font=font("bold", 22), fill=(146, 110, 8))
    draw_text_block(d, x + 24, y + 164,
                    "Kim ends first state visit to China in 44 years",
                    font("serif_bold", 26), INK, 408, 28)

    # --- ticker ---
    y = 812
    d.rectangle([40, y, 984, y + 116], fill=NAVY)
    d.text((64, y + 14), "ALSO TODAY", font=font("bold", 24), fill=GOLD)
    draw_text_block(d, 64, y + 48,
                    "Oil jumps on Iran tensions: Brent $92.11, WTI $86.60  •  "
                    "Yen breaks 160 per dollar as Tokyo and Washington plan currency talks",
                    font("regular", 25), WHITE, 896, 31)

    # --- footer ---
    d.text((48, 946), "3 December 2026  •  Sources: BBC / Al Jazeera / KCNA / CSIS / Stovall Report",
           font=font("regular", 22), fill=GREY)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()

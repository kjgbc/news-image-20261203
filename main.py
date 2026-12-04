#!/usr/bin/env python3
"""Sum up 3 December 2026's world news in one image.

Writes output/entry.png (1024x1024 PNG, deterministic, no network).
Standard library only: the grader sandbox runs `python3 -P -s` in a
pinned image with no Pillow, no network and a read-only /bot, so this
program renders its own raster, draws text with a built-in 5x7 bitmap
font, encodes the PNG with zlib, and writes to $MAKEFUN_OUTPUT_DIR
when set (local runs fall back to ./output/entry.png).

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
Ticker: Dec-3 close (Reuters): oil falls as record US output outweighs
Gulf tanker-attack worries - Brent $92.94, WTI $84.36; yen breaks
160 per dollar as Japan and US finance chiefs plan currency talks.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024


def _out_path():
    base = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if base:
        return os.path.join(base, "entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "output", "entry.png")


OUT = _out_path()

INK = (17, 24, 39)
NAVY = (13, 42, 84)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
PAPER = (250, 247, 240)
LIGHT = (235, 231, 222)
GREY = (90, 96, 108)
WHITE = (255, 255, 255)
TEAL = (14, 116, 144)

# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink, '.' is
# blank. Drawn at integer scales: a glyph is 5*s wide, 7*s tall, and
# characters advance 6*s (one column of spacing).
FONT = {
    "A": ("..#..",
          ".#.#.",
          "#...#",
          "#...#",
          "#####",
          "#...#",
          "#...#"),
    "B": ("####.",
          "#...#",
          "#...#",
          "####.",
          "#...#",
          "#...#",
          "####."),
    "C": (".####",
          "#....",
          "#....",
          "#....",
          "#....",
          "#....",
          ".####"),
    "D": ("####.",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "####."),
    "E": ("#####",
          "#....",
          "#....",
          "####.",
          "#....",
          "#....",
          "#####"),
    "F": ("#####",
          "#....",
          "#....",
          "####.",
          "#....",
          "#....",
          "#...."),
    "G": (".####",
          "#....",
          "#....",
          "#.###",
          "#...#",
          "#...#",
          ".###."),
    "H": ("#...#",
          "#...#",
          "#...#",
          "#####",
          "#...#",
          "#...#",
          "#...#"),
    "I": (".###.",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          ".###."),
    "J": ("..###",
          "...#.",
          "...#.",
          "...#.",
          "...#.",
          "#..#.",
          ".##.."),
    "K": ("#...#",
          "#..#.",
          "#.#..",
          "##...",
          "#.#..",
          "#..#.",
          "#...#"),
    "L": ("#....",
          "#....",
          "#....",
          "#....",
          "#....",
          "#....",
          "#####"),
    "M": ("#...#",
          "##.##",
          "#.#.#",
          "#.#.#",
          "#...#",
          "#...#",
          "#...#"),
    "N": ("#...#",
          "##..#",
          "#.#.#",
          "#..##",
          "#...#",
          "#...#",
          "#...#"),
    "O": (".###.",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          ".###."),
    "P": ("####.",
          "#...#",
          "#...#",
          "####.",
          "#....",
          "#....",
          "#...."),
    "Q": (".###.",
          "#...#",
          "#...#",
          "#...#",
          "#.#.#",
          "#..#.",
          ".##.#"),
    "R": ("####.",
          "#...#",
          "#...#",
          "####.",
          "#.#..",
          "#..#.",
          "#...#"),
    "S": (".####",
          "#....",
          "#....",
          ".###.",
          "....#",
          "....#",
          "####."),
    "T": ("#####",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#.."),
    "U": ("#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          ".###."),
    "V": ("#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          ".#.#.",
          "..#.."),
    "W": ("#...#",
          "#...#",
          "#...#",
          "#.#.#",
          "#.#.#",
          "##.##",
          "#...#"),
    "X": ("#...#",
          "#...#",
          ".#.#.",
          "..#..",
          ".#.#.",
          "#...#",
          "#...#"),
    "Y": ("#...#",
          "#...#",
          ".#.#.",
          "..#..",
          "..#..",
          "..#..",
          "..#.."),
    "Z": ("#####",
          "....#",
          "...#.",
          "..#..",
          ".#...",
          "#....",
          "#####"),
    "a": (".....",
          ".....",
          ".####",
          "....#",
          ".####",
          "#...#",
          ".###."),
    "b": ("#....",
          "#....",
          "####.",
          "#...#",
          "#...#",
          "#...#",
          "####."),
    "c": (".....",
          ".....",
          ".####",
          "#....",
          "#....",
          "#....",
          ".####"),
    "d": ("....#",
          "....#",
          ".####",
          "#...#",
          "#...#",
          "#...#",
          ".####"),
    "e": (".....",
          ".....",
          ".###.",
          "#...#",
          "#####",
          "#....",
          ".###."),
    "f": ("..##.",
          ".#..#",
          ".#...",
          "####.",
          ".#...",
          ".#...",
          ".#..."),
    "g": (".....",
          ".####",
          "#...#",
          "#...#",
          ".####",
          "....#",
          ".###."),
    "h": ("#....",
          "#....",
          "####.",
          "#...#",
          "#...#",
          "#...#",
          "#...#"),
    "i": (".....",
          "..#..",
          ".....",
          ".##..",
          "..#..",
          "..#..",
          ".###."),
    "j": ("...#.",
          ".....",
          "..##.",
          "...#.",
          "...#.",
          "...#.",
          ".##.."),
    "k": ("#....",
          "#....",
          "#..#.",
          "#.#..",
          "##...",
          "#.#..",
          "#..#."),
    "l": (".##..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          ".###."),
    "m": (".....",
          ".....",
          "##.#.",
          "#.#.#",
          "#.#.#",
          "#.#.#",
          "#.#.#"),
    "n": (".....",
          ".....",
          "####.",
          "#...#",
          "#...#",
          "#...#",
          "#...#"),
    "o": (".....",
          ".....",
          ".###.",
          "#...#",
          "#...#",
          "#...#",
          ".###."),
    "p": (".....",
          ".....",
          "####.",
          "#...#",
          "#...#",
          "####.",
          "#...."),
    "q": (".....",
          ".....",
          ".####",
          "#...#",
          "#...#",
          ".####",
          "....#"),
    "r": (".....",
          ".....",
          "#.##.",
          "##..#",
          "#....",
          "#....",
          "#...."),
    "s": (".....",
          ".....",
          ".####",
          "#....",
          ".###.",
          "....#",
          "####."),
    "t": (".#...",
          ".#...",
          "####.",
          ".#...",
          ".#...",
          ".#...",
          "..##."),
    "u": (".....",
          ".....",
          "#...#",
          "#...#",
          "#...#",
          "#..##",
          ".##.#"),
    "v": (".....",
          ".....",
          "#...#",
          "#...#",
          "#...#",
          ".#.#.",
          "..#.."),
    "w": (".....",
          ".....",
          "#...#",
          "#.#.#",
          "#.#.#",
          "#.#.#",
          ".#.#."),
    "x": (".....",
          ".....",
          "#...#",
          ".#.#.",
          "..#..",
          ".#.#.",
          "#...#"),
    "y": (".....",
          ".....",
          "#...#",
          "#...#",
          "#...#",
          ".####",
          "....#"),
    "z": (".....",
          ".....",
          "#####",
          "...#.",
          "..#..",
          ".#...",
          "#####"),
    "0": (".###.",
          "#...#",
          "#..##",
          "#.#.#",
          "##..#",
          "#...#",
          ".###."),
    "1": ("..#..",
          ".##..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          ".###."),
    "2": (".###.",
          "#...#",
          "....#",
          "...#.",
          "..#..",
          ".#...",
          "#####"),
    "3": ("####.",
          "....#",
          "....#",
          ".###.",
          "....#",
          "....#",
          "####."),
    "4": ("...#.",
          "..##.",
          ".#.#.",
          "#..#.",
          "#####",
          "...#.",
          "...#."),
    "5": ("#####",
          "#....",
          "####.",
          "....#",
          "....#",
          "#...#",
          ".###."),
    "6": (".###.",
          "#....",
          "#....",
          "####.",
          "#...#",
          "#...#",
          ".###."),
    "7": ("#####",
          "....#",
          "...#.",
          "...#.",
          "..#..",
          "..#..",
          "..#.."),
    "8": (".###.",
          "#...#",
          "#...#",
          ".###.",
          "#...#",
          "#...#",
          ".###."),
    "9": (".###.",
          "#...#",
          "#...#",
          ".####",
          "....#",
          "....#",
          ".###."),
    " ": (".....",
          ".....",
          ".....",
          ".....",
          ".....",
          ".....",
          "....."),
    ".": (".....",
          ".....",
          ".....",
          ".....",
          ".....",
          ".##..",
          ".##.."),
    ",": (".....",
          ".....",
          ".....",
          ".....",
          ".##..",
          ".##..",
          ".#..."),
    ":": (".....",
          ".##..",
          ".....",
          ".....",
          ".##..",
          ".....",
          "....."),
    ";": (".....",
          ".##..",
          ".....",
          ".....",
          ".##..",
          ".##..",
          ".#..."),
    "!": ("..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          ".....",
          "..#.."),
    "?": (".###.",
          "#...#",
          "....#",
          "...#.",
          "..#..",
          ".....",
          "..#.."),
    "'": ("..#..",
          "..#..",
          ".#...",
          ".....",
          ".....",
          ".....",
          "....."),
    '"': (".#.#.",
          ".#.#.",
          ".....",
          ".....",
          ".....",
          ".....",
          "....."),
    "(": ("...#.",
          "..#..",
          ".#...",
          ".#...",
          ".#...",
          "..#..",
          "...#."),
    ")": (".#...",
          "..#..",
          "...#.",
          "...#.",
          "...#.",
          "..#..",
          ".#..."),
    "/": ("....#",
          "....#",
          "...#.",
          "..#..",
          ".#...",
          "#....",
          "#...."),
    "-": (".....",
          ".....",
          ".....",
          "#####",
          ".....",
          ".....",
          "....."),
    "—": (".....",
          ".....",
          ".....",
          "#####",
          ".....",
          ".....",
          "....."),
    "•": (".....",
          ".....",
          ".###.",
          ".###.",
          ".###.",
          ".....",
          "....."),
    "$": ("..#..",
          ".####",
          "#.#..",
          ".###.",
          "..#.#",
          "####.",
          "..#.."),
    "%": ("##..#",
          "##.#.",
          "...#.",
          "..#..",
          ".#...",
          "#.##.",
          "#..##"),
    "&": (".###.",
          "#...#",
          "#.#..",
          ".#...",
          "#.#.#",
          "#..#.",
          ".##.#"),
    "+": (".....",
          ".....",
          "..#..",
          ".###.",
          "..#..",
          ".....",
          "....."),
    "=": (".....",
          ".....",
          "#####",
          ".....",
          "#####",
          ".....",
          "....."),
    "_": (".....",
          ".....",
          ".....",
          ".....",
          ".....",
          ".....",
          "#####"),
}

_BLANK = (".....",) * 7


def _glyph(ch):
    return FONT.get(ch, _BLANK)


# ---------------------------------------------------------------------------
# Raster canvas: a plain RGB bytearray, drawn with integer primitives.
# ---------------------------------------------------------------------------

def _new_canvas():
    px = bytearray(W * H * 3)
    px[0::3] = bytes([PAPER[0]]) * (W * H)
    px[1::3] = bytes([PAPER[1]]) * (W * H)
    px[2::3] = bytes([PAPER[2]]) * (W * H)
    return px


def _set(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = color[0]
        px[i + 1] = color[1]
        px[i + 2] = color[2]


def _fill_rect(px, x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def _rect_outline(px, x0, y0, x1, y1, color, width=2):
    _fill_rect(px, x0, y0, x1, y0 + width, color)
    _fill_rect(px, x0, y1 - width, x1, y1, color)
    _fill_rect(px, x0, y0, x0 + width, y1, color)
    _fill_rect(px, x1 - width, y0, x1, y1, color)


def _line(px, x0, y0, x1, y1, color, width=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    half = width // 2
    while True:
        _fill_rect(px, x0 - half, y0 - half, x0 + half + 1, y0 + half + 1,
                   color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def _fill_circle(px, cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        _fill_rect(px, cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)


def _fill_polygon(px, pts, color):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _fill_rect(px, int(math.ceil(xs[i])), y,
                       int(math.floor(xs[i + 1])) + 1, y + 1, color)


# ---------------------------------------------------------------------------
# Text with the built-in bitmap font.
# ---------------------------------------------------------------------------

def _text_width(text, scale):
    return len(text) * 6 * scale


def _draw_text(px, x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = _glyph(ch)
        for r, row in enumerate(glyph):
            for c, cell in enumerate(row):
                if cell == "#":
                    _fill_rect(px, cx + c * scale, y + r * scale,
                               cx + (c + 1) * scale, y + (r + 1) * scale,
                               color)
        cx += 6 * scale
    return cx


def _wrap(text, scale, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if _text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _draw_text_block(px, x, y, text, scale, color, max_w, leading):
    for line in _wrap(text, scale, max_w):
        _draw_text(px, x, y, line, scale, color)
        y += leading
    return y


# ---------------------------------------------------------------------------
# Minimal PNG encoder (signature, IHDR, IDAT with filter 0, IEND).
# ---------------------------------------------------------------------------

def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def _encode_png(w, h, px):
    raw = b"".join(b"\x00" + bytes(px[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(raw, 6)) + _chunk(b"IEND", b""))


def main():
    px = _new_canvas()

    # --- masthead ---
    _fill_rect(px, 0, 0, W, 148, NAVY)
    _fill_rect(px, 0, 148, W, 154, GOLD)
    _draw_text(px, 48, 22, "THE WORLD  \u2022  THURSDAY 3 DECEMBER 2026",
               4, WHITE)
    _draw_text(px, 48, 78,
               "World news in one image  \u2014  the day in three stories",
               3, (205, 214, 232))

    # --- Story 1: Ukraine strikes (lead, with a burst icon) ---
    y = 182
    _fill_rect(px, 40, y, 984, y + 330, WHITE)
    _rect_outline(px, 40, y, 984, y + 330, LIGHT, 2)
    _fill_rect(px, 40, y, 984, y + 8, RED)
    cx, cy = 120, y + 115
    pts = []
    for i in range(16):
        r = 62 if i % 2 == 0 else 30
        a = math.pi * i / 8
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    _fill_polygon(px, pts, GOLD)
    for i in range(16):
        _line(px, int(pts[i][0]), int(pts[i][1]),
              int(pts[(i + 1) % 16][0]), int(pts[(i + 1) % 16][1]), NAVY, 2)
    _fill_circle(px, cx, cy, 16, RED)
    _draw_text(px, 196, y + 26, "UKRAINE  \u2022  WAR IN EUROPE", 3, RED)
    y2 = _draw_text_block(
        px, 196, y + 62,
        "Russian strikes kill 24 as Rubio warns war may widen",
        4, INK, 760, 40)
    _draw_text_block(
        px, 196, y2 + 8,
        "Massive Dec 2-3 strikes \u2014 the deadliest since late "
        "November \u2014 damaged the German embassy in Kyiv.",
        3, GREY, 760, 26)

    # --- Story 2: Nvidia chip scandal ---
    y = 540
    _fill_rect(px, 40, y, 496, y + 250, WHITE)
    _rect_outline(px, 40, y, 496, y + 250, LIGHT, 2)
    _fill_rect(px, 40, y, 496, y + 8, TEAL)
    _fill_rect(px, 76, y + 62, 156, y + 126, NAVY)
    _fill_rect(px, 96, y + 80, 136, y + 108, WHITE)
    for lx in (92, 116, 140):
        _line(px, lx, y + 52, lx, y + 62, NAVY, 5)
        _line(px, lx, y + 126, lx, y + 136, NAVY, 5)
    for ly in (78, 94, 110):
        _line(px, 60, ly, 76, ly, NAVY, 5)
        _line(px, 156, ly, 172, ly, NAVY, 5)
    _draw_text(px, 64, y + 26, "TECH  \u2022  UNITED STATES", 3, TEAL)
    _draw_text_block(px, 64, y + 150,
                     "Nvidia grilled as AI chips diverted to China",
                     4, INK, 408, 30)

    # --- Story 3: Kim's state visit to China ---
    x = 528
    _fill_rect(px, x, y, 984, y + 250, WHITE)
    _rect_outline(px, x, y, 984, y + 250, LIGHT, 2)
    _fill_rect(px, x, y, 984, y + 8, GOLD)
    _fill_rect(px, x + 56, y + 56, x + 176, y + 126, NAVY)
    _fill_rect(px, x + 70, y + 70, x + 106, y + 92, WHITE)
    _fill_rect(px, x + 118, y + 70, x + 162, y + 92, WHITE)
    _fill_circle(px, x + 86, y + 128, 10, INK)
    _fill_circle(px, x + 146, y + 128, 10, INK)
    _line(px, x + 40, y + 146, x + 192, y + 146, NAVY, 4)
    _draw_text(px, x + 24, y + 26, "ASIA  \u2022  DIPLOMACY", 3, (146, 110, 8))
    _draw_text_block(px, x + 24, y + 160,
                     "Kim ends first state visit to China in 44 years",
                     4, INK, 408, 30)

    # --- ticker ---
    y = 812
    _fill_rect(px, 40, y, 984, y + 116, NAVY)
    _draw_text(px, 64, y + 14, "ALSO TODAY", 3, GOLD)
    ticker_text = ("Oil falls on record US output: Brent $92.94, WTI $84.36"
                   "  \u2022  Yen breaks 160 per dollar")
    # Shrink the ticker font until the text fits its two-line box: a third
    # line would spill past the navy box onto the paper, invisible in white.
    ticker_scale = 3
    ticker_lines = _wrap(ticker_text, ticker_scale, 896)
    while len(ticker_lines) > 2 and ticker_scale > 2:
        ticker_scale -= 1
        ticker_lines = _wrap(ticker_text, ticker_scale, 896)
    for i, line in enumerate(ticker_lines):
        _draw_text(px, 64, y + 48 + i * 31, line, ticker_scale, WHITE)

    # --- footer ---
    _draw_text(px, 48, 946,
               "3 December 2026  \u2022  Sources: BBC / Al Jazeera / KCNA / "
               "CSIS / Stovall Report",
               2, GREY)

    data = _encode_png(W, H, px)
    parent = os.path.dirname(OUT)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    # The grader reads /output as another user: the file must be
    # world-readable whatever the sandbox umask is.
    os.chmod(OUT, 0o644)

    # Verify the finished poster: a real PNG at the right size, ticker fit.
    with open(OUT, "rb") as f:
        head = f.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", head[16:24])
    assert (width, height) == (W, H)
    assert len(ticker_lines) <= 2


if __name__ == "__main__":
    main()

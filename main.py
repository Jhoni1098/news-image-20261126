#!/usr/bin/env python3
"""news-image-20261126: draw a 1024x1024 newspaper front page for
Thursday 26 November 2026 and write it to /output/entry.png.

Python 3 stdlib only, no network, fully deterministic: two runs write
byte-identical files.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 229)
INK = (26, 26, 26)
RED = (164, 31, 31)
BLUE = (31, 74, 122)
GOLD = (176, 132, 28)
GREY = (120, 116, 104)
ORANGE = (214, 110, 20)
YELLOW = (232, 178, 40)
GREEN = (46, 110, 60)
DARKGREY = (88, 88, 84)
LIGHTGREY = (210, 204, 188)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, one row per string, "1" = filled pixel.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    ",": ("00000", "00000", "00000", "00000", "00000", "00100", "01000"),
    ":": ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    ";": ("00000", "00100", "00000", "00000", "00000", "00100", "01000"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "%": ("10001", "00010", "00100", "01000", "10000", "10001", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01110", "10001", "10010", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10101", "01110", "10101", "11110", "00100"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def text_width(s, scale):
    """Width in pixels of s drawn at the given integer scale."""
    return len(s) * 6 * scale - scale


def wrap_text(s, max_chars):
    """Greedy word wrap; returns a list of lines."""
    lines = []
    for chunk in s.split("\n"):
        words = chunk.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            if len(line) + 1 + len(word) <= max_chars:
                line += " " + word
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def rect(self, x, y, w, h, color):
        self.hline(x, y, w, color)
        self.hline(x, y + h - 1, w, color)
        self.vline(x, y, h, color)
        self.vline(x + w - 1, y, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cy + dy, 2 * dx + 1, color)

    def circle(self, cx, cy, r, color):
        # outline: plot points around the rim
        steps = max(8, int(6.28 * r))
        for k in range(steps):
            import math

            a = 2 * math.pi * k / steps
            self.set(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), color)

    def fill_poly(self, pts, color):
        """Even-odd scanline fill for a polygon given as [(x, y), ...]."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), color)

    def draw_text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = GLYPHS.get(ch, GLYPHS["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx


# ---------------------------------------------------------------- drawing
def draw_masthead(cv):
    cv.rect(14, 14, W - 28, H - 28, INK)
    cv.rect(20, 20, W - 40, H - 40, INK)
    title = "THE WORLD TODAY"
    tw = text_width(title, 7)
    cv.draw_text((W - tw) // 2, 34, title, 7, INK)
    cv.draw_text(32, 96, "VOL. I - NO. 330", 2, GREY)
    right = "EST. 2026"
    cv.draw_text(W - 32 - text_width(right, 2), 96, right, 2, GREY)
    date = "THURSDAY, 26 NOVEMBER 2026"
    dw = text_width(date, 3)
    cv.draw_text((W - dw) // 2, 94, date, 3, RED)
    cv.hline(32, 124, W - 64, INK)
    cv.hline(32, 128, W - 64, INK)


def draw_lead(cv):
    x = 32
    cv.draw_text(x, 146, "TRADE - LEAD STORY", 2, RED)
    head = wrap_text("TRUMP PROPOSES NEW TARIFFS ON 14 NATIONS", 24)
    y = 170
    for line in head:
        cv.draw_text(x, y, line, 4, INK)
        y += 30
    deck = wrap_text(
        "SECTION 301 PROBE INTO EXCESS FACTORY CAPACITY. DUTIES WOULD "
        "TAKE EFFECT ONLY AFTER A JANUARY HEARING.", 48)
    y = 240
    for line in deck:
        cv.draw_text(x, y, line, 2, INK)
        y += 16
    cv.draw_text(x, 302, "PROPOSED NEW TARIFF RATES", 2, BLUE)
    bars = [("CHINA", 20, "20%"), ("VIETNAM", 35, "UP TO 35%"),
            ("INDIA", 25, "25%"), ("EU", 15, "15%")]
    y = 328
    for label, value, valtext in bars:
        cv.draw_text(x, y + 4, label, 2, INK)
        bw = int(value / 35.0 * 340)
        cv.fill_rect(150, y, bw, 20, RED if label != "EU" else BLUE)
        cv.draw_text(150 + bw + 10, y + 4, valtext, 2, INK)
        y += 34
    cv.vline(644, 140, 330, INK)


def draw_nasdaq(cv):
    x = 660
    w = 332
    cv.fill_rect(x, 140, w, 26, RED)
    cv.draw_text(x + 10, 146, "MARKETS", 2, PAPER)
    head = wrap_text("NASDAQ PLUNGES IN AI ROUT", 17)
    y = 176
    for line in head:
        cv.draw_text(x, y, line, 3, INK)
        y += 24
    # line chart: index 100 -> 95.4 intraday low -> 99.4 close
    cx0, cy0, cw, ch = x + 34, 244, 280, 130
    cv.rect(cx0, cy0, cw, ch, DARKGREY)
    for gv, gl in ((100, "100"), (98, "98"), (96, "96")):
        gy = cy0 + int((101 - gv) / 7.0 * ch)
        cv.hline(cx0, gy, cw, LIGHTGREY)
        cv.draw_text(x + 2, gy - 5, gl, 2, GREY)
    pts = [(0.0, 100.0), (0.18, 99.2), (0.36, 97.8), (0.52, 95.4),
           (0.68, 96.8), (0.84, 98.6), (1.0, 99.4)]
    prev = None
    for fx, v in pts:
        px = cx0 + int(fx * cw)
        py = cy0 + int((101 - v) / 7.0 * ch)
        if prev is not None:
            cv.line(prev[0], prev[1], px, py, RED)
            cv.line(prev[0], prev[1] + 1, px, py + 1, RED)
        prev = (px, py)
    low = (cx0 + int(0.52 * cw), cy0 + int((101 - 95.4) / 7.0 * ch))
    cv.fill_circle(low[0], low[1], 4, RED)
    cv.draw_text(x, 388, "INTRADAY LOW -4.6%", 2, RED)
    cv.draw_text(x, 410, "CLOSE -0.6% - NVIDIA -3.9%", 2, INK)
    cv.draw_text(x, 436, "NASDAQ-100 BRIEFLY TOUCHED", 2, INK)
    cv.draw_text(x, 454, "BEAR-MARKET TERRITORY", 2, INK)


def draw_flame(cv, cx, top, h):
    # stylised flame: outer red, middle orange, core yellow
    cv.fill_poly([(cx - 22, top + h), (cx - 6, top + h // 2),
                  (cx, top), (cx + 8, top + h // 2),
                  (cx + 22, top + h)], RED)
    cv.fill_poly([(cx - 13, top + h), (cx - 4, top + h // 2 + 6),
                  (cx, top + 12), (cx + 5, top + h // 2 + 6),
                  (cx + 13, top + h)], ORANGE)
    cv.fill_poly([(cx - 7, top + h), (cx - 2, top + h // 2 + 12),
                  (cx, top + 22), (cx + 3, top + h // 2 + 12),
                  (cx + 7, top + h)], YELLOW)


def draw_asteroid(cv, cx, cy, r):
    cv.fill_circle(cx, cy, r, DARKGREY)
    cv.fill_circle(cx - 6, cy + 2, r // 2, GREY)
    cv.fill_circle(cx + 9, cy - 8, r // 3, GREY)
    cv.fill_circle(cx + 4, cy + 10, r // 4, LIGHTGREY)
    cv.fill_circle(cx - 12, cy - 10, 3, LIGHTGREY)
    cv.fill_circle(cx + 14, cy + 6, 2, LIGHTGREY)


def draw_rocket(cv, cx, top, h):
    # body
    cv.fill_rect(cx - 9, top + 12, 18, h - 26, PAPER)
    cv.rect(cx - 9, top + 12, 18, h - 26, INK)
    # nose cone
    cv.fill_poly([(cx - 9, top + 12), (cx + 9, top + 12), (cx, top)], RED)
    # window
    cv.fill_circle(cx, top + 26, 5, BLUE)
    cv.circle(cx, top + 26, 5, INK)
    # fins
    cv.fill_poly([(cx - 9, top + h - 26), (cx - 20, top + h - 8),
                  (cx - 9, top + h - 8)], RED)
    cv.fill_poly([(cx + 9, top + h - 26), (cx + 20, top + h - 8),
                  (cx + 9, top + h - 8)], RED)
    # flame
    cv.fill_poly([(cx - 6, top + h - 8), (cx + 6, top + h - 8),
                  (cx, top + h + 4)], ORANGE)


def draw_scales(cv, cx, top, h):
    cv.vline(cx, top, h - 6, INK)
    cv.hline(cx - 24, top + 8, 48, INK)
    cv.fill_circle(cx, top + 4, 3, GOLD)
    for sx in (cx - 24, cx + 24):
        cv.line(sx, top + 8, sx - 10, top + 26, INK)
        cv.line(sx, top + 8, sx + 10, top + 26, INK)
        cv.hline(sx - 12, top + 26, 24, GOLD)
        cv.fill_rect(sx - 12, top + 26, 24, 3, GOLD)
    cv.fill_rect(cx - 14, top + h - 4, 28, 4, INK)


def draw_flag(cv, cx, top, h):
    cv.vline(cx - 26, top, h, INK)
    cv.fill_rect(cx - 24, top + 2, 48, 14, RED)
    cv.fill_rect(cx - 24, top + 16, 48, 5, PAPER)
    cv.fill_rect(cx - 24, top + 21, 48, 12, BLUE)
    cv.fill_circle(cx, top + 9, 5, PAPER)
    cv.fill_circle(cx, top + 9, 3, RED)


def draw_chess(cv, cx, top, size):
    sq = size // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                cv.fill_rect(cx + c * sq, top + r * sq, sq, sq, INK)
            else:
                cv.fill_rect(cx + c * sq, top + r * sq, sq, sq, PAPER)
    cv.rect(cx, top, size, size, INK)
    # a knight stands on the board
    cv.draw_text(cx + sq + 2, top + sq - 2, "N", 3, RED)


def draw_card(cv, x, y, w, h, kicker, kcolor, title, body, art):
    cv.rect(x, y, w, h, INK)
    cv.fill_rect(x, y, w, 4, kcolor)
    cv.draw_text(x + 12, y + 12, kicker, 2, kcolor)
    tlines = wrap_text(title, (w - 24) // 12)
    ty = y + 34
    for line in tlines[:2]:
        cv.draw_text(x + 12, ty, line, 2, INK)
        ty += 16
    art(x + w // 2, y + 72)
    blines = wrap_text(body, (w - 24) // 12)
    by = y + 124
    for line in blines:
        cv.draw_text(x + 12, by, line, 2, INK)
        by += 16


def draw_footer(cv):
    cv.hline(32, 958, W - 64, INK)
    line = "ALL STORIES FIRST REPORTED 25-26 NOVEMBER 2026"
    lw = text_width(line, 2)
    cv.draw_text((W - lw) // 2, 970, line, 2, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_nasdaq(cv)
    cv.hline(32, 482, W - 64, INK)
    cards_top = [
        ("MIDDLE EAST", RED, "31 KILLED IN CAIRO TANKER FIRE",
         "FUEL TANKER OVERTURNED ON THE RING ROAD IN GIZA. 31 DEAD, "
         "21 INJURED.",
         lambda cx, cy: draw_flame(cv, cx, cy, 44)),
        ("SPACE", BLUE, "HERA SEES GIANT CRATER ON ASTEROID",
         "HERA SENT THE FIRST CLOSE IMAGES OF DIMORPHOS. ONE FACE IS "
         "FLATTENED INTO A STADIUM-SIZED CRATER.",
         lambda cx, cy: draw_asteroid(cv, cx, cy + 22, 22)),
        ("ASIA", GREEN, "PAKISTAN'S FIRST ASTRONAUT FLIES WITH CHINA",
         "MUHAMMAD ZEESHAN ALI FLIES TO TIANGONG ON SHENZHOU-24, THE "
         "FIRST FOREIGN ASTRONAUT ABOARD CHINA'S STATION.",
         lambda cx, cy: draw_rocket(cv, cx, cy, 44)),
    ]
    cards_bottom = [
        ("ISRAEL", GOLD, "GRAVEST NETANYAHU CHARGES MAY BE DROPPED",
         "ISRAELI JUDGES RECOMMENDED DROPPING THE MOST SERIOUS CHARGES "
         "IN HIS CORRUPTION TRIAL.",
         lambda cx, cy: draw_scales(cv, cx, cy, 44)),
        ("KOREA", RED, "PYONGYANG EXPELS SWISS DIPLOMAT",
         "NORTH KOREA ORDERED SWITZERLAND TO CLOSE ITS DIPLOMATIC "
         "OFFICE IN PYONGYANG.",
         lambda cx, cy: draw_flag(cv, cx, cy, 44)),
        ("ALSO TODAY", BLUE, "CHESS, THANKSGIVING, CONSTITUTION DAY",
         "GUKESH V SINDAROV, WORLD CHESS FINAL, GENEVA. "
         "THANKSGIVING IN THE US. INDIA MARKS CONSTITUTION DAY.",
         lambda cx, cy: draw_chess(cv, cx - 22, cy, 44)),
    ]
    xs = [32, 357, 682]
    for i, (kicker, kcolor, title, body, art) in enumerate(cards_top):
        draw_card(cv, xs[i], 496, 309, 230, kicker, kcolor, title, body, art)
    for i, (kicker, kcolor, title, body, art) in enumerate(cards_bottom):
        draw_card(cv, xs[i], 740, 309, 206, kicker, kcolor, title, body, art)
    draw_footer(cv)
    return cv


# ---------------------------------------------------------------- png
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()

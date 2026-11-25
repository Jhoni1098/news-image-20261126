#!/usr/bin/env python3
"""news-image-20261126: one front page summing up Thursday 26 November 2026.

Pure standard library. Draws a 1024x1024 newspaper front page into an RGB
pixel buffer and encodes it as a PNG by hand (zlib + struct only), so the
program is fully offline and byte-deterministic: same input, same bytes.
Writes to $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png by default.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 242, 231)
INK = (20, 20, 20)
GREY = (110, 105, 95)
RED = (176, 32, 32)
BLUE = (31, 78, 121)
DARKBLUE = (18, 48, 80)
ORANGE = (224, 110, 20)
YELLOW = (240, 196, 60)
GREEN = (34, 120, 70)
LIGHT = (232, 226, 214)
SKY = (178, 214, 235)
SEA = (52, 110, 150)
STEEL = (120, 128, 136)
ROCK = (150, 140, 128)

# --- 5x7 bitmap font (each glyph: 7 rows of 5 bits, MSB = left column) -----
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x1F, 0, 0, 0),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def text(self, x, y, s, color, scale=2):
        """Draw uppercase text; returns width in px."""
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale=2):
        return len(s) * 6 * scale

    def text_center(self, cx, y, s, color, scale=2):
        self.text(cx - self.text_w(s, scale) // 2, y, s, color, scale)

    def para(self, x, y, max_w, s, color, scale=2, leading=None):
        """Word-wrap a paragraph; returns y after the last line."""
        if leading is None:
            leading = 9 * scale
        words = s.upper().split(" ")
        max_chars = max(1, max_w // (6 * scale))
        lines = []
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for ln in lines:
            self.text(x, y, ln, color, scale)
            y += leading
        return y


def encode_png(cv):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png

# --- small drawn illustrations ---------------------------------------------

def draw_ship(cv, x, y, w, h):
    """Container ship on the sea, inside box (x, y, w, h)."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + int(w * 0.82), y + int(h * 0.20), 16, YELLOW)  # sun
    sea_y = y + int(h * 0.66)
    cv.rect(x, sea_y, w, h - int(h * 0.66), SEA)
    cv.hline(x, sea_y, w, (255, 255, 255), 2)
    # hull
    hx, hy, hw, hh = x + 14, sea_y - 26, w - 28, 30
    cv.rect(hx, hy, hw, hh, DARKBLUE)
    cv.rect(hx, hy + hh - 6, hw, 6, RED)
    # containers
    cols = [RED, YELLOW, BLUE, GREEN, ORANGE]
    cw = (hw - 10) // 5
    for i, c in enumerate(cols):
        cv.rect(hx + 5 + i * cw, hy - 20, cw - 3, 20, c)
        cv.vline(hx + 5 + i * cw + (cw - 3) // 2, hy - 20, 20, (0, 0, 0), 1)
    # bridge
    cv.rect(hx + hw - 34, hy - 36, 26, 18, (255, 255, 255))
    cv.rect(hx + hw - 30, hy - 32, 18, 6, BLUE)
    # waves
    for i in range(4):
        wx = x + 10 + i * (w // 4)
        cv.line(wx, sea_y + 14, wx + 18, sea_y + 14, (255, 255, 255), 2)


def draw_bars(cv, x, y, w, h, items):
    """Vertical bar chart of proposed tariff rates."""
    cv.rect(x, y, w, h, (255, 255, 255))
    cv.rect(x, y, w, h, INK)  # placeholder overwritten below
    cv.rect(x + 1, y + 1, w - 2, h - 2, (255, 255, 255))
    base = y + h - 26
    cv.hline(x + 8, base, w - 16, INK, 2)
    n = len(items)
    slot = (w - 16) // n
    top = y + 18
    for i, (label, val, col) in enumerate(items):
        bh = int((base - top - 4) * val / 40.0)
        bx = x + 8 + i * slot + 6
        bw = slot - 14
        cv.rect(bx, base - bh, bw, bh, col)
        cv.text_center(bx + bw // 2, base - bh - 13, str(val) + "%", RED, 1)
        cv.text_center(bx + bw // 2, base + 5, label, INK, 1)


def draw_chart_down(cv, x, y, w, h):
    cv.rect(x, y, w, h, (255, 255, 255))
    cv.rect(x, y, w, h, INK)
    cv.rect(x + 1, y + 1, w - 2, h - 2, (255, 255, 255))
    cv.line(x + 10, y + 12, x + w - 12, y + 12, GREY, 1)
    pts = [(x + 12, y + 16), (x + w // 3, y + 26), (x + w // 2, y + 22),
           (x + 2 * w // 3, y + 52), (x + w - 14, y + h - 16)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    cv.line(pts[-1][0], pts[-1][1], pts[-1][0] - 12, pts[-1][1] - 2, RED, 3)
    cv.line(pts[-1][0], pts[-1][1], pts[-1][0] - 2, pts[-1][1] - 12, RED, 3)
    cv.text(x + 12, y + h - 18, "-4.6%", RED, 2)


def draw_flame(cv, x, y, w, h):
    cv.rect(x, y, w, h, (40, 32, 28))
    cx, cy = x + w // 2, y + h // 2 + 8
    cv.circle(cx, cy, 26, ORANGE)
    cv.circle(cx - 6, cy - 14, 18, RED)
    cv.circle(cx + 8, cy - 10, 14, ORANGE)
    cv.circle(cx, cy + 4, 12, YELLOW)
    cv.circle(cx, cy - 6, 6, (255, 240, 170))
    cv.text_center(cx, y + h - 16, "31 DEAD", (255, 255, 255), 2)


def draw_asteroid(cv, x, y, w, h):
    cv.rect(x, y, w, h, (8, 10, 22))
    for i in range(40):
        sx = x + (i * 53) % (w - 4) + 2
        sy = y + (i * 97) % (h - 4) + 2
        cv.set(sx, sy, (255, 255, 255))
    cx, cy = x + w // 2 - 10, y + h // 2
    cv.circle(cx, cy, 30, ROCK)
    cv.circle(cx + 8, cy - 6, 22, (168, 158, 146))
    cv.circle(cx - 4, cy + 2, 12, (110, 100, 88))  # crater
    cv.circle(cx - 4, cy + 2, 6, (88, 80, 70))
    cv.circle(cx + 34, cy + 18, 4, ROCK)
    cv.circle(cx - 34, cy - 20, 3, ROCK)
    cv.circle(cx + 26, cy - 24, 3, ROCK)
    cv.text_center(x + w // 2, y + h - 16, "HERA • ESA", (255, 255, 255), 1)


def draw_rocket(cv, x, y, w, h):
    cv.rect(x, y, w, h, (10, 16, 34))
    for i in range(30):
        sx = x + (i * 61) % (w - 4) + 2
        sy = y + (i * 89) % (h - 4) + 2
        cv.set(sx, sy, (255, 255, 255))
    cx = x + w // 2
    # body
    cv.rect(cx - 12, y + 14, 24, 46, (255, 255, 255))
    cv.circle(cx, y + 14, 12, RED)
    cv.circle(cx, y + 26, 6, SKY)
    cv.rect(cx - 22, y + 44, 10, 16, RED)
    cv.rect(cx + 12, y + 44, 10, 16, RED)
    # flame
    cv.circle(cx, y + 66, 8, ORANGE)
    cv.circle(cx, y + 64, 4, YELLOW)
    cv.text_center(cx, y + h - 14, "TIANGONG", (255, 255, 255), 1)


def draw_scales(cv, x, y, w, h):
    cv.rect(x, y, w, h, LIGHT)
    cx = x + w // 2
    cv.vline(cx, y + 10, h - 26, INK, 3)
    cv.hline(cx - 30, y + 16, 60, INK, 3)
    cv.circle(cx, y + 12, 4, INK)
    for sgn in (-1, 1):
        px = cx + sgn * 30
        cv.line(px, y + 16, px - 8, y + 34, INK, 2)
        cv.line(px, y + 16, px + 8, y + 34, INK, 2)
        cv.rect(px - 11, y + 34, 22, 4, INK)
    cv.rect(cx - 16, y + h - 18, 32, 4, INK)


def draw_flag(cv, x, y, w, h):
    cv.rect(x, y, w, h, (255, 255, 255))
    cv.rect(x, y, w, h // 3, BLUE)
    cv.rect(x, y + 2 * h // 3, w, h // 3, RED)
    cv.circle(x + w // 2, y + h // 2, 16, RED)
    cv.circle(x + w // 2, y + h // 2, 12, (255, 255, 255))
    cv.text_center(x + w // 2, y + h - 16, "PYONGYANG", INK, 1)


# --- the front page ---------------------------------------------------------

def build():
    cv = Canvas(W, H, PAPER)
    M = 28  # margin
    # thin frame
    cv.rect(M - 6, M - 6, W - 2 * M + 12, H - 2 * M + 12, INK)
    cv.rect(M - 4, M - 4, W - 2 * M + 8, H - 2 * M + 8, PAPER)

    # masthead
    cv.text_center(W // 2, 34, "THE WORLD TODAY", INK, 6)
    cv.hline(M, 96, W - 2 * M, INK, 3)
    cv.text_center(W // 2, 106, "THURSDAY, 26 NOVEMBER 2026  |  ONE DAY, ONE PAGE, THE WORLD",
                   RED, 2)
    cv.hline(M, 132, W - 2 * M, INK, 2)

    # ---- lead story: tariffs -------------------------------------------
    lx, ly = M, 146
    lw = 560
    cv.text(lx, ly, "TRADE  |  WASHINGTON", RED, 2)
    y = cv.para(lx, ly + 30, lw, "TRUMP HITS 14 NATIONS WITH NEW TARIFFS",
                INK, 4, leading=34)
    y = cv.para(lx, y + 6, lw,
                "The US proposed new import duties on 14 trading partners "
                "after an eight-month Section 301 probe into excess factory "
                "capacity. China faces 20%, with higher rates if its trade "
                "truce lapses. The duties take effect only after a public "
                "hearing in January.",
                INK, 2, leading=17)
    # lead illustration: ship + tariff bars
    ix = lx + lw + 16
    iw = W - M - ix
    draw_ship(cv, ix, ly + 2, iw, 100)
    draw_bars(cv, ix, ly + 116, iw, 140,
              [("CHN", 20, RED), ("VNM", 35, ORANGE),
               ("IND", 25, BLUE), ("EU", 15, GREEN)])
    cv.text(ix, ly + 260, "* TOP RATE IF NO TRADE DEAL", GREY, 1)
    cv.hline(M, 430, W - 2 * M, INK, 2)

    # ---- story cards -----------------------------------------------------
    def card(x, y, w, h, kicker, headline, body, draw):
        cv.rect(x, y, w, h, (255, 255, 255))
        cv.rect(x, y, w, h, INK)
        cv.rect(x + 1, y + 1, w - 2, h - 2, (255, 255, 255))
        draw(cv, x + 10, y + 10, w - 20, 96)
        yy = y + 114
        cv.text(x + 10, yy, kicker, RED, 2)
        yy = cv.para(x + 10, yy + 18, w - 20, headline, INK, 2, leading=17)
        cv.para(x + 10, yy + 4, w - 20, body, INK, 2, leading=14)

    cw = (W - 2 * M - 24) // 3
    row2 = 444
    card(M, row2, cw, 244, "MARKETS | NEW YORK",
         "NASDAQ PLUNGES IN AI ROUT",
         "The Nasdaq fell as much as 4.6% in a day and closed 0.6% lower, "
         "briefly nearing bear-market ground.",
         draw_chart_down)
    card(M + cw + 12, row2, cw, 244, "DISASTER | EGYPT",
         "31 KILLED IN CAIRO TANKER FIRE",
         "A fuel tanker overturned and burst into flames on the Ring Road "
         "in Giza, killing 31 people and injuring 21.",
         draw_flame)
    card(M + 2 * (cw + 12), row2, cw, 244, "SPACE | EUROPE",
         "HERA SEES GIANT CRATER ON ASTEROID",
         "ESA's Hera sent back the first close images of "
         "Dimorphos, the asteroid NASA's DART probe struck in 2022.",
         draw_asteroid)

    row3 = 702
    card(M, row3, cw, 232, "SPACE | CHINA",
         "PAKISTAN'S FIRST ASTRONAUT IN SPACE",
         "Muhammad Zeeshan Ali is the first foreign astronaut to reach "
         "China's Tiangong station.",
         draw_rocket)
    card(M + cw + 12, row3, cw, 232, "ISRAEL | JERUSALEM",
         "JUDGES URGE DROPPING GRAVEST CHARGES",
         "Israeli judges urged dropping the most serious charges against "
         "Prime Minister Netanyahu.",
         draw_scales)
    card(M + 2 * (cw + 12), row3, cw, 232, "ASIA | KOREA",
         "PYONGYANG EXPELS SWISS DIPLOMAT",
         "North Korea ordered Switzerland to close its diplomatic office "
         "in Pyongyang.",
         draw_flag)

    # ---- footer ticker ---------------------------------------------------
    cv.hline(M, 944, W - 2 * M, INK, 2)
    cv.text(M, 952,
            "ALSO TODAY:", RED, 2)
    cv.para(M, 968, W - 2 * M,
            "Gukesh faces Sindarov in the World Chess Championship in "
            "Geneva  |  Thanksgiving Day in the United States  |  India "
            "marks Constitution Day",
            INK, 2, leading=15)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    png = encode_png(build())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()

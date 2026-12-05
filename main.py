#!/usr/bin/env python3
"""Draw the front page of Saturday 5 December 2026 in one image.

A pure-stdlib Python program: it rasterises a 1024x1024 newspaper poster
with its own tiny bitmap font and writes a PNG with zlib, so it runs with
no network and no third-party packages. Run it and it writes entry.png
into $MAKEFUN_OUTPUT_DIR (default /output).
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 229)
INK = (22, 26, 34)
NAVY = (20, 33, 61)
NAVY_LT = (38, 58, 94)
GOLD = (201, 162, 39)
GOLD_LT = (232, 196, 94)
CARD = (255, 253, 247)
GREY = (90, 92, 98)
RULE = (180, 172, 150)
RED = (178, 44, 36)
RED_LT = (214, 90, 78)
GREEN = (34, 122, 72)
TEAL = (18, 110, 110)
BROWN = (122, 84, 52)
SAND = (214, 186, 140)
SKY = (16, 28, 52)
SKY_MID = (44, 74, 110)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 pixels, "#" on, "." off. Written by hand here.
GLYPHS = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "# # #", "##  #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", "     ", "  #  "),
    ",": ("     ", "     ", "     ", "     ", "     ", "  #  ", " #   "),
    ":": ("     ", "  #  ", "     ", "     ", "     ", "  #  ", "     "),
    ";": ("     ", "  #  ", "     ", "     ", "     ", "  #  ", " #   "),
    "'": ("  #  ", "  #  ", "     ", "     ", "     ", "     ", "     "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "/": ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "(": ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ")": ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    "%": ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    "&": (" ### ", "#   #", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    "$": ("  #  ", " ####", "# # #", " ### ", "  # #", "#### ", "  #  "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "*": ("     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    "<": ("   # ", "  #  ", " #   ", "#    ", " #   ", "  #  ", "   # "),
    ">": (" #   ", "  #  ", "   # ", "    #", "   # ", "  #  ", " #   "),
}


def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale) - scale


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = (yy * self.w + xx) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.put(xx, yy, c)
                else:
                    if abs(d2 - r * r) <= r:
                        self.put(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) ** 2) / (rx * rx) + ((yy - cy) ** 2) / (ry * ry)
                if v <= 1.0:
                    self.put(xx, yy, c)

    def ellipse_outline(self, cx, cy, rx, ry, c):
        for deg in range(0, 360):
            a = math.radians(deg)
            self.put(cx + int(rx * math.cos(a)), cy + int(ry * math.sin(a)), c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if len(pts) < 3:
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
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.put(x, y, c)

    def glyph(self, x, y, ch, scale, c):
        rows = GLYPHS.get(ch.upper(), GLYPHS["?"])
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == "#":
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c, align="l"):
        s = s.upper()
        w = text_w(s, scale)
        if align == "c":
            x -= w // 2
        elif align == "r":
            x -= w
        for ch in s:
            self.glyph(x, y, ch, scale, c)
            x += char_w(scale)
        return w

    def para(self, x, y, s, scale, c, max_chars, lh=None):
        lh = lh or 7 * scale + 3
        yy = y
        for ln in wrap(s, max_chars):
            self.text(x, yy, ln, scale, c)
            yy += lh
        return yy


# ------------------------------------------------------------------ drawing
def draw_globe(cv, cx, cy, r):
    cv.circle(cx, cy, r, NAVY_LT, fill=True)
    cv.circle(cx, cy, r, GOLD, fill=False)
    cv.ellipse_outline(cx, cy, r // 3, r, GOLD)
    cv.ellipse_outline(cx, cy, r, r // 3, GOLD)
    cv.hline(cx - r, cy, 2 * r, GOLD, 2)
    cv.vline(cx, cy - r, 2 * r, GOLD, 2)


def scene_missile(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    for sx, sy, sr in ((x + 40, y + 22, 2), (x + 120, y + 12, 2),
                       (x + 210, y + 26, 2), (x + 300, y + 14, 2),
                       (x + 380, y + 24, 2), (x + 450, y + 10, 2)):
        cv.circle(sx, sy, sr, WHITE)
    # skyline
    base = y + h
    for bx, bw, bh in ((x + 8, 46, 30), (x + 60, 34, 44), (x + 100, 52, 26),
                       (x + 158, 30, 52), (x + 194, 44, 34), (x + 244, 36, 48),
                       (x + 286, 50, 30), (x + 342, 34, 42), (x + 382, 46, 28),
                       (x + 434, 40, 36)):
        cv.rect(bx, base - bh, bw, bh, (24, 34, 54))
        for wy in range(base - bh + 6, base - 4, 12):
            for wx in range(bx + 6, bx + bw - 6, 12):
                cv.rect(wx, wy, 4, 5, GOLD_LT)
    # incoming missile streak and burst
    cv.line(x + 330, y + 8, x + 250, y + 52, RED_LT, 3)
    cv.line(x + 250, y + 52, x + 236, y + 60, WHITE, 2)
    for a, b in ((0, -14), (10, -10), (14, 0), (10, 10), (0, 14),
                 (-10, 10), (-14, 0), (-10, -10)):
        cv.line(x + 250, y + 52, x + 250 + a, y + 52 + b, GOLD_LT, 2)
    cv.circle(x + 250, y + 52, 6, GOLD_LT)
    # shield dome arc over the city
    cv.circle(x + w // 2, base - 6, 78, GOLD, fill=False)
    cv.circle(x + w // 2, base - 6, 76, GOLD, fill=False)


def scene_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (233, 220, 196))
    cv.poly([(x, y + h), (x + 120, y + 8), (x + 240, y + h)], (176, 138, 96))
    cv.poly([(x + 180, y + h), (x + 330, y + 2), (x + 489, y + h)], (146, 110, 72))
    cv.poly([(x + 96, y + 26), (x + 120, y + 8), (x + 144, y + 26)],
            (250, 250, 250))
    cv.poly([(x + 306, y + 20), (x + 330, y + 2), (x + 354, y + 20)],
            (250, 250, 250))
    # mine camp: tents and shaft
    cv.poly([(x + 30, y + h - 18), (x + 62, y + h - 52), (x + 94, y + h - 18)],
            (94, 74, 52))
    cv.rect(x + 330, y + h - 46, 90, 46, (74, 58, 42))
    cv.poly([(x + 322, y + h - 46), (x + 375, y + h - 66), (x + 428, y + h - 46)],
            (58, 44, 32))
    cv.rect(x + 362, y + h - 30, 26, 30, (20, 16, 12))
    # warning triangle
    tx, ty = x + 428, y + 8
    cv.poly([(tx, ty + 34), (tx + 17, ty), (tx + 34, ty + 34)], RED)
    cv.rect(tx + 15, ty + 10, 4, 14, WHITE)
    cv.rect(tx + 15, ty + 27, 4, 4, WHITE)


def scene_bitcoin(cv, x, y, w, h):
    cv.rect(x, y, w, h, (24, 26, 32))
    # falling chart
    pts = [(x + 8, y + 18), (x + 90, y + 30), (x + 170, y + 22),
           (x + 250, y + 48), (x + 330, y + 44), (x + 420, y + 74)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED_LT, 3)
    for px, py in pts:
        cv.circle(px, py, 4, RED_LT)
    # big coin
    cx, cy = x + 118, y + h // 2 + 8
    cv.circle(cx, cy, 34, GOLD)
    cv.circle(cx, cy, 28, GOLD_LT)
    cv.text(cx, cy - 21, "B", 6, (120, 84, 10), align="c")
    # down arrow
    ax = x + 400
    cv.poly([(ax - 16, y + 12), (ax + 16, y + 12), (ax + 16, y + 44),
             (ax + 30, y + 44), (ax, y + 76), (ax - 30, y + 44),
             (ax - 16, y + 44)], RED)


def scene_court(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 220, 205))
    cx = x + 150
    cv.poly([(cx - 118, y + 34), (cx, y + 4), (cx + 118, y + 34)], NAVY)
    cv.circle(cx, y + 22, 8, GOLD)
    for i, colx in enumerate((cx - 96, cx - 34, cx + 28, cx + 90)):
        cv.rect(colx, y + 38, 12, 44, CARD)
        cv.rect(colx - 3, y + 34, 18, 5, NAVY)
        cv.rect(colx - 3, y + 82, 18, 5, NAVY)
    cv.rect(cx - 128, y + 86, 256, 6, NAVY)
    # gavel
    gx, gy = x + 356, y + 30
    cv.rect(gx, gy, 52, 16, BROWN)
    cv.rect(gx + 22, gy + 16, 8, 40, BROWN)
    cv.rect(gx - 8, gy + 56, 68, 8, BROWN)


def scene_clock(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 226, 232))
    cx, cy = x + 120, y + h // 2
    cv.circle(cx, cy, 40, CARD)
    cv.circle(cx, cy, 40, NAVY, fill=False)
    cv.circle(cx, cy, 36, NAVY, fill=False)
    for ang in range(0, 360, 30):
        r1 = 30
        px = cx + int(r1 * math.sin(math.radians(ang)))
        py = cy - int(r1 * math.cos(math.radians(ang)))
        cv.rect(px - 2, py - 2, 4, 4, NAVY)
    cv.line(cx, cy, cx + 2, cy - 26, NAVY, 3)
    cv.line(cx, cy, cx + 20, cy - 4, NAVY, 3)
    cv.circle(cx, cy, 4, RED)
    # flag stripes
    fx, fy = x + 260, y + 8
    for i in range(6):
        cv.rect(fx, fy + i * 8, 150, 4, RED if i % 2 == 0 else WHITE)
    cv.rect(fx, fy, 60, 28, NAVY)
    for sy in range(fy + 5, fy + 26, 8):
        for sx in range(fx + 6, fx + 54, 12):
            cv.circle(sx, sy, 2, WHITE)
    cv.text(x + 262, y + h - 24, "1 PM TODAY", 2, NAVY)


def scene_ball(cv, x, y, w, h):
    cv.rect(x, y, w, h, (18, 94, 58))
    # confetti
    for cx, cy, c in ((x + 30, y + 14, GOLD_LT), (x + 90, y + 30, WHITE),
                      (x + 180, y + 10, RED_LT), (x + 260, y + 26, GOLD_LT),
                      (x + 330, y + 12, WHITE), (x + 420, y + 30, RED_LT),
                      (x + 460, y + 14, GOLD_LT), (x + 60, y + 70, RED_LT)):
        cv.rect(cx, cy, 6, 6, c)
    # soccer ball
    bx, by = x + 130, y + h // 2 + 4
    cv.circle(bx, by, 36, WHITE)
    cv.circle(bx, by, 36, INK, fill=False)
    cv.poly([(bx, by - 12), (bx + 11, by - 4), (bx + 7, by + 10),
             (bx - 7, by + 10), (bx - 11, by - 4)], INK)
    for px, py in ((bx - 26, by - 20), (bx + 26, by - 20), (bx - 32, by + 8),
                   (bx + 32, by + 8), (bx, by + 30)):
        cv.circle(px, py, 5, INK)
    # trophy
    tx, ty = x + 330, y + 14
    cv.poly([(tx, ty), (tx + 70, ty), (tx + 62, ty + 34), (tx + 8, ty + 34)],
            GOLD)
    cv.circle(tx - 4, ty + 14, 12, GOLD, fill=False)
    cv.circle(tx + 74, ty + 14, 12, GOLD, fill=False)
    cv.rect(tx + 28, ty + 34, 14, 12, GOLD)
    cv.rect(tx + 16, ty + 46, 38, 8, GOLD)


# ------------------------------------------------------------------- poster
STORIES = [
    dict(kicker="MIDDLE EAST", color=RED,
         head="MISSILE DOWN OVER RIYADH",
         sub="Saudi defences intercept a Houthi ballistic missile aimed at "
             "the capital - the third night in a row.",
         scene=scene_missile),
    dict(kicker="PAKISTAN", color=BROWN,
         head="HOSTAGES AT COPPER MINE",
         sub="Militants attack Barrick's Reko Diq camp in Balochistan and "
             "seize hostages, including foreigners.",
         scene=scene_mine),
    dict(kicker="MARKETS", color=TEAL,
         head="BITCOIN SLIDES UNDER $50,000",
         sub="Crypto fear hits a record low as encryption-security worries "
             "sink the market.",
         scene=scene_bitcoin),
    dict(kicker="U.S. POLITICS", color=NAVY_LT,
         head="BOLTON JAILED FOR 6 MONTHS",
         sub="Ex-Trump adviser sentenced over classified notes; fined "
             "$2.25 million.",
         scene=scene_court),
    dict(kicker="U.S. JUSTICE", color=NAVY,
         head="EXECUTION SET FOR TODAY",
         sub="Supreme Court clears the way for the Army's first execution "
             "in 65 years.",
         scene=scene_clock),
    dict(kicker="SPORT", color=GREEN,
         head="WORLD CUP DRAW DAY",
         sub="48 teams learn their groups at the Kennedy Center in "
             "Washington.",
         scene=scene_ball),
]


def draw_poster():
    cv = Canvas(W, H, PAPER)
    # ---- masthead
    cv.rect(0, 0, W, 152, NAVY)
    cv.rect(0, 152, W, 4, GOLD)
    draw_globe(cv, 74, 76, 52)
    cv.text(150, 26, "THE WORLD IN ONE DAY", 4, WHITE)
    cv.text(150, 82, "SATURDAY  -  5 DECEMBER 2026", 3, GOLD_LT)
    cv.text(150, 118, "SIX STORIES FROM AROUND THE GLOBE", 2, (190, 200, 220))
    cv.text(W - 24, 30, "5 DEC", 3, GOLD_LT, align="r")
    cv.text(W - 24, 66, "2026", 3, GOLD_LT, align="r")
    cv.text(W - 24, 102, "No. 339", 2, (190, 200, 220), align="r")

    # ---- panels
    mx, my = 16, 168
    pw, ph, gap = 489, 263, 14
    for i, st in enumerate(STORIES):
        px = mx + (i % 2) * (pw + gap)
        py = my + (i // 2) * (ph + gap)
        cv.rect(px, py, pw, ph, CARD)
        cv.frame(px, py, pw, ph, RULE, 2)
        cv.rect(px + 2, py + 2, pw - 4, 34, st["color"])
        cv.text(px + 14, py + 11, st["kicker"], 2, WHITE)
        cv.text(px + pw - 14, py + 11, "5 DEC 2026", 2,
                (235, 235, 235), align="r")
        cv.para(px + 14, py + 48, st["head"], 3, INK, 25, lh=26)
        cv.para(px + 14, py + 104, st["sub"], 2, GREY, 38, lh=17)
        st["scene"](cv, px + 2, py + ph - 94, pw - 4, 92)

    # ---- footer
    fy = 988
    cv.hline(16, fy, W - 32, RULE, 2)
    cv.text(16, fy + 10, "SOURCES: REUTERS - WALL STREET JOURNAL - BBC - FIFA",
            2, GREY)
    cv.text(W - 16, fy + 10, "DRAWN ENTIRELY IN CODE", 2, GREY, align="r")
    return cv


# ---------------------------------------------------------------------- png
def png_bytes(cv):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw_poster())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()

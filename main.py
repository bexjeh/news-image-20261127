#!/usr/bin/env python3
"""news-image-20261127: sum up Friday 27 November 2026 in one image.

A front-page-style picture: the EU summit deadlock over a 45bn Ukraine
loan leads, with the day's other big stories as illustrated panels --
Hormuz tanker attacks and oil, Russia's overnight drone barrage,
Gaza strikes, Ebola in Congo, New Zealand's hung parliament and Spain
heading to the polls, plus a ticker of the day's other news.

Pure standard library. No network, no files read, no clock, no random
numbers: the same bytes come out of every run.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 241, 222)
INK = (25, 21, 18)
RED = (179, 32, 44)
BLUE = (29, 78, 137)
GOLD = (217, 164, 65)
TEAL = (15, 59, 76)
NIGHT = (16, 24, 40)
DUSK = (91, 35, 51)
DARKRED = (122, 20, 32)
GREEN = (31, 77, 46)
RUST = (140, 47, 27)
WHITE = (250, 248, 240)
GREY = (120, 112, 96)
LIGHTGREY = (210, 202, 182)

# ---------------------------------------------------------------- font
# 5x7 pixel font. '#' is a set pixel, '.' is empty. Only the glyphs the
# image needs are defined; anything else renders as a blank.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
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
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "\u00b7": ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(-(t // 2), t // 2 + 1):
                for b in range(-(t // 2), t // 2 + 1):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        if fill:
            for yy in range(-r, r + 1):
                half = int(math.sqrt(max(0, r * r - yy * yy)))
                for xx in range(-half, half + 1):
                    self.set(cx + xx, cy + yy, color)
        else:
            steps = max(24, int(2 * math.pi * r))
            for i in range(steps):
                a = 2 * math.pi * i / steps
                self.set(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), color)

    def star(self, cx, cy, r_out, r_in, color, rot=-math.pi / 2):
        pts = []
        for i in range(10):
            r = r_out if i % 2 == 0 else r_in
            a = rot + i * math.pi / 5
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        for i in range(10):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % 10]
            self.line(x0, y0, x1, y1, color)
        # fill by scanline between the outline
        for yy in range(cy - r_out, cy + r_out + 1):
            xs = []
            for i in range(10):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % 10]
                if y0 == y1:
                    continue
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(int(x0 + (yy - y0) * (x1 - x0) / (y1 - y0)))
            if len(xs) >= 2:
                xs.sort()
                for xx in range(xs[0], xs[-1] + 1):
                    self.set(xx, yy, color)

    def poly(self, pts, color):
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.line(x0, y0, x1, y1, color)
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if y0 == y1:
                    continue
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(int(x0 + (yy - y0) * (x1 - x0) / (y1 - y0)))
            if len(xs) >= 2:
                xs.sort()
                for k in range(0, len(xs) - 1, 2):
                    for xx in range(xs[k], xs[k + 1] + 1):
                        self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, FONT[" "])
            ox = x + ci * 6 * scale
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "1":
                        self.fill_rect(ox + col * scale, y + row * scale,
                                       scale, scale, color)

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def text_block(self, x, y, s, scale, color, max_width, gap=4):
        for line in wrap_text(s, scale, max_width):
            self.text(x, y, line, scale, color)
            y += 7 * scale + gap
        return y


# ---------------------------------------------------------------- png
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for yy in range(canvas.h):
        raw.append(0)
        raw += canvas.px[yy * stride:(yy + 1) * stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

# ---------------------------------------------------------------- scene
def draw_masthead(c):
    c.text_center(512, 34, "THE WORLD IN ONE DAY", 5, INK)
    c.fill_rect(20, 92, 984, 3, INK)
    c.text_center(512, 104, "FRIDAY 27 NOVEMBER 2026", 3, RED)
    c.text_center(512, 130, "ONE IMAGE  -  THE WHOLE DAY", 2, GREY)
    c.fill_rect(20, 154, 984, 2, INK)


def draw_eu_hero(c, x, y, w, h):
    c.fill_rect(x, y, w, h, BLUE)
    c.rect(x, y, w, h, INK, 3)
    # circle of 12 gold stars around a cracked gold coin
    cx, cy, r = x + 150, y + h // 2 + 8, 108
    for i in range(12):
        a = -math.pi / 2 + i * math.pi / 6
        sx = cx + int(r * math.cos(a))
        sy = cy + int(r * math.sin(a))
        c.star(sx, sy, 13, 5, GOLD)
    c.circle(cx, cy, 62, GOLD)
    c.circle(cx, cy, 62, (150, 105, 20), fill=False)
    c.circle(cx, cy, 54, (232, 184, 84))
    c.text_center(cx, cy - 34, "45BN", 3, (120, 80, 10))
    c.text_center(cx, cy - 10, "LOAN", 3, (120, 80, 10))
    # the crack: a jagged white break across the lower half of the coin,
    # below the text so the figure stays readable
    crack = [(cx - 50, cy + 16), (cx - 26, cy + 34), (cx - 6, cy + 18),
             (cx + 14, cy + 36), (cx + 32, cy + 20), (cx + 50, cy + 34)]
    for i in range(len(crack) - 1):
        c.line(crack[i][0], crack[i][1], crack[i + 1][0], crack[i + 1][1],
               WHITE, 4)
    c.text(x + 300, y + 22, "EUROPE  -  TOP STORY", 2, GOLD)
    c.text(x + 300, y + 52, "EU FAILS TO AGREE", 4, WHITE)
    c.text(x + 300, y + 92, "45BN UKRAINE LOAN", 4, WHITE)
    c.fill_rect(x + 300, y + 138, 620, 3, GOLD)
    c.text_block(x + 300, y + 156,
                 "12+ HOURS OF TALKS IN BRUSSELS END WITH NO DEAL ON "
                 "THE 2028-2034 BUDGET. DECISION PUSHED TO DECEMBER.",
                 2, WHITE, 620, gap=6)
    c.text(x + 300, y + h - 40, "24 STATES BACKED THE LOAN. NO AGREEMENT.",
         2, (200, 215, 235))


def draw_tanker(c, x, y, w, h):
    c.fill_rect(x, y, w, h, TEAL)
    c.rect(x, y, w, h, INK, 3)
    c.text(x + 16, y + 14, "ENERGY", 2, (140, 200, 215))
    # tanker: hull, containers, funnel, flame
    hx, hy = x + 30, y + 92
    c.poly([(hx, hy), (hx + 220, hy), (hx + 205, hy + 34),
            (hx + 12, hy + 34)], (40, 40, 44))
    c.fill_rect(hx + 30, hy - 34, 44, 34, (200, 90, 40))
    c.fill_rect(hx + 82, hy - 34, 44, 34, GOLD)
    c.fill_rect(hx + 134, hy - 34, 44, 34, (200, 90, 40))
    c.fill_rect(hx + 186, hy - 52, 22, 52, (220, 220, 215))
    c.poly([(hx + 197, hy - 78), (hx + 212, hy - 58), (hx + 197, hy - 52),
            (hx + 186, hy - 58)], (255, 140, 30))
    c.poly([(hx + 197, hy - 66), (hx + 206, hy - 54), (hx + 197, hy - 50),
            (hx + 190, hy - 56)], (255, 210, 60))
    # waves
    for k in range(5):
        wx = x + 16 + k * 62
        c.line(wx, y + 140, wx + 30, y + 132, (140, 200, 215), 3)
        c.line(wx + 30, y + 132, wx + 60, y + 140, (140, 200, 215), 3)
    c.text(x + 16, y + 150, "BRENT $97.71", 3, WHITE)
    c.text(x + 16, y + 180, "TANKER ATTACKS IN HORMUZ", 2, (200, 225, 235))


def draw_drones(c, x, y, w, h):
    c.fill_rect(x, y, w, h, NIGHT)
    c.rect(x, y, w, h, INK, 3)
    c.text(x + 16, y + 14, "WAR IN UKRAINE", 2, (160, 175, 210))
    # stars in the night sky
    for sx, sy in [(x + 40, y + 40), (x + 120, y + 34), (x + 250, y + 44),
                   (x + 290, y + 70), (x + 70, y + 66), (x + 200, y + 30)]:
        c.star(sx, sy, 4, 2, (200, 205, 220))
    # laser beam from lower left up to a drone
    c.line(x + 30, y + 138, x + 235, y + 62, GOLD, 3)
    c.line(x + 30, y + 138, x + 235, y + 62, (255, 240, 180), 1)
    # three drones: body + rotors
    for dx, dy, s in [(x + 235, y + 62, 1), (x + 150, y + 88, 1),
                      (x + 275, y + 108, 1)]:
        c.fill_rect(dx - 10 * s, dy - 3, 20 * s, 6, WHITE)
        c.fill_rect(dx - 3, dy - 8, 6, 16, WHITE)
        for rx in (-14, 14):
            c.circle(dx + rx * s, dy - 10, 4, WHITE)
    # explosion star where the beam hits
    c.star(x + 235, y + 62, 16, 6, (255, 210, 60))
    c.text(x + 16, y + 150, "155 DRONES", 3, WHITE)
    c.text(x + 16, y + 180, "JET DRONE DOWNED BY LASER", 2, (200, 210, 230))


def draw_gaza(c, x, y, w, h):
    c.fill_rect(x, y, w, h, DUSK)
    c.rect(x, y, w, h, INK, 3)
    c.text(x + 16, y + 14, "MIDDLE EAST", 2, (235, 190, 170))
    # skyline
    base = y + 136
    for bx, bw, bh in [(x + 22, 34, 62), (x + 62, 26, 88), (x + 94, 40, 54),
                       (x + 140, 30, 96), (x + 176, 36, 66),
                       (x + 218, 28, 80), (x + 252, 34, 58)]:
        c.fill_rect(bx, base - bh, bw, bh, (30, 18, 24))
    # smoke columns
    for sx, sy, sr in [(x + 75, y + 62, 12), (x + 88, y + 44, 16),
                       (x + 155, y + 58, 13), (x + 168, y + 38, 17)]:
        c.circle(sx, sy, sr, (150, 135, 120))
    c.circle(x + 88, y + 44, 9, (180, 168, 152))
    c.circle(x + 168, y + 38, 10, (180, 168, 152))
    c.text(x + 16, y + 150, "10 KILLED", 3, WHITE)
    c.text(x + 16, y + 180, "ISRAELI STRIKES ON GAZA", 2, (240, 205, 190))


def draw_ebola(c, x, y, w, h):
    c.fill_rect(x, y, w, h, DARKRED)
    c.rect(x, y, w, h, INK, 3)
    c.text(x + 16, y + 14, "HEALTH EMERGENCY", 2, (245, 200, 195))
    # virus: spiked circles
    for vx, vy, vr in [(x + 70, y + 95, 30), (x + 165, y + 80, 22),
                       (x + 245, y + 105, 26)]:
        for i in range(10):
            a = i * math.pi / 5
            c.line(vx + int(vr * math.cos(a)), vy + int(vr * math.sin(a)),
                   vx + int((vr + 12) * math.cos(a)),
                   vy + int((vr + 12) * math.sin(a)), (255, 120, 110), 3)
        c.circle(vx, vy, vr, (200, 60, 70))
        c.circle(vx - 8, vy - 8, 7, (255, 150, 140))
        c.circle(vx + 9, vy + 7, 5, (255, 150, 140))
    c.text(x + 16, y + 150, "12,021 CASES", 3, WHITE)
    c.text(x + 16, y + 180, "5,904 DEAD IN CONGO", 2, (245, 205, 200))


def draw_nz(c, x, y, w, h):
    c.fill_rect(x, y, w, h, GREEN)
    c.rect(x, y, w, h, INK, 3)
    c.text(x + 16, y + 14, "NEW ZEALAND", 2, (190, 225, 195))
    # parliament: pediment, columns, steps
    px, py = x + 84, y + 48
    c.poly([(px, py), (px + 160, py), (px + 80, py - 26)], (220, 215, 190))
    c.fill_rect(px + 6, py + 4, 148, 6, (220, 215, 190))
    for k in range(5):
        c.fill_rect(px + 14 + k * 30, py + 12, 12, 62, (220, 215, 190))
    c.fill_rect(px, py + 74, 160, 8, (220, 215, 190))
    c.fill_rect(px - 10, py + 84, 180, 6, (200, 195, 170))
    c.fill_rect(px - 20, py + 92, 200, 6, (180, 175, 150))
    # one seat short: 65 of 130 tally, the last seat empty
    c.text(x + 16, y + 150, "65 OF 130", 3, WHITE)
    c.text(x + 16, y + 180, "ONE SEAT SHORT", 2, (200, 230, 205))


def draw_spain(c, x, y, w, h):
    c.fill_rect(x, y, w, h, RUST)
    c.rect(x, y, w, h, INK, 3)
    c.text(x + 16, y + 14, "SPAIN", 2, (250, 215, 180))
    # ballot box with a ballot going in
    bx, by = x + 118, y + 82
    c.fill_rect(bx - 8, by - 52, 84, 30, WHITE)
    c.line(bx + 2, by - 40, bx + 18, by - 28, RED, 4)
    c.line(bx + 18, by - 28, bx + 44, by - 48, RED, 4)
    c.fill_rect(bx - 28, by - 14, 124, 78, (250, 240, 230))
    c.fill_rect(bx - 28, by - 14, 124, 10, RED)
    c.fill_rect(bx + 22, by - 8, 24, 4, INK)
    c.text(x + 16, y + 150, "VOTING DAY", 3, WHITE)
    c.text(x + 16, y + 180, "ELECTION ON SATURDAY", 2, (250, 220, 190))


def build():
    c = Canvas(W, H, PAPER)
    draw_masthead(c)

    # hero: EU summit deadlock
    draw_eu_hero(c, 20, 168, 984, 300)

    # row 2: oil, drones, Gaza
    draw_tanker(c, 20, 484, 328, 216)
    draw_drones(c, 356, 484, 328, 216)
    draw_gaza(c, 692, 484, 328, 216)

    # row 3: Ebola, New Zealand, Spain
    draw_ebola(c, 20, 716, 328, 216)
    draw_nz(c, 356, 716, 328, 216)
    draw_spain(c, 692, 716, 328, 216)

    # ticker: the rest of the day
    ty = 948
    c.fill_rect(20, ty, 984, 56, INK)
    c.text(36, ty + 12,
           "ALSO: KARACHI COLLAPSE KILLS 7  \u00b7  CAIRO TANKER FIRE KILLS 31",
           2, WHITE)
    c.text(36, ty + 32,
           "MECCA DEFENCE PACT RATIFIED  \u00b7  THANKSGIVING STORMS CUT US POWER",
           2, GOLD)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    canvas = build()
    write_png(canvas, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()

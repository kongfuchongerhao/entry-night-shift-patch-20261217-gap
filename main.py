#!/usr/bin/env python3
"""Retro-futuristic night-shift operator mission patch, 1024x1024 PNG.

Pure standard library: a scanline canvas, a handful of shape primitives,
and a hand-drawn 5x7 pixel alphabet. Writes entry.png into
$MAKEFUN_OUTPUT_DIR (default /output).
"""
import math
import os
import struct
import zlib

SIZE = 1024
CENTER = SIZE // 2

NAVY = (11, 29, 58)
NAVY_LIGHT = (16, 42, 82)
CREAM = (244, 231, 199)
ORANGE = (238, 108, 42)
RED = (198, 52, 48)
WINE = (150, 44, 66)
GOLD = (242, 178, 52)
TEAL = (64, 196, 196)
INK = (8, 16, 34)

# 5x7 glyphs, one string per row, '#' = ink.
GLYPHS = {
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    " ": ["....."] * 7,
}


class Canvas:
    def __init__(self, size, background):
        self.size = size
        self.pixels = bytearray(bytes(background) * size * size)

    def span(self, y, x0, x1, colour):
        """Paint one horizontal run, clipped to the canvas."""
        if not 0 <= y < self.size:
            return
        x0, x1 = max(0, x0), min(self.size, x1)
        if x1 <= x0:
            return
        start = (y * self.size + x0) * 3
        self.pixels[start:start + (x1 - x0) * 3] = bytes(colour) * (x1 - x0)

    def box(self, x0, y0, x1, y1, colour):
        for y in range(y0, y1):
            self.span(y, x0, x1, colour)

    def disc(self, cx, cy, radius, colour, clip_top=None, clip_bottom=None):
        top = cy - radius if clip_top is None else max(cy - radius, clip_top)
        bottom = cy + radius if clip_bottom is None else min(cy + radius, clip_bottom)
        for y in range(top, bottom + 1):
            half = int(math.sqrt(max(0, radius * radius - (y - cy) ** 2)))
            self.span(y, cx - half, cx + half + 1, colour)

    def stroke(self, x0, y0, x1, y1, width, colour):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for step in range(steps + 1):
            x = x0 + (x1 - x0) * step // steps
            y = y0 + (y1 - y0) * step // steps
            self.disc(x, y, width, colour)

    def sparkle(self, cx, cy, radius, colour):
        for dy in range(-radius, radius + 1):
            half = radius - abs(dy)
            self.span(cy + dy, cx - half, cx + half + 1, colour)
        self.box(cx - radius, cy - 2, cx + radius + 1, cy + 3, colour)

    def letter(self, char, x, y, scale, colour):
        for row, line in enumerate(GLYPHS[char]):
            for col, mark in enumerate(line):
                if mark == "#":
                    self.box(x + col * scale, y + row * scale,
                             x + (col + 1) * scale, y + (row + 1) * scale, colour)

    def centred_text(self, text, cx, y, scale, colour):
        width = len(text) * 6 * scale - scale
        x = cx - width // 2
        for char in text:
            self.letter(char, x, y, scale, colour)
            x += 6 * scale

    def arched_text(self, text, cx, cy, radius, scale, colour):
        for index, char in enumerate(text):
            angle = math.radians((index - (len(text) - 1) / 2) * 9.5)
            x = int(cx + radius * math.sin(angle)) - 5 * scale // 2
            y = int(cy - radius * math.cos(angle)) - 7 * scale // 2
            self.letter(char, x, y, scale, colour)

    def save_png(self, path):
        rows = b"".join(
            b"\0" + bytes(self.pixels[y * self.size * 3:(y + 1) * self.size * 3])
            for y in range(self.size))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.size, self.size, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(rows, 9))
               + chunk(b"IEND", b""))
        assert len(png) <= 1024 * 1024
        with open(path, "wb") as handle:
            handle.write(png)
        return len(png)


def paint_patch(canvas):
    c = CENTER
    # Stitched cream ring over an orange pinstripe on deep navy.
    canvas.disc(c, c, 486, CREAM)
    canvas.disc(c, c, 452, ORANGE)
    canvas.disc(c, c, 440, NAVY_LIGHT)
    for degrees in range(0, 360, 6):
        angle = math.radians(degrees)
        canvas.disc(int(c + 468 * math.cos(angle)), int(c + 468 * math.sin(angle)), 5, NAVY)

    # Banded retro sunset behind the operator.
    for top, bottom, colour in [(170, 300, GOLD), (300, 395, ORANGE),
                                (395, 470, RED), (470, 540, WINE)]:
        canvas.disc(c, 470, 300, colour, clip_top=top, clip_bottom=bottom - 1)

    # Deterministic starfield, kept clear of the sunset disc.
    seed = 987654321
    for _ in range(110):
        seed = (seed * 1103515245 + 12345) % 2 ** 31
        x = 90 + seed % 844
        seed = (seed * 1103515245 + 12345) % 2 ** 31
        y = 90 + seed % 700
        if (x - c) ** 2 + (y - c) ** 2 <= 425 ** 2 and (x - c) ** 2 + (y - 470) ** 2 >= 315 ** 2:
            canvas.sparkle(x, y, 3 + seed % 4, CREAM)

    # Crescent moon, upper right.
    canvas.disc(738, 272, 48, CREAM)
    canvas.disc(764, 256, 42, NAVY_LIGHT)

    canvas.arched_text("NIGHT SHIFT", c, c, 382, 8, CREAM)

    # Headset ear cups, then the cream helmet shell and dark face plate.
    for ear_x in (338, 686):
        canvas.disc(ear_x, 460, 42, ORANGE)
        canvas.disc(ear_x, 460, 20, CREAM)
    canvas.box(356, 360, 668, 580, CREAM)
    canvas.disc(c, 360, 156, CREAM, clip_top=204, clip_bottom=420)
    canvas.box(386, 392, 638, 552, INK)
    canvas.disc(c, 392, 126, INK, clip_top=266, clip_bottom=450)

    # Glowing eyes, a small grin, and the headset microphone boom.
    for eye_x in (462, 562):
        canvas.disc(eye_x, 452, 30, TEAL)
        canvas.disc(eye_x, 452, 12, CREAM)
    canvas.box(466, 516, 558, 528, TEAL)
    canvas.box(466, 504, 478, 528, TEAL)
    canvas.box(546, 504, 558, 528, TEAL)
    canvas.stroke(690, 496, 600, 542, 7, CREAM)
    canvas.disc(594, 544, 13, ORANGE)

    # Neck, uniform shoulders, collar V and chest lights.
    canvas.box(472, 580, 552, 616, CREAM)
    for y in range(616, 716):
        half = 150 + (y - 616) * 110 // 100
        canvas.span(y, c - half, c + half + 1, INK)
    canvas.stroke(c - 70, 620, c, 676, 9, ORANGE)
    canvas.stroke(c + 70, 620, c, 676, 9, ORANGE)
    canvas.sparkle(c, 692, 14, GOLD)
    # Chest lights sit on one baseline, clear of the collar sparkle.
    for index, colour in enumerate([TEAL, GOLD, ORANGE, TEAL]):
        canvas.disc(406 + index * 70, 702, 11, colour)

    canvas.centred_text("OPERATOR", c, 738, 10, CREAM)
    canvas.centred_text("EST 03:00", c, 842, 7, GOLD)
    canvas.box(256, 862, 324, 870, ORANGE)
    canvas.box(700, 862, 768, 870, ORANGE)


def main():
    canvas = Canvas(SIZE, NAVY)
    paint_patch(canvas)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    size = canvas.save_png(os.path.join(output_dir, "entry.png"))
    print(f"entry.png {SIZE}x{SIZE} {size} bytes")


if __name__ == "__main__":
    main()

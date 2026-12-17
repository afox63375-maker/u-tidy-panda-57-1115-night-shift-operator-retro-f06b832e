#!/usr/bin/env python3
"""Night Shift Operator mission patch.

A flat-colour, mid-century screen-print style emblem drawn entirely with
the Python standard library.  The scene is rasterised at twice the final
resolution and box-averaged down, which keeps every edge clean while the
shapes themselves stay bold enough to read at sleeve-patch size.
"""

import math
import os
import struct
import zlib

SIZE = 1024          # final image is SIZE x SIZE
SS = 2               # supersampling factor
W = SIZE * SS
H = SIZE * SS

# Flat screen-print palette: ink navy, warm cream, vermilion, amber, teal.
INK = (7, 20, 38)
NAVY = (13, 39, 68)
NAVY_LIFT = (21, 58, 95)
CREAM = (246, 236, 210)
VERMILION = (219, 68, 42)
AMBER = (246, 178, 64)
TEAL = (46, 164, 157)
TEAL_DARK = (27, 110, 112)


class Canvas:
    """A tiny RGB raster with span-based shape fills (coordinates in
    final-image pixels; everything is scaled up internally)."""

    def __init__(self, colour):
        self.px = bytearray(bytes(colour) * (W * H))

    # -- low level -----------------------------------------------------
    def span(self, y, x0, x1, colour):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        start = (y * W + x0) * 3
        self.px[start:start + (x1 - x0 + 1) * 3] = \
            bytes(colour) * (x1 - x0 + 1)

    # -- shapes --------------------------------------------------------
    def rect(self, x, y, w, h, colour):
        x0, y0 = int(round(x * SS)), int(round(y * SS))
        x1 = int(round((x + w) * SS)) - 1
        y1 = int(round((y + h) * SS)) - 1
        for yy in range(y0, y1 + 1):
            self.span(yy, x0, x1, colour)

    def disc(self, cx, cy, r, colour):
        cx, cy, r = cx * SS, cy * SS, r * SS
        for yy in range(int(cy - r), int(cy + r) + 1):
            dy = yy + 0.5 - cy
            if abs(dy) >= r:
                continue
            dx = math.sqrt(r * r - dy * dy)
            self.span(yy, int(math.ceil(cx - dx)), int(math.floor(cx + dx)),
                      colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy + 0.5 - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, int(math.ceil(cx - dx)), int(math.floor(cx + dx)),
                      colour)

    def polygon(self, points, colour):
        pts = [(x * SS, y * SS) for x, y in points]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            yc = yy + 0.5
            hits = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    hits.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            hits.sort()
            for i in range(0, len(hits) - 1, 2):
                self.span(yy, int(math.ceil(hits[i])),
                          int(math.floor(hits[i + 1])), colour)

    def thick_line(self, points, width, colour):
        r = width / 2.0
        for i in range(len(points) - 1):
            x0, y0 = points[i]
            x1, y1 = points[i + 1]
            steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 1.5))
            for s in range(steps + 1):
                t = s / steps
                self.disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, colour)

    def arc(self, cx, cy, r, start_deg, end_deg, width, colour):
        pts = []
        steps = max(8, int(abs(end_deg - start_deg) / 2))
        for s in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * s / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.thick_line(pts, width, colour)

    def sparkle(self, cx, cy, r, colour):
        """Four-point star: two slim diamonds crossed."""
        w = r * 0.22
        self.polygon([(cx, cy - r), (cx + w, cy), (cx, cy + r),
                      (cx - w, cy)], colour)
        self.polygon([(cx - r, cy), (cx, cy - w), (cx + r, cy),
                      (cx, cy + w)], colour)

    # -- output --------------------------------------------------------
    def downsample(self):
        out = bytearray(SIZE * SIZE * 3)
        src = self.px
        for y in range(SIZE):
            row0 = (2 * y) * W * 3
            row1 = (2 * y + 1) * W * 3
            dst = y * SIZE * 3
            for x in range(SIZE):
                i0 = row0 + 6 * x
                i1 = row1 + 6 * x
                o = dst + 3 * x
                out[o] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
                out[o + 1] = (src[i0 + 1] + src[i0 + 4] +
                              src[i1 + 1] + src[i1 + 4]) >> 2
                out[o + 2] = (src[i0 + 2] + src[i0 + 5] +
                              src[i1 + 2] + src[i1 + 5]) >> 2
        return out


# A chunky 5x7 block alphabet, drawn as filled cells so the lettering
# stays crisp and exactly spelled at any size.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    " ": (".....",) * 7,
}


def draw_text(cv, text, cx, cy, cell, colour, tracking=1.6):
    """Straight centred lettering; `cell` is one block in final pixels."""
    advance = (5 + tracking) * cell
    width = advance * len(text) - tracking * cell
    x = cx - width / 2.0
    y = cy - 3.5 * cell
    for ch in text:
        for row, line in enumerate(GLYPHS[ch]):
            for col, mark in enumerate(line):
                if mark == "#":
                    cv.rect(x + col * cell, y + row * cell,
                            cell + 0.4, cell + 0.4, colour)
        x += advance


def draw_arc_text(cv, text, cx, cy, radius, centre_deg, cell, colour,
                  flip=False):
    """Lettering set around the patch ring.  With flip=True the glyphs
    hang from the inside of the ring so bottom text reads left-to-right."""
    advance = (5 + 1.7) * cell
    step = math.degrees(advance / radius)
    start = centre_deg + (step * (len(text) - 1) / 2.0 if flip
                          else -step * (len(text) - 1) / 2.0)
    for i, ch in enumerate(text):
        ang = start + (step * i if not flip else -step * i)
        a = math.radians(ang)
        # Radial (outward) and tangential (reading direction) unit axes.
        rx, ry = math.cos(a), math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)
        if flip:
            rx, ry, tx, ty = -rx, -ry, -tx, -ty
        gx = cx + radius * math.cos(a)
        gy = cy + radius * math.sin(a)
        for row, line in enumerate(GLYPHS[ch]):
            for col, mark in enumerate(line):
                if mark != "#":
                    continue
                # Local glyph coords: u across, v down from glyph top.
                u0, v0 = (col - 2.5) * cell, (row - 3.5) * cell
                corners = []
                for u, v in ((u0, v0), (u0 + cell + 0.4, v0),
                             (u0 + cell + 0.4, v0 + cell + 0.4),
                             (u0, v0 + cell + 0.4)):
                    # v grows downward in glyph space, i.e. against the
                    # outward radial axis.
                    corners.append((gx + tx * u - rx * v,
                                    gy + ty * u - ry * v))
                cv.polygon(corners, colour)


def orbit_point(cx, cy, rx, ry, tilt_deg, ang_deg):
    a = math.radians(ang_deg)
    t = math.radians(tilt_deg)
    x, y = rx * math.cos(a), ry * math.sin(a)
    return (cx + x * math.cos(t) - y * math.sin(t),
            cy + x * math.sin(t) + y * math.cos(t))


def draw_orbit(cv, cx, cy, rx, ry, tilt, start, end, width, colour):
    pts = [orbit_point(cx, cy, rx, ry, tilt, start + (end - start) * s / 90)
           for s in range(91)]
    cv.thick_line(pts, width, colour)


def build_scene():
    cv = Canvas(INK)
    cx = cy = SIZE / 2.0

    # --- patch body: vermilion edge, cream lettering ring, navy field
    cv.disc(cx, cy, 499, VERMILION)
    cv.disc(cx, cy, 490, CREAM)
    cv.disc(cx, cy, 437, VERMILION)
    cv.disc(cx, cy, 429, NAVY)

    # Stitched seam dashes just inside the outer edge.
    for i in range(72):
        a = math.radians(i * 5)
        cv.disc(cx + 494 * math.cos(a), cy + 494 * math.sin(a), 2.6, CREAM)

    # Halftone dot field low in the navy, a screen-print texture that
    # stays quiet behind the emblem.
    for row in range(9):
        for col in range(26):
            x = 205 + col * 25 + (12 if row % 2 else 0)
            y = 700 + row * 25
            if math.hypot(x - cx, y - cy) < 408:
                cv.disc(x, y, 3.2, NAVY_LIFT)

    # Sparse stars in the night field.
    for x, y, r, col in ((218, 300, 17, CREAM), (300, 205, 12, AMBER),
                         (742, 238, 14, CREAM), (812, 420, 11, AMBER),
                         (205, 560, 11, AMBER), (828, 640, 15, CREAM),
                         (660, 168, 10, CREAM), (368, 150, 10, CREAM)):
        cv.sparkle(x, y, r, col)
    for x, y in ((262, 420), (782, 330), (700, 760), (300, 690),
                 (590, 150), (170, 452)):
        cv.disc(x, y, 5, CREAM)

    # --- crescent moon cradling the operator from the upper left
    cv.disc(438, 442, 272, CREAM)
    cv.disc(528, 386, 238, NAVY)
    # Re-lay halftone-free navy is fine; add two crater dots on the limb.
    cv.disc(252, 520, 13, (226, 212, 182))
    cv.disc(292, 330, 9, (226, 212, 182))

    # --- orbit sweep behind the operator, satellite riding upper right
    draw_orbit(cv, cx, 512, 392, 128, -17, 0, 360, 9, TEAL)

    # --- the operator -------------------------------------------------
    # Antenna with a star tip.
    cv.thick_line([(512, 318), (512, 232)], 13, CREAM)
    cv.sparkle(512, 205, 34, AMBER)
    cv.disc(512, 205, 9, VERMILION)

    # Helmet dome and its navy face plate.
    cv.disc(512, 492, 190, CREAM)
    cv.rect(322, 492, 380, 128, CREAM)          # square the dome's base
    # Ear pods overlapping the dome's flanks.
    cv.disc(324, 512, 44, VERMILION)
    cv.disc(700, 512, 44, VERMILION)
    cv.disc(324, 512, 20, AMBER)
    cv.disc(700, 512, 20, AMBER)
    cv.disc(512, 500, 158, NAVY)
    cv.rect(354, 500, 316, 104, NAVY)
    # Helmet brow stripe.
    cv.arc(512, 492, 174, 205, 335, 17, VERMILION)

    # One big amber eye: the night-shift operator, wide awake.
    cv.disc(512, 478, 74, AMBER)
    cv.disc(512, 478, 40, INK)
    cv.disc(534, 454, 15, CREAM)
    # Cheerful indicator cheeks.
    cv.disc(408, 552, 13, TEAL)
    cv.disc(616, 552, 13, TEAL)
    # Small smile arc under the eye.
    cv.arc(512, 548, 44, 25, 155, 11, CREAM)

    # Neck ring, then the chest console.
    cv.rect(452, 618, 120, 26, VERMILION)
    cv.polygon([(392, 644), (632, 644), (676, 792), (348, 792)], TEAL_DARK)
    cv.polygon([(410, 662), (614, 662), (648, 774), (376, 774)], NAVY)
    # Three indicator lamps.
    for x, col in ((452, VERMILION), (512, AMBER), (572, TEAL)):
        cv.disc(x, 700, 17, col)
    # Heartbeat waveform across the console screen.
    cv.thick_line([(404, 742), (452, 742), (474, 716), (498, 758),
                   (518, 742), (566, 742), (586, 724), (604, 742),
                   (628, 742)], 9, CREAM)

    # Orbit passing in front of the console, satellite on the wire.
    draw_orbit(cv, cx, 512, 392, 128, -17, 18, 128, 9, TEAL)
    sx, sy = orbit_point(cx, 512, 392, 128, -17, -38)
    cv.polygon([(sx - 58, sy - 16), (sx - 22, sy - 26), (sx - 16, sy + 2),
                (sx - 52, sy + 12)], TEAL)
    cv.polygon([(sx + 22, sy - 26), (sx + 58, sy - 16), (sx + 52, sy + 12),
                (sx + 16, sy + 2)], TEAL)
    cv.rect(sx - 19, sy - 19, 38, 38, CREAM)
    cv.disc(sx, sy, 9, VERMILION)

    # --- ribbon banner with the unit designation
    cv.polygon([(196, 824), (250, 824), (250, 884), (196, 884),
                (222, 854)], TEAL_DARK)
    cv.polygon([(828, 824), (774, 824), (774, 884), (828, 884),
                (802, 854)], TEAL_DARK)
    cv.rect(238, 812, 548, 76, VERMILION)
    draw_text(cv, "AUTONOMOUS UNIT 03", cx, 850, 4.6, CREAM, tracking=1.2)

    # --- ring lettering and side stars
    draw_arc_text(cv, "NIGHT SHIFT", cx, cy, 463, -90, 6.6, NAVY)
    draw_arc_text(cv, "OPERATOR", cx, cy, 463, 90, 6.6, NAVY, flip=True)
    cv.sparkle(512 - 463, 512, 21, VERMILION)
    cv.sparkle(512 + 463, 512, 21, VERMILION)

    return cv


def write_png(path, pixels):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = build_scene()
    write_png(os.path.join(out_dir, "entry.png"), canvas.downsample())


if __name__ == "__main__":
    main()

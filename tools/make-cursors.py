#!/usr/bin/env python3
"""Draws the ring cursors: a thick coloured ring with a see-through fill, a white square in the
middle, a thin dark edge and a soft glow, so it shows on light and dark ground. Writes one .cur per colour (32-128 px, PNG images, hotspot
on the dot) into cursors/, and media/preview.png for the store. Standard library only."""
import math, os, struct, zlib

COLOURS = {
    "White": (245, 245, 245), "Yellow": (255, 214, 10), "Cyan": (40, 220, 255),
    "Red": (255, 70, 70), "Green": (80, 235, 110), "Magenta": (255, 80, 220),
}
SIZES = [32, 48, 64, 96, 128]
SS = 4  # samples per pixel each way
FILL = 0.55  # opacity of the tint inside the ring

def png(w, h, rgba):
    raw = b"".join(b"\0" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def draw(s, colour):
    h = s // 2
    c = h + 0.5                         # centre on the hotspot pixel
    r_out = 0.40 * s                    # outer edge of the ring
    r_in = r_out - max(2.0, 0.10 * s)   # inner edge of the ring
    edge = max(1.0, 0.025 * s)          # thin dark outline outside the ring
    glow = max(1.5, 0.07 * s)           # soft glow beyond the outline
    sq = max(0.75, 0.022 * s)            # half size of the white centre square
    sq_rim = max(0.75, 0.015 * s)        # coloured rim round the square
    deep = [ch * 0.8 for ch in colour]  # the fill is a deeper shade of the ring
    white = (255, 255, 255)
    out = []
    for y in range(s):
        for x in range(s):
            pr = pg = pb = pa = 0.0     # premultiplied sums over the samples
            for j in range(SS):
                for i in range(SS):
                    dx = x + (i + .5) / SS - c
                    dy = y + (j + .5) / SS - c
                    d = math.hypot(dx, dy)
                    box = max(abs(dx), abs(dy))
                    if box <= sq:
                        rgb, a = white, 1.0
                    elif box <= sq + sq_rim:
                        rgb, a = colour, 1.0
                    elif d <= r_in:
                        rgb, a = deep, FILL + 0.15 * (1 - d / r_in)   # a touch lighter in the middle
                    elif d <= r_out:
                        rgb, a = colour, 1.0
                    elif d <= r_out + edge:
                        rgb, a = (0, 0, 0), 0.85
                    elif d <= r_out + edge + glow:
                        t = 1 - (d - r_out - edge) / glow
                        rgb, a = colour, 0.45 * t * t
                    else:
                        continue
                    pr += rgb[0] * a; pg += rgb[1] * a; pb += rgb[2] * a; pa += a
            n = SS * SS
            if pa == 0:
                out += [0, 0, 0, 0]
                continue
            out += [round(pr / pa), round(pg / pa), round(pb / pa), round(pa / n * 255)]
    return png(s, s, out)

def cur(images):
    head = struct.pack("<HHH", 0, 2, len(images))
    off = 6 + 16 * len(images)
    dirs, data = b"", b""
    for s, img in images:
        dirs += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, s // 2, s // 2, len(img), off + len(data))
        data += img
    return head + dirs + data

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for name, colour in COLOURS.items():
    with open(os.path.join(root, "cursors", f"Ring {name}.cur"), "wb") as f:
        f.write(cur([(s, draw(s, colour)) for s in SIZES]))

# Store preview: each colour at 96 px on a dark and a light strip.
s, pad = 96, 24
w, hh = len(COLOURS) * (s + pad) + pad, 2 * (s + pad) + pad
canvas = [0] * (w * hh * 4)
for y in range(hh):
    g = (32, 34, 40) if y < hh // 2 else (205, 200, 190)
    for x in range(w):
        canvas[(y * w + x) * 4:(y * w + x) * 4 + 4] = [*g, 255]
for k, colour in enumerate(COLOURS.values()):
    p = draw(s, colour)
    raw = zlib.decompress(p[p.index(b"IDAT") + 4:p.index(b"IEND") - 8])
    for row in range(2):
        ox, oy = pad + k * (s + pad), pad + row * (s + pad)
        for y in range(s):
            line = raw[y * (s * 4 + 1) + 1:(y + 1) * (s * 4 + 1)]
            for x in range(s):
                r, g, b, a = line[x * 4:x * 4 + 4]
                i = ((oy + y) * w + ox + x) * 4
                for ch, v in enumerate((r, g, b)):
                    canvas[i + ch] = round(v * a / 255 + canvas[i + ch] * (1 - a / 255))
with open(os.path.join(root, "media", "preview.png"), "wb") as f:
    f.write(png(w, hh, canvas))

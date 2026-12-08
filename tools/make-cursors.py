#!/usr/bin/env python3
"""Draws the ring cursors: a thick coloured ring with a tinted fill, a tiny white centre point, a thin
dark edge and a soft glow, so it shows on light and dark ground. One .cur per game cursor (named
exactly like the cursor, see the AxiDPS cursor names) plus six "Pointer <colour>" files, 32-128 px,
PNG images, hotspot on the ring centre. Text and the four resize cursors carry a small mark (I-beam
or double arrow) instead of the centre point. Writes cursors/*.cur and media/preview.png, and
/var/tmp/ring-preview.png when that folder exists. Standard library only."""
import math, os, struct, zlib

POINTERS = {
    "White": (245, 245, 245), "Yellow": (255, 214, 10), "Cyan": (40, 220, 255),
    "Red": (255, 70, 70), "Green": (80, 235, 110), "Magenta": (255, 80, 220),
}
RED, GREEN, WHITE = POINTERS["Red"], POINTERS["Green"], POINTERS["White"]
GOLD, BLUE, GREY = (240, 190, 70), (80, 150, 255), (150, 150, 158)
# name -> (colour, mark, dimmed). Mark is None (centre point), "ibeam" or a direction (dx, dy).
CURSORS = {
    "Attack": (RED, None, False), "Target": (RED, None, False),
    "Friendly": (GREEN, None, False), "Rotate friendly": (GREEN, None, False),
    "Interact": (GOLD, None, False), "Talk": (GOLD, None, False), "Inspect": (GOLD, None, False),
    "Hand": (GOLD, None, False), "Grab": (GOLD, None, False), "Split": (GOLD, None, False),
    "Spirit": (GOLD, None, False), "Spirit blue": (BLUE, None, False),
    "Interact off": (GREY, None, True), "Grab off": (GREY, None, True), "Target off": (GREY, None, True),
    "Text": (WHITE, "ibeam", False),
    "Resize left-right": (WHITE, (1, 0), False), "Resize up-down": (WHITE, (0, 1), False),
    "Resize diagonal NE-SW": (WHITE, (1, -1), False), "Resize diagonal NW-SE": (WHITE, (1, 1), False),
    "Rotate": (WHITE, None, False), "Brush": (WHITE, None, False), "Dropper": (WHITE, None, False),
}
FILES = {f"Pointer {n}": (c, None, False) for n, c in POINTERS.items()}
FILES.update(CURSORS)
SIZES = [32, 48, 64, 96, 128]
SS = 4  # samples per pixel each way
FILL = 0.55  # opacity of the tint inside the ring
DIM = 0.6  # overall opacity of the dimmed (unavailable) cursors

def png(w, h, rgba):
    raw = b"".join(b"\0" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def seg_sd(px, py, a, b, hw):
    ax, ay = a; bx, by = b
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy)))
    return math.hypot(px - ax - t * vx, py - ay - t * vy) - hw

def tri_sd(px, py, tri):
    sides = [(tri[i], tri[(i + 1) % 3]) for i in range(3)]
    d = min(seg_sd(px, py, a, b, 0) for a, b in sides)
    cr = [(b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0]) for a, b in sides]
    inside = all(c >= 0 for c in cr) or all(c <= 0 for c in cr)
    return -d if inside else d

def mark_shapes(mark, s, c):
    """Segments (a, b, half width) and triangles of a mark, in pixels around centre c."""
    hw = max(0.7, 0.022 * s)
    if mark == "ibeam":
        h, w = 0.15 * s, 0.075 * s
        return ([((c, c - h), (c, c + h), hw), ((c - w, c - h), (c + w, c - h), hw),
                 ((c - w, c + h), (c + w, c + h), hw)], [])
    ux, uy = mark
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    vx, vy = -uy, ux
    L, hl, hwid = 0.17 * s, 0.10 * s, 0.075 * s
    segs, tris = [((c - ux * (L - hl), c - uy * (L - hl)), (c + ux * (L - hl), c + uy * (L - hl)), hw)], []
    for sg in (1, -1):
        tip = (c + sg * ux * L, c + sg * uy * L)
        bx, by = c + sg * ux * (L - hl), c + sg * uy * (L - hl)
        tris.append((tip, (bx + vx * hwid, by + vy * hwid), (bx - vx * hwid, by - vy * hwid)))
    return segs, tris

def draw(s, colour, mark=None, dim=False):
    h = s // 2
    c = h + 0.5                         # centre on the hotspot pixel
    r_out = 0.40 * s                    # outer edge of the ring
    r_in = r_out - max(2.0, 0.10 * s)   # inner edge of the ring
    edge = max(1.0, 0.025 * s)          # thin dark outline outside the ring
    glow = max(1.5, 0.07 * s)           # soft glow beyond the outline
    sq = max(0.5, 0.012 * s)            # half size of the white centre square
    sq_rim = max(0.5, 0.01 * s)        # coloured rim round the square
    m_edge = max(0.5, 0.016 * s)        # dark outline round a mark
    deep = [ch * 0.8 for ch in colour]  # the fill is a deeper shade of the ring
    white = (255, 255, 255)
    segs, tris = mark_shapes(mark, s, c) if mark else ([], [])
    mr = 0.27 * s                       # marks live inside this radius
    k = DIM if dim else 1.0
    out = []
    for y in range(s):
        for x in range(s):
            pr = pg = pb = pa = 0.0     # premultiplied sums over the samples
            for j in range(SS):
                for i in range(SS):
                    px = x + (i + .5) / SS
                    py = y + (j + .5) / SS
                    dx, dy = px - c, py - c
                    d = math.hypot(dx, dy)
                    box = max(abs(dx), abs(dy))
                    msd = 99.0
                    if mark and d < mr:
                        msd = min([seg_sd(px, py, a, b, w) for a, b, w in segs]
                                  + [tri_sd(px, py, t) for t in tris])
                    if mark and msd <= 0:
                        rgb, a = white, 1.0
                    elif mark and msd <= m_edge:
                        rgb, a = (0, 0, 0), 0.9
                    elif not mark and box <= sq:
                        rgb, a = white, 1.0
                    elif not mark and box <= sq + sq_rim:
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
                    a *= k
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
cache = {}
def image(name, s):
    if (name, s) not in cache:
        cache[(name, s)] = draw(s, *FILES[name])
    return cache[(name, s)]

for name in FILES:
    with open(os.path.join(root, "cursors", f"{name}.cur"), "wb") as f:
        f.write(cur([(s, image(name, s)) for s in SIZES]))

# Contact sheet: every file at 64 px on mid-grey, eight to a row.
s, pad, cols = 64, 20, 8
names = list(FILES)
rows = -(-len(names) // cols)
w, hh = cols * (s + pad) + pad, rows * (s + pad) + pad
canvas = [0] * (w * hh * 4)
for p in range(w * hh):
    canvas[p * 4:p * 4 + 4] = [128, 128, 128, 255]
for k, name in enumerate(names):
    p = image(name, s)
    raw = zlib.decompress(p[p.index(b"IDAT") + 4:p.index(b"IEND") - 8])
    ox, oy = pad + (k % cols) * (s + pad), pad + (k // cols) * (s + pad)
    for y in range(s):
        line = raw[y * (s * 4 + 1) + 1:(y + 1) * (s * 4 + 1)]
        for x in range(s):
            r, g, b, a = line[x * 4:x * 4 + 4]
            i = ((oy + y) * w + ox + x) * 4
            for ch, v in enumerate((r, g, b)):
                canvas[i + ch] = round(v * a / 255 + canvas[i + ch] * (1 - a / 255))
sheet = png(w, hh, canvas)
with open(os.path.join(root, "media", "preview.png"), "wb") as f:
    f.write(sheet)
if os.path.isdir("/var/tmp"):
    with open("/var/tmp/ring-preview.png", "wb") as f:
        f.write(sheet)

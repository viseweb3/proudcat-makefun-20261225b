import os, math, random, struct, zlib

# Pure-stdlib raster painter: the grader image ships no Pillow,
# so shapes are scanline-filled here at 2x and written as PNG via zlib.
class Raster:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))
    def _span(self, y, x0, x1, col):
        if y < 0 or y >= self.h: return
        x0, x1 = max(0, int(math.ceil(x0))), min(self.w - 1, int(math.floor(x1)))
        if x1 < x0: return
        base = (y * self.w + x0) * 3
        if len(col) < 4 or col[3] >= 255:
            self.buf[base:base + (x1 - x0 + 1) * 3] = bytes(col[:3]) * (x1 - x0 + 1)
        else:
            a, ia = col[3], 255 - col[3]
            for x in range(x0, x1 + 1):
                i = base + (x - x0) * 3
                self.buf[i] = (col[0] * a + self.buf[i] * ia) // 255
                self.buf[i + 1] = (col[1] * a + self.buf[i + 1] * ia) // 255
                self.buf[i + 2] = (col[2] * a + self.buf[i + 2] * ia) // 255
    def _px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self._span(y, x, x, col)
    def rectangle(self, b, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [int(round(v)) for v in b]
        if fill:
            for y in range(y0, y1 + 1): self._span(y, x0, x1, fill)
        if outline:
            for i in range(width):
                self._span(y0 + i, x0, x1, outline); self._span(y1 - i, x0, x1, outline)
                for y in range(y0, y1 + 1):
                    self._span(y, x0 + i, x0 + i, outline); self._span(y, x1 - i, x1 - i, outline)
    def ellipse(self, b, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = b; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(0.5, (x1 - x0) / 2), max(0.5, (y1 - y0) / 2)
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            t = 1 - ((y - cy) / ry) ** 2
            if t < 0: continue
            dx = rx * math.sqrt(t)
            if fill: self._span(y, cx - dx, cx + dx, fill)
            if outline:
                irx, iry = max(0.0, rx - width), max(0.0, ry - width)
                it = 1 - ((y - cy) / iry) ** 2 if iry else -1
                idx = irx * math.sqrt(it) if it >= 0 else -1
                if idx < 0: self._span(y, cx - dx, cx + dx, outline)
                else:
                    self._span(y, cx - dx, cx - idx, outline)
                    self._span(y, cx + idx, cx + dx, outline)
    def rounded_rectangle(self, b, radius=0, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = b; r = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
        def half(y, inset):
            yy0, yy1, rr = y0 + inset, y1 - inset, max(0.0, r - inset)
            if y < yy0 or y > yy1: return None
            dy = max(yy0 + rr - y, y - (yy1 - rr), 0)
            dx = rr - math.sqrt(max(0.0, rr * rr - dy * dy)) if rr else 0
            return x0 + inset + dx, x1 - inset - dx
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            seg = half(y, 0)
            if not seg: continue
            if fill: self._span(y, seg[0], seg[1], fill)
            if outline:
                inner = half(y, width)
                if not inner or y < y0 + width or y > y1 - width:
                    self._span(y, seg[0], seg[1], outline)
                else:
                    self._span(y, seg[0], inner[0], outline)
                    self._span(y, inner[1], seg[1], outline)
    def polygon(self, pts, fill=None, outline=None, width=1):
        if fill:
            ys = [p[1] for p in pts]
            for y in range(int(math.floor(min(ys))), int(math.ceil(max(ys))) + 1):
                nodes = []
                for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                    if (ay <= y < by) or (by <= y < ay):
                        nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
                nodes.sort()
                for i in range(0, len(nodes) - 1, 2):
                    self._span(y, nodes[i], nodes[i + 1], fill)
        if outline:
            self.line(list(pts) + [pts[0]], fill=outline, width=width)
    def line(self, pts, fill=None, width=1, joint=None):
        if fill is None: return
        r = width / 2
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay; ln2 = dx * dx + dy * dy or 1
            for y in range(int(math.floor(min(ay, by) - r)), int(math.ceil(max(ay, by) + r)) + 1):
                for x in range(int(math.floor(min(ax, bx) - r)), int(math.ceil(max(ax, bx) + r)) + 1):
                    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / ln2))
                    if (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2 <= r * r:
                        self._px(x, y, fill)
    def arc(self, b, a0, a1, fill=None, width=1):
        if fill is None: return
        x0, y0, x1, y1 = b; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(0.5, (x1 - x0) / 2), max(0.5, (y1 - y0) / 2)
        irx, iry = max(0.0, rx - width), max(0.0, ry - width)
        sweep = (a1 - a0) % 360 or 360
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            for x in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 1: continue
                if irx and iry and ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2 < 1: continue
                ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
                if (ang - a0) % 360 <= sweep: self._px(x, y, fill)
    def save_png(self, path, out_w):
        step = self.w // out_w; rows = []
        for oy in range(out_w):
            row = bytearray()
            for ox in range(out_w):
                sr = sg = sb = 0
                for dy in range(step):
                    base = ((oy * step + dy) * self.w + ox * step) * 3
                    for dx in range(step):
                        i = base + dx * 3
                        sr += self.buf[i]; sg += self.buf[i + 1]; sb += self.buf[i + 2]
                n = step * step; row += bytes((sr // n, sg // n, sb // n))
            rows.append(b"\x00" + bytes(row))
        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", out_w, out_w, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(b"".join(rows), 6)) + chunk(b"IEND", b"")
        with open(path, "wb") as fh: fh.write(png)

S = 2
W = 1024 * S
img = Raster(W, W, (240, 232, 218))
d = img
random.seed(5)

def sc(v): return v * S
def box(x0, y0, x1, y1): return [sc(x0), sc(y0), sc(x1), sc(y1)]
def ell(x0, y0, x1, y1, **k): d.ellipse(box(x0, y0, x1, y1), **k)
def rrect(x0, y0, x1, y1, r, **k): d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), **k)
def poly(pts, **k): d.polygon([(sc(x), sc(y)) for x, y in pts], **k)
def line(pts, fill, w=6): d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(w), joint="curve")
def arc(x0, y0, x1, y1, a0, a1, fill, w=6):
    # normalize wrap-around arcs (mug handles) so every Pillow version draws them the same
    if a1 < a0: a1 += 360
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(w))

INK = (58, 44, 40)
# kitchen wall tiles + floor
d.rectangle(box(0, 0, 1024, 640), fill=(226, 236, 228))
for x in range(0, 1025, 128): line([(x, 0), (x, 640)], (198, 214, 202), 4)
for y in range(0, 641, 128): line([(0, y), (1024, y)], (198, 214, 202), 4)
d.rectangle(box(0, 640, 1024, 1024), fill=(214, 176, 128))
for y in range(700, 1024, 62): line([(0, y), (1024, y)], (188, 148, 100), 4)
for x in range(-100, 1200, 210): line([(x, 640), (x - 90, 1024)], (188, 148, 100), 3)
# window with sun, shelf with surviving plant
rrect(660, 60, 950, 360, 14, fill=(196, 228, 240), outline=INK, width=sc(7))
line([(805, 60), (805, 360)], INK, 6); line([(660, 210), (950, 210)], INK, 6)
ell(700, 95, 772, 167, fill=(252, 210, 90))
poly([(660, 360), (770, 265), (880, 360)], fill=(120, 178, 120))
poly([(820, 360), (905, 285), (950, 360)], fill=(96, 156, 104))
rrect(70, 300, 400, 330, 8, fill=(150, 106, 70), outline=INK, width=sc(5))
# intact plant on shelf (the survivor, leaning away)
poly([(150, 300), (235, 300), (222, 225), (163, 225)], fill=(96, 150, 190), outline=INK, width=sc(5))
for a, ln in [(-70, 95), (-35, 115), (0, 125), (38, 105), (72, 85)]:
    x2 = 192 + math.sin(math.radians(a)) * ln; y2 = 228 - math.cos(math.radians(a)) * ln
    line([(192, 230), (x2, y2)], (70, 140, 84), 9)
    ell(x2 - 26, y2 - 20, x2 + 26, y2 + 20, fill=(92, 168, 100), outline=INK, width=sc(3))
# mugs on shelf
for x, c in [(285, (232, 120, 90)), (345, (250, 190, 80))]:
    rrect(x, 248, x + 46, 302, 8, fill=c, outline=INK, width=sc(4))
    arc(x + 38, 258, x + 68, 292, 270, 90, INK, 5)

# ---- the crime scene: overturned flowerpot, soil, broken plant ----
# soil spill
ell(95, 855, 520, 985, fill=(96, 66, 44))
ell(160, 830, 460, 950, fill=(116, 82, 54))
for _ in range(70):
    x, y = random.uniform(110, 520), random.uniform(845, 975); r = random.uniform(5, 15)
    ell(x - r, y - r * 0.7, x + r, y + r * 0.7, fill=random.choice([(80, 54, 36), (132, 96, 62), (100, 70, 46)]))
# pot on its side, cracked, rim toward viewer-left
poly([(150, 745), (360, 700), (395, 845), (190, 905)], fill=(196, 96, 62), outline=INK, width=sc(7))
ell(118, 730, 215, 918, fill=(214, 116, 76), outline=INK, width=sc(7))   # rim opening
ell(140, 758, 196, 890, fill=(96, 66, 44))                                # soil inside rim
line([(255, 725), (300, 790), (272, 855)], INK, 6)                       # crack
line([(300, 790), (352, 775)], INK, 5)
# broken shards
poly([(430, 920), (505, 895), (520, 950), (455, 968)], fill=(196, 96, 62), outline=INK, width=sc(5))
poly([(70, 940), (135, 925), (140, 978), (80, 985)], fill=(214, 116, 76), outline=INK, width=sc(5))
# uprooted plant sprawled, roots up
for a, ln in [(-95, 130), (-60, 155), (-25, 165), (15, 150), (55, 125)]:
    x2 = 300 + math.sin(math.radians(a)) * ln; y2 = 880 - abs(math.cos(math.radians(a))) * ln * 0.45 - 10
    line([(300, 885), (x2, y2)], (70, 140, 84), 10)
    ell(x2 - 34, y2 - 24, x2 + 34, y2 + 24, fill=(92, 168, 100), outline=INK, width=sc(4))
for i in range(7):  # roots
    a = math.radians(-50 + i * 18)
    line([(215, 830), (215 + math.sin(a) * 70, 830 - math.cos(a) * 55)], (150, 116, 80), 6)

# ---- spilled coffee: mug tipped, brown puddle reaching cat's paw ----
ell(560, 880, 980, 1005, fill=(110, 66, 38))
ell(625, 862, 925, 972, fill=(134, 84, 48))
ell(690, 885, 845, 935, fill=(160, 106, 64, 160))
for x, y, r in [(545, 930, 20), (975, 905, 16), (905, 995, 14), (600, 995, 12)]:
    ell(x - r, y - r * 0.6, x + r, y + r * 0.6, fill=(110, 66, 38))
# tipped mug on side, clear of the cat
poly([(855, 745), (975, 705), (1005, 825), (885, 868)], fill=(72, 130, 180), outline=INK, width=sc(7))
ell(828, 732, 912, 875, fill=(96, 158, 205), outline=INK, width=sc(7))
ell(846, 758, 896, 850, fill=(110, 66, 38))
arc(930, 655, 1018, 760, 300, 130, INK, 12)  # handle
line([(875, 815), (720, 910)], (110, 66, 38), 20)  # coffee stream trail
# coffee paw prints leading away — evidence
def paw(cx, cy, s, col=(110, 66, 38)):
    ell(cx - s, cy - s * 0.75, cx + s, cy + s * 0.75, fill=col)
    for dx, dy in [(-1.15, -0.95), (-0.4, -1.25), (0.4, -1.25), (1.15, -0.95)]:
        ell(cx + dx * s - s * 0.42, cy + dy * s - s * 0.42, cx + dx * s + s * 0.42, cy + dy * s + s * 0.42, fill=col)
paw(655, 955, 17); paw(590, 905, 15); paw(665, 845, 14)

# ---- the cat: sitting tall, serene, utterly unbothered ----
CAT = (245, 150, 70); CAT_D = (214, 116, 44); CREAM = (255, 238, 214)
# tail curled neatly around the front, tip flicking (drawn after body below)
# haunches + upright body
ell(545, 745, 705, 950, fill=CAT, outline=INK, width=sc(7))
ell(705, 745, 865, 950, fill=CAT, outline=INK, width=sc(7))
poly([(605, 540), (805, 540), (850, 935), (560, 935)], fill=CAT, outline=INK, width=sc(7))
ell(640, 625, 770, 940, fill=CREAM)
for yy in (600, 665, 730):  # tabby stripes on sides
    line([(588, yy), (638, yy + 14)], CAT_D, 12)
    line([(822, yy), (772, yy + 14)], CAT_D, 12)
# front legs primly together, one paw IN the coffee
for x in (655, 720):
    rrect(x, 760, x + 44, 930, 20, fill=CAT, outline=INK, width=sc(6))
    ell(x - 10, 912, x + 54, 956, fill=CREAM, outline=INK, width=sc(6))
    line([(x + 12, 926), (x + 12, 946)], INK, 4); line([(x + 32, 926), (x + 32, 946)], INK, 4)
paw(742, 938, 13, col=(110, 66, 38, 200))  # coffee on the paw
# tail wrapped primly around the front paws
arc(545, 815, 865, 990, 25, 155, INK, 50)
arc(545, 815, 865, 990, 25, 155, CAT, 38)
for a in range(40, 150, 26):
    x = 705 + math.cos(math.radians(a)) * 160; y = 902 + math.sin(math.radians(a)) * 87
    line([(x, y - 17), (x, y + 17)], CAT_D, 10)
# head high, chin up
ell(572, 315, 838, 575, fill=CAT, outline=INK, width=sc(8))
# ears perked, pink inners
poly([(600, 385), (578, 240), (700, 320)], fill=CAT, outline=INK, width=sc(7))
poly([(810, 385), (832, 240), (710, 320)], fill=CAT, outline=INK, width=sc(7))
poly([(612, 360), (600, 278), (668, 322)], fill=(248, 170, 178))
poly([(798, 360), (810, 278), (742, 322)], fill=(248, 170, 178))
# forehead stripes
for x in (672, 705, 738): line([(x, 330), (x, 378)], CAT_D, 11)
# muzzle, nose, smug closed smile
ell(640, 455, 770, 560, fill=CREAM)
poly([(688, 468), (722, 468), (705, 492)], fill=(232, 110, 130), outline=INK, width=sc(4))
line([(705, 492), (705, 508)], INK, 5)
arc(662, 492, 705, 532, 25, 140, INK, 6)
arc(705, 492, 748, 532, 40, 155, INK, 6)
# half-closed serene eyes, looking down at viewer
for cx in (650, 760):
    ell(cx - 36, 408, cx + 36, 462, fill=(255, 255, 255), outline=INK, width=sc(5))
    ell(cx - 13, 416, cx + 13, 458, fill=(70, 150, 90))       # green iris
    ell(cx - 4, 420, cx + 4, 454, fill=INK)                    # slit pupil
    ell(cx + 3, 424, cx + 11, 434, fill=(255, 255, 255))
    poly([(cx - 38, 402), (cx + 38, 402), (cx + 38, 430), (cx - 38, 436)], fill=CAT)  # heavy lids
    line([(cx - 38, 434), (cx + 38, 428)], INK, 6)
# whiskers, one bent from the incident
for sgn in (-1, 1):
    for dy, bend in [(-16, 0), (2, 0), (20, 26 if sgn < 0 else 0)]:
        x0 = 705 + sgn * 52; x1 = 705 + sgn * 185
        line([(x0, 495 + dy), ((x0 + x1) // 2, 490 + dy + bend), (x1, 478 + dy + bend)], (255, 255, 255), 5)
ell(600, 478, 652, 510, fill=(244, 160, 130, 140))
ell(758, 478, 810, 510, fill=(244, 160, 130, 140))
# a leaf stuck on head + soil smudge on cheek: the confession
ell(742, 300, 812, 348, fill=(92, 168, 100), outline=INK, width=sc(4))
line([(748, 340), (806, 308)], (70, 140, 84), 5)
ell(592, 452, 632, 484, fill=(116, 82, 54, 190))
# halo of innocence (ironic sparkle)
for cx, cy, r in [(520, 300, 22), (895, 345, 18), (855, 215, 14)]:
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
          (cx, cy + r), (cx - r * 0.28, cy + r * 0.28), (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)],
         fill=(252, 214, 100), outline=(220, 170, 60), width=sc(3))

out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out, exist_ok=True)
img.save_png(os.path.join(out, "entry.png"), 1024)
print("wrote entry.png")

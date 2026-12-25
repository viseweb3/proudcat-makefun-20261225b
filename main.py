import os, math, random
from PIL import Image, ImageDraw

S = 2
W = 1024 * S
img = Image.new("RGB", (W, W), (240, 232, 218))
d = ImageDraw.Draw(img, "RGBA")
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
img.resize((1024, 1024), Image.LANCZOS).save(os.path.join(out, "entry.png"), optimize=True)
print("wrote entry.png")

#!/usr/bin/env python3
"""Original programmatic illustration: a focused Shiba Inu barista pouring latte art.
Stdlib + PIL only. Deterministic, no network, no external assets.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), 1024x1024.
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = 1024
img = Image.new("RGB", (W * S, W * S), (247, 227, 194))
d = ImageDraw.Draw(img, "RGBA")

INK   = (74, 44, 28, 255)
CREAM = (255, 243, 220, 255)
PAPER = (255, 250, 238, 255)
ORANGE= (224, 138, 60, 255)
ORANGE_D=(196, 108, 42, 255)
ORANGE_L=(240, 166, 92, 255)
TEAL  = (38, 110, 108, 255)
TEAL_D= (27, 84, 86, 255)
TEAL_L= (84, 156, 150, 255)
BROWN = (122, 76, 44, 255)
COFFEE= (146, 90, 52, 255)
COFFEE_D=(108, 62, 34, 255)
PINK  = (244, 164, 150, 255)
RED   = (196, 84, 66, 255)
GOLD  = (238, 183, 84, 255)
GREEN = (96, 142, 84, 255)
GREY  = (176, 184, 188, 255)
GREY_D= (112, 124, 130, 255)
WHITE = (255, 255, 255, 255)

def sc(v): return v * S
def box(b): return [sc(x) for x in b]
def pts(p): return [(sc(x), sc(y)) for x, y in p]
def ell(b, fill, outline=None, w=6):
    d.ellipse(box(b), fill=fill, outline=outline, width=sc(w) if outline else 1)
def rr(b, r, fill, outline=None, w=6):
    d.rounded_rectangle(box(b), radius=sc(r), fill=fill, outline=outline,
                        width=sc(w) if outline else 1)
def poly(p, fill, outline=None, w=6):
    d.polygon(pts(p), fill=fill)
    if outline:
        d.line(pts(p + [p[0]]), fill=outline, width=sc(w), joint="curve")
def line(p, fill, w=6):
    d.line(pts(p), fill=fill, width=sc(w), joint="curve")
def arc(b, a0, a1, fill, w=6):
    d.arc(box(b), a0, a1, fill=fill, width=sc(w))
def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                    u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return out
def curve(p0, p1, p2, p3, fill, w=6):
    line(bez(p0, p1, p2, p3), fill, w)
def heart(cx, cy, s, fill, outline=None, w=4):
    p = []
    for i in range(61):
        t = 2 * math.pi * i / 60
        x = 16 * math.sin(t) ** 3
        y = 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)
        p.append((cx + x * s / 16, cy - y * s / 16))
    poly(p, fill, outline, w)
def leaf(cx, cy, length, width, angle_deg, fill):
    a = math.radians(angle_deg); ca, sa = math.cos(a), math.sin(a)
    p = []
    for i in range(25):
        t = i / 24
        x = (t - 0.5) * length
        y = math.sin(math.pi * t) * width / 2
        p.append((cx + x*ca - y*sa, cy + x*sa + y*ca))
    for i in range(24, -1, -1):
        t = i / 24
        x = (t - 0.5) * length
        y = -math.sin(math.pi * t) * width / 2
        p.append((cx + x*ca - y*sa, cy + x*sa + y*ca))
    poly(p, fill)
def paw(cx, cy, s, fill, toe=(255, 243, 220, 255)):
    ell((cx-s, cy-s*0.75, cx+s, cy+s*0.85), fill, INK, 5)
    for dx, dy in [(-0.55, -0.55), (0, -0.72), (0.55, -0.55)]:
        ell((cx+dx*s-s*0.24, cy+dy*s-s*0.24, cx+dx*s+s*0.24, cy+dy*s+s*0.24), toe, INK, 3)
    ell((cx-s*0.42, cy-s*0.05, cx+s*0.42, cy+s*0.55), toe)

# ---------- background: warm cafe wall ----------
for y in range(W):
    t = y / W
    c = (int(250 - 22*t), int(232 - 42*t), int(199 - 55*t))
    d.line([(0, sc(y)), (sc(W), sc(y))], fill=c + (255,), width=S)
# subtle wall tiles / wainscot
for x in range(0, W, 128):
    line([(x, 560), (x, 820)], (226, 190, 150, 90), 3)
line([(0, 560), (W, 560)], (214, 172, 128, 160), 5)

# arched window, right
rr((712, 66, 972, 520), 120, (255, 240, 205, 255), INK, 7)
rr((736, 90, 948, 496), 100, (196, 224, 222, 255))
ell((812, 128, 902, 218), (255, 214, 120, 255))                 # sun
for cx, cy, s in [(782, 250, 46), (900, 300, 38)]:              # clouds
    ell((cx-s, cy-s*0.45, cx+s, cy+s*0.45), (255, 252, 240, 230))
    ell((cx-s*0.5, cy-s*0.8, cx+s*0.5, cy+s*0.3), (255, 252, 240, 230))
poly([(736, 496), (820, 392), (888, 452), (948, 398), (948, 496)], (150, 186, 150, 255))
line([(842, 92), (842, 496)], INK, 6)
line([(738, 300), (946, 300)], INK, 6)
rr((712, 66, 972, 520), 120, None, INK, 7)
# plant on windowsill
poly([(760, 500), (824, 500), (812, 552), (772, 552)], RED, INK, 5)
for ang in (-70, -40, -10, 25, 55):
    leaf(792 + 34*math.sin(math.radians(ang)), 478 - 18*math.cos(math.radians(ang)),
         56, 34, ang - 90, GREEN)

# menu board, left (chalk doodles, no text)
rr((46, 62, 338, 392), 18, (62, 82, 76, 255), BROWN, 12)
rr((66, 82, 318, 372), 12, None, (255, 243, 220, 140), 3)
# chalk cup doodle
arc((150, 128, 234, 196), 0, 180, CREAM, 6)
line([(150, 140), (234, 140)], CREAM, 6)
arc((228, 138, 262, 178), -80, 90, CREAM, 6)
curve((178, 122), (166, 104), (190, 96), (180, 78), (255, 243, 220, 200), 5)
curve((206, 122), (194, 104), (218, 96), (208, 78), (255, 243, 220, 200), 5)
heart(192, 168, 20, (255, 205, 170, 255))
for i, y in enumerate((232, 272, 312)):
    line([(92, y), (92 + 128 - i*22, y)], (255, 243, 220, 210), 7)
    heart(272, y - 4, 15, (255, 205, 170, 220))
    line([(92, y + 18), (180 - i*14, y + 18)], (255, 243, 220, 120), 5)
paw(282, 132, 22, (62, 82, 76, 255), toe=(255, 243, 220, 220))

# shelf with jars & cups under menu
rr((52, 470, 330, 492), 8, BROWN, INK, 5)
for i, (jx, col) in enumerate([(78, COFFEE), (140, GOLD), (202, RED)]):
    rr((jx, 402, jx + 48, 472), 10, (255, 248, 232, 200), INK, 4)
    rr((jx + 5, 428, jx + 43, 467), 8, col)
    rr((jx - 2, 392, jx + 50, 408), 6, BROWN, INK, 4)
for cx in (282,):
    poly([(cx-24, 438), (cx+24, 438), (cx+18, 472), (cx-18, 472)], TEAL_L, INK, 4)
    arc((cx+18, 442, cx+42, 466), -80, 90, INK, 5)

# hanging lamps + string lights
for lx in (430, 610):
    line([(lx, 0), (lx, 92)], INK, 5)
    poly([(lx-58, 148), (lx+58, 148), (lx+26, 92), (lx-26, 92)], TEAL, INK, 6)
    ell((lx-24, 140, lx+24, 182), (255, 220, 140, 255), INK, 5)
    ell((lx-70, 132, lx+70, 210), (255, 214, 130, 60))
curve((-10, 30), (260, 96), (760, 96), (1034, 22), (122, 76, 44, 200), 4)
for i in range(13):
    t = i / 12
    x = -10 + 1044 * t
    y = 30 + 66 * math.sin(math.pi * t) - 8 * t
    col = [GOLD, RED, TEAL_L, PINK][i % 4]
    ell((x-11, y+2, x+11, y+26), col, INK, 3)
    ell((x-4, y+6, x+3, y+14), (255, 255, 255, 200))

# soft shadow behind shiba
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
sd = ImageDraw.Draw(sh)
sd.ellipse(box((190, 150, 730, 880)), fill=(120, 70, 30, 70))
img.paste(Image.alpha_composite(img.convert("RGBA"),
          sh.filter(ImageFilter.GaussianBlur(sc(18)))).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---------- Shiba body (behind counter) ----------
# torso / shirt
poly([(300, 850), (320, 600), (400, 552), (560, 552), (648, 610), (668, 850)],
     (255, 238, 210, 255), INK, 7)
for x in range(345, 650, 52):                                   # shirt stripes
    line([(x, 580), (x - 8, 850)], (240, 205, 160, 160), 10)
# apron
poly([(372, 850), (392, 612), (452, 580), (530, 580), (592, 618), (612, 850)],
     TEAL, INK, 7)
poly([(452, 580), (530, 580), (522, 640), (460, 640)], TEAL_D)  # bib shading
line([(410, 612), (430, 552)], TEAL_D, 20)                      # straps
line([(574, 618), (552, 552)], TEAL_D, 20)
line([(392, 700), (606, 700)], TEAL_D, 8)                       # waist tie
heart(500, 668, 26, GOLD, INK, 4)
# apron pocket + spoon
rr((438, 742, 562, 838), 16, TEAL_D, INK, 5)
line([(438, 778), (562, 778)], INK, 4)
line([(528, 742), (548, 700)], GREY_D, 9)
ell((532, 676, 564, 706), GREY, INK, 4)
# name tag with paw
rr((398, 648, 472, 692), 10, PAPER, INK, 4)
paw(422, 670, 13, PAPER, toe=RED)
line([(442, 662), (464, 662)], INK, 5)
line([(442, 678), (458, 678)], (150, 130, 110, 255), 5)
# towel over left shoulder
poly([(318, 596), (382, 574), (398, 742), (330, 758)], PAPER, INK, 6)
for y in (640, 676, 712):
    line([(332, y), (394, y - 14)], RED, 8)

# ---------- Shiba head ----------
# ears (triangular, upright)
poly([(252, 330), (286, 92), (448, 214)], ORANGE, INK, 8)
poly([(540, 208), (668, 88), (684, 336)], ORANGE, INK, 8)
poly([(296, 292), (316, 150), (404, 222)], (250, 214, 178, 255))
poly([(578, 216), (646, 148), (652, 292)], (250, 214, 178, 255))
poly([(316, 258), (330, 182), (380, 226)], PINK)
poly([(600, 224), (634, 180), (636, 258)], PINK)
# head
ell((212, 178, 706, 640), ORANGE, INK, 8)
# cheek fluff zigzags
poly([(232, 420), (196, 478), (238, 492), (210, 548), (268, 556), (262, 440)], ORANGE, INK, 6)
poly([(678, 420), (716, 478), (672, 492), (700, 548), (644, 556), (650, 440)], ORANGE, INK, 6)
# cream cheeks / muzzle mask (classic shiba urajiro)
ell((252, 348, 668, 642), CREAM)
poly([(252, 430), (330, 330), (460, 392), (590, 330), (668, 430),
      (640, 600), (460, 642), (282, 600)], CREAM)
ell((356, 428, 604, 606), PAPER)                                # muzzle
ell((238, 400, 322, 560), ORANGE_L)
ell((598, 400, 682, 560), ORANGE_L)
ell((262, 430, 330, 580), CREAM)
ell((590, 430, 658, 580), CREAM)
# forehead shading + fur tuft
arc((300, 196, 620, 430), 195, 345, ORANGE_D, 10)
poly([(430, 190), (462, 150), (486, 192), (516, 156), (528, 202), (470, 218)], ORANGE_L, INK, 5)
# barista bandana across forehead, knot at side
curve((258, 300), (380, 238), (560, 238), (668, 302), TEAL, 46)
curve((258, 300), (380, 238), (560, 238), (668, 302), TEAL_L, 14)
for x, y in [(340, 272), (430, 256), (520, 256), (600, 276)]:
    ell((x-9, y-9, x+9, y+9), (255, 243, 220, 230))
poly([(664, 292), (724, 262), (716, 330), (668, 330)], TEAL, INK, 6)   # knot tails
poly([(668, 322), (722, 336), (690, 388), (656, 348)], TEAL_D, INK, 6)
ell((648, 282, 692, 326), TEAL_D, INK, 5)
# shiba dot eyebrows (maro)
ell((328, 310, 364, 332), CREAM, INK, 3)
ell((536, 310, 572, 332), CREAM, INK, 3)
# concentrated brows angled down toward centre
line([(318, 380), (382, 394)], INK, 9)
line([(582, 380), (518, 394)], INK, 9)
# eyes looking down-right at the cup
for cx in (356, 544):
    ell((cx-38, 398, cx+38, 452), WHITE, INK, 6)
    ell((cx+2, 412, cx+38, 454), (52, 32, 22, 255))            # iris offset right/down
    ell((cx+18, 416, cx+31, 431), WHITE)
    arc((cx-40, 394, cx+40, 448), 180, 330, INK, 9)            # upper lid
# nose + mouth + tongue tip of concentration
rr((446, 478, 526, 528), 24, (52, 36, 30, 255), INK, 5)
ell((462, 486, 492, 502), (255, 255, 255, 170))
line([(486, 528), (486, 548)], INK, 6)
arc((446, 528, 488, 566), 10, 150, INK, 6)
arc((484, 528, 526, 566), 30, 170, INK, 6)
rr((514, 540, 558, 592), 16, (244, 140, 150, 255), INK, 5)  # tongue
line([(538, 548), (540, 580)], (214, 100, 112, 255), 5)
# blush + whisker dots
ell((282, 478, 348, 514), (244, 164, 150, 150))
ell((566, 478, 632, 514), (244, 164, 150, 150))
for x, y in [(402, 516), (424, 528), (548, 516), (526, 528)]:
    ell((x-4, y-4, x+4, y+4), (170, 130, 100, 255))

# ---------- counter ----------
poly([(0, 900), (W, 900), (W, 1024), (0, 1024)], (146, 96, 58, 255))
poly([(0, 796), (W, 796), (W, 905), (0, 905)], (186, 132, 82, 255), INK, 7)  # counter surface
for x in range(60, W, 150):                                     # wood grain
    curve((x, 826), (x+50, 834), (x+90, 826), (x+140, 836), (146, 96, 58, 140), 5)
    curve((x, 872), (x+50, 880), (x+90, 872), (x+140, 882), (146, 96, 58, 110), 5)
for x in range(0, W, 170):                                      # front planks
    line([(x, 905), (x, 1024)], (110, 70, 40, 255), 6)
line([(0, 964), (W, 964)], (110, 70, 40, 160), 5)
# hanging sign on counter front: paw badge
ell((96, 918, 190, 1012), TEAL, INK, 6)
paw(143, 968, 30, TEAL, toe=CREAM)

# left paw resting on counter
poly([(322, 640), (238, 764), (252, 826), (340, 760)], ORANGE, INK, 7)
paw(258, 820, 42, ORANGE)

# croissant plate, left
ell((330, 846, 520, 912), PAPER, INK, 6)
ell((356, 856, 494, 900), (240, 226, 204, 255))
for i, (cx, cy, r) in enumerate([(392, 866, 30), (428, 854, 38), (464, 866, 30)]):
    ell((cx-r, cy-r*0.72, cx+r, cy+r*0.72), (222, 160, 92, 255), INK, 5)
    arc((cx-r*0.6, cy-r*0.6, cx+r*0.6, cy+r*0.5), 200, 340, BROWN, 5)

# ---------- big ceramic cup (foreground, right) ----------
# saucer shadow + saucer
ell((548, 884, 952, 952), (90, 55, 30, 90))
ell((540, 862, 956, 946), PAPER, INK, 7)
ell((592, 880, 904, 928), (238, 224, 200, 255))
# handle
arc((852, 738, 972, 862), -75, 95, INK, 26)
arc((852, 738, 972, 862), -75, 95, PAPER, 15)
# cup body
poly([(576, 742), (896, 742), (862, 888), (610, 888)], PAPER, INK, 8)
poly([(576, 742), (640, 742), (628, 888), (610, 888)], (240, 226, 204, 255))  # shade
poly([(584, 806), (888, 806), (878, 848), (594, 848)], TEAL)    # teal band
heart(736, 826, 24, GOLD)
for x in (640, 672, 800, 832):
    ell((x-8, 818, x+8, 834), (255, 243, 220, 230))
# coffee surface
ell((576, 692, 896, 792), COFFEE, INK, 8)
ell((600, 704, 872, 780), COFFEE_D)
ell((616, 710, 856, 774), COFFEE)
# latte art: rosetta leaves + heart, clearly visible
line([(736, 772), (736, 730)], CREAM, 6)
for i in range(3):
    y = 764 - i * 17
    leaf(736 - 38 + i*5, y, 66 - i*9, 17, 208, CREAM)
    leaf(736 + 38 - i*5, y, 66 - i*9, 17, -28, CREAM)
    line([(736, y + 8), (736, y - 6)], COFFEE_D, 3)
heart(736, 728, 26, CREAM, COFFEE_D, 3)
# crema speckles
for x, y in [(640, 736), (664, 758), (824, 734), (806, 760), (690, 722), (788, 720)]:
    ell((x-6, y-4, x+6, y+4), (196, 140, 92, 220))

# ---------- pouring arm + milk pitcher ----------
# right arm reaching out (sleeve + fur)
poly([(596, 628), (800, 548), (856, 606), (650, 712)], ORANGE, INK, 7)
line([(640, 600), (682, 662)], TEAL, 22)                       # cuff
line([(640, 600), (682, 662)], INK, 3)
# pitcher handle (behind paw)
arc((848, 520, 940, 628), -80, 110, GREY_D, 20)
arc((848, 520, 940, 628), -80, 110, GREY, 11)
# pitcher body, tilted toward cup
poly([(728, 560), (796, 498), (892, 532), (866, 676), (772, 700), (724, 624)],
     GREY, INK, 8)
poly([(728, 560), (796, 498), (830, 510), (788, 694), (772, 700), (724, 624)],
     (205, 214, 218, 255))                                      # highlight side
poly([(706, 576), (762, 522), (786, 566), (742, 612)], (205, 214, 218, 255), INK, 6)  # spout
ell((760, 492, 902, 552), PAPER, INK, 6)                       # milk surface
ell((782, 502, 880, 542), (255, 252, 244, 255))
heart(830, 520, 16, (238, 214, 190, 255))
line([(770, 640), (856, 622)], GREY_D, 6)
# paw gripping pitcher
paw(866, 600, 38, ORANGE)
# milk stream: tapered white ribbon from spout to latte heart
stream = bez((710, 582), (712, 640), (726, 694), (736, 724))
for i in range(len(stream) - 1):
    wdt = 13 - 6 * i / len(stream)
    line([stream[i], stream[i+1]], WHITE, int(wdt))
line(bez((706, 584), (708, 640), (722, 694), (732, 722)), (226, 236, 238, 255), 4)
ell((726, 716, 746, 728), (255, 250, 238, 200))                # splash pool
for x, y, r in [(706, 716, 6), (764, 712, 5), (752, 736, 4)]:
    ell((x-r, y-r, x+r, y+r), WHITE)

# steam curls (sides, not hiding stream)
for x0, ph in [(606, 0)]:
    p = [(x0 + 16*math.sin((t/80)*math.pi*2 + ph), 684 - t) for t in range(0, 96, 6)]
    line(p, (255, 255, 255, 150), 8)
    line(p, (210, 196, 180, 120), 4)

# coffee beans + spoon on counter
for x, y, a in [(512, 922, 30), (560, 934, -20), (958, 924, 50), (262, 928, 70)]:
    leaf(x, y, 40, 26, a, COFFEE_D)
    line([(x-14*math.cos(math.radians(a)), y-14*math.sin(math.radians(a))),
          (x+14*math.cos(math.radians(a)), y+14*math.sin(math.radians(a)))], INK, 4)
line([(448, 928), (532, 906)], GREY_D, 10)
ell((528, 890, 570, 918), GREY, INK, 4)

# vignette warmth
vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
vd.ellipse(box((-260, -260, 1284, 1284)), outline=(120, 70, 30, 90), width=sc(220))
img = Image.alpha_composite(img.convert("RGBA"),
        vig.filter(ImageFilter.GaussianBlur(sc(90)))).convert("RGB")

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
img.resize((W, W), Image.LANCZOS).save(os.path.join(out_dir, "entry.png"), optimize=True)
print("wrote", os.path.join(out_dir, "entry.png"))

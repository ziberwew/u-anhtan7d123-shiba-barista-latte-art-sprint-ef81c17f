#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Shiba Inu barista pouring latte art - original procedural illustration.

Pure Python standard library only (math/os/struct/zlib).  A tiny software
rasterizer (scanline polygon/ellipse fill, rounded rects, thick lines and
Bezier strokes, alpha blending) renders the scene at 2x supersampling and
box-downscales to exactly 1024x1024, then writes a PNG with a hand-rolled
zlib/struct encoder.  Deterministic: no randomness, no clock, no fonts.
"""
import math
import os
import struct
import zlib

OUT_W = 1024
OUT_H = 1024
SS = 2                      # supersampling factor
W = OUT_W * SS
H = OUT_H * SS
FB = bytearray(W * H * 3)   # RGB framebuffer at supersampled resolution


def _c(rgb):
    return bytes(rgb)


def _row(y, x0, x1, rgb):
    """Fill one framebuffer row span [x0, x1) with an opaque colour."""
    if y < 0 or y >= H:
        return
    if x0 < 0:
        x0 = 0
    if x1 > W:
        x1 = W
    if x1 <= x0:
        return
    i = (y * W + x0) * 3
    FB[i:i + (x1 - x0) * 3] = _c(rgb) * (x1 - x0)


def _row_alpha(y, x0, x1, rgb, a):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W, x1)
    ia = 255 - a
    base = (y * W + x0) * 3
    r, g, b = rgb
    for k in range(x1 - x0):
        i = base + k * 3
        FB[i] = (r * a + FB[i] * ia) // 255
        FB[i + 1] = (g * a + FB[i + 1] * ia) // 255
        FB[i + 2] = (b * a + FB[i + 2] * ia) // 255


def rect(x, y, w, h, rgb, a=255):
    x0, y0 = int(x * SS), int(y * SS)
    x1, y1 = int((x + w) * SS), int((y + h) * SS)
    for yy in range(y0, y1):
        if a >= 255:
            _row(yy, x0, x1, rgb)
        else:
            _row_alpha(yy, x0, x1, rgb, a)


def ellipse(cx, cy, rx, ry, rgb, a=255):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = int(cy - ry), int(cy + ry) + 1
    for yy in range(y0, y1):
        t = (yy + 0.5 - cy) / ry
        if t <= -1.0 or t >= 1.0:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        if a >= 255:
            _row(yy, int(cx - dx), int(cx + dx), rgb)
        else:
            _row_alpha(yy, int(cx - dx), int(cx + dx), rgb, a)


def circle(cx, cy, r, rgb, a=255):
    ellipse(cx, cy, r, r, rgb, a)


def poly(points, rgb, a=255):
    """Scanline polygon fill (even-odd)."""
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys)) + 1
    n = len(pts)
    for yy in range(y0, y1):
        yc = yy + 0.5
        xs = []
        for i in range(n):
            x1, y1e = pts[i]
            x2, y2e = pts[(i + 1) % n]
            if (y1e <= yc < y2e) or (y2e <= yc < y1e):
                xs.append(x1 + (yc - y1e) * (x2 - x1) / (y2e - y1e))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            if a >= 255:
                _row(yy, int(xs[i]), int(xs[i + 1]), rgb)
            else:
                _row_alpha(yy, int(xs[i]), int(xs[i + 1]), rgb, a)


def round_rect(x, y, w, h, r, rgb, a=255):
    rect(x + r, y, w - 2 * r, h, rgb, a)
    rect(x, y + r, w, h - 2 * r, rgb, a)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, rgb, a)


def thick_line(p1, p2, width, rgb, a=255):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length * width / 2.0, dx / length * width / 2.0
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], rgb, a)
    circle(x1, y1, width / 2.0, rgb, a)
    circle(x2, y2, width / 2.0, rgb, a)


def polyline(points, width, rgb, a=255):
    for i in range(len(points) - 1):
        thick_line(points[i], points[i + 1], width, rgb, a)


def bezier(p0, p1, p2, p3, width, rgb, a=255, steps=90):
    prev = p0
    for i in range(1, steps + 1):
        t = i / steps
        u = 1.0 - t
        x = (u ** 3 * p0[0] + 3 * u * u * t * p1[0]
             + 3 * u * t * t * p2[0] + t ** 3 * p3[0])
        y = (u ** 3 * p0[1] + 3 * u * u * t * p1[1]
             + 3 * u * t * t * p2[1] + t ** 3 * p3[1])
        thick_line(prev, (x, y), width, rgb, a)
        prev = (x, y)


def arc(cx, cy, rx, ry, a0, a1, width, rgb, a=255, steps=70):
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev is not None:
            thick_line(prev, p, width, rgb, a)
        prev = p


def heart(cx, cy, s, rgb, a=255):
    """Filled heart from two lobes and a tapered body."""
    circle(cx - 0.42 * s, cy - 0.28 * s, 0.46 * s, rgb, a)
    circle(cx + 0.42 * s, cy - 0.28 * s, 0.46 * s, rgb, a)
    poly([(cx - 0.86 * s, cy - 0.12 * s), (cx + 0.86 * s, cy - 0.12 * s),
          (cx, cy + 1.05 * s)], rgb, a)


def star(cx, cy, r, rgb, a=255):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(pts, rgb, a)


def bean(cx, cy, rx, ry, ang, rgb):
    """Coffee bean: rotated ellipse built as a polygon, with centre crease."""
    pts = []
    for i in range(36):
        t = i / 36.0 * 2 * math.pi
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * math.cos(ang) - ey * math.sin(ang),
                    cy + ex * math.sin(ang) + ey * math.cos(ang)))
    poly(pts, rgb)
    d = (math.cos(ang), math.sin(ang))
    n = (-math.sin(ang), math.cos(ang))
    crease = []
    for i in range(13):
        t = -0.82 + 1.64 * i / 12.0
        bend = math.sin(t * math.pi) * ry * 0.38
        crease.append((cx + d[0] * rx * t + n[0] * bend,
                       cy + d[1] * rx * t + n[1] * bend))
    polyline(crease, max(2.2, ry * 0.22), (52, 30, 18))


# ---------------------------------------------------------------- palette
CREAM = (255, 243, 222)
WALL_TOP = (250, 226, 190)
WALL_BOT = (243, 199, 152)
WOOD = (146, 92, 55)
WOOD_D = (110, 66, 38)
WOOD_L = (176, 118, 72)
TEAL = (38, 110, 112)
TEAL_D = (27, 82, 86)
TEAL_L = (84, 158, 155)
RED = (205, 64, 52)
RED_D = (168, 44, 38)
SHIBA = (226, 138, 62)
SHIBA_D = (196, 108, 42)
SHIBA_L = (240, 166, 92)
URAJIRO = (255, 238, 210)
INK = (58, 36, 26)
COFFEE = (96, 54, 30)
COFFEE_L = (140, 88, 48)
MILK = (255, 251, 240)
STEEL = (196, 205, 212)
STEEL_D = (140, 152, 162)
STEEL_L = (232, 238, 242)
PINK = (244, 150, 140)
GOLD = (244, 184, 74)


def gradient_wall():
    for y in range(OUT_H):
        t = y / OUT_H
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        rect(0, y, OUT_W, 1, col)


def cafe_background():
    gradient_wall()
    # wall panel stripes (subtle wallpaper)
    for x in range(40, OUT_W, 92):
        rect(x, 0, 3, 790, (238, 205, 164))
    # ---- arched window, left
    round_rect(56, 120, 252, 430, 110, (120, 80, 50))
    round_rect(70, 134, 224, 402, 98, (174, 216, 228))
    poly([(74, 532), (74, 452), (150, 408), (226, 452), (290, 428),
          (290, 532)], (150, 196, 150))                  # hills, clipped
    poly([(74, 532), (74, 488), (170, 448), (290, 492), (290, 532)],
         (128, 182, 138))
    circle(238, 216, 40, (255, 214, 110))                # sun
    circle(238, 216, 54, (255, 224, 150), a=70)
    for cx, cy, r in ((130, 210, 26), (162, 196, 32), (196, 212, 24)):
        circle(cx, cy, r, (255, 252, 246))
    rect(176, 140, 10, 392, (120, 80, 50))               # mullions
    rect(74, 330, 216, 10, (120, 80, 50))
    # scalloped awning over the window
    for i in range(6):
        x = 52 + i * 44
        col = RED if i % 2 == 0 else CREAM
        poly([(x, 96), (x + 44, 96), (x + 40, 140), (x + 4, 140)], col)
        circle(x + 22, 140, 20, col)
    rect(44, 84, 276, 16, WOOD_D)
    # window sill with tiny plant
    rect(48, 544, 268, 18, WOOD)
    poly([(118, 544), (168, 544), (158, 500), (128, 500)], (188, 96, 62))
    for ang in (-0.9, -0.45, 0.0, 0.45, 0.9):
        ex = 143 + 44 * math.sin(ang)
        ey = 500 - 52 * math.cos(ang)
        thick_line((143, 504), (ex, ey), 9, (74, 150, 92))
        ellipse(ex, ey, 15, 9, (92, 172, 106))
    # ---- chalk menu board, right (doodles only, no text)
    round_rect(742, 104, 232, 300, 18, WOOD_D)
    round_rect(758, 120, 200, 268, 12, (44, 74, 72))
    chalk = (226, 240, 232)
    # chalk cup doodle
    polyline([(806, 176), (812, 222), (872, 222), (878, 176)], 5, chalk)
    arc(888, 198, 16, 15, -1.2, 1.2, 5, chalk)
    heart(842, 196, 13, chalk)
    polyline([(800, 240), (884, 240)], 5, chalk)
    for i, wdt in enumerate((150, 118, 138, 96)):        # menu squiggles
        y = 272 + i * 30
        pts = [(782 + j * 8, y + (4 if j % 2 else -4))
               for j in range(int(wdt / 8))]
        polyline(pts, 4, chalk)
        circle(940, y, 5, GOLD)
    star(790, 150, 12, GOLD)
    star(930, 150, 10, GOLD)
    # ---- pendant lamps
    for lx, ly in ((356, 112), (664, 78)):
        thick_line((lx, 0), (lx, ly), 5, INK)
        circle(lx, ly + 44, 74, (255, 216, 130), a=52)  # warm glow
        poly([(lx - 46, ly + 42), (lx + 46, ly + 42),
              (lx + 18, ly), (lx - 18, ly)], TEAL_D)
        ellipse(lx, ly + 42, 46, 10, TEAL)
        circle(lx, ly + 50, 15, (255, 226, 150))


def counter():
    rect(0, 786, OUT_W, 162, WOOD_L)                     # counter top surface
    rect(0, 786, OUT_W, 14, (196, 138, 86))
    for y in (838, 890):                                 # surface plank seams
        rect(0, y, OUT_W, 5, WOOD)
    for x in range(90, OUT_W, 210):
        polyline([(x, 812), (x + 80, 808), (x + 150, 814)], 4,
                 (190, 130, 80))
    rect(0, 948, OUT_W, OUT_H - 948, WOOD)               # front panel
    rect(0, 948, OUT_W, 10, WOOD_D)
    for x in range(64, OUT_W, 128):
        rect(x, 958, 5, OUT_H - 958, WOOD_D)




def shiba_body():
    # torso behind counter: shirt + apron
    ellipse(428, 800, 238, 250, SHIBA)                   # furry torso
    poly([(300, 610), (556, 610), (612, 820), (244, 820)], CREAM)  # shirt
    # apron bib + skirt
    poly([(348, 612), (508, 612), (556, 820), (300, 820)], TEAL)
    poly([(348, 612), (508, 612), (520, 700), (336, 700)], TEAL_L)
    thick_line((372, 612), (404, 548), 20, TEAL_D)       # straps
    thick_line((484, 612), (452, 548), 20, TEAL_D)
    rect(306, 724, 244, 16, TEAL_D)                      # waist tie band
    # apron pocket with a coffee bean
    round_rect(392, 716, 80, 58, 10, TEAL_D)
    round_rect(400, 724, 64, 42, 8, TEAL)
    bean(424, 748, 15, 10, 0.5, COFFEE)
    # name tag with paw print (innovative detail)
    round_rect(338, 642, 74, 46, 10, GOLD)
    round_rect(344, 648, 62, 34, 7, CREAM)
    ellipse(375, 672, 11, 8, RED)
    for dx, dy in ((-14, -8), (-5, -13), (5, -13), (14, -8)):
        circle(375 + dx, 672 + dy, 4.5, RED)
    # neckerchief knot at throat
    poly([(368, 588), (488, 588), (428, 676)], RED)
    poly([(368, 588), (428, 676), (396, 596)], RED_D)
    circle(428, 594, 18, RED_D)
    for dx, dy in ((-30, 16), (0, 30), (30, 16), (-14, 44), (16, 46)):
        circle(428 + dx, 594 + dy, 4, CREAM)


def shiba_head():
    cx, cy = 428, 392
    # ears (triangles with cream inner + dark tips)
    poly([(268, 330), (226, 112), (396, 232)], SHIBA_D)
    poly([(588, 330), (630, 112), (460, 232)], SHIBA_D)
    poly([(282, 300), (254, 158), (366, 240)], SHIBA)
    poly([(574, 300), (602, 158), (490, 240)], SHIBA)
    poly([(292, 288), (272, 186), (348, 246)], (250, 196, 168))
    poly([(564, 288), (584, 186), (508, 246)], (250, 196, 168))
    # fluffy cheeks: layered ellipses
    ellipse(cx, cy, 232, 204, SHIBA)
    ellipse(cx - 168, cy + 88, 92, 84, SHIBA)
    ellipse(cx + 168, cy + 88, 92, 84, SHIBA)
    ellipse(cx, cy - 66, 196, 140, SHIBA_L)              # forehead light
    # urajiro cream muzzle / cheeks
    ellipse(cx - 104, cy + 104, 104, 82, URAJIRO)
    ellipse(cx + 104, cy + 104, 104, 82, URAJIRO)
    ellipse(cx, cy + 122, 118, 86, URAJIRO)
    # bandana across the top of the head, dotted, knot at side
    poly([(238, 316), (268, 214), (340, 188), (428, 178), (516, 188),
          (588, 214), (618, 316), (540, 262), (428, 240), (316, 262)], RED)
    poly([(238, 316), (316, 262), (428, 240), (428, 176), (268, 214)],
         (218, 80, 64))
    for dx, dy in ((-132, -118), (-66, -140), (0, -148), (66, -140),
                   (132, -118)):
        circle(cx + dx, cy + dy - 24, 7, CREAM)
    circle(610, 300, 24, RED_D)                          # side knot
    poly([(618, 316), (664, 392), (612, 398), (596, 330)], RED)
    poly([(600, 322), (622, 404), (578, 392), (584, 330)], RED_D)
    # maro dot brows
    ellipse(cx - 96, cy - 34, 21, 14, URAJIRO)
    ellipse(cx + 96, cy - 34, 21, 14, URAJIRO)
    # focused eyes, glancing down-right at the cup
    for ex in (cx - 96, cx + 96):
        ellipse(ex, cy + 22, 27, 33, (255, 255, 255))
        circle(ex + 9, cy + 34, 19, INK)
        circle(ex + 15, cy + 26, 6.5, (255, 255, 255))
        circle(ex + 3, cy + 42, 3.5, (255, 255, 255))
        arc(ex, cy + 16, 29, 34, math.pi * 1.08, math.pi * 1.92, 8, INK)
    # nose + muzzle line
    ellipse(cx, cy + 96, 34, 25, INK)
    ellipse(cx - 11, cy + 88, 12, 7, (120, 92, 80))
    thick_line((cx, cy + 118), (cx, cy + 140), 7, INK)
    arc(cx - 30, cy + 128, 30, 22, 0.15 * math.pi, 0.85 * math.pi, 7, INK)
    arc(cx + 30, cy + 128, 30, 22, 0.15 * math.pi, 0.85 * math.pi, 7, INK)
    # tiny concentration tongue poking out at the side of the mouth
    ellipse(cx + 66, cy + 152, 20, 27, (246, 128, 138))
    ellipse(cx + 66, cy + 164, 13, 16, (250, 158, 162))
    thick_line((cx + 66, cy + 140), (cx + 66, cy + 172), 4, (222, 96, 108))
    # blush + freckle dots
    ellipse(cx - 168, cy + 78, 36, 20, PINK, a=150)
    ellipse(cx + 168, cy + 78, 36, 20, PINK, a=150)
    for dx, dy in ((-58, 108), (-44, 120), (58, 108), (44, 120)):
        circle(cx + dx, cy + dy, 3.5, SHIBA_D)



def left_paw_on_counter():
    # slim arm down to a paw resting flat on the counter surface
    bezier((300, 652), (228, 692), (212, 748), (240, 792), 62, SHIBA)
    bezier((300, 652), (228, 692), (212, 748), (240, 792), 40, SHIBA_L)
    ellipse(258, 806, 56, 27, SHIBA)
    ellipse(258, 810, 50, 22, URAJIRO)
    for dx in (-28, 0, 28):
        arc(258 + dx, 802, 12, 15, 0.1 * math.pi, 0.9 * math.pi, 5, SHIBA_D)



def pitcher_and_paw():
    # right arm reaching out, sleeve cuff at the wrist
    bezier((548, 652), (632, 628), (672, 606), (704, 588), 66, SHIBA)
    bezier((548, 652), (632, 628), (672, 606), (704, 588), 42, SHIBA_L)
    thick_line((676, 614), (700, 592), 30, CREAM)        # shirt cuff
    # ---- milk pitcher tilted toward the cup, spout low at left
    poly([(692, 512), (800, 478), (842, 592), (812, 668),
          (706, 668), (672, 584)], STEEL)
    poly([(692, 512), (742, 498), (734, 668), (706, 668), (672, 584)],
         STEEL_L)
    poly([(786, 484), (800, 478), (842, 592), (812, 668), (788, 668)],
         STEEL_D)
    # pronounced triangular spout; its tip is the stream origin (640, 560)
    poly([(700, 508), (640, 560), (656, 588), (702, 572)], STEEL)
    poly([(700, 508), (640, 560), (680, 556), (706, 532)], STEEL_L)
    ellipse(748, 492, 58, 17, STEEL_D)                   # rim
    ellipse(748, 490, 48, 12, MILK)                      # milk surface
    ellipse(708, 636, 60, 13, STEEL_D)                   # base band
    # handle on the far side
    arc(840, 568, 42, 60, -1.25, 1.25, 17, STEEL_D)
    arc(840, 568, 42, 60, -1.25, 1.25, 9, STEEL)
    ellipse(716, 624, 46, 38, SHIBA)                     # paw gripping body
    ellipse(706, 636, 33, 25, URAJIRO)
    for dy in (-20, 2, 24):
        ellipse(752, 618 + dy, 16, 12, URAJIRO)          # toes wrapping front
        arc(752, 618 + dy, 9, 7, -0.4 * math.pi, 0.6 * math.pi, 4, SHIBA_D)
    for i in range(3):                                   # measure ticks
        thick_line((720, 560 + i * 28), (744, 560 + i * 28), 5, STEEL_D)
    polyline([(712, 528), (702, 604)], 10, (255, 255, 255), a=140)


def cup_and_latte():
    cx = 664
    # saucer
    ellipse(cx, 918, 178, 34, TEAL_D)
    ellipse(cx, 910, 178, 34, (250, 246, 236))
    ellipse(cx, 908, 128, 23, (232, 222, 200))
    # cup body (big ceramic mug)
    poly([(cx - 138, 756), (cx + 138, 756), (cx + 112, 902),
          (cx - 112, 902)], (250, 246, 236))
    poly([(cx - 138, 756), (cx - 84, 756), (cx - 70, 902), (cx - 112, 902)],
         (255, 252, 244))
    poly([(cx + 92, 756), (cx + 138, 756), (cx + 112, 902), (cx + 78, 902)],
         (226, 214, 192))
    # teal band + paw-print motif on the cup
    poly([(cx - 128, 836), (cx + 128, 836), (cx + 120, 884),
          (cx - 120, 884)], TEAL)
    ellipse(cx, 866, 17, 12, CREAM)
    for dx, dy in ((-22, -12), (-8, -19), (8, -19), (22, -12)):
        circle(cx + dx, 866 + dy, 6.5, CREAM)
    # handle
    arc(cx + 140, 826, 52, 58, -1.2, 1.2, 26, (226, 214, 192))
    arc(cx + 140, 826, 52, 58, -1.2, 1.2, 15, (250, 246, 236))
    # rim + coffee surface
    ellipse(cx, 756, 140, 44, TEAL_D)
    ellipse(cx, 754, 140, 44, (250, 246, 236))
    ellipse(cx, 754, 124, 37, COFFEE)
    ellipse(cx, 752, 124, 37, COFFEE_L)
    ellipse(cx, 754, 112, 33, COFFEE)
    # latte art: bold heart with a rosetta fan of leaves beneath it
    for dx, s_ in ((-72, 13), (-50, 16), (50, 16), (72, 13)):
        ellipse(cx + dx, 776, s_, s_ * 0.38, MILK)
    # hero heart, squashed for the coffee-surface perspective
    ellipse(cx - 20, 740, 22, 12, MILK)
    ellipse(cx + 20, 740, 22, 12, MILK)
    poly([(cx - 41, 745), (cx + 41, 745), (cx, 774)], MILK)
    ellipse(cx - 12, 742, 12, 7, (252, 238, 212))
    ellipse(cx + 12, 742, 12, 7, (252, 238, 212))
    poly([(cx - 23, 746), (cx + 23, 746), (cx, 764)], (252, 238, 212))
    circle(cx - 88, 748, 6, MILK)
    circle(cx + 88, 748, 6, MILK)



def milk_stream():
    # bold stream with a clear origin at the spout tip (640, 560),
    # landing in the centre of the latte heart
    bezier((642, 562), (634, 632), (646, 692), (660, 734), 17, (238, 226, 204))
    bezier((642, 562), (634, 632), (646, 692), (660, 734), 11, MILK)
    circle(642, 562, 10, MILK)
    ellipse(661, 738, 22, 8, MILK)                       # splash pool
    for dx, dy, r in ((-30, -14, 5), (28, -18, 6), (-18, -32, 4),
                      (20, -38, 4)):
        circle(661 + dx, 734 + dy, r, MILK)              # droplets
    star(600, 618, 13, GOLD)
    star(706, 676, 10, GOLD)
    star(612, 706, 8, (255, 214, 120))



def steam_hearts():
    # innovative: steam curls rising beside the stream bloom into hearts
    for x0, phase, s, top in ((548, 0.0, 19, 606), (600, 2.4, 14, 640)):
        pts = []
        for i in range(21):
            t = i / 20.0
            pts.append((x0 + 15 * math.sin(phase + t * 4.2),
                        714 - t * (714 - top - 26)))
        polyline(pts, 10, (255, 255, 255), a=115)
        hx = x0 + 15 * math.sin(phase + 4.2)
        heart(hx, top, s, (250, 150, 150), a=230)
        heart(hx, top, s * 0.55, (255, 198, 190), a=235)


def counter_props():
    # croissant on a plate, left
    ellipse(150, 884, 104, 24, TEAL_D)
    ellipse(150, 878, 104, 24, (250, 246, 236))
    for dx, ry in ((-58, 22), (-30, 32), (0, 38), (30, 32), (58, 22)):
        ellipse(150 + dx, 856 - ry * 0.3, 30, ry, (216, 150, 78))
        ellipse(150 + dx - 6, 848 - ry * 0.3, 16, ry * 0.55, (238, 184, 108))
    for dx in (-44, -15, 15, 44):
        arc(150 + dx, 852, 12, 26, -1.2, 1.2, 5, (176, 110, 52))
    # scattered beans + a bean trail curving toward the cup
    trail = [(330, 918, 0.4), (392, 936, 1.2), (452, 924, 2.2),
             (508, 940, 0.9), (872, 930, 1.8), (928, 902, 0.3),
             (892, 928, 2.6), (120, 926, 1.1), (210, 932, 2.4)]
    for bx, by, ang in trail:
        bean(bx, by, 21, 14, ang, (110, 64, 36))
    # sugar cubes + spoon near the saucer
    for sx, sy in ((424, 872), (458, 890)):
        ellipse(sx + 18, sy + 34, 24, 7, (120, 74, 40), a=90)
        round_rect(sx, sy, 36, 32, 6, (226, 214, 192))
        round_rect(sx + 3, sy + 3, 30, 26, 5, (255, 252, 246))
        round_rect(sx + 3, sy + 3, 30, 11, 5, (255, 255, 255))
    thick_line((856, 928), (942, 902), 10, STEEL)
    ellipse(952, 898, 22, 13, STEEL_L)
    # small vase with a flower, far right
    poly([(946, 812), (1002, 812), (992, 700), (956, 700)], TEAL)
    poly([(956, 700), (992, 700), (990, 736), (958, 736)], TEAL_L)
    thick_line((974, 704), (974, 648), 7, (74, 150, 92))
    for i in range(6):
        ang = i * math.pi / 3
        ellipse(974 + 24 * math.cos(ang), 630 + 24 * math.sin(ang),
                17, 12, (248, 168, 190))
    circle(974, 630, 14, GOLD)


def vignette():
    # soft warm corners
    for cx, cy in ((0, 0), (OUT_W, 0), (0, OUT_H), (OUT_W, OUT_H)):
        ellipse(cx, cy, 340, 340, (120, 66, 34), a=34)


def draw():
    cafe_background()
    shiba_body()
    shiba_head()
    counter()
    left_paw_on_counter()
    counter_props()
    cup_and_latte()
    pitcher_and_paw()
    milk_stream()
    steam_hearts()
    vignette()


def downscale():
    """Box-downscale the 2x framebuffer to 1024x1024 RGB bytes."""
    out = bytearray(OUT_W * OUT_H * 3)
    fb = FB
    stride = W * 3
    for y in range(OUT_H):
        src = (2 * y) * stride
        dst = y * OUT_W * 3
        for x in range(OUT_W):
            i = src + x * 6
            j = dst + x * 3
            out[j] = (fb[i] + fb[i + 3] + fb[i + stride]
                      + fb[i + stride + 3]) >> 2
            out[j + 1] = (fb[i + 1] + fb[i + 4] + fb[i + stride + 1]
                          + fb[i + stride + 4]) >> 2
            out[j + 2] = (fb[i + 2] + fb[i + 5] + fb[i + stride + 2]
                          + fb[i + stride + 5]) >> 2
    return bytes(out)


def png_bytes(rgb):
    raw = bytearray()
    row_len = OUT_W * 3
    for y in range(OUT_H):
        raw.append(0)                                    # filter: none
        raw += rgb[y * row_len:(y + 1) * row_len]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", OUT_W, OUT_H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes(downscale())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), OUT_W, OUT_H))


if __name__ == "__main__":
    main()

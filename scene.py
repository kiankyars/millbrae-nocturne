import functools
import math
import random
from math import cos, sin

import numpy as np
from PIL import Image as I
from PIL import ImageChops as IC
from PIL import ImageDraw as D

from stops import work

rng = np.random.default_rng(203)
r = random.Random(803)
u = r.uniform
W, H = 1920, 1080
T = 2
Y, X = np.mgrid[0:H, 0:W].astype("f")
coast = 813
mx, my, rad = 1584, 255, 78


def color(a):
    return tuple(bytes.fromhex(a.lstrip("#"))) if isinstance(a, str) else a


def mix(a, b, f):
    return tuple(int(i + (j - i) * f) for i, j in zip(color(a), color(b)))


def raster(a):
    return I.fromarray(np.clip(a, 0, 255).astype("uint8"))


def resize(img):
    return img.resize((W, H), I.Resampling.LANCZOS)


def grid(sx, sy):
    return np.asarray(
        I.fromarray(rng.normal(size=(sy, sx)).astype("f")).resize((W, H), I.Resampling.BICUBIC)
    )


@functools.cache
def halo(rx, ry, col):
    y, x = np.mgrid[-ry : ry + 1, -rx : rx + 1].astype("f")
    z = np.maximum(0, 1 - np.sqrt((x / rx) ** 2 + (y / ry) ** 2))
    return raster(z[:, :, None] ** 2 * np.array(color(col))[None, None, :])


def add(img, gl, x, y, f=1):
    xx = round(x - gl.width / 2)
    yy = round(y - gl.height / 2)
    box = (xx, yy, xx + gl.width, yy + gl.height)
    ov = img.crop(box)
    if f < 1:
        gl = I.blend(I.new("RGB", gl.size), gl, f)
    img.paste(IC.add(ov, gl), (xx, yy))


def glow(img, x, y, rx, ry, col, f=1):
    add(img, halo(rx, ry, col), x, y, f)


class Pen:
    def __init__(self, im, k=T):
        self.d = D.Draw(im)
        self.k = k

    def line(self, points, c, w=1):
        self.d.line(
            [(round(x * self.k), round(y * self.k)) for x, y in points],
            color(c),
            max(1, round(w * self.k)),
            joint="curve",
        )

    def poly(self, points, c):
        self.d.polygon([(round(x * self.k), round(y * self.k)) for x, y in points], fill=color(c))

    def disk(self, x, y, rx, ry, c):
        self.d.ellipse(
            ((x - rx) * self.k, (y - ry) * self.k, (x + rx) * self.k, (y + ry) * self.k), color(c)
        )

    def box(self, x, y, w, h, c, rd=0):
        self.d.rounded_rectangle(
            (x * self.k, y * self.k, (x + w) * self.k, (y + h) * self.k), rd * self.k, fill=color(c)
        )


def paint():
    # Pigment layers, ragged low clouds, and a cold halo around the moon.
    a = np.zeros((H, W, 3), "f")
    gradient = [
        (0, "090e2a"),
        (200, "10214a"),
        (455, "1d4073"),
        (641, "385888"),
        (726, "746e99"),
        (810, "e19992"),
        (1080, "080d21"),
    ]
    for k in range(3):
        a[:, :, k] = np.interp(Y, [t[0] for t in gradient], [color(t[1])[k] for t in gradient])
    g = np.hypot(X - mx, Y - my)
    pigment = grid(9, 8) * 1.6 + grid(22, 16) * 0.9 + grid(51, 40) * 0.6 + grid(129, 145) * 0.42
    cloud = grid(5, 30) + grid(9, 68) * 0.54 + grid(22, 180) * 0.39 + grid(101, 409) * 0.16
    a += pigment[:, :, None] * [1, 1, 1.3]
    a += (
        np.maximum(0, cloud + 0.1)[:, :, None]
        * np.exp(-(((Y - 688) / 143) ** 2))[:, :, None]
        * [13, 8, 7]
    )
    a += np.exp(-(((X - 330) / 620) ** 2) - ((Y - 790) / 144) ** 2)[:, :, None] * [37, 16, 7]
    a += np.exp(-g[:, :, None] / 290) * [7, 26, 36] + np.exp(-g[:, :, None] / 94) * [62, 66, 41]
    a += np.exp(-np.abs((g - rad) / 13))[:, :, None] * [12, 15, 12]
    # Stars in the surrounding sky
    sky = raster(a).resize((W * T, H * T), I.Resampling.BICUBIC)
    p = Pen(sky)
    for _ in range(2100):
        x = u(0, W)
        y = u(0, 730)
        f = (1 - (y / 730) ** 4) * u(0.15, 0.7)
        if 80 < x < 800 and 150 < y < 505:
            f *= 0.57
        sz = u(0.28, 0.79)
        c = mix(sky.getpixel((int(x * T), int(y * T))), "e3f9ff", f)
        p.disk(x, y, sz, sz, c)
    # Orion, above the city
    for x, y, b in [
        (571, 88, 1.55),
        (673, 109, 1.2),
        (575, 228, 1.2),
        (679, 250, 1.7),
        (604, 163, 1.1),
        (620, 168, 1.25),
        (636, 172, 1.25),
        (618, 186, 0.65),
        (620, 193, 0.85),
        (620, 201, 0.6),
        (632, 69, 0.7),
    ]:
        p.disk(x, y, b, b, "fbedda")
        p.line([(x - 4 * b, y), (x + 4 * b, y)], "b5cadf", 0.4)
        p.line([(x, y - 5 * b), (x, y + 5 * b)], "e5ded7", 0.45)
    p.disk(mx, my, rad, rad, "fff3ce")
    # Delicate lunar maria
    mask = grid(95, 55) * 0.32 + grid(130, 140) * 0.39 + grid(265, 277) * 0.3
    m = g < rad - 1
    arr = np.asarray(resize(sky)).astype("f")
    arr[m] += ((np.clip(mask[m] - 0.08, 0, 1) * 10 + (Y[m] - my) / rad * 7)[:, None]) * [
        -0.37,
        -0.84,
        -1.2,
    ]
    sky = raster(arr).resize((W * T, H * T), I.Resampling.LANCZOS)
    p = Pen(sky)
    # Ridges on the east side of the bay
    for j, col in enumerate(["616896", "4e5b88", "3a4a75", "26355c", "19264a"]):
        ky = grid(11 + j, 11)[0, :] * 10 + grid(54, 10)[0, :] * 3.3 + grid(170, 10)[0, :] * 1.55
        top = []
        for x in range(W):
            h = 814 - (52 - j * 10) * (
                1.16 + 0.38 * sin(x / 183 + j * 2) + 0.31 * cos(x / 122 + 2.4 * j)
            )
            h -= (67 - 9 * j) * math.exp(-(((x - 1920) / 380) ** 2))
            h -= (45 - 6 * j) * math.exp(-(((x - 700) / 290) ** 2))
            top.append((x, h + ky[x]))
        p.poly([(0, 842), *top, (1920, 842)], col)
        if j >= 1:
            for _ in range(1780):
                x = r.randrange(0, W)
                y = top[x][1] + min(50, r.expovariate(0.06))
                c = mix(col, r.choice(["ffae79", "ffd597", "fff5cc", "c4ddff"]), u(0.25, 0.89))
                p.box(x, y, u(0.3, 1.5), 0.45, c)
    # Build the waterfront in successive planes.

    def tower(x, y, w, h, c, glass, step, shape="box"):
        top = y - h
        if shape == "pyramid":
            p.poly([(x, y), (x + w, y), (x + w * 0.55, top), (x + w * 0.48, top)], c)
            p.poly([(x, y), (x + w * 0.4, y), (x + w * 0.5, top)], mix(c, "738abc", 0.29))
            p.line([(x + w * 0.5, top - 15), (x + w * 0.5, top + 6)], "ffd9b3", 1.2)
        elif shape == "round":
            p.box(x, top, w, h, c, w * 0.46)
            p.box(x, top + w * 0.88, w, h - w * 0.88, c)
            for xx in range(5, int(w) - 4, 6):
                p.line([(x + xx, top + 9), (x + xx, y)], mix(c, "979ec9", 0.13), 1)
            for yy in range(9, 31, 4):
                p.box(x + 4, top + yy, w - 8, 0.75, mix(c, "9ae2fd", u(0.48, 0.93)))
        else:
            p.box(x, top, w, h, c)
            p.box(x, top, w * 0.24, h, mix(c, "80aed8", 0.14))
            if w > 12:
                p.box(x + w * 0.2, top - 4, w * 0.66, 6, c)
                p.box(x + w * 0.34, top - 6, w * 0.38, 6, c)
                if r.random() < 0.39:
                    p.line([(x + w * 0.3, top - 10), (x + w * 0.3, top)], c, 1.3)
                    p.disk(x + w * 0.3, top - 10, 0.86, 0.86, "ffa169")
        for yy in np.arange(top + step * 0.74 + (30 if shape == "round" else 1), y - 2, step):
            shade = u(0.49, 1)
            for xx in np.arange(x + 2, x + w - step * 0.52, step * 0.93):
                if shape == "pyramid" and abs(xx - x - w * 0.48) > (yy - top) / h * w / 2 - 2:
                    continue
                if r.random() > 0.35:
                    continue
                cl = r.choice(["ffd393", "ffb975", "ffe7b4", "8bcdff", "c9d9fd"])
                p.box(
                    xx,
                    yy,
                    step * u(0.3, 0.63),
                    step * u(0.19, 0.34),
                    mix(c, cl, glass * shade * u(0.56, 1.0)),
                )

    for j in range(2):
        c = ["344571", "202e53"][j]
        x = -10
        while x < 805:
            w = u(8, 29)
            h = (
                u(28, 86)
                + 66 * math.exp(-(((x - 351) / 310) ** 2)) * r.random()
                - 0.06 * max(x - 440, 0)
            )
            tower(x, 810, w, h, mix(c, "090f2a", u(0.0, 0.25)), 0.8, 3.35)
            x += w + u(-3, 4)
    for x, w, h, kind in [
        (135, 33, 230, "pyramid"),
        (183, 35, 144, ""),
        (264, 39, 181, ""),
        (324, 46, 219, "round"),
        (383, 24, 158, ""),
        (448, 36, 178, ""),
        (421, 26, 160, ""),
        (494, 31, 122, ""),
        (83, 32, 140, ""),
        (28, 29, 173, ""),
        (206, 23, 152, ""),
        (572, 28, 104, ""),
    ]:
        tower(x, 804, w, h, "18264b", 1, 4.32, kind)
    x = -9
    while x < 834:
        w = u(8, 41)
        h = u(23, 107) - max(x - 540, 0) * 0.07
        tower(x, 817, w, h, mix("142349", "070d29", u(0, 0.53)), 1, 4.5)
        x += w + u(-3, 3)
    # Ferry Building and clock
    p.box(520, 755, 129, 45, "1b2549")
    p.box(571, 701, 17, 80, "202745")
    p.poly([(568, 703), (580, 682), (591, 703)], "202745")
    p.line([(580, 677), (580, 693)], "ffcc93")
    p.disk(580, 713, 6.4, 6.4, "ffdfa5")
    p.line([(580, 709), (580, 713), (583, 714)], "7e5135", 1.2)
    for x in range(524, 647, 6):
        p.box(x, 762, 2.5, 8, "f2ae7a", 1.2)

    # Suspension span, receding toward San Francisco
    def deck(x):
        return 804 - 0.065 * x

    def pier(x, ww, hh):
        y = deck(x)
        top = y - hh
        p.box(x - ww * 0.85, 798, ww * 1.7, 20, "101630")
        for side in [-1, 1]:
            p.poly(
                [
                    (x + side * ww * 0.35 - ww * 0.116, top),
                    (x + side * ww * 0.35 + ww * 0.116, top),
                    (x + side * ww * 0.54 + ww * 0.12, 807),
                    (x + side * ww * 0.54 - ww * 0.12, 807),
                ],
                "0e1837",
            )
        for j in range(5):
            yy = top + (y - top) / 5 * j
            f = (y - top) / 5
            p.line(
                [(x - ww * 0.41, yy + 1), (x + ww * 0.41, yy + 1)], "101a39", max(2.0, ww * 0.143)
            )
            p.line([(x - ww * 0.41, yy), (x + ww * 0.41, yy + f)], "131d3b", ww * 0.077)
            p.line([(x + ww * 0.41, yy), (x - ww * 0.41, yy + f)], "131d3b", ww * 0.077)
        p.disk(x, top - 4, 1.95, 1.95, "ff8c62")

    pylons = [(630, 3, 2), (846, 10, 62), (1160, 17, 106), (1719, 27, 171), (2300, 39, 230)]
    for (x, w, h), (v, q, k) in zip(pylons, pylons[1:]):
        points = []
        for i in range(x, v):
            z = (i - x) / (v - x)
            y = deck(i) - ((1 - z) * h + z * k) + 3.33 * (h + k) * 0.5 * z * (1 - z)
            y = min(y, deck(i) - 7)
            points.append((i, y))
            if (i - x) % max(6, int((v - x) / 34)) == 0:
                p.line([(i, y), (i, deck(i))], "273558", 0.88)
                p.disk(i, y, 1.12, 1.12, "ffe3ad")
        p.line(points, "121c3d", 1.58)
    for a in pylons[1:-1]:
        pier(*a)
    p.line([(630, deck(630)), (1920, deck(1920))], "0d1634", 8)
    p.line([(630, deck(630) - 5), (1920, deck(1920) - 5)], "efa677", 1)
    for xx in range(650, 1920, 13):
        p.line([(xx, deck(xx) - 5), (xx, deck(xx) - 11)], "151b32")
        p.disk(xx, deck(xx) - 11, 1.43, 1.15, "ffe8aa")
    p.box(0, 797, 680, 17, "10172e")
    for _ in range(690):
        x = u(0, W)
        y = u(797, 812)
        p.box(
            x,
            y,
            u(0.4, 3.1),
            u(0.4, 1.5),
            r.choice(["fff79d", "ffd08b", "ffa776", "6cb4e2", "fdd4bb"]),
        )
    sky = resize(sky)
    for x, y in [
        (846, deck(846) - 65),
        (1160, deck(1160) - 110),
        (1719, deck(1719) - 175),
        (580, 714),
        (151, 559),
        (345, 601),
    ]:
        glow(sky, x, y, 18, 18, "5d3418")
    for _ in range(108):
        x = u(0, W)
        y = u(793, 811)
        glow(sky, x, y, 18, 12, "62331e", u(0.2, 0.86))
    # Water and reflections
    d = Y - coast
    warpx = grid(140, 227) + 0.65 * grid(65, 516) + 0.68 * grid(240, 591)
    warpy = grid(70, 412) + 0.82 * grid(101, 970)
    a = np.array(sky).astype("f")
    surface = a[
        np.clip(
            np.round(coast - d * 0.84 + warpy * (4 + np.maximum(0, d * 0.115))), 0, coast
        ).astype(int),
        np.clip(np.round(X + warpx * (3 + np.maximum(0, d * 0.073))), 0, W - 1).astype(int),
    ]
    shine = np.maximum(0, grid(68, 515) + grid(178, 720) * 0.51 + grid(32, 480) * 0.48)
    moonwater = np.exp(-((np.abs((X + warpx * 32 - mx)) / (50 + np.maximum(0, d) * 0.28)) ** 2))
    q = (
        surface * [0.4, 0.43, 0.51]
        + [5, 11, 23]
        + np.clip(shine[:, :, None] * 0.62, 0, 1)
        * ([6, 10, 16] + moonwater[:, :, None] * [158, 128, 79])
    )
    q *= np.clip((1180 - Y[:, :, None]) / 302, 0.48, 1.08)
    a[coast:] = q[coast:]
    a += rng.normal(size=(H, W, 1)) * (2.08 + 1.61 * Y[:, :, None] / H)
    a *= np.minimum(
        1,
        1.19 - 0.2 * ((X[:, :, None] - 975) / 985) ** 2 - 0.19 * ((Y[:, :, None] - 540) / 530) ** 2,
    )
    return raster(a)


if __name__ == "__main__":
    bg = paint()
    bg.save(work / "bay.png")
    bg.resize((1280, 720), I.Resampling.LANCZOS).save(work / "sketch.png")

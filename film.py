import ctypes
import functools
import math
import random
import sys
from math import sin

from PIL import Image as I
from PIL import ImageDraw as D
from PIL import ImageFont as Font

from scene import H, Pen, W, coast, color, glow
from stops import END, START, data, groups, stops, work

FPS = 24
bg = I.open(work / "bay.png").convert("RGB")
srcwater = bg.crop((0, coast, W, H)).tobytes()
dstwater = ctypes.create_string_buffer(len(srcwater))
water = ctypes.CDLL(str(work / "water.dylib")).water
water.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_float]
water.restype = None
clock = {s["id"]: s["minute"] - 1488 + START for s in stops}

# Hand-drawn star chart. The same sky positions are used throughout.
chart = {
    "MCAR": (825, 240),
    "ROCK": (851, 216),
    "ORIN": (935, 174),
    "LAFY": (994, 153),
    "WCRK": (1057, 141),
    "PHIL": (1076, 116),
    "CONC": (1118, 86),
    "NCON": (1149, 72),
    "PITT": (1231, 55),
    "PCTR": (1298, 64),
    "ANTC": (1371, 87),
    "19TH": (817, 264),
    "12TH": (807, 285),
    "WOAK": (770, 280),
    "EMBR": (657, 301),
    "MONT": (636, 313),
    "POWL": (618, 329),
    "CIVC": (603, 348),
    "16TH": (592, 374),
    "24TH": (599, 398),
    "GLEN": (572, 425),
    "BALB": (554, 451),
    "DALY": (522, 471),
    "COLM": (531, 500),
    "SSAN": (561, 525),
    "SBRN": (600, 548),
    "SFIA": (634, 567),
    "MLBR": (616, 597),
    "RICH": (663, 63),
    "DELN": (707, 103),
    "PLZA": (732, 132),
    "NBRK": (760, 170),
    "DBRK": (791, 185),
    "ASHB": (803, 211),
    "LAKE": (836, 290),
    "FTVL": (888, 321),
    "COLS": (920, 347),
    "SANL": (961, 380),
    "BAYF": (996, 399),
    "HAYW": (1014, 425),
    "SHAY": (1036, 450),
    "UCTY": (1076, 482),
    "FRMT": (1121, 510),
    "WARM": (1152, 545),
    "MLPT": (1194, 576),
    "BERY": (1215, 608),
    "CAST": (1058, 403),
    "WDUB": (1219, 391),
    "DUBL": (1260, 389),
    "OAKL": (891, 396),
}
assert set(clock) == set(chart)


def smooth(t):
    f = min(1, max(0, t))
    return f * f * (3 - 2 * f)


def fade(t, a, b, n):
    return smooth((t - a) / n) * smooth((b - t) / n)


def stamp(frame, tile, x, y, alpha=1):
    if alpha < 0.004:
        return
    mask = tile.getchannel("A")
    if alpha < 0.998:
        mask = mask.point([round(k * alpha) for k in range(256)])
    frame.paste(tile, (round(x - tile.width / 2), round(y - tile.height / 2)), mask)


@functools.cache
def typeface(size, style):
    file, i = {
        "text": ("Supplemental/Baskerville", 0),
        "italic": ("Supplemental/Baskerville", 2),
        "sans": ("Avenir Next", 5),
    }[style]
    return Font.truetype("/System/Library/Fonts/" + file + ".ttc", size * 3, index=i)


@functools.cache
def phrase(txt, size, col="ffefcf", style="text", space=0):
    ft = typeface(size, style)
    total = sum(ft.getlength(c) + space * 3 for c in txt) if space else ft.getlength(txt)
    w = round(total) + size * 4
    h = size * 6
    art = I.new("RGBA", (w, h))
    pen = D.Draw(art)
    if not space:
        pen.text((w / 2, h / 2), txt, fill=color(col), anchor="mm", font=ft)
    else:
        xx = (w - total + space * 3) / 2
        for c in txt:
            pen.text((xx, h / 2), c, fill=color(col), anchor="lm", font=ft)
            xx += ft.getlength(c) + space * 3
    return art.resize((w // 3, h // 3), I.Resampling.LANCZOS)


@functools.cache
def spark(size, tint="fff7d2"):
    w = size * 2 + 2
    art = I.new("RGBA", (w * 3, w * 3))
    p = Pen(art, 3)
    x = w / 2
    y = w / 2
    p.poly(
        [
            (x, y - size),
            (x + size * 0.1, y - size * 0.14),
            (x + 0.77 * size, y),
            (x + size * 0.1, y + size * 0.14),
            (x, y + size),
            (x - size * 0.1, y + size * 0.14),
            (x - 0.77 * size, y),
            (x - size * 0.1, y - size * 0.14),
        ],
        tint,
    )
    p.disk(x, y, max(1.7, size * 0.139), max(1.7, size * 0.139), tint)
    return art.resize((w, w), I.Resampling.LANCZOS)


def glint(fr, x, y, n, a=1):
    glow(fr, x, y, min(84, n * 3), min(84, n * 3), "a96922", a)
    glow(fr, x, y, n, n, "ffcb75", a)
    stamp(fr, spark(n), x, y, a)


def chart_layer(im, t):
    # Edges are drawn only once both adjacent station sounds have arrived.
    for i, j in data["links"]:
        if clock[i] > clock[j]:
            i, j = j, i
        age = t - clock[j]
        if age < 0.01:
            continue
        x, y = chart[i]
        xx, yy = chart[j]
        q = smooth(age / 0.75)
        mx = min(x, xx) - 4
        my = min(y, yy) - 4
        w = abs(x - xx) + 8
        h = abs(y - yy) + 8
        temp = I.new("RGBA", (w * 3, h * 3))
        Pen(temp, 3).line(
            [(x - mx, y - my), (x - mx + (xx - x) * q, y - my + (yy - y) * q)], "ffdf9e", 1.36
        )
        stamp(
            im,
            temp.resize((w, h), I.Resampling.LANCZOS),
            mx + w / 2,
            my + h / 2,
            0.49 + 0.32 * math.exp(-age * 0.9),
        )
    for k, (x, y) in chart.items():
        age = t - clock[k]
        if age < 0:
            continue
        gate = smooth((age + 0.04) / 0.18)
        hot = math.exp(-age * 1.27) * gate
        size = 9 if k in ("MCAR", "MLBR", "ANTC", "RICH", "BERY", "DUBL", "SFIA", "OAKL") else 6
        n = round(size + 21 * hot)
        if k == "MLBR":
            n += round(9 * smooth(age / 0.32))
        glint(im, x, y, n, gate * (0.89 + 0.11 * sin(t * 1.8 + y)))
        if hot > 0.008:
            glow(im, x, y, 99, 99, "784b22", hot)
            glow(im, x, y, 104, 9, "874916", hot)
            glow(im, x, y, 11, 85, "794115", hot)


def ferry():
    f = I.new("RGBA", (416, 184))
    p = Pen(f, 4)
    p.poly([(3, 30), (100, 30), (89, 42), (19, 42)], "0a1129")
    p.box(15, 20, 69, 11, "112040")
    p.box(22, 14, 50, 7, "16264a")
    p.box(63, 12, 12, 8, "151d32")
    p.line([(55, 18), (55, 5)], "091332", 1.3)
    p.disk(55, 4, 1.4, 1.4, "fff9cb")
    p.disk(84, 24, 1.2, 1.2, "ff8254")
    for x in range(18, 81, 5):
        p.box(x, 23, 3, 3, "ffd598" if x % 3 else "efae7a", 0.6)
    for x in range(27, 71, 6):
        p.box(x, 16, 4, 2, "ffdc99", 0.4)
    p.line([(10, 31), (95, 31)], "9daac5")
    return f.resize((104, 46), I.Resampling.LANCZOS)


boat = ferry()
lights = random.Random(1589)
stars = [
    (
        lights.randrange(10, W - 10),
        lights.randrange(12, 501),
        lights.uniform(0.53, 1.66),
        lights.uniform(0, 10),
    )
    for _ in range(161)
]


def bay(im, t):
    water(dstwater, srcwater, t)
    im.paste(I.frombytes("RGB", (W, H - coast), dstwater.raw), (0, coast))
    for x, y, k, z in stars:
        g = (0.5 + 0.5 * sin(t * k + z)) ** 4
        if g > 0.19 and (x - 1584) ** 2 + (y - 255) ** 2 > 8000:
            glow(im, x, y, 4, 4, "91aac1", g)
    for at, x, y, l in (
        (10, 1480, 66, 212),
        (36, 462, 232, 305),
        (68, 1571, 410, 236),
        (83, 1346, 128, 370),
    ):
        dt = t - at
        if dt < 0 or dt > 1.9:
            continue
        f = fade(dt, 0, 1.9, 0.49)
        q = dt / 1.9
        for a in range(54):
            z = q - a * 0.004
            glow(im, x - l * z, y + l * z * 0.57, 4, 4, "bbddfd", f * (1 - a / 54) ** 1.4)
        glow(im, x - l * q, y + l * q * 0.57, 18, 18, "d3efff", f)
    for i in range(35):
        x = (i * 379.73 + t * (18 + (i % 7) * 0.8) * (-1 if i % 2 else 1)) % 1300 + 627
        y = 804 - 0.065 * x - 5
        glow(im, x, y, 8, 4, "f56232" if i % 2 else "ffe7ab", 0.48 + 0.22 * sin(i * t * 0.02))
    for i, (x, y) in enumerate([(846, 684), (1160, 619), (1719, 517), (151, 559)]):
        glow(im, x, y, 15, 15, "ea3919", (0.5 + 0.5 * sin(t * 2.7 + i * 0.35)) ** 4)
    x = 200 + 16 * t
    y = 861 + sin(t * 0.45) * 1.6 + 3 * sin(t * 0.09)
    for i in range(43):
        u = (i * 13 + t * 16) % 110
        v = (i * 7 + t * 3) % 24
        glow(im, x - u - 35, y + 17 + u * 0.033 + v * 0.33, 11, 2, "4d698b", (1 - u / 111) * 0.73)
        glow(
            im,
            x + 36 * sin(i * 2.7 + v * 0.057),
            y + 21 + v * 1.8,
            8,
            2,
            "e79046",
            0.33 * (1 - v / 24),
        )
    stamp(im, boat, x, y)
    glow(im, x + 3, y - 19, 9, 9, "fef5b9")
    glow(im, x, y + 1, 50, 14, "8b501a")
    glow(im, x + 32, y + 1, 9, 9, "fa6923")


short = {
    "19TH": "19th Street",
    "12TH": "12th Street",
    "PHIL": "Pleasant Hill",
    "SFIA": "San Francisco Airport",
    "16TH": "16th Street",
    "24TH": "24th Street",
    "CIVC": "Civic Center",
    "PITT": "Pittsburg",
    "OAKL": "Oakland Airport",
    "CAST": "Castro Valley",
    "WDUB": "West Dublin",
    "DUBL": "Dublin",
    "NCON": "North Concord",
    "WARM": "Warm Springs",
    "BERY": "Berryessa",
}
timeline = [
    (
        b + START,
        [short.get(s["id"], s["name"]) for s in g],
        f"{(s0 // 60) % 12 or 12}:{s0 % 60:02d} AM",
    )
    for b, g in groups.items()
    for s0 in [g[0]["minute"]]
]


def words(im, t):
    a = fade(t, 0, 5.95, 1.14)
    if a > 0:
        stamp(im, phrase("Millbrae, 2:02", 122, "fff1d4", "italic"), 960, 354, a)
        stamp(im, phrase("A NOCTURNE FOR FIFTY STATIONS", 19, "e7eaf1", "sans", 5), 960, 464, a)
    for i, (at, names, tm) in enumerate(timeline):
        finish = timeline[i + 1][0] if i + 1 < len(timeline) else 85.9
        a = fade(t, at - 0.09, finish + 0.09, min(0.24, (finish - at) * 0.16))
        if a <= 0:
            continue
        stamp(im, phrase(tm, 19, "ffd994", "sans", 4), 960, 949, a)
        stamp(im, phrase("   ·   ".join(names), 44, "fff4da", "text"), 960, 1001, a)
    a = fade(t, 86.1, 92.55, 1.42)
    if a > 0:
        stamp(im, phrase("For Kian", 55, "fff0d1", "italic"), 960, 969, a)
        for x in [832, 1088]:
            glint(im, x, 970, 7, a)


def frame(t):
    im = bg.copy()
    bay(im, t)
    chart_layer(im, t)
    words(im, t)
    f = smooth((END - t) / 3.75)
    if f < 0.999:
        im = im.point([round(k * f) for k in range(256)] * 3)
    return im


if __name__ == "__main__":
    if len(sys.argv) == 1:
        for tm in [3, 17.25, 52.21, 80.3, 88]:
            frame(tm).resize((1200, 675), I.Resampling.LANCZOS).save(
                work / f"test{tm}.jpg", quality=96
            )
    else:
        start = int(sys.argv[1])
        finish = int(sys.argv[2])
        for f in range(start, finish):
            sys.stdout.buffer.write(frame(f / FPS).tobytes())

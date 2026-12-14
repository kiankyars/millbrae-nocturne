"""A short nocturne in D flat. One beat for every minute of the last service."""

import numpy as np
from scipy import signal
from scipy.io.wavfile import write

from stops import END, START, groups, work

sr = 44100
rng = np.random.default_rng(477)
dry = np.zeros((round(END * sr), 2))
air = dry.copy()


def filt(x, hz, mode="lowpass", n=2):
    return signal.sosfilt(signal.butter(n, hz, btype=mode, fs=sr, output="sos"), x, axis=0)


def mix(t, x, pan, wet=0.55):
    i = round(t * sr)
    if i < 0:
        return
    m = x[: len(dry) - i, None] * np.sqrt([1 - pan, 1 + pan])
    dry[i : i + len(m)] += m
    air[i : i + len(m)] += m * wet


def F(n):
    return 440 * 2 ** ((n + 1 - 69) / 12)


def piano(beat, n, v, length, pan, star=False):
    f = F(n)
    tau = 1.90 * (240 / f) ** 0.33
    t = np.arange(round(sr * (length + 2.4))) / sr
    y = np.zeros_like(t)
    # Two slightly mismatched strings. The upper partials die away first.
    for k, g in enumerate(
        [1, 0.435, 0.225, 0.15, 0.088, 0.045, 0.054, 0.025, 0.017, 0.012, 0.007], 1
    ):
        freq = f * k * np.sqrt(1 + (0.000073 + 0.00000034 * f) * (k * k - 1))
        phase = rng.uniform(0, 0.44) + np.pi / 2 * (k % 3)
        a = 2 * np.pi * t * freq + phase
        spread = 0.00050 + f * 0.00000022
        y += (
            g
            * min(1.0, (v * 1.2 + 0.43) ** ((k - 1) * 0.61))
            * (np.sin(a) * 0.57 + 0.43 * np.sin(a + 2 * np.pi * freq * spread * t))
            * np.exp(-t * ((0.84 + 0.47 * k) / tau + 0.018 * (k - 1) ** 2))
        )
    if star:
        y += 0.095 * np.sin(2 * np.pi * f * 2.001 * t) * np.exp(-t * 0.575) + 0.038 * np.sin(
            2 * np.pi * 3.985 * f * t
        ) * np.exp(-t * 2.1)
        y += 0.03 * np.sin(2 * np.pi * 5.41 * f * t) * np.exp(-t * 5.6) + 0.08 * np.sin(
            2 * np.pi * 2.005 * f * t
        ) * np.exp(-t * 12)
    a = rng.normal(size=int(0.125 * sr))
    y[: len(a)] += (
        np.exp(-np.arange(len(a)) / (sr * 0.019)) * filt(a, [190, 1750], "bandpass") * 0.24
    )
    y *= (-np.expm1(-t / 0.006)) * np.exp(-np.maximum(t - length, 0) * 4.8)
    y = filt(y, min(5800, 1100 + v * 950 + f * 2.7))
    if star:
        v *= 0.88 * min(1, (610 / f) ** 0.28)
    mix(START + beat, v * y * np.clip((f / 310) ** 0.086, 0.84, 1.12), pan, 0.86 if star else 0.55)


def bow(beat, n, v, length, pan):
    f = F(n)
    t = np.arange(round(sr * (length + 4.2))) / sr
    y = np.zeros_like(t)
    for i in [-1, 0, 1]:
        a = (
            2 * np.pi * f * t * (1 + i * 0.00145)
            + rng.uniform(0, 6)
            + 0.052 * np.sin(t * rng.uniform(16, 27))
            + 0.38 * np.sin(t * rng.uniform(1.2, 2.7))
        )
        for k, g in enumerate(
            [1, 0.5, 0.33, 0.25, 0.18, 0.14, 0.115, 0.093, 0.07, 0.045, 0.048, 0.032], 1
        ):
            y += (
                g
                * np.sin(a * k)
                * (0.72 + 0.22 * np.sin(rng.uniform(0.9, 2.3) * t + rng.uniform(0, 6)))
                / 2.5
            )
    y = filt(y, 1150)
    y *= np.sin(np.minimum(1, t / 2.4) * np.pi / 2) ** 2 * np.exp(
        -(np.maximum(0, t - length) ** 1.6) / 0.99
    )
    mix(START + beat, y * v, pan, 1.28)


# Pitches are fingered in C, sounding one semitone higher.
melody = {
    0: [76],
    6: [72],
    7: [64, 67],
    9: [67, 74],
    11: [60, 67, 76],
    14: [64, 79],
    15: [81],
    16: [76],
    18: [60, 79],
    21: [64, 76],
    23: [62, 67, 74],
    24: [72],
    25: [74],
    26: [64, 76],
    29: [67, 79],
    31: [65, 81],
    32: [79],
    33: [76],
    35: [72],
    37: [69],
    39: [72],
    40: [74],
    42: [76],
    45: [71],
    46: [67],
    48: [72],
    50: [74],
    51: [69],
    54: [72],
    55: [76],
    58: [74],
    59: [67],
    63: [69],
    64: [67],
    66: [64],
    68: [62],
    69: [67],
    74: [72],
}
assert set(melody) == set(groups)
for b, ss in groups.items():
    assert len(ss) == len(melody[b])
    for i, (s, n) in enumerate(zip(ss, melody[b])):
        v = (0.41 + 0.146 * np.sin(np.pi * b / 74) ** 2) * (0.57 if i + 1 < len(ss) else 1)
        if b in [0, 6, 14, 18, 23, 29, 42, 54, 74]:
            v += 0.054
        if b in [15, 31, 32, 33]:
            v *= 0.86
        stereo = (s["lon"] + 122.125) * 1.48
        piano(b, n, v, 4.1 if b < 74 else 8.7, stereo, True)
        if b in [0, 6, 11, 18, 23, 29, 42, 48, 54, 63, 74] and i + 1 == len(ss):
            piano(b + 0.062, n - 12, 0.155, 4.7, -stereo)
# Each line is two bars. Let the left hand come in a fraction behind the melody.
harmony = [
    (-6, [41, 48, 55, 57, 60, 64]),  # Fmaj9
    (0, [36, 43, 52, 55, 59, 62]),
    (6, [33, 40, 48, 52, 55, 59]),
    (12, [29, 36, 45, 52, 55, 60]),
    (18, [40, 47, 50, 55, 59, 62]),
    (24, [33, 40, 48, 52, 55, 60]),
    (30, [29, 36, 45, 52, 55, 60]),
    (36, [38, 45, 53, 57, 60, 64]),
    (42, [40, 47, 52, 55, 59, 64]),
    (48, [29, 36, 45, 52, 55, 60]),
    (54, [33, 40, 48, 52, 55, 59]),
    (60, [38, 45, 53, 57, 60, 64]),
    (66, [43, 50, 53, 57, 60, 64]),
    (69, [31, 38, 47, 53, 57, 62]),
    (72, [29, 36, 45, 52, 55, 60]),
    (74, [36, 43, 52, 55, 60, 64]),
]
for j, (b, ch) in enumerate(harmony):
    length = harmony[j + 1][0] - b if j + 1 < len(harmony) else 10
    amp = 0.83 + 0.21 * np.sin(np.pi * (j + 1) / len(harmony))
    if b == -6:
        amp = 0.6
    if b >= 60:
        amp *= 0.91
    if b >= 74:
        amp = 0.86
    pattern = [
        (0, 0, 0.39),
        (0.52, 1, 0.21),
        (1.03, 2, 0.235),
        (1.54, 3, 0.16),
        (2.04, 4, 0.19),
        (3, 1, 0.26),
        (3.53, 2, 0.185),
        (4.04, 4, 0.20),
        (4.54, 5, 0.19),
        (5.02, 3, 0.145),
    ]
    if j % 2 == 1:
        pattern = [
            (0, 0, 0.41),
            (0.54, 1, 0.2),
            (1.03, 2, 0.235),
            (2.02, 3, 0.19),
            (2.54, 4, 0.125),
            (3, 1, 0.24),
            (3.52, 3, 0.18),
            (4.04, 5, 0.21),
            (5, 4, 0.115),
        ]
    if b == -6:
        pattern = [
            (0.49, 1, 0.20),
            (1, 3, 0.19),
            (1.53, 4, 0.19),
            (2, 5, 0.26),
            (3.23, 2, 0.24),
            (4.06, 3, 0.185),
        ]
    if b == 74:
        pattern = [
            (0, 0, 0.42),
            (0.10, 1, 0.18),
            (0.19, 2, 0.22),
            (0.30, 3, 0.16),
            (0.48, 5, 0.12),
            (2.22, 4, 0.15),
            (3.34, 5, 0.115),
            (4.95, 4, 0.066),
        ]
    for delta, k, v in pattern:
        if delta < length - 0.22:
            piano(
                b + delta + rng.uniform(0.009, 0.05),
                ch[k],
                v * amp,
                length - delta + 0.31,
                rng.uniform(-0.23, 0.12),
            )
    if b >= 0:
        for k, a in [(0, 0.098), (2, 0.077), (3, 0.057)]:
            bow(
                b - (0.62 if k else 0.2),
                ch[k],
                a * amp * (0.6 if b < 9 else 1.0),
                length + 0.36 if b < 74 else 5.4,
                [-0.08, 0.02, -0.47, 0.5][k],
            )
# The distant answering phrase
for b, n, v in [
    (2, 67, 0.20),
    (3.05, 71, 0.21),
    (4.04, 69, 0.165),
    (12.5, 67, 0.12),
    (19.55, 71, 0.19),
    (20.06, 69, 0.15),
    (27.57, 72, 0.115),
    (34.58, 67, 0.15),
    (38.54, 65, 0.15),
    (43.5, 67, 0.165),
    (44, 64, 0.17),
    (52.53, 65, 0.2),
    (53.02, 67, 0.16),
    (56.51, 72, 0.17),
    (57, 71, 0.14),
    (60.07, 65, 0.22),
    (61.1, 64, 0.135),
    (62.06, 62, 0.15),
    (70.59, 62, 0.13),
    (71.06, 65, 0.14),
    (72.05, 69, 0.19),
    (73.12, 67, 0.115),
]:
    piano(b, n, v, 2.1, 0.24)
# A track bed of filtered noise, with long stereo early reflections and a diffuse tail.
sec = np.arange(len(dry)) / sr
out = dry.copy()
for c in [0, 1]:
    t = np.arange(round(5 * sr)) / sr
    impulse = (
        filt(rng.normal(size=len(t)), [125, 4600], "bandpass")
        * np.exp(-t * 1.48)
        * np.minimum(1, t / 0.06)
    )
    impulse[: int(sr * 0.027)] = 0
    impulse = impulse / np.linalg.norm(impulse) * 0.41
    for delay, a in [
        (0.029, 0.182),
        (0.049, 0.15),
        (0.083, -0.105),
        (0.153, 0.083),
        (0.264, 0.07),
        (0.51, 0.066),
    ]:
        impulse[int(sr * (delay + rng.uniform(-0.003, 0.003)))] += a
    out[:, c] += signal.oaconvolve(0.6 * air[:, c] + 0.4 * air[:, 1 - c], impulse)[: len(out)]
    wind = filt(rng.normal(size=len(out)), [55, 560], "bandpass")
    out[:, c] += wind * (
        0.015
        + 0.018 * np.cos(sec * 0.35 + c * 0.44) ** 2
        + 0.066 * np.exp(-(((sec - 4.1) / 3.4) ** 2))
    )
out = filt(out, 40, "high", 2)
out *= (
    np.clip(sec / 0.38, 0, 1)[:, None] * np.minimum(1, np.maximum(0, (END - sec) / 7))[:, None] ** 2
)
out = np.tanh(out * 0.62)
out = out / np.max(np.abs(out)) * 0.54
write(work / "music.wav", sr, out.astype(np.float32))
print(len(out) / sr, "seconds", len(melody), "chords", sum(map(len, melody.values())), "star notes")

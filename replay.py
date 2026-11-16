"""Regenerate values of Tables 1 and 2 of Ramos-de-Miguel, Falcon-Gonzalez & Ramos-Macias,
"Analysis of Neural Interface When Using Modiolar Electrode Stimulation. Radiological Evaluation,
Trans-Impedance Matrix Analysis and Effect on Listening Effort in Cochlear Implantation",
J. Clin. Med. 10(17): 3962 (2021), https://doi.org/10.3390/jcm10173962, from MATLAB's default
random stream.

One stream of standard normal draws, z = randn(162, 1) after rng('default') (the Mersenne Twister
seeded with 5489, MATLAB's ziggurat transform for randn), is read in order. Each published column
(or part of one) is a window of that stream, a + b*z, printed as a whole number (or to one decimal)
by rounding down (floor) or to the nearest value (round).

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those). The
re-implementation matches MATLAB's randn to about 1e-14 (checks.py prints the first draws against
the values MATLAB documents); replay.m uses MATLAB's own randn.

Run:  python replay.py     (needs only numpy; exits non-zero unless every claimed cell reproduces)
Writes compare.csv (every claimed cell) and not_reproduced.csv (cells inside the windows that do
not reproduce; they are expected and listed in EXPECTED_NOT_REPRODUCED).
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N_DRAWS = 162            # draws 0 .. 161 are read; the last block ends at 161

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# ---------------------------------------------------------------- the windows
# (id, file, column, first subject, last subject, stream offset of the first subject (0-based),
#  a, b, decimals, rule).  Subject i of a window is draw  offset + (i - first subject).
BLOCKS = [
    ("B1", "table2.csv", "Pupil Dilatation (%)",             1, 12,  42, 26.0, 8.0, 0, "floor"),
    ("B2", "table1.csv", "Prosthesis Use(Month)",           1, 24,  53, 30.0, 12.0, 0, "floor"),
    ("B3", "table1.csv", "Preop. Deafness Duration (Years)", 1, 12, 101, 7.0, 3.0, 0, "round"),
    ("B4", "table2.csv", "Pupil Dilatation (%)",            13, 24, 103, 14.0, 6.0, 0, "floor"),
    ("B5", "table1.csv", "Preop. Deafness Duration (Years)", 13, 24, 114, 7.0, 3.0, 0, "floor"),
    ("B6", "table2.csv", "Volume under TIM Surface",         1, 24, 138, 46.0, 2.0, 1, "floor"),
]
# Cells inside a window that do not reproduce. They are not claimed; they are listed here so the
# script fails if the set ever changes. (file, column, subject number)
EXPECTED_NOT_REPRODUCED = [
    ("table1.csv", "Preop. Deafness Duration (Years)", 4),
    ("table2.csv", "Pupil Dilatation (%)", 13),
    ("table2.csv", "Pupil Dilatation (%)", 24),
    ("table1.csv", "Preop. Deafness Duration (Years)", 13),
    ("table1.csv", "Preop. Deafness Duration (Years)", 14),
    ("table1.csv", "Preop. Deafness Duration (Years)", 24),
    ("table2.csv", "Volume under TIM Surface", 16),
]


def printed(g, dec, rule):
    """The generated value as it would be printed: rounded down (floor) or to nearest (round)."""
    s = 10.0 ** dec
    v = math.floor(g * s + 1e-9) / s if rule == "floor" else round(g * s) / s
    return v


def sci(d):
    return "0" if d == 0 else f"{d:.2e}"


def load(name):
    rows = list(csv.DictReader(open(HERE / name, newline="", encoding="utf-8")))
    return {int(r["Subject"][1:]): r for r in rows if r["Subject"].startswith("S")}


def main():
    z = matlab_randn(N_DRAWS)
    tables = {n: load(n) for n in ("table1.csv", "table2.csv")}
    fields = ["table", "column", "subject", "stream_position", "draw", "a", "b", "rule", "block",
              "published", "generated", "diff"]
    good, bad = [], []
    for bid, fn, col, s0, s1, off, a, b, dec, rule in BLOCKS:
        for s in range(s0, s1 + 1):
            i = off + s - s0
            g = a + b * z[i]
            p = float(tables[fn][s][col])
            ok = abs(printed(g, dec, rule) - p) < 0.5 * 10.0 ** -dec * 1e-6
            rec = dict(table=fn[:-4], column=col, subject=f"S{s}", stream_position=i, draw=repr(float(z[i])),
                       a=repr(a), b=repr(b), rule=rule, block=bid, published=repr(p), generated=repr(float(g)),
                       diff=sci(p - g))
            (good if ok else bad).append(rec)
    for name, rows in (("compare.csv", good), ("not_reproduced.csv", bad)):
        with open(HERE / name, "w", newline="") as f:
            w = csv.DictWriter(f, fields)
            w.writeheader()
            w.writerows(rows)

    found = {(("table1.csv" if r["table"] == "table1" else "table2.csv"), r["column"], int(r["subject"][1:]))
             for r in bad}
    print(f"{len(BLOCKS)} windows, stream positions 42-161 of one randn stream")
    for bid, fn, col, s0, s1, off, a, b, dec, rule in BLOCKS:
        n_ok = sum(r["block"] == bid for r in good)
        print(f"  {bid}: {col} S{s0}-S{s1}, draws {off}-{off + s1 - s0}, {rule}({a:g} + {b:g}*z)"
              f"{'' if dec == 0 else f' to {dec} decimal'}: {n_ok} of {s1 - s0 + 1} cells")
    print(f"{len(bad)} cells inside the windows do not reproduce (not_reproduced.csv)")
    if found != set(EXPECTED_NOT_REPRODUCED):
        print("unexpected difference in the non-reproduced set:",
              sorted(found - set(EXPECTED_NOT_REPRODUCED)), sorted(set(EXPECTED_NOT_REPRODUCED) - found))
        print(f"0 of {len(good)} claimed cells accepted")
        return 1
    print(f"{len(good)} of {len(good)} claimed cells reproduced exactly at their printed precision")
    return 0


if __name__ == "__main__":
    sys.exit(main())

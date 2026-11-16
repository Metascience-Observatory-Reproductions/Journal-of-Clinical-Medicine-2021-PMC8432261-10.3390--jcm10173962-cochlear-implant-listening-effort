"""Consistency checks that need no generator, plus a few that use the reproduced stream only to
measure how unlikely a match is. Run: python checks.py   (numpy and scipy)."""

import csv
import math
from pathlib import Path

import numpy as np
from scipy import stats

import replay                                   # the MATLAB randn re-implementation lives there

HERE = Path(__file__).resolve().parent


def col(fn, name, rows=None):
    rr = [r for r in csv.DictReader(open(HERE / fn, encoding="utf-8")) if r["Subject"].startswith("S")]
    return [r[name] for r in rr]


def num(fn, name):
    return np.array([float(v) for v in col(fn, name)])


print("0. The re-implemented MATLAB randn")
z = replay.matlab_randn(720)
print("   first four draws: " + " ".join(f"{v:.4f}" for v in z[:4]) + "   (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)")

# ------------------------------------------------------------------------------------------------
print("\n1. Table 2 summary rows recomputed from the 24 subject rows (CI622 = S1-S12, CI632 = S13-S24)")
summ = {(r["Group"], r["Statistic"]): r for r in csv.DictReader(open(HERE / "table2_summary.csv", encoding="utf-8"))}
for name in ("WF", "ICPI", "HF", "Electrode Discrimination (%)", "Pupil Dilatation (%)", "Volume under TIM Surface"):
    x = num("table2.csv", name)
    a, b = x[:12], x[12:]
    F, p = stats.f_oneway(a, b)
    pm = [summ[("CI622", "Mean")][name], summ[("CI632", "Mean")][name]]
    ps = [summ[("CI622", "Std. Dev.")][name], summ[("CI632", "Std. Dev.")][name]]
    pF, pp = summ[("Anova Test", "F")][name], summ[("Anova Test", "p")][name]
    print(f"   {name}: mean {a.mean():.4f}/{b.mean():.4f} (printed {pm[0]}/{pm[1]}), sample SD {a.std(ddof=1):.4f}/"
          f"{b.std(ddof=1):.4f} (printed {ps[0]}/{ps[1]}), F {F:.2f} (printed {pF}), p {p:.3g} (printed {pp})")
print("   All means and SDs match the printed values. All F values match except ICPI: recomputed 3464.17,"
      " printed 2464.17.")

# ------------------------------------------------------------------------------------------------
print("\n2. Text versus Table 1")
age = num("table1.csv", "Age (Years)")
sex = col("table1.csv", "Sex")
imp = col("table1.csv", "Type of Implant")
use = num("table1.csv", "Prosthesis Use(Month)")
print(f"   Methods: 'Nine of them were women and 15 were men, and their age ranged from 26 to 75 years old"
      f" (mean 41.38 years)'.")
print(f"   Table 1: {sex.count('F')} F, {sex.count('M')} M; age {age.min():.0f}-{age.max():.0f}, mean {age.mean():.2f}"
      f" (S1-S12 {age[:12].mean():.2f}, S13-S24 {age[12:].mean():.2f}).")
print(f"   CI622: {imp.count('CI622')}, CI632: {imp.count('CI632')} (text: twelve each).")
print(f"   Prosthesis use: min {use.min():.0f}, max {use.max():.0f} months (text: at least one year of use);"
      f" mean {use.mean():.2f}, S1-S12 {use[:12].mean():.2f}, S13-S24 {use[12:].mean():.2f}.")

# ------------------------------------------------------------------------------------------------
print("\n3. Group means of the pre-operative deafness duration (Table 1)")
pre = num("table1.csv", "Preop. Deafness Duration (Years)")
print(f"   S1-S12 sum {pre[:12].sum():.0f}, mean {pre[:12].mean():.4f}; S13-S24 sum {pre[12:].sum():.0f}, mean"
      f" {pre[12:].mean():.4f} (both groups have the same sum).")
g1 = np.floor(7 + 3 * z[101:113] + 0.5)           # round(7 + 3z), what window B3 would print
g2 = np.floor(7 + 3 * z[114:126])                 # floor(7 + 3z), what window B5 would print
print(f"   The windows as generated would sum to {g1.sum():.0f} (S1-S12) and {g2.sum():.0f} (S13-S24)."
      f" The published cells that differ from the generated ones are S4 (6 vs {g1[3]:.0f}) and S13 (3 vs {g2[0]:.0f}),"
      f" S14 (9 vs {g2[1]:.0f}), S24 (2 vs {g2[11]:.0f}).")

# ------------------------------------------------------------------------------------------------
print("\n4. Draws used by more than one reproduced window (0-based stream positions)")
use_by = {}
for bid, fn, c, s0, s1, off, a, b, dec, rule in replay.BLOCKS:
    for s in range(s0, s1 + 1):
        use_by.setdefault(off + s - s0, []).append(f"{bid} S{s}")
shared = {k: v for k, v in sorted(use_by.items()) if len(v) > 1}
for k, v in shared.items():
    print(f"   draw {k}: {', '.join(v)}")
print(f"   {len(shared)} draws are read by two windows. The gaps between windows (not read by any reproduced cell):"
      f" 77-100, 113, 126-137.")

# ------------------------------------------------------------------------------------------------
print("\n5. How unlikely are the partial windows? Same search on the real column and on shuffled copies")
print("   Search: offsets 0-499 of the stream, a in 0..60 step 0.5, b in 0.5..12 step 0.5, floor and round.")
A = np.arange(0, 60.5, 0.5)
Bv = np.arange(0.5, 12.5, 0.5)
OFFS = 500


def best_match(x):
    n = len(x)
    idx = np.arange(OFFS)[:, None] + np.arange(n)[None, :]
    W = z[idx]                                           # (offsets, n)
    best, where = 0, None
    for b in Bv:
        G = A[:, None, None] + b * W[None]               # (a, offsets, n)
        for rule, f in (("floor", np.floor), ("round", np.rint)):
            m = (f(G) == x[None, None, :]).sum(axis=2)
            k = int(m.max())
            if k > best:
                a_i, o_i = np.unravel_index(m.argmax(), m.shape)
                best, where = k, (rule, float(A[a_i]), float(b), int(o_i))
    return best, where


rng = np.random.RandomState(1)
for label, x in (("Pupil Dilatation S14-S23 (10 cells)", num("table2.csv", "Pupil Dilatation (%)")[13:23]),
                 ("Preop. Deafness S15-S23 (9 cells)", num("table1.csv", "Preop. Deafness Duration (Years)")[14:23])):
    real, where = best_match(x)
    null = [best_match(rng.permutation(x))[0] for _ in range(40)]
    print(f"   {label}: best match on the real values {real} of {len(x)} at {where}; on 40 shuffled copies the best"
          f" was {min(null)}-{max(null)} cells (median {int(np.median(null))}).")

# ------------------------------------------------------------------------------------------------
print("\n6. Columns with no reproduced window: best correlation with any window of the stream")
print("   (Pearson r with 12- and 24-cell windows at every offset of the first 700 draws; the reproduced")
print("   columns reach 0.99 or more, so a column made like them would show here.)")
streams = z[:700]


def best_r(x):
    n = len(x)
    W = np.lib.stride_tricks.sliding_window_view(streams, n)
    Wc = (W - W.mean(1, keepdims=True)) / W.std(1, keepdims=True)
    xc = (x - x.mean()) / x.std()
    r = np.abs(Wc @ xc) / n
    return float(r.max()), int(r.argmax())


cols1 = ("Age (Years)", "Disyllabics %")
cols2 = ("WF", "ICPI", "HF", "Electrode Discrimination (%)")
for fn, names in (("table1.csv", cols1), ("table2.csv", cols2)):
    for name in names:
        x = num(fn, name)
        out = []
        for lab, part in (("S1-S12", x[:12]), ("S13-S24", x[12:]), ("S1-S24", x)):
            r, o = best_r(part)
            out.append(f"{lab} {r:.3f}@{o}")
        print(f"   {name}: " + "; ".join(out))
for name, fn, parts in (("Pupil Dilatation (%)", "table2.csv", ("S1-S12", "S13-S24")),
                        ("Prosthesis Use(Month)", "table1.csv", ("S1-S24",)),
                        ("Volume under TIM Surface", "table2.csv", ("S1-S24",)),
                        ("Preop. Deafness Duration (Years)", "table1.csv", ("S1-S12", "S13-S24"))):
    x = num(fn, name)
    sl = {"S1-S12": x[:12], "S13-S24": x[12:], "S1-S24": x}
    print(f"   (for comparison) {name}: " + "; ".join(f"{p} {best_r(sl[p])[0]:.3f}@{best_r(sl[p])[1]}" for p in parts))
print("   The rngdetect screen of these columns against every indexed generator and seed is saved in screen/.")

# ------------------------------------------------------------------------------------------------
print("\n7. Rounding pattern of a column with no reproduced window")
dis = num("table1.csv", "Disyllabics %")
print(f"   Disyllabics %: {int((dis % 4 == 0).sum())} of {len(dis)} values are multiples of 4 "
      f"(range {dis.min():.0f}-{dis.max():.0f}, {len(set(dis))} distinct values).")
print(f"   Number of Active Electrodes: {set(col('table1.csv', 'Number of Active Electrodes'))} (constant).")

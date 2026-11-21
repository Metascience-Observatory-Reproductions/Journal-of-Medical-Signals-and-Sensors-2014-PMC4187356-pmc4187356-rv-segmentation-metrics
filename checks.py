"""Consistency checks on Table 1 and Table 2 that need no generator, plus a window scan of the
same MATLAB stream for Table 1.  Run:  python checks.py   (needs numpy; replay.py supplies randn)"""

import csv
import math
from pathlib import Path

import numpy as np

from replay import matlab_randn

HERE = Path(__file__).resolve().parent


def table(name):
    rows = list(csv.DictReader(open(HERE / name, newline="")))
    return rows, {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k not in ("Patient number", "Parameter number", "row")}


rows2, t2 = table("PMC4187356-table2-segmentation.csv")
_, summ = table("PMC4187356-table2-summary.csv")
_, t1 = table("PMC4187356-table1-volumes.csv")

print("1. Printed average and standard deviation of Table 2 against its 30 published rows")
for c in ("SI", "JI", "SE", "SP"):
    m, s = t2[c].mean(), t2[c].std(ddof=1)
    pm, ps = summ[c][1], summ[c][0]
    print(f"   {c}: mean {m:.5f} (printed {pm}), sample SD {s:.5f} (printed {ps}); "
          f"match at 4 decimals: {round(m, 4) == round(pm, 4) and round(s, 4) == round(ps, 4)}")
    assert abs(m - pm) < 1e-4 and abs(s - ps) < 1e-4

print("2. Table 2 values outside the possible range of a percentage")
for c in ("SI", "JI", "SE", "SP"):
    bad = [(r["Patient number"], r[c]) for r in rows2 if float(r[c]) > 100]
    print(f"   {c}: {len(bad)} above 100 {bad}")
sd = t2["SE"].std(ddof=1)
print(f"   SE: mean {t2['SE'].mean():.2f}, SD {sd:.2f}; share of a N(92.76, 5.1) above 100 = "
      f"{0.5 * math.erfc((100 - 92.76) / 5.1 / math.sqrt(2)):.3f}, i.e. about {30 * 0.5 * math.erfc((100 - 92.76) / 5.1 / math.sqrt(2)):.1f} of 30")

print("3. SI against JI, patient by patient")
si, ji = t2["SI"] / 100, t2["JI"] / 100
print(f"   JI = SI/(2 - SI) would give mean {100 * np.mean(si / (2 - si)):.2f} for the printed SI; the printed JI mean is {t2['JI'].mean():.2f}")
print(f"   patients with JI above SI: {[int(r['Patient number']) for r, a, b in zip(rows2, si, ji) if b > a]} "
      f"({int((ji > si).sum())} of 30); a Jaccard index of a segmentation cannot exceed its Dice (SI) value")
print("   the printed formulas (27) SI and (28) JI are the same expression, 2*N_Tp/(N_M + N_A)*100%")

print("4. Correlation between columns across the 30 patients (same patients, so related measures would correlate)")
cols = ("SI", "JI", "SE", "SP")
R = np.corrcoef([t2[c] for c in cols])
t_crit = 0.361   # |r| needed for p < 0.05 with n = 30
for i in range(4):
    for j in range(i + 1, 4):
        print(f"   r({cols[i]}, {cols[j]}) = {R[i, j]:+.3f}")
print(f"   largest |r| = {np.abs(R - np.eye(4)).max():.3f} (|r| > {t_crit} is needed for p < 0.05 at n = 30)")

print("5. Table 1: EF against (EDV - ESV)/EDV")
edv, esv, ef, efm = t1["EDV (ml)"], t1["ESV (ml)"], t1["EF (%)"], t1["EF (%) manual"]
calc = 100 * (edv - esv) / edv
for i, (c, p) in enumerate(zip(calc, ef), 1):
    print(f"   parameter {i}: printed EF {p:.3f}, from EDV and ESV {c:.3f}, difference {p - c:+.3f}")
print(f"   within 0.002 in {int((np.abs(calc - ef) < 0.002).sum())} of 10 rows")
d = ef - efm
print(f"   EF minus EF manual: min {d.min():+.3f}, max {d.max():+.3f}; RMS {math.sqrt((d ** 2).mean()):.3f} percentage points "
      f"({math.sqrt((d ** 2).mean()) / 100:.4f} as a fraction); the text reports RMSE <= 0.06 for RV EF")

print("6. Table 1 columns against windows of the same MATLAB stream (a + b*z at the printed precision)")
z = matlab_randn(1100)
found = 0
for name, y, dec in (("EDV (ml)", edv, 1), ("ESV (ml)", esv, 1), ("EF (%)", ef, 3), ("EF (%) manual", efm, 3)):
    best = (9e9, None)
    for s in range(0, len(z) - 10):
        w = z[s:s + 10]
        for yy in (y, y[::-1]):
            b, a = np.polyfit(w, yy, 1)
            r = np.abs(yy - (a + b * w)).max()
            if r < best[0]:
                best = (r, s)
    ok = best[0] < 0.5 * 10 ** -dec
    found += ok
    print(f"   {name}: best least-squares window starts at draw {best[1]}, largest residual {best[0]:.3g} "
          f"(printed step {10 ** -dec}); reproduced: {ok}")
print(f"   {found} of 4 Table 1 columns found in draws 0-1099")

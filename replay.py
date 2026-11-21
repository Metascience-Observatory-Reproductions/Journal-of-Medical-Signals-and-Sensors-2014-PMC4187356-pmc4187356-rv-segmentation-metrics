"""Regenerate Table 2 (SI, JI, SE, SP; patients 1-30) of Ghelich Oghli, Dehlaghi, Zadeh, Fallahi &
Pooyan, "Right Ventricle Functional Parameters Estimation in Arrhythmogenic Right Ventricular
Dysplasia Using a Robust Shape Based Deformable Model", J Med Signals Sens 4(3): 211-222 (2014),
from MATLAB's default random stream (rng('default'), Mersenne Twister seed 5489; randn).

z = randn(1021, 1); the first 902 draws are not printed anywhere in the paper.  Each column of
Table 2 is a consecutive block of 30 draws, a + b*z, printed to 4 decimals.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those).  The
re-implementation reproduces MATLAB's randn to about 1e-14; replay.m uses MATLAB's own randn.

Run:  python replay.py     (needs only numpy; exits non-zero unless every cell reproduces)
Writes compare.csv: Patient number, then <col>_published, <col>_generated, <col>_diff per column.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC4187356-table2-segmentation.csv"
N_DRAWS = 1021

# column -> (0-based first draw, a, b); value = a + b * z[first : first + 30], printed to 4 decimals
BLOCKS = {"SI": (901, 87.01, 2.8), "JI": (931, 83.22, 4.1), "SE": (961, 92.76, 5.1), "SP": (991, 89.14, 3.7)}
DECIMALS = 4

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


def printed(x, dec):
    """Round half away from zero to `dec` decimals (MATLAB's round)."""
    return math.floor(abs(x) * 10 ** dec + 0.5) / 10 ** dec * (1 if x >= 0 else -1)


def sci(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    z = matlab_randn(N_DRAWS)
    rows = list(csv.DictReader(open(DATA, newline="")))
    out, n_ok, n_all, worst = [], 0, 0, 0.0
    for i, r in enumerate(rows):
        rec = {"Patient number": r["Patient number"]}
        for col, (start, a, b) in BLOCKS.items():
            p = float(r[col])
            g = a + b * float(z[start + i])
            ok = abs(printed(g, DECIMALS) - p) < 0.5 * 10 ** -DECIMALS * 1e-6
            n_ok += ok
            n_all += 1
            worst = max(worst, abs(p - g))
            rec[f"{col}_published"] = r[col]
            rec[f"{col}_generated"] = repr(g)
            rec[f"{col}_diff"] = sci(p - g)
        out.append(rec)
    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"4 blocks of 30 draws, stream positions 901-1020 (0-based) of z = randn(1021, 1) after rng('default')")
    print(f"largest |published - generated| = {worst:.2e}")
    print(f"{n_ok} of {n_all} cells reproduced exactly at their printed precision (4 decimals)")
    sys.exit(0 if n_ok == n_all else 1)


if __name__ == "__main__":
    main()

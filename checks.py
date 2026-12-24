"""Consistency checks on sheet "Figure S19" of the Source Data workbook (EPR spectrum of SiO2 NSs).

Numbered observations, printed in order. Needs numpy and scipy; reads figure_S19_source_data.csv,
figure_comparison.csv (written by make_overlays.py) and screen/other_sheets_matlab_seed0_xcorr.csv
(written by scan_other_sheets.py). Run replay.py first only if you want compare.csv; this script
does not need it.
"""

import csv
import math
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares, linprog

from replay import A, CENTRE_INDEX, DBPP, FIRST_DRAW, N_POINTS, S, matlab_randn

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "figure_S19_source_data.csv", encoding="utf-8")))
B_pub = np.array([float(r["Magnetic field"]) for r in rows])
I_pub = np.array([float(r["Intensity"]) for r in rows])
g_pub = np.array([float(r["g value"]) for r in rows])
D_txt = [r["Intensity (column D)"] for r in rows]
z_all = matlab_randn(FIRST_DRAW + N_POINTS + 2)
z = z_all[FIRST_DRAW:FIRST_DRAW + N_POINTS]
B = np.linspace(3460, 3560, N_POINTS)
w = DBPP * math.sqrt(3) / 2
u = (B - B[CENTRE_INDEX]) / w
shape = -u / (1 + u * u) ** 2
n = N_POINTS


def head(k, text):
    print(f"\n{k}. {text}")


# 1 ---------------------------------------------------------------------------------------------
head(1, "Subtracting the scaled draws leaves a smooth curve only at the matched stream positions.")
for off in (-1, 0, 1):
    zz = z_all[FIRST_DRAW + off:FIRST_DRAW + off + n]
    r = I_pub - S * zz
    print(f"   draws {FIRST_DRAW + off}-{FIRST_DRAW + off + n - 1}: median |2nd difference| of "
          f"Intensity - {S:.4f} z = {np.median(np.abs(np.diff(r, 2))):.6f}")
r = I_pub - S * z
print(f"   column B itself: median |2nd difference| = {np.median(np.abs(np.diff(I_pub, 2))):.1f}")

# 2 ---------------------------------------------------------------------------------------------
head(2, "A free least-squares fit (amplitude, centre, width, offset, noise scale) finds the round values.")


def model(p):
    amp, b0, hw, c, s = p
    uu = (B - b0) / hw
    return c - amp * uu / (1 + uu * uu) ** 2 + s * z


fit = least_squares(lambda p: model(p) - I_pub, [30000, 3515, 2, 0, 800], xtol=1e-15, ftol=1e-15, gtol=1e-15)
amp, b0, hw, c, s = fit.x
print(f"   centre      {b0:.7f} G   (grid point B(567) = {B[CENTRE_INDEX]:.7f} G; difference {b0 - B[CENTRE_INDEX]:.1e})")
print(f"   peak-to-peak width 2*hw/sqrt(3) = {2 * hw / math.sqrt(3):.7f} G")
print(f"   offset      {c:.2e}")
print(f"   amplitude   {amp:.4f}   noise scale {s:.6f}")
print(f"   largest |residual| {np.max(np.abs(fit.fun)):.2e}  (printed step 1e-05)")

# 3 ---------------------------------------------------------------------------------------------
head(3, "Rounding: the sheet's 5 decimals come from 6-decimal text rounded half away from zero.")


def q5(x, mode=ROUND_HALF_UP, via6=True):
    d = Decimal("%.6f" % x) if via6 else Decimal(repr(float(x)))
    return float(d.quantize(Decimal("1e-5"), rounding=mode))


print(f"   Magnetic field = linspace(3460, 3560, 1024): rounded directly to 5 decimals "
      f"{sum(q5(x, via6=False) == p for x, p in zip(B, B_pub))} of {n}; "
      f"via 6 decimals {sum(q5(x) == p for x, p in zip(B, B_pub))} of {n}")
gen = A * shape + S * z
print(f"   Intensity (replay constants): via 6 decimals, half away from zero "
      f"{sum(q5(x) == p for x, p in zip(gen, I_pub))} of {n}; second step half to even "
      f"{sum(q5(x, ROUND_HALF_EVEN) == p for x, p in zip(gen, I_pub))} of {n}; directly to 5 decimals "
      f"{sum(q5(x, via6=False) == p for x, p in zip(gen, I_pub))} of {n}")
# which (A, s) reproduce every cell: linear programme over the two constants
M = np.c_[shape, z]
pos = I_pub >= 0
lo6 = np.where(pos, I_pub - 5.5e-6, I_pub - 4.5e-6)    # 6-decimal text, then half away from zero
hi6 = np.where(pos, I_pub + 4.5e-6, I_pub + 5.5e-6)
rng = {}
for i, name in enumerate(("A", "s")):
    for sign in (1, -1):
        cvec = np.zeros(2)
        cvec[i] = sign
        res = linprog(cvec, A_ub=np.r_[M, -M], b_ub=np.r_[hi6, -lo6], bounds=[(None, None)] * 2, method="highs")
        rng[(name, sign)] = res.x[i]
print(f"   constants that reproduce all {n} cells under that rule (centre and width fixed): "
      f"A in [{rng[('A', 1)]:.7f}, {rng[('A', -1)]:.7f}], s in [{rng[('s', 1)]:.10f}, {rng[('s', -1)]:.10f}]")
res = linprog([0, 0, 1], A_ub=np.r_[np.c_[M, -np.ones(n)], np.c_[-M, -np.ones(n)]],
              b_ub=np.r_[I_pub, -I_pub], bounds=[(None, None)] * 3, method="highs")
print(f"   rounding straight to 5 decimals instead: the best (A, s) still misses by {res.x[2]:.3e} "
      f"(> 5e-06), so no pair reproduces every cell")

# 4 ---------------------------------------------------------------------------------------------
head(4, "Column D is column B at 5 significant digits (not at 2 decimals).")
d5 = [Decimal(r["Intensity"]) for r in rows]
sig = [d.quantize(Decimal(1).scaleb(d.adjusted() - 4), rounding=ROUND_HALF_UP) for d in d5]
two = [d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) for d in d5]
print(f"   5 significant digits: {sum(a == Decimal(t) for a, t in zip(sig, D_txt))} of {n}; "
      f"2 decimals: {sum(a == Decimal(t) for a, t in zip(two, D_txt))} of {n}")

# 5 ---------------------------------------------------------------------------------------------
head(5, "Column C ('g value') is a constant divided by the field (g = h*nu / (muB*B)).")
k_lo = np.max((g_pub - 5e-6) * B)
k_hi = np.min((g_pub + 5e-6) * B)
h, muB = 6.62607015e-34, 9.2740100783e-24
print(f"   g * B is constant: every cell fits K in [{k_lo:.5f}, {k_hi:.5f}] G "
      f"(nu = {k_lo * 1e-4 * muB / h / 1e9:.8f}-{k_hi * 1e-4 * muB / h / 1e9:.8f} GHz with CODATA 2018 h, muB)")
print(f"   g at the line centre B(567) = {B[CENTRE_INDEX]:.5f} G: column C {g_pub[CENTRE_INDEX]}; the paper "
      f"states g = 2.003")

# 6 ---------------------------------------------------------------------------------------------
head(6, "Size of the noise relative to the line.")
far = np.abs(B - B[CENTRE_INDEX]) > 20
print(f"   curve peak-to-peak on the grid {np.ptp(A * shape):.1f}; noise scale s = {S:.4f} "
      f"(ratio {S / np.ptp(A * shape):.4f})")
print(f"   SD of column B more than 20 G from the centre ({far.sum()} points): {np.std(I_pub[far], ddof=1):.1f}")

# 7 ---------------------------------------------------------------------------------------------
head(7, "Figure S19 (Supplementary Information p. 37) plots these values (make_overlays.py).")
fc = list(csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")))[0]
print(f"   {fc['panel']}: axis {fc['axis_range_G']} G holds {fc['file_points_in_range']} of {n} file points; "
      f"{fc['file_points_on_trace']} lie on the published trace (within {fc['tolerance_px']} px vertically, "
      f"about {fc['tolerance_intensity_units']} intensity units)")
print(f"   control: same curve with the noise draws shifted one position earlier / later: "
      f"{fc['control_draws_minus1_on_trace']} / {fc['control_draws_plus1_on_trace']} on the trace")
print("   the panel has no y-axis ticks; its vertical scale is one fitted factor "
      f"({fc['px_per_intensity_unit']} px per unit)")

# 8 ---------------------------------------------------------------------------------------------
head(8, "No other sheet holds MATLAB rng(0) randn draws 0-15,999 (scan_other_sheets.py).")
sc = list(csv.DictReader(open(HERE / "screen" / "other_sheets_matlab_seed0_xcorr.csv", encoding="utf-8")))
other = [r for r in sc if r["sheet"] != "Figure S19"]
top = max(other, key=lambda r: abs(float(r["best_correlation"])))
s19 = [r for r in sc if r["sheet"] == "Figure S19" and r["column"] in ("B", "D")]
print(f"   {len(sc)} numeric runs (>= 30 values) in {len({r['sheet'] for r in sc})} sheets")
for r in s19:
    print(f"   Figure S19 column {r['column']}: correlation {r['best_correlation']} at draw {r['best_offset_of_second_differences']}")
print(f"   largest elsewhere: {top['sheet']} column {top['column']} (n = {top['n']}): {top['best_correlation']}")

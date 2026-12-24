"""Regenerate the EPR spectrum in sheet "Figure S19" of the Source Data workbook
(41467_2026_78129_MOESM5_ESM.xlsx) of Yuan et al., "Stress homogenization enabled by a layered
composite electrolyte for high-performance all-solid-state lithium metal batteries",
Nature Communications 17: 11256 (2026), https://doi.org/10.1038/s41467-026-78129-0.

Recipe (MATLAB's default random stream, rng(0) = Mersenne Twister seeded with 5489, randn):
    B  = linspace(3460, 3560, 1024)                      magnetic field, G
    B0 = B[566]  (MATLAB B(567))                         line centre, 3515.32747 G
    w  = 2.2252 * sqrt(3) / 2                            peak-to-peak width 2.2252 G
    u  = (B - B0) / w
    I  = -A * u / (1 + u^2)^2 + s * z[11276:12300]       derivative Lorentzian plus scaled randn
with A = 38647.318082 and s = 812.0703873692 (found by search; see README).
Each value is written with 6 decimals ('%.6f') and then rounded half away from zero to the
5 decimals of the sheet (columns A and B). Column D holds the same intensity at 5 significant
digits. Every cell is compared as printed.

MATLAB's randn is re-implemented below on the raw 32-bit outputs of the Mersenne Twister
(NumPy's legacy RandomState with seed 5489 supplies those). replay.m runs the same recipe in
MATLAB or GNU Octave.

Run:  python replay.py   (needs only numpy; exits non-zero unless every cell reproduces)
Writes compare.csv.
"""

import csv
import math
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "figure_S19_source_data.csv"

FIRST_DRAW = 11276          # 0-based stream position of the first draw used (MATLAB z(11277))
N_POINTS = 1024
CENTRE_INDEX = 566          # 0-based; MATLAB B(567)
DBPP = 2.2252               # peak-to-peak width, G
A = 38647.318082            # amplitude (found by search)
S = 812.0703873692          # noise scale (found by search)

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
    """n draws of MATLAB's randn after rng(0) / rng('default') (Mersenne Twister seed 5489).
    Per draw: two 32-bit words a, b; layer = (b >> 24) + 1 mod 256; mantissa =
    ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits, signed); accepted when below the layer's
    bound, else a wedge test with one 53-bit uniform (two words) or, in the base layer, the
    tail algorithm (two uniforms per try)."""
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


def generate():
    """Field and intensity before any rounding (float64), as the recipe computes them."""
    z = matlab_randn(FIRST_DRAW + N_POINTS)[FIRST_DRAW:]
    field = np.linspace(3460, 3560, N_POINTS)
    w = DBPP * math.sqrt(3) / 2
    u = (field - field[CENTRE_INDEX]) / w
    intensity = -A * u / (1 + u * u) ** 2 + S * z
    return field, intensity


def as_printed_5dp(x):
    """'%.6f' text, then rounded half away from zero to 5 decimals."""
    return Decimal("%.6f" % x).quantize(Decimal("1e-5"), rounding=ROUND_HALF_UP)


def five_significant(d):
    """Decimal d to 5 significant digits, half away from zero."""
    return d.quantize(Decimal(1).scaleb(d.adjusted() - 4), rounding=ROUND_HALF_UP)


def diff_text(p, g):
    d = p - g
    return "0" if d == 0 else f"{d:.2e}"


def main():
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    field, intensity = generate()
    out = []
    ok = {"Magnetic field": 0, "Intensity": 0, "Intensity (column D)": 0}
    worst_b = 0.0
    for i, r in enumerate(rows):
        f5 = as_printed_5dp(field[i])
        i5 = as_printed_5dp(intensity[i])
        d5 = five_significant(i5)
        pub_f = Decimal(r["Magnetic field"])
        pub_i = Decimal(r["Intensity"])
        pub_d = Decimal(r["Intensity (column D)"])
        ok["Magnetic field"] += pub_f == f5
        ok["Intensity"] += pub_i == i5
        ok["Intensity (column D)"] += pub_d == d5
        worst_b = max(worst_b, abs(float(pub_i) - intensity[i]))
        out.append({
            "point": r["point"], "sheet_row_AB": r["A_row"], "sheet_row_CD": r["C_row"],
            "Magnetic field_published": r["Magnetic field"],
            "Magnetic field_generated": repr(float(field[i])),
            "Magnetic field_diff": diff_text(float(pub_f), float(field[i])),
            "Intensity_published": r["Intensity"],
            "Intensity_generated": repr(float(intensity[i])),
            "Intensity_diff": diff_text(float(pub_i), float(intensity[i])),
            "Intensity (column D)_published": r["Intensity (column D)"],
            "Intensity (column D)_generated": repr(float(intensity[i])),
            "Intensity (column D)_diff": diff_text(float(pub_d), float(intensity[i])),
        })
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, list(out[0]))
        wr.writeheader()
        wr.writerows(out)
    n = len(rows)
    print(f"MATLAB rng(0); randn draws {FIRST_DRAW}-{FIRST_DRAW + N_POINTS - 1} (0-based), "
          f"one per field point")
    print(f"Intensity = -{A} u/(1+u^2)^2 + {S} z,  u = (B - B(567)) / ({DBPP}*sqrt(3)/2)")
    print(f"Magnetic field (column A, linspace(3460, 3560, 1024)): {ok['Magnetic field']} of {n} reproduced")
    print(f"Intensity (column B, 5 decimals): {ok['Intensity']} of {n} reproduced")
    print(f"Intensity (column D, 5 significant digits): {ok['Intensity (column D)']} of {n} reproduced")
    print(f"largest |published - generated| in column B: {worst_b:.2e} (printed step 1e-05)")
    total, n_all = sum(ok.values()), 3 * n
    print(f"{total} of {n_all} cells reproduced (columns A, B and D of sheet Figure S19).")
    sys.exit(0 if total == n_all else 1)


if __name__ == "__main__":
    main()

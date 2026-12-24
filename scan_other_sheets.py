"""Look for the same MATLAB randn stream (rng(0), draws 0-15,999) in every numeric column of every
sheet of the Source Data workbook, including columns that also hold a smooth signal.

For each contiguous run of at least 30 numbers in a column, the second differences of the run
(which remove a slowly varying curve) are correlated with the second differences of the stream at
every offset. A column built as curve + s * randn, like sheet "Figure S19", gives a correlation
near 1 at its offset; unrelated data give the largest of 16,000 chance correlations, which is
larger for short runs.

Reads sources/41467_2026_78129_MOESM5_ESM.xlsx (not committed; download link in README).
Writes screen/other_sheets_matlab_seed0_xcorr.csv (one row per run, best offset and correlation).
Needs numpy and openpyxl.
"""

import csv
from pathlib import Path

import numpy as np
import openpyxl
from numpy.lib.stride_tricks import sliding_window_view

from replay import matlab_randn

HERE = Path(__file__).resolve().parent
WORKBOOK = HERE / "sources" / "41467_2026_78129_MOESM5_ESM.xlsx"
OUT = HERE / "screen" / "other_sheets_matlab_seed0_xcorr.csv"
N_STREAM = 16000
MIN_RUN = 30


def col_letter(j):
    s = ""
    j += 1
    while j:
        j, r = divmod(j - 1, 26)
        s = chr(65 + r) + s
    return s


def main():
    dz = np.diff(matlab_randn(N_STREAM), 2)
    wb = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    out = []
    for name in wb.sheetnames:
        rows = list(wb[name].iter_rows(values_only=True))
        ncol = max(len(r) for r in rows)
        for j in range(ncol):
            run, start = [], None
            for i, r in enumerate(rows + [()]):
                v = r[j] if j < len(r) else None
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if not run:
                        start = i + 1
                    run.append(float(v))
                    continue
                if len(run) >= MIN_RUN:
                    a = np.diff(np.array(run), 2)
                    n = len(a)
                    if np.std(a) > 0 and n <= len(dz):
                        win = sliding_window_view(dz, n)
                        an = (a - a.mean()) / a.std()
                        c = (win @ an) / n / win.std(axis=1)
                        k = int(np.argmax(np.abs(c)))
                        out.append([name, col_letter(j), start, start + len(run) - 1, len(run), k,
                                    f"{c[k]:.3f}"])
                run = []
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sheet", "column", "first_row", "last_row", "n", "best_offset_of_second_differences",
                    "best_correlation"])
        w.writerows(out)
    strong = [r for r in out if abs(float(r[6])) > 0.9]
    print(f"{len(out)} runs of >= {MIN_RUN} numbers in {len(wb.sheetnames)} sheets; "
          f"{len(strong)} with |correlation| > 0.9:")
    for r in strong:
        print("  ", r)


if __name__ == "__main__":
    main()

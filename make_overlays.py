"""Compare the source-data EPR spectrum (sheet "Figure S19") with Figure S19 as published in the
Supplementary Information PDF (sources/41467_2026_78129_MOESM1_ESM.pdf, page 37; a raster image).

The article is CC BY-NC-ND 4.0, so the published panel is not redistributed here:
  - sources/overlays_local/figure_S19_overlay.png (not committed): the published panel, and the
    same panel with the file's values drawn on top;
  - overlays/figure_S19_replot.png (committed): the file's values and the trace measured from the
    published panel (figure_S19_trace.csv), redrawn on the panel's axis range; no published pixels.

Calibration
  x: the labelled ticks 3500 G and 3530 G sit at pixel columns 52 and 679 of the 708 x 592 image
     (the frame's left and right edges; the five ticks between them are at 156-157, 261,
     365-366, 470, 574-575, i.e. every 104.5 px).
  y: the panel has no tick labels ("Intensity (arb.unit)"). Zero is taken at the blue horizontal
     line (pixel rows 252-255, centre 253.5). The vertical scale is ONE factor, pixels per
     intensity unit, fitted by least squares between the file's values and the measured trace.
     So the comparison tests the shape and the point-by-point noise, not the vertical scale.

Agreement: a file value agrees when its pixel row lies within TOL_PX of the vertical extent of
the black trace in the two pixel columns that bracket its field value (a line plot passes
through each of its vertices). As a control, the same count is made after
replacing the noise draws by the neighbouring draws of the same stream (one position earlier
and one later), keeping the curve.

Writes figure_S19_trace.csv, figure_comparison.csv and the two images.
Needs: numpy, matplotlib, pymupdf (fitz). Run after replay.py (reads compare.csv).
"""

import csv
import math
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from replay import A, CENTRE_INDEX, DBPP, FIRST_DRAW, N_POINTS, S, matlab_randn  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
SI_PDF = HERE / "sources" / "41467_2026_78129_MOESM1_ESM.pdf"
PAGE = 37                  # 1-based page of Figure S19 in the Supplementary Information
X_TICK_LO, X_TICK_LO_PX = 3500.0, 52.0     # labelled tick "3500" (left frame edge)
X_TICK_HI, X_TICK_HI_PX = 3530.0, 679.0    # labelled tick "3530" (right frame edge)
ZERO_ROW = 253.5           # centre of the blue horizontal line (rows 252-255)
TOL_PX = 1.0
LOCAL = HERE / "sources" / "overlays_local"
OUT = HERE / "overlays"


def load_panel():
    doc = fitz.open(SI_PDF)
    xref = doc[PAGE - 1].get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
    return img


def col_of(field):
    return X_TICK_LO_PX + (field - X_TICK_LO) * (X_TICK_HI_PX - X_TICK_LO_PX) / (X_TICK_HI - X_TICK_LO)


def main():
    img = load_panel()
    rgb = img.astype(int)
    black = (rgb.sum(axis=2) < 250) & (np.abs(rgb[:, :, 2] - rgb[:, :, 0]) < 60)
    black[:, : int(X_TICK_LO_PX) + 2] = False        # frame and ticks
    black[:, int(X_TICK_HI_PX) - 1:] = False
    black[:8, :] = False                              # top frame and its minor ticks
    black[495:, :] = False                            # bottom frame, ticks and labels
    black[178:211, 415:547] = False                   # the "g: 2.003" label (rows 180-208)
    for r in range(208, 238):                         # the arrow's shaft, about col = 626 - row
        black[r, max(0, 626 - r - 4):626 - r + 5] = False
    black[236:251, 380:394] = False                   # the arrow head

    rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    field = np.array([float(r["Magnetic field_published"]) for r in rows])
    inten = np.array([float(r["Intensity_published"]) for r in rows])
    inside = (field >= X_TICK_LO) & (field <= X_TICK_HI)
    idx = np.nonzero(inside)[0]

    # measured trace: median row of the black pixels in each image column
    trace = []
    for c in range(int(X_TICK_LO_PX) + 2, int(X_TICK_HI_PX) - 1):
        r = np.nonzero(black[:, c])[0]
        if len(r):
            trace.append((c, X_TICK_LO + (c - X_TICK_LO_PX) * (X_TICK_HI - X_TICK_LO) / (X_TICK_HI_PX - X_TICK_LO_PX),
                          float(np.median(r))))
    trace = np.array(trace)
    # one vertical scale: least squares between the file's values and the trace row at their column
    tr_at = np.interp(col_of(field[idx]), trace[:, 0], trace[:, 2])
    k = float(np.sum((ZERO_ROW - tr_at) * inten[idx]) / np.sum(inten[idx] ** 2))   # px per unit

    def n_agree(values):
        """points whose row lies within TOL_PX of the black trace's vertical extent in the two
        pixel columns that bracket the point (a line plot passes through each of its vertices)"""
        n = 0
        for c, r in zip(col_of(field[idx]), ZERO_ROW - k * values):
            rs = np.concatenate([np.nonzero(black[:, cc])[0] for cc in (math.floor(c), math.ceil(c))])
            if len(rs) and rs.min() - TOL_PX <= r <= rs.max() + TOL_PX:
                n += 1
        return n

    n_file = n_agree(inten[idx])
    # control: same curve, noise draws shifted by one stream position either way
    z = matlab_randn(FIRST_DRAW + N_POINTS + 1)
    grid = np.linspace(3460, 3560, N_POINTS)
    w = DBPP * math.sqrt(3) / 2
    u = (grid - grid[CENTRE_INDEX]) / w
    curve = -A * u / (1 + u * u) ** 2
    ctrl = {}
    for shift in (-1, 1):
        alt = curve + S * z[FIRST_DRAW + shift: FIRST_DRAW + shift + N_POINTS]
        ctrl[shift] = n_agree(alt[idx])

    with open(HERE / "figure_S19_trace.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["pixel_column", "field_G", "pixel_row_median", "intensity_units"])
        for c, x, r in trace:
            wr.writerow([int(c), f"{x:.4f}", f"{r:.1f}", f"{(ZERO_ROW - r) / k:.1f}"])
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["panel", "axis_range_G", "file_points_in_range", "reproduced_cells_in_range",
                     "file_points_on_trace", "tolerance_px", "tolerance_intensity_units", "control_draws_minus1_on_trace",
                     "control_draws_plus1_on_trace", "px_per_intensity_unit", "trace_columns"])
        wr.writerow(["Figure S19", "3500-3530", len(idx), len(idx), n_file, TOL_PX,
                     f"{TOL_PX / k:.0f}", ctrl[-1], ctrl[1], f"{k:.6g}", len(trace)])
    print(f"Figure S19: {len(idx)} file points in 3500-3530 G; {n_file} lie within {TOL_PX:.0f} px of the published trace")
    print(f"  control, noise draws shifted -1 / +1: {ctrl[-1]} / {ctrl[1]} within {TOL_PX:.0f} px")
    print(f"  vertical scale {k:.6g} px per intensity unit (one fitted factor; the panel has no y ticks)")

    title = (f"Fig. S19: {n_file} of {len(idx)} source-data points (3500-3530 G) lie on the published "
             f"trace (\u00b1{TOL_PX:.0f} px)")
    # local overlay with the published panel (not committed: CC BY-NC-ND)
    LOCAL.mkdir(parents=True, exist_ok=True)
    h, wd = img.shape[:2]
    fig, ax = plt.subplots(1, 2, figsize=(2 * wd / 100, h / 100 + 0.6), dpi=100)
    ax[0].imshow(img)
    ax[0].set_title("Figure S19 as published", fontsize=9)
    ax[1].imshow(img, alpha=0.45)
    ax[1].plot(col_of(field[idx]), ZERO_ROW - k * inten[idx], "-", color="red", lw=0.7,
               label="Source Data 'Figure S19', all values reproduced by replay.py")
    ax[1].legend(loc="upper right", fontsize=7)
    ax[1].set_title(title, fontsize=8)
    for a_ in ax:
        a_.set_xlim(0, wd)
        a_.set_ylim(h, 0)
        a_.axis("off")
    fig.tight_layout()
    fig.savefig(LOCAL / "figure_S19_overlay.png", dpi=100)
    plt.close(fig)

    # committed replot: file values and the measured trace, no published pixels
    OUT.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=120)
    ax.plot(trace[:, 1], (ZERO_ROW - trace[:, 2]) / k, color="0.55", lw=2.2,
            label="trace measured from the published panel (figure_S19_trace.csv)")
    ax.plot(field[idx], inten[idx], color="red", lw=0.8,
            label="Source Data 'Figure S19' (reproduced by replay.py)")
    ax.axhline(0, color="blue", lw=0.6)
    ax.set_xlim(3500, 3530)
    ax.set_xlabel("Magnetic field (Gauss)")
    ax.set_ylabel("Intensity (source-data units)")
    ax.set_title(f"Fig. S19 replotted from the Source Data workbook: {n_file} of {len(idx)} points "
                 f"on the published trace (\u00b1{TOL_PX:.0f} px)", fontsize=8.5)
    ax.legend(loc="upper right", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(OUT / "figure_S19_replot.png")
    plt.close(fig)


if __name__ == "__main__":
    main()

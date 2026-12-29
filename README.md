# Reproducing data in "Stress homogenization enabled by a layered composite electrolyte for high-performance all-solid-state lithium metal batteries" with a random number generator

**Summary**

- The EPR spectrum of the SiO2 nanosheets in the Source Data workbook (sheet `Figure S19`, 1,024 points) is reproduced exactly: all 1,024 intensities (column B), the same intensities at 5 significant digits (column D) and the 1,024 field values (column A), 3,072 of 3,072 cells.
- Recipe: a first-derivative Lorentzian line (centre at grid point 567 = 3515.32747 G, peak-to-peak width 2.2252 G) plus 812.07 × MATLAB `randn` after `rng(0)`, draws 11,277–12,300, one per field point in order.
- The paper presents the spectrum as a measurement: "the EPR was conducted on Bruker EMX Plus for the characterization of oxygen vacancies on SiO2 NSs" (Methods). It does not say the spectrum was simulated.
- Figure S19 of the Supplementary Information plots these values: 304 of the 307 file points in its 3500–3530 G window lie on the published trace, noise included.
- The spectrum was added during peer review, in reply to a reviewer who asked for further evidence of oxygen vacancies.

## Paper

Qunyao Yuan, Zhe-Tao Sun, Gang Wang, Ce Zhang, Junyu Hou, Changsheng Song, Wu Sun, Yuanfan Gu, Tianke Zhu, Zhaoyu Wen, Xingyu Lei, Yun Song, Yongji Gong, Dalin Sun, Shou-Hang Bo, Xinyong Tao, Jie Zhao. "Stress homogenization enabled by a layered composite electrolyte for high-performance all-solid-state lithium metal batteries". *Nature Communications* 17, 11256 (2026). <https://doi.org/10.1038/s41467-026-78129-0> · [Europe PMC](https://europepmc.org/article/PMC/PMC13720145)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the Source Data workbook `41467_2026_78129_MOESM5_ESM.xlsx` from the article page at [doi.org/10.1038/s41467-026-78129-0](https://doi.org/10.1038/s41467-026-78129-0) (Source data), or from the PMC Open Access copy: <https://pmc-oa-opendata.s3.amazonaws.com/PMC13720145.1/41467_2026_78129_MOESM5_ESM.xlsx>. Open sheet `Figure S19`. The values are column A (`Magnetic field`, A3:A1026), column B (`Intensity`, B3:B1026) and column D (`Intensity`, D4:D1027, one row lower, next to the `g value` column C). `figure_S19_source_data.csv` in this repository transcribes all four columns, one row per point with its sheet rows, so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13720145-10.1038--s41467-026-78129-0-silica-epr-spectrum.git
   cd Nature-Communications-2026-PMC13720145-10.1038--s41467-026-78129-0-silica-epr-spectrum
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   `replay.py` needs only NumPy. It rebuilds MATLAB's `randn` (the ziggurat on the Mersenne Twister seeded with 5489, which is what `rng(0)` selects) from the 32-bit words of NumPy's `RandomState(5489)`. `replay.m` runs in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   MATLAB rng(0); randn draws 11276-12299 (0-based), one per field point
   Intensity = -38647.318082 u/(1+u^2)^2 + 812.0703873692 z,  u = (B - B(567)) / (2.2252*sqrt(3)/2)
   Magnetic field (column A, linspace(3460, 3560, 1024)): 1024 of 1024 reproduced
   Intensity (column B, 5 decimals): 1024 of 1024 reproduced
   Intensity (column D, 5 significant digits): 1024 of 1024 reproduced
   largest |published - generated| in column B: 5.49e-06 (printed step 1e-05)
   3072 of 3072 cells reproduced (columns A, B and D of sheet Figure S19).
   ```
   A successful run ends with `3072 of 3072 cells reproduced` and exit status 0. It writes `compare.csv`: the published value, the generated value before rounding and their difference for every cell.
5. **Check it by hand, without this repository's code.** In MATLAB:
   ```matlab
   rng(0);
   z = randn(1, 12300);
   B = linspace(3460, 3560, 1024);
   u = (B - B(567)) / (2.2252 * sqrt(3) / 2);
   I = -38647.318082 * u ./ (1 + u.^2).^2 + 812.0703873692 * z(11277:12300);
   fprintf('%.6f\n', I(1:5))
   ```
   prints
   ```
   -216.319822
   -745.682694
   120.069272
   791.920177
   -1362.579338
   ```
   Rounded to 5 decimals these are the first five intensities of sheet `Figure S19`: B3 = -216.31982, B4 = -745.68269, B5 = 120.06927, B6 = 791.92018, B7 = -1362.57934. The printed output was computed from draws exported from MATLAB itself (`rngdetect_replay_kit/matlab_matlab_normal_seed0_11276-11472.txt`), not from a MATLAB session on this machine. GNU Octave's `randn` is a different algorithm, so in Octave use step 6.
6. **The other languages.** `octave --no-gui --quiet replay.m` (or `replay` in MATLAB) ends with `3072 of 3072 cells reproduced (columns A, B and D of sheet Figure S19).`

## Dataset

Sheet `Figure S19` holds one spectrum: `Magnetic field` and `Intensity` (columns A–B, 1,024 rows), then `g value` and `Intensity` again (columns C–D). The Supplementary Information caption is "Figure S19. Electron Paramagnetic Resonance (EPR) curve of SiO2 NSs." (Supplementary Information, p. 37). What the article says about it:

- Results (Design and characterization of layered SPE): "The amorphous properties of 2D SiO2 NSs are further characterized with X-ray diffraction (XRD), Raman spectroscopy, and electron paramagnetic resonance (EPR), as detailed in Figs. S17–19." and "As the indicator of free electrons and oxygen defect sites, the EPR signal at g = 2.003 further confirms the abundant Ovs anchored on the amorphous 2D SiO2 NSs".
- Methods (Characterization): "the EPR was conducted on Bruker EMX Plus for the characterization of oxygen vacancies on SiO2 NSs."
- Data availability: "Source data are provided with this paper."

The paper's simulations (finite element, phase-field and DFT) concern stress, Li deposition and adsorption; none is described for the EPR spectrum.

## Finding

The complete program, in MATLAB (the stream is MATLAB's default):

```matlab
% EPR spectrum in sheet "Figure S19": a first-derivative Lorentzian line plus scaled randn noise
rng(0);                                  % MATLAB's default stream (Mersenne Twister, seed 5489)
earlier = randn(11276, 1);               % draws 1-11276: used before this spectrum (use not identified)

B = linspace(3460, 3560, 1024)';         % magnetic field (G)
B0 = B(567);                             % line centre: grid point 567 = 3515.32747 G
dBpp = 2.2252;                           % peak-to-peak width (G)
w = dBpp * sqrt(3) / 2;                  % half width at half maximum of the Lorentzian
A = 38647.318082;                        % amplitude (found by search, not round)
s = 812.0703873692;                      % noise scale (found by search, not round)

u = (B - B0) / w;
signal = -A * u ./ (1 + u.^2).^2;        % first derivative of a Lorentzian absorption line
noise = s * randn(1024, 1);              % draws 11277-12300, one per field point, in field order
I = signal + noise;                      % intensity before rounding

% Columns A and B: each value written with 6 decimals, then rounded half away from zero to 5.
% Column D: column B rounded to 5 significant digits.
colA = zeros(1024, 1);
colB = zeros(1024, 1);
colD = zeros(1024, 1);
for j = 1:1024
  n6 = round(str2double(sprintf('%.6f', B(j))) * 1e6);
  colA(j) = sign(n6) * floor((abs(n6) + 5) / 10) / 1e5;
  n6 = round(str2double(sprintf('%.6f', I(j))) * 1e6);
  colB(j) = sign(n6) * floor((abs(n6) + 5) / 10) / 1e5;
  e = floor(log10(abs(colB(j)))) - 4;
  colD(j) = sign(colB(j)) * floor(abs(colB(j)) / 10^e + 0.5) * 10^e;
end
```

- **Field.** Column A is `linspace(3460, 3560, 1024)` as printed (1,024 of 1,024).
- **Line.** A derivative Lorentzian centred exactly on grid point 567 (3515.32747 G) with a peak-to-peak width of exactly 2.2252 G. A free five-parameter fit (amplitude, centre, width, offset, noise scale) recovers both to within 1e-7, and an offset of 7e-8 (`checks.py`, 2).
- **Noise.** 812.0703873692 × `randn`, draws 11,277–12,300 after `rng(0)`, one per field point in field order. Subtracting it leaves a curve whose second differences have a median of 0.003; with the draws shifted by one position either way the median is about 2,300 (`checks.py`, 1).
- **Constants.** The amplitude and noise scale are not round. Every pair with A in [38647.3180805, 38647.3180838] and s in [812.0703873630, 812.0703873756] reproduces all 1,024 cells; the program uses one such pair (`checks.py`, 3).
- **Rounding.** The cells are 6-decimal text rounded half away from zero to 5 decimals. Rounding `linspace` straight to 5 decimals matches 973 of 1,024 field cells, the two-step rule 1,024. For the intensities no (A, s) reproduces every cell with direct rounding (`checks.py`, 3).
- **Column D** is column B at 5 significant digits (1,024 of 1,024; at 2 decimals 677).
- The paper does not say the spectrum was simulated.

Running and checking it: see "How to reproduce".

## Published vs generated values

Generated values are shown as the sheet prints them; `compare.csv` has every point, unrounded. Built with `python readme_table.py`.

<table>
<tr><th rowspan=2>point</th><th rowspan=2>rows (A/B, D)</th><th colspan=2>Magnetic field (A)</th><th colspan=2>Intensity (B)</th><th colspan=2>Intensity (D)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>3, 4</td><td>3460</td><td>3460</td><td>-216.31982</td><td>-216.31982</td><td>-216.32</td><td>-216.32</td></tr>
<tr><td>2</td><td>4, 5</td><td>3460.09775</td><td>3460.09775</td><td>-745.68269</td><td>-745.68269</td><td>-745.68</td><td>-745.68</td></tr>
<tr><td>3</td><td>5, 6</td><td>3460.1955</td><td>3460.1955</td><td>120.06927</td><td>120.06927</td><td>120.07</td><td>120.07</td></tr>
<tr><td>4</td><td>6, 7</td><td>3460.29326</td><td>3460.29326</td><td>791.92018</td><td>791.92018</td><td>791.92</td><td>791.92</td></tr>
<tr><td>5</td><td>7, 8</td><td>3460.39101</td><td>3460.39101</td><td>-1362.57934</td><td>-1362.57934</td><td>-1362.6</td><td>-1362.6</td></tr>
<tr><td colspan=8 align="center">&#8942;</td></tr>
<tr><td>565</td><td>567, 568</td><td>3515.13197</td><td>3515.13197</td><td>4246.37579</td><td>4246.37579</td><td>4246.4</td><td>4246.4</td></tr>
<tr><td>566</td><td>568, 569</td><td>3515.22972</td><td>3515.22972</td><td>876.53162</td><td>876.53162</td><td>876.53</td><td>876.53</td></tr>
<tr><td>567</td><td>569, 570</td><td>3515.32747</td><td>3515.32747</td><td>-35.86918</td><td>-35.86918</td><td>-35.869</td><td>-35.869</td></tr>
<tr><td>568</td><td>570, 571</td><td>3515.42522</td><td>3515.42522</td><td>-968.6796</td><td>-968.6796</td><td>-968.68</td><td>-968.68</td></tr>
<tr><td>569</td><td>571, 572</td><td>3515.52297</td><td>3515.52297</td><td>-3916.47219</td><td>-3916.47219</td><td>-3916.5</td><td>-3916.5</td></tr>
<tr><td colspan=8 align="center">&#8942;</td></tr>
<tr><td>1020</td><td>1022, 1023</td><td>3559.60899</td><td>3559.60899</td><td>-771.69289</td><td>-771.69289</td><td>-771.69</td><td>-771.69</td></tr>
<tr><td>1021</td><td>1023, 1024</td><td>3559.70675</td><td>3559.70675</td><td>225.1969</td><td>225.1969</td><td>225.2</td><td>225.2</td></tr>
<tr><td>1022</td><td>1024, 1025</td><td>3559.8045</td><td>3559.8045</td><td>187.17148</td><td>187.17148</td><td>187.17</td><td>187.17</td></tr>
<tr><td>1023</td><td>1025, 1026</td><td>3559.90225</td><td>3559.90225</td><td>-374.07067</td><td>-374.07067</td><td>-374.07</td><td>-374.07</td></tr>
<tr><td>1024</td><td>1026, 1027</td><td>3560</td><td>3560</td><td>-295.09651</td><td>-295.09651</td><td>-295.1</td><td>-295.1</td></tr>
</table>

## Figure S19 compared with the source data

`make_overlays.py` reads Figure S19 from the Supplementary Information PDF (p. 37, a raster image) and compares it with the sheet (`figure_comparison.csv`).

| panel | axis range | file points in range | on the published trace | tolerance | control: draws shifted −1 / +1 |
|---|---|---|---|---|---|
| Fig. S19 | 3500–3530 G | 307 of 1,024 (all reproduced) | 304 | ±1 px (about 80 intensity units) | 124 / 135 |

- The panel plots the file's values. Its field axis is calibrated from the labelled ticks 3500 and 3530 G. Its intensity axis has no tick labels ("Intensity (arb.unit)"), so zero is the panel's blue line and the vertical scale is one factor fitted over all points. The test is therefore of the shape and of the point-by-point noise, not of the scale.
- 304 of the 307 points lie on the black trace. Two miss the band by 0.2 and 0.8 px; the last, at 3529.99 G, sits under the right frame.
- With the same line and the noise taken from the neighbouring draws of the stream, only 124 and 135 points lie on the trace, so the published noise is that of draws 11,277–12,300.
- The file covers 3460–3560 G; the panel shows 3500–3530 G.

## Figure overlays

The article is CC BY-NC-ND 4.0, so the published panel is not reproduced here; the overlay on the published image is kept locally. The image below redraws the panel: grey is the trace measured from the published panel (`figure_S19_trace.csv`), red the Source Data values that `replay.py` reproduces, on the panel's 3500–3530 G axis.

![Fig. S19: published, and with the Source Data values drawn on top](overlays/figure_S19_replot.png)

Fig. S19 of Yuan et al. 2026 (CC BY-NC-ND 4.0), trace measured from the panel and redrawn with the Source Data values.

## Supporting observations

From `python checks.py` (and `make_overlays.py`, `scan_other_sheets.py` for 7 and 8):

1. Intensity minus 812.0704 × draws 11,277–12,300 has a median second difference of 0.003; with the draws shifted one position either way, about 2,297 and 2,299 (column B alone: 1,311).
2. A free least-squares fit puts the line centre at 3515.3274682 G, which is field grid point 567, and the peak-to-peak width at 2.2252000 G; the largest residual is 5.33e-06 against a printed step of 1e-05.
3. Rounding rule: field 973 of 1,024 cells by direct rounding and 1,024 via 6 decimals; intensities 1,024 with half-away-from-zero second rounding, 988 with half-to-even, 985 with direct rounding.
4. Column D equals column B at 5 significant digits in 1,024 of 1,024 rows.
5. Column C (`g value`) equals K / field for one constant K in [7040.71417, 7040.71429] G, i.e. a microwave frequency of 9.854356 GHz (CODATA 2018 constants). At the line centre column C gives 2.00286; the paper states "g = 2.003".
6. The noise scale (812.07) is 3.24% of the line's peak-to-peak height on the grid (25,080.5). More than 20 G from the centre (615 points), column B has an SD of 800.1.
7. Figure S19: 304 of 307 file points on the published trace; 124 and 135 with neighbouring draws.
8. In the workbook's 250 numeric runs of 30 or more values (17 sheets), only `Figure S19` columns B and D correlate with MATLAB `rng(0)` draws 0–15,999 after removing smooth trends (1.000 at draw 11,276). The largest correlation elsewhere is 0.644 (`Figure S9c` column A, n = 50).

**Peer review.** The journal's Peer Review File (`41467_2026_78129_MOESM4_ESM.pdf`, linked from the [article page](https://www.nature.com/articles/s41467-026-78129-0)) shows the spectrum arriving in revision. In the first round, Reviewer #3 asked: "Apart from the HRTEM results confirming the amorphous nature of SiO2 nanosheets, is there any other evidence to further support the existence of oxygen vacancies?" The authors replied: "To further confirm the amorphous nature of the prepared SiO2 NSs and the presence of oxygen vacancies, XRD, Raman spectroscopy, and Electron Paramagnetic Resonance (EPR) characterizations were conducted." They showed the spectrum as Figure R32c (and as Figure R23c in their reply to Reviewer #2). No later reviewer comment mentions the EPR data.

## Not explained

- **The 11,276 earlier draws.** Draws 1–11,276 of the stream are used by no value found in this workbook (`checks.py`, 8). They may have gone to other spectra or to values outside the Source Data.
- **The amplitude and noise scale.** 38647.318082 and 812.0703873692 are not round, and this reproduction did not find where they come from (the noise scale is 3.24% of the line's peak-to-peak height on the grid). They may come from a normalisation or scaling step not reconstructed here.
- **Column C.** The `g value` column follows g = K / B with K = 7040.7142 G (about 9.854356 GHz). Where that frequency comes from is not explained; it is not random.

## Open checks

- Figure R32c and R23c of the Peer Review File were compared with Figure S19 by eye only (same trace shape); they were not compared point by point.
- No preprint or thesis version of the paper was searched for.
- Other generators and seeds were not searched in the other sheets beyond the screen's own index.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- MATLAB's `randn` is a 256-layer ziggurat on the Mersenne Twister. `replay.py` (`matlab_randn`) and `zig_randn_from_state.m` rebuild it from the generator's 32-bit words; the first draws are 0.5377, 1.8339, -2.2588, 0.8622, as MATLAB documents. `replay.m` loads the seed-5489 state from `mt19937_seed5489_state.txt` under Octave and calls MATLAB's own `randn` in MATLAB.
- Stream positions in this README count from 1 (MATLAB indexing): draws 11,277–12,300 are 0-based positions 11,276–12,299, as `replay.py` prints them.
- The screen reported the column as 13 blocks with drifting offsets; that was the sloping line under the noise. Its replay kit (`rngdetect_replay_kit/`, "Generator details" below) fits a constant offset per block and so reproduces 0 of 581 cells at the printed precision. With the line modelled the column is one block, and `replay.py` reproduces all of it.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `3.6571921143162536 + 812.0357441045574 * draw` | — | 11276–11472 | 0 of 196 |
| F1B2 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `-5.260049142436917 + 812.0187694850133 * draw` | — | 12183–12299 | 0 of 115 |
| F1B3 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `-8.485258019738312 + 812.1922733908812 * draw` | — | 12144–12203 | 0 of 58 |
| F1B4 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `9.748179969981203 + 811.2144838584197 * draw` | — | 11510–11557 | 0 of 46 |
| F1B5 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `-13.980827433477952 + 812.9874436121057 * draw` | — | 12102–12135 | 0 of 33 |
| F1B6 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `15.624975484371749 + 812.5053037261955 * draw` | — | 11561–11592 | 0 of 30 |
| F1B7 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `-17.937712164043564 + 812.352474532888 * draw` | — | 12086–12108 | 0 of 22 |
| F1B8 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `21.114805614170265 + 812.415802496419 * draw` | — | 11593–11611 | 0 of 19 |
| F1B9 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `-23.234488936301595 + 811.4876122185319 * draw` | — | 12067–12085 | 0 of 19 |
| F1B10 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `25.597530924702813 + 813.130431448946 * draw` | — | 11612–11624 | 0 of 12 |
| F1B11 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `31.447585325847047 + 811.5402875727372 * draw` | — | 11626–11637 | 0 of 10 |
| F1B12 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `-33.015468935674114 + 811.4715393586132 * draw` | — | 12043–12054 | 0 of 10 |
| F1B13 | 41467_2026_78129_MOESM5_ESM.xlsx [Figure S19] Intensity | `matlab:normal`, seed 0, value = `-27.846686694994936 + 810.6686669576598 * draw` | — | 12055–12066 | 0 of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `figure_S19_source_data.csv` | sheet `Figure S19`, all 1,024 points (columns A–D with their sheet rows) |
| `replay.py` | regenerates columns A, B and D with NumPy and compares every cell; writes `compare.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same in MATLAB or GNU Octave |
| `compare.csv` | published, generated (unrounded) and difference for every cell |
| `checks.py` | supporting observations 1–8 |
| `make_overlays.py` | compares Figure S19 with the sheet; writes `figure_comparison.csv`, `figure_S19_trace.csv` and `overlays/figure_S19_replot.png` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv`, `figure_S19_trace.csv` | the comparison counts, and the trace measured from the published panel |
| `overlays/figure_S19_replot.png` | the panel redrawn from the measured trace and the sheet |
| `scan_other_sheets.py`, `screen/other_sheets_matlab_seed0_xcorr.csv` | search of every sheet for the same stream |
| `readme_table.py` | builds the table above from `compare.csv` |
| `requirements.txt`, `.gitignore` | Python requirements; `sources/` (downloaded PDFs and workbook) is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This study is financially supported by National Key R&D Program of China (2022YFB2502000), National Natural Science Foundation of China (52225208, 52471223, and 22561142235), Science and Technology Commission of Shanghai Municipality (23160714000), Shanghai International Science and Technology Partnership Project (23520750400), and China Postdoctoral Science Foundation (2022TQ0065 and 2023M730614)."

# Reproducing data in "Analysis of Neural Interface When Using Modiolar Electrode Stimulation. Radiological Evaluation, Trans-Impedance Matrix Analysis and Effect on Listening Effort in Cochlear Implantation" with a random number generator

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Metascience-Observatory-Reproductions/Journal-of-Clinical-Medicine-2021-PMC8432261-10.3390--jcm10173962-cochlear-implant-listening-effort/blob/main/walkthrough.ipynb) Step through the generation in Google Colab (`walkthrough.ipynb`).

**Summary**

- 89 cells of Tables 1 and 2 are reproduced exactly: the whole "Prosthesis Use(Month)" column of Table 1 (24 patients) and large parts of "Preop. Deafness Duration (Years)" (Table 1), "Pupil Dilatation (%)" and "Volume under TIM Surface" (Table 2).
- They equal the output of MATLAB's default random stream (`rng('default')`, then `randn`), each column or half-column being a window of one stream of 162 draws, scaled as `a + b*z` and printed rounded down.
- The paper presents the columns as measurements on 24 real patients ("Patients’ demographic data."). It does not say that any value was generated or simulated.
- The match has gaps: 7 cells inside the windows differ from the generated value, and six other columns (age, disyllabic score, the three radiological ratios, electrode discrimination) match no window.
- The data are "available on request"; the raw patient records are the way to check.

## Paper

Ramos-de-Miguel A., Falcón-González J.C., Ramos-Macias A. "Analysis of Neural Interface When Using Modiolar Electrode Stimulation. Radiological Evaluation, Trans-Impedance Matrix Analysis and Effect on Listening Effort in Cochlear Implantation." *Journal of Clinical Medicine* 2021, 10(17), 3962. [doi:10.3390/jcm10173962](https://doi.org/10.3390/jcm10173962) · [Europe PMC](https://europepmc.org/article/PMC/PMC8432261).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Tables

Both tables list the 24 implanted adults, S1–S24: S1–S12 with a CI622 straight electrode array, S13–S24 with a CI632 slim perimodiolar array.

- **Table 1**, "Patients’ demographic data.", has implant type, sex, age, months of prosthesis use, tinnitus, active electrodes, pre-operative deafness duration, disyllabic score and ear.
- **Table 2**, "Correlation for radiological, electrode discrimination, pupil dilatation, and volume under the TIM (TransImpedance Matrix) surface results.", has the radiological ratios WF, ICPI and HF, electrode discrimination (%), pupil dilatation (%) and the volume under the TIM surface, then group means, SDs and ANOVA results.

What the paper says about the participants (section 2, Materials and Methods): "24 post-lingual deaf adults were unilaterally implanted, with at least one year of use of the implant and good audiological performance". The abstract calls it "A prospective randomized study including 24 post-lingual deaf adults was performed." For the pupil measurements, "custom-made software was developed by using MATLAB (R2008b, Math- Works, Natick, MA, USA)" (section 2.2). Data availability: "The data presented in this study are available on request from the corresponding author. The data are not publicly available due to informed consent restrictions." The paper does not mention simulated or generated values.

## Finding

Run in a fresh MATLAB session (the transcribed tables are `table1.csv` and `table2.csv`):

```matlab
rng('default')                          % Mersenne Twister, seed 5489
z = randn(162, 1);                      % one stream, read in order
pupil_S1_12  = floor(26 + 8*z(43:54));            % Table 2, Pupil Dilatation (%)      S1-S12   12 of 12
prosthesis   = floor(30 + 12*z(54:77));           % Table 1, Prosthesis Use(Month)     S1-S24   24 of 24
preop_S1_12  = round(7 + 3*z(102:113));           % Table 1, Preop. Deafness Duration  S1-S12   11 of 12
pupil_S13_24 = floor(14 + 6*z(104:115));          % Table 2, Pupil Dilatation (%)      S13-S24  10 of 12
preop_S13_24 = floor(7 + 3*z(115:126));           % Table 1, Preop. Deafness Duration  S13-S24   9 of 12
volume       = floor(10*(46 + 2*z(139:162)))/10;  % Table 2, Volume under TIM Surface  S1-S24   23 of 24
```

- **The columns are normal draws.** Each is a window of consecutive draws, with mean and standard deviation as above (prosthesis use 30 ± 12 months, pupil dilatation 26 ± 8 in S1–S12 and 14 ± 6 in S13–S24, pre-operative deafness 7 ± 3 years, volume 46 ± 2), printed as whole numbers (volume to one decimal) by rounding down. For "Preop. Deafness Duration" S1–S12, `round(7 + 3*z)` and `floor(7.5 + 3*z)` give the same cells.
- **One stream, windows that overlap.** The windows sit at stream positions 42–53, 53–76, 101–112, 103–114, 114–125 and 138–161 (0-based). Draw 53 is read by both the last pupil cell of S1–S12 and the first prosthesis cell, and draws 105–112 by both a deafness cell of S5–S12 and a pupil cell of S15–S22, all reproduced (`checks.py`, item 4). The windows are not consecutive blocks drawn one after the other.
- **Not every cell.** Seven cells inside the windows differ from the generated value (see *Not explained*). They are not counted.
- **Two of the six windows are partial matches found by search** (pupil S14–S23, 10 of 10 cells; deafness S15–S23, 9 of 9). On 40 shuffled copies of the same values, the same search found at most 6 matching cells (`checks.py`, item 5).
- **The paper does not say the values were simulated.** The pupil software is described as written in MATLAB; the match is to MATLAB's default stream.

### Published vs generated values

The paper's own column names; "generated" is `a + b*z` rounded down (or to nearest for S1–S12 deafness) at the printed precision, from `compare.csv` (exact values and differences there). ✗ marks a cell inside a window that does not equal the generated value. Table built by `readme_tables.py`.

<table>
  <thead>
    <tr><th rowspan="2">Subject</th><th colspan="2">Table 1<br>Prosthesis Use(Month)</th><th colspan="2">Table 1<br>Preop. Deafness Duration (Years)</th><th colspan="2">Table 2<br>Pupil Dilatation (%)</th><th colspan="2">Table 2<br>Volume under TIM Surface</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td align="center">S1</td><td align="right">16</td><td align="right">16</td><td align="right">4</td><td align="right">4</td><td align="right">28</td><td align="right">28</td><td align="right">46.7</td><td align="right">46.7</td></tr>
    <tr><td align="center">S2</td><td align="right">29</td><td align="right">29</td><td align="right">7</td><td align="right">7</td><td align="right">28</td><td align="right">28</td><td align="right">45.4</td><td align="right">45.4</td></tr>
    <tr><td align="center">S3</td><td align="right">48</td><td align="right">48</td><td align="right">5</td><td align="right">5</td><td align="right">19</td><td align="right">19</td><td align="right">46.0</td><td align="right">46.0</td></tr>
    <tr><td align="center">S4</td><td align="right">20</td><td align="right">20</td><td align="right">6</td><td align="right"><b>8 ✗</b></td><td align="right">25</td><td align="right">25</td><td align="right">45.4</td><td align="right">45.4</td></tr>
    <tr><td align="center">S5</td><td align="right">34</td><td align="right">34</td><td align="right">5</td><td align="right">5</td><td align="right">24</td><td align="right">24</td><td align="right">42.4</td><td align="right">42.4</td></tr>
    <tr><td align="center">S6</td><td align="right">27</td><td align="right">27</td><td align="right">8</td><td align="right">8</td><td align="right">31</td><td align="right">31</td><td align="right">45.4</td><td align="right">45.4</td></tr>
    <tr><td align="center">S7</td><td align="right">43</td><td align="right">43</td><td align="right">9</td><td align="right">9</td><td align="right">34</td><td align="right">34</td><td align="right">44.3</td><td align="right">44.3</td></tr>
    <tr><td align="center">S8</td><td align="right">16</td><td align="right">16</td><td align="right">12</td><td align="right">12</td><td align="right">34</td><td align="right">34</td><td align="right">44.0</td><td align="right">44.0</td></tr>
    <tr><td align="center">S9</td><td align="right">30</td><td align="right">30</td><td align="right">6</td><td align="right">6</td><td align="right">19</td><td align="right">19</td><td align="right">43.6</td><td align="right">43.6</td></tr>
    <tr><td align="center">S10</td><td align="right">36</td><td align="right">36</td><td align="right">1</td><td align="right">1</td><td align="right">26</td><td align="right">26</td><td align="right">44.9</td><td align="right">44.9</td></tr>
    <tr><td align="center">S11</td><td align="right">43</td><td align="right">43</td><td align="right">4</td><td align="right">4</td><td align="right">16</td><td align="right">16</td><td align="right">41.9</td><td align="right">41.9</td></tr>
    <tr><td align="center">S12</td><td align="right">48</td><td align="right">48</td><td align="right">11</td><td align="right">11</td><td align="right">17</td><td align="right">17</td><td align="right">47.9</td><td align="right">47.9</td></tr>
    <tr><td align="center">S13</td><td align="right">31</td><td align="right">31</td><td align="right">3</td><td align="right"><b>9 ✗</b></td><td align="right">14</td><td align="right"><b>10 ✗</b></td><td align="right">47.0</td><td align="right">47.0</td></tr>
    <tr><td align="center">S14</td><td align="right">12</td><td align="right">12</td><td align="right">9</td><td align="right"><b>7 ✗</b></td><td align="right">15</td><td align="right">15</td><td align="right">45.9</td><td align="right">45.9</td></tr>
    <tr><td align="center">S15</td><td align="right">21</td><td align="right">21</td><td align="right">11</td><td align="right">11</td><td align="right">10</td><td align="right">10</td><td align="right">45.9</td><td align="right">45.9</td></tr>
    <tr><td align="center">S16</td><td align="right">17</td><td align="right">17</td><td align="right">1</td><td align="right">1</td><td align="right">16</td><td align="right">16</td><td align="right">44.5</td><td align="right"><b>44.4 ✗</b></td></tr>
    <tr><td align="center">S17</td><td align="right">58</td><td align="right">58</td><td align="right">6</td><td align="right">6</td><td align="right">18</td><td align="right">18</td><td align="right">48.0</td><td align="right">48.0</td></tr>
    <tr><td align="center">S18</td><td align="right">22</td><td align="right">22</td><td align="right">3</td><td align="right">3</td><td align="right">24</td><td align="right">24</td><td align="right">45.7</td><td align="right">45.7</td></tr>
    <tr><td align="center">S19</td><td align="right">38</td><td align="right">38</td><td align="right">15</td><td align="right">15</td><td align="right">12</td><td align="right">12</td><td align="right">44.5</td><td align="right">44.5</td></tr>
    <tr><td align="center">S20</td><td align="right">27</td><td align="right">27</td><td align="right">9</td><td align="right">9</td><td align="right">1</td><td align="right">1</td><td align="right">48.7</td><td align="right">48.7</td></tr>
    <tr><td align="center">S21</td><td align="right">40</td><td align="right">40</td><td align="right">11</td><td align="right">11</td><td align="right">8</td><td align="right">8</td><td align="right">45.5</td><td align="right">45.5</td></tr>
    <tr><td align="center">S22</td><td align="right">20</td><td align="right">20</td><td align="right">3</td><td align="right">3</td><td align="right">22</td><td align="right">22</td><td align="right">44.8</td><td align="right">44.8</td></tr>
    <tr><td align="center">S23</td><td align="right">13</td><td align="right">13</td><td align="right">5</td><td align="right">5</td><td align="right">7</td><td align="right">7</td><td align="right">45.4</td><td align="right">45.4</td></tr>
    <tr><td align="center">S24</td><td align="right">12</td><td align="right">12</td><td align="right">2</td><td align="right"><b>6 ✗</b></td><td align="right">10</td><td align="right"><b>19 ✗</b></td><td align="right">44.3</td><td align="right">44.3</td></tr>
  </tbody>
</table>

Run `python replay.py` (NumPy only) or `replay.m` (MATLAB or GNU Octave). Both print per-window counts and end with:

```
89 of 89 claimed cells reproduced exactly at their printed precision
```

(`replay.m` adds the note `(7 expected misses listed)`). The seven cells that do not reproduce are written to `not_reproduced.csv`.

## Supporting observations (`python checks.py`)

1. **Table 2's summary rows follow from its 24 rows.** Group means and sample SDs equal the printed ones in all six columns, and so do the F values, except ICPI: printed 2464.17, recomputed 3464.17. The summaries were computed from the table as printed, including the reproduced cells.
2. **The text's age figure does not match Table 1.** Section 2 says "Nine of them were women and 15 were men, and their age ranged from 26 to 75 years old (mean 41.38 years)." Table 1 has 9 F, 15 M and ages 26–75, but the mean age is 53.00. Age is a column with no reproduced window.
3. **Equal deafness totals.** "Preop. Deafness Duration (Years)" sums to 78 in S1–S12 and in S13–S24 (mean 6.5000 each). The generated windows would sum to 80 and 86, and four of the seven non-reproduced cells are in this column. Whether cells were adjusted is not known.
4. **Overlapping draws.** The reproduced cells that read the same draw are listed in `checks.py`.
5. **Specificity of the partial windows.** Pupil S14–S23 (10 of 10) and deafness S15–S23 (9 of 9) were found by a search over offsets, `a`, `b` and the rounding rule; shuffled copies of the same values reach at most 6 cells.
6. **Other columns.** Age, disyllabic score, WF, ICPI, HF and electrode discrimination correlate at most 0.55–0.90 with any 12- or 24-cell window of the first 700 draws, against 0.985 or more for the four fully matched windows.
7. **Rounding pattern.** All 24 "Disyllabics %" values are multiples of 4 (8 distinct values, 68–96); "Number of Active Electrodes" is 22 throughout.

## Not explained

- **Seven cells inside the windows:** deafness S4 (published 6, generated 7.91), S13 (3 vs 9.88), S14 (9 vs 7.37), S24 (2 vs 6.18); pupil S13 (14 vs 10.73) and S24 (10 vs 19.77); volume S16 (44.5 vs 44.40). Possible explanations: values edited after generation, a slightly different draw order at the ends of the windows, or a different recipe for those cells. The window ends for S13–S24 (stream positions 103 and 114, 114 and 125) are inferred by extending the matching interior cells.
- **The rule differs between windows.** Most windows round down; S1–S12 deafness equals `round(7 + 3*z)`, and S15–S23 deafness equals `floor(7 + 3*z)`. Nothing in the repository shows why.
- **Columns with no window:** Age, Disyllabics %, WF, ICPI, HF and Electrode Discrimination (%), all 24 rows. The `rngdetect` screen of every column and half-column against all indexed generators and seeds (`screen/`) found only the prosthesis-use and volume windows.
- **Stream gaps.** Draws 0–41, 77–100, 113, 126–137 and 162 onward are not read by any reproduced cell.
- **Categorical and constant columns** (implant type, sex, tinnitus, active electrodes, ear) were not tested.

## Open checks

- Compare the patient records, kept "on request", with Table 1 and Table 2: prosthesis use (months), deafness duration, pupil dilatation and TIM volume in particular.
- Ask for the source of the age column (mean 53.00 against the text's 41.38) and of the ICPI F value.
- Look for earlier versions of this work by the same authors; none was fetched.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 1, column 'Prosthesis Use(Month)' | `matlab:normal`, seed 0, value = `30 + 12 * draw` | — | 53–76 | 24 of 24 |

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
| `table1.csv`, `table2.csv`, `table2_summary.csv` | Tables 1 and 2 as printed (subject rows; Table 2's summary and ANOVA rows) |
| `replay.py` | regenerates the 89 cells with NumPy only, writes `compare.csv` and `not_reproduced.csv`, exits non-zero on any mismatch |
| `replay.m`, `read_col.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB; under GNU Octave MATLAB's `randn` is rebuilt from the saved Mersenne Twister state |
| `compare.csv` | published, generated (exact) and difference for the 89 reproduced cells |
| `not_reproduced.csv` | the 7 cells inside the windows that differ |
| `checks.py` | recomputed summaries, text-versus-table checks, search specificity, correlation scan of the other columns |
| `readme_tables.py` | builds the table above from `compare.csv` |
| `screen/` | the `rngdetect screen` inputs and results for the other columns |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |
| `walkthrough.ipynb` | Colab notebook: steps through the Finding program, then runs `replay.py` and shows `compare.csv` |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research received no external funding."

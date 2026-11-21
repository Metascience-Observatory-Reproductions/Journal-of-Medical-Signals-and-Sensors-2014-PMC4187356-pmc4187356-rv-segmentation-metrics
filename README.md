# Reproducing data in "Right Ventricle Functional Parameters Estimation in Arrhythmogenic Right Ventricular Dysplasia Using a Robust Shape Based Deformable Model" with a random number generator

**Summary**

- All 120 values of the four columns of Table 2 (SI, JI, SE, SP for patients 1 to 30) equal `round(a + b·z)` to 4 decimals, where `z` is one stream of MATLAB `randn` draws after `rng('default')` and `a`, `b` are round numbers: `87.01 + 2.8z`, `83.22 + 4.1z`, `92.76 + 5.1z`, `89.14 + 3.7z`.
- The four columns are consecutive blocks of 30 draws (draws 902 to 1021), read in column order. The paper uses MATLAB.
- The paper presents Table 2 as the segmentation accuracy of its algorithm against "an expert radiologist" on "30 datasets". It does not say the values were simulated or generated.
- Within Table 2, three SE values (patients 18, 21, 24) are above 100%, and seven JI values are above the SI of the same patient (observations 2 and 3).
- Table 1 (10 parameters) does not match this stream. Its EF column is derived from its EDV and ESV columns, except one row.

## Paper

Mostafa Ghelich Oghli, Vahab Dehlaghi, Ali Mohammad Zadeh, Alireza Fallahi, Mohammad Pooyan. "Right Ventricle Functional Parameters Estimation in Arrhythmogenic Right Ventricular Dysplasia Using a Robust Shape Based Deformable Model". *Journal of Medical Signals and Sensors* 4(3): 211-222 (2014). DOI: not listed in the article record. Europe PMC: [PMC4187356](https://europepmc.org/article/PMC/PMC4187356).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 2 (page 9 of the PDF; the Europe PMC XML holds it as an image) lists, for patients 1 to 30, four percentages and, below them, a "Standard deviation" row and an "Average result" row. `PMC4187356-table2-segmentation.csv` transcribes the 30 rows, `PMC4187356-table2-summary.csv` the two summary rows, and `PMC4187356-table1-volumes.csv` Table 1.

- Caption: "Table 2: Evaluation of segmentation results by means of four measures contain SI, JI, SE and SP for which an expert radiologist segmentation was available".
- Results: "Table 2 shows evaluation of the segmentation of RV on 30 datasets. Results show that this algorithm can robustly segments RV on MR cardiac images."
- Abstract: "The average value of similarity index is 86.87%. The Jaccard index mean value is 83.85% which shows a good accuracy of segmentation. The average of sensitivity is 93.9% and mean value of the specificity is 89.45%."
- Results, on the reference segmentation: "The manual delineation was a regular clinical quantification performed at the Shahid Rajaie Hospital a Philips EasyVision workstation, on patients with suspected ARVD."
- Software: "The implementation of this method is done using MATLAB 7.12.0.635 (R2011a) with License Number: 161052."
- The article has no data availability statement, and no sentence mentions simulated, random or synthetic values.

## Finding

```matlab
rng('default');                      % Mersenne Twister, seed 5489 (rng(0) is the same)
z = randn(1021, 1);                  % draws 1 to 901 are not printed anywhere in the paper
r4 = @(x) round(1e4*x)/1e4;
SI = r4(87.01 + 2.8*z(902:931));     % Table 2, patients 1 to 30
JI = r4(83.22 + 4.1*z(932:961));
SE = r4(92.76 + 5.1*z(962:991));
SP = r4(89.14 + 3.7*z(992:1021));
```

- **Distributions.** Each column is a normal distribution with a round mean and standard deviation: SI 87.01 and 2.8, JI 83.22 and 4.1, SE 92.76 and 5.1, SP 89.14 and 3.7, printed to 4 decimals. No value is clipped: the SE values above 100 are reproduced as they are.
- **Stream positions.** Draws 902 to 931 (SI), 932 to 961 (JI), 962 to 991 (SE) and 992 to 1021 (SP) of `randn(1021, 1)` (1-based; 901 to 1020 counting from 0). They follow each other with no gap. The 901 earlier draws match nothing printed in the paper (observation 6).
- **Derived columns.** None. Table 2's "Standard deviation" and "Average result" rows are the sample mean and SD of the 30 published values (observation 1), not separate draws.
- The paper does not say these values were simulated or randomly generated.

Run `python replay.py` (NumPy only) or `octave --no-gui --quiet replay.m`. Both end with:

```
120 of 120 cells reproduced exactly at their printed precision (4 decimals)
```

## Published vs generated values

Generated values are `a + b·z` rounded as printed (`compare.csv` has the unrounded ones and the differences, at most 4.93e-05, half of the printed step); patients 1 to 5 and 26 to 30 shown.

<table>
<tr><th rowspan="2">Patient number</th><th colspan="2">SI</th><th colspan="2">JI</th><th colspan="2">SE</th><th colspan="2">SP</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>85.5978</td><td>85.5978</td><td>80.3763</td><td>80.3763</td><td>89.1969</td><td>89.1969</td><td>85.2435</td><td>85.2435</td></tr>
<tr><td>2</td><td>87.2959</td><td>87.2959</td><td>88.4740</td><td>88.4740</td><td>97.0071</td><td>97.0071</td><td>91.5367</td><td>91.5367</td></tr>
<tr><td>3</td><td>90.3595</td><td>90.3595</td><td>79.9001</td><td>79.9001</td><td>89.2175</td><td>89.2175</td><td>87.9648</td><td>87.9648</td></tr>
<tr><td>4</td><td>87.3468</td><td>87.3468</td><td>78.1490</td><td>78.1490</td><td>90.4044</td><td>90.4044</td><td>95.6853</td><td>95.6853</td></tr>
<tr><td>5</td><td>84.1068</td><td>84.1068</td><td>84.1002</td><td>84.1002</td><td>97.2664</td><td>97.2664</td><td>94.7292</td><td>94.7292</td></tr>
<tr><td>26</td><td>89.1892</td><td>89.1892</td><td>78.4619</td><td>78.4619</td><td>94.2604</td><td>94.2604</td><td>92.5103</td><td>92.5103</td></tr>
<tr><td>27</td><td>82.8651</td><td>82.8651</td><td>92.9674</td><td>92.9674</td><td>88.7930</td><td>88.7930</td><td>88.2530</td><td>88.2530</td></tr>
<tr><td>28</td><td>88.5230</td><td>88.5230</td><td>89.4769</td><td>89.4769</td><td>87.3289</td><td>87.3289</td><td>89.8097</td><td>89.8097</td></tr>
<tr><td>29</td><td>86.7537</td><td>86.7537</td><td>83.9109</td><td>83.9109</td><td>83.7411</td><td>83.7411</td><td>90.0437</td><td>90.0437</td></tr>
<tr><td>30</td><td>84.8813</td><td>84.8813</td><td>81.9851</td><td>81.9851</td><td>90.6031</td><td>90.6031</td><td>89.4967</td><td>89.4967</td></tr>
</table>

## Supporting observations (`python checks.py`, numbered as in its output)

1. **Summary rows.** The printed averages (86.8699, 83.8555, 93.9, 89.4490) and standard deviations (2.5818, 4.1311, 5.8215, 3.5217) equal the mean and sample SD (n - 1) of the 30 published rows at 4 decimals, so they were computed from the published rows.
2. **Range.** Sensitivity is a percentage of at most 100. SE is above 100 for patient 18 (110.7461), 21 (102.5270) and 24 (106.1084). For a normal distribution with mean 92.76 and SD 5.1, about 2.3 of 30 values would be expected above 100.
3. **SI against JI.** If both come from the same pair of segmentations, JI equals SI/(2 - SI) and cannot exceed SI. JI is above SI in 7 of 30 patients (2, 6, 10, 14, 25, 27, 28). With the printed SI mean of 86.87, SI/(2 - SI) would give 76.88; the printed JI mean is 83.86. The paper's formulas (27) for SI and (28) for JI are printed as the same expression.
4. **Independence.** Across the 30 patients the largest correlation between two columns is 0.320 (JI and SP; 0.361 is needed for p < 0.05). The four columns behave as unrelated variables, as separate blocks of draws would.
5. **Table 1.** EF equals 100 (EDV - ESV)/EDV within 0.002 in 9 of 10 rows. Row 2 prints 51.716 where EDV 218.5 and ESV 165.5 give 24.256. The Abstract says: "The results show low RMSE for Right Ventricle Ejection Fraction and Volume (≤ 0.06 for RV EF, and ≤ 10 mL for RV volume)." The RMS difference between EF and EF manual in these 10 rows is 3.195 percentage points (0.0319 as a fraction), which is below 0.06 if EF is read as a fraction.
6. **Table 1 against the stream.** A least-squares scan of every 10-draw window in draws 0 to 1099 found no `a + b·z` that reproduces EDV, ESV, EF or EF manual (largest residuals 7.2 to 27.1, far above the printed step). The `rngdetect` screen of Table 1 (4 columns, 10 values each) and of Table 2 are saved under `screen/`; the Table 2 screen reports all four columns.

## Not explained

- **Draws 1 to 901** of the stream are not matched to any printed value. A program that drew 901 values first, or drew other quantities, would fit; what they were is not known.
- **Table 1** (EDV, ESV, EF, EF manual) is not reproduced. Its EF column follows from EDV and ESV in 9 of 10 rows; row 2 does not.
- **Figures.** Figure 8 (EF and volume, "30 exams") and the other figures are raster images in the PDF; they were not tested.
- **Why SE and JI behave as they do** (above 100%, JI above SI) is not explained here. Different definitions per slice or per phase would be an innocent explanation, but the paper states none.

## Open checks

- Compare with the MS thesis the paper says it is prepared from ("thesis No. 92208 that is done in Kermanshah University of Medical Sciences as a Ms thesis"). No copy was located or fetched.
- Ask whether Table 2 reports measured overlaps for 30 patients, and what the 901 earlier draws were used for.
- Check Table 1's row 2 EF against the source data.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF screen, 2026-11-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- MATLAB `randn` is a 256-layer ziggurat on the Mersenne Twister (MT19937) and has no public specification. `replay.py` rebuilds it from the raw 32-bit MT outputs of `numpy.random.RandomState(5489)` (two words per attempt, extra words for the wedge and tail tests); it agrees with MATLAB's own output to about 1e-14. Draw counts here are draws of `randn`, not 32-bit words.
- `rng('default')` is the Mersenne Twister seeded with 5489, equal to `rng(0)`. In Octave, `replay.m` loads that state from `mt19937_seed5489_state.txt` into `zig_randn_from_state.m`, because Octave's own `randn` is a different algorithm (the first four draws are checked against MATLAB's documented 0.5377, 1.8339, -2.2588, 0.8622).
- The affine constants are the roundest `a`, `b` that reproduce every cell of a column.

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
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC4187356.1/PMC4187356.1.pdf [page 9], column 'p9 col@x406 y308' | `matlab:normal`, seed 0, value = `87.01 + 2.8 * draw` | — | 901–930 | 30 of 30 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC4187356.1/PMC4187356.1.pdf [page 9], column 'p9 col@x451 y308' | `matlab:normal`, seed 0, value = `83.22 + 4.1 * draw` | — | 931–960 | 30 of 30 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC4187356.1/PMC4187356.1.pdf [page 9], column 'p9 col@x498 y308' | `matlab:normal`, seed 0, value = `92.76 + 5.1 * draw` | — | 961–990 | 30 of 30 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC4187356.1/PMC4187356.1.pdf [page 9], column 'p9 col@x545 y308' | `matlab:normal`, seed 0, value = `89.14 + 3.7 * draw` | — | 991–1020 | 30 of 30 |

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
| `PMC4187356-table2-segmentation.csv` | Table 2, patients 1 to 30, transcribed from the PDF |
| `PMC4187356-table2-summary.csv` | Table 2's "Standard deviation" and "Average result" rows |
| `PMC4187356-table1-volumes.csv` | Table 1, transcribed from the PDF |
| `replay.py` | NumPy-only replay; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | MATLAB / GNU Octave replay and its Octave helper and state file |
| `compare.csv` | published, generated (exact) and difference for all 120 cells |
| `checks.py` | the supporting observations |
| `readme_tables.py` | prints the table above from `compare.csv` |
| `screen/` | saved `rngdetect screen` output for Tables 1 and 2 |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Source of Support). "This paper is prepared from thesis No. 92208 that is done in Kermanshah University of Medical Sciences as a Ms thesis"

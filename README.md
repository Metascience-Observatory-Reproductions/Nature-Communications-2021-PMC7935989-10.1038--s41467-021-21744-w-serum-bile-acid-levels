# Reproducing data in "Hyocholic acid species as novel biomarkers for metabolic disorders" with a random number generator

**Summary**

- In the paper's Source Data workbook, sheet `FigS3e` (source data of Supplementary Fig. 3, by its name), **441 serum values** equal the output of MATLAB's default normal generator (`rng(0); randn`), each rounded to six decimals: 334 of the 585 healthy-lean (HL) values and 107 of the 419 healthy overweight/obese (HO) values. None of the 103 type 2 diabetes (OD) values reproduces.
- Recipe: HL = 0.01438862 + 0.00141454·z, HO = 0.00794265 + (0.00141454/4)·z, with the HL scale halved for female stream positions 300–401. The two sex columns take turns along one stream.
- The paper describes these as serum bile-acid levels of 585 HL, 419 HO and 103 OD participants. It does not mention simulation, random numbers or imputation.
- The total-HCA column of the same Supplementary Fig. 3 equals the sum of the four individual columns, row by row, and its group medians and quartiles equal the paper's Supplementary Table 2. So the matched cells sit inside the totals behind that table.
- 23 further cells equal the generated value plus a whole number of 0.00070727 steps, and 22 cells inside the matched stretches match neither (see "Not explained").

## Paper

Xiaojiao Zheng, Tianlu Chen, Aihua Zhao, Zhangchi Ning, Junliang Kuang, Shouli Wang, Yijun You, Yuqian Bao, Xiaojing Ma, Haoyong Yu, Jian Zhou, Miao Jiang, Mengci Li, Jieyi Wang, Xiaohui Ma, Shuiping Zhou, Yitao Li, Kun Ge, Cynthia Rajani, Guoxiang Xie, Cheng Hu, Yike Guo, Aiping Lu, Weiping Jia, Wei Jia. "Hyocholic acid species as novel biomarkers for metabolic disorders". *Nature Communications* 12, 1487 (2021). DOI: [10.1038/s41467-021-21744-w](https://doi.org/10.1038/s41467-021-21744-w). Europe PMC: [PMC7935989](https://europepmc.org/article/PMC/PMC7935989).

## Dataset

`41467_2021_21744_MOESM3_ESM.xlsx` (the Source Data file), sheet `FigS3e`: three side-by-side copies of the columns HL, HO, OD for all participants (A–C), men (E–G) and women (I–K). The labels come from sheets `Fig S1` and `FigS3a`, which have the same layout; `checks.py` item 1 confirms that each "all" column is the male column followed by the female one. The sheet has no title or unit. The CSV is a transcription (columns renamed `all_HL`, `male_HL`, ...). The supplementary text says: "Supplementary Fig. 3. Serum concentrations of total and individual HCA species for HL (n=585), HO (n=419), and OD (n=103) groups in the first cross-sectional study. Data are expressed as median with interquartile range." (Supplementary Information, `MOESM1`). The species shown in panel e is not stated in the files I have.

What the article says about the participants (Methods, Human study 1): "This cohort included 585 HL (329 men and 256 women), 419 HO (229 men and 190 women) and 103 OD (52 men and 51 women) participants (all samples from cohort 1)." Results: "The participants were separated into three groups: healthy lean (HL, n = 585), healthy overweight/obese (HO, n = 419), and overweight/obese with T2DM (newly diagnosed, drug naive) (OD, n = 103)." Data availability: "Source data are provided with this paper." The article and the supplementary PDF contain none of the words simulat-, random, seed, imput-, missing or MATLAB.

## Finding

```matlab
rng(0);  z = randn(1000,1);                 % MATLAB's default stream
sigma = 0.00141454;
HL = round(0.01438862 + sigma   * z(p+1), 6);   % most of the HL stretches
HL = round(0.01438862 + sigma/2 * z(p+1), 6);   % female HL, stream positions 300-401
HO = round(0.00794265 + sigma/4 * z(p+1), 6);   % HO
```

- `p` is the stream position (0-based). The stream position of a cell is its row index plus a constant per stretch (`replay.py`, `RECIPES`).
- The reproduced HL values lie in 0.0101–0.0195 (sd 0.00143) and the reproduced HO values in 0.00719–0.00886 (sd 0.00035). The other cells of the same columns range from 0.0003 to 0.615 (HL) and 0.0003 to 0.072 (HO) (`checks.py` item 8).
- Stretches (sheet rows; stream positions): male HL 28–135 (0–107) and 242–327 (214–299); female HL 51–155 (108–212), 156–196 (300–340) and 241–257 (385–401); male HO 45–87 (600–642) and 209–229 (764–784); female HO 116–146 (600–630) and 82–115 (866–899). Within a stretch most cells match; a few do not.
- The article does not say that any of these values were simulated.

Run `python replay.py`. Last line:

`441 of 441 cells reproduced at the printed precision (6 decimals); 23 of 23 offset cells reproduced`

MATLAB or Octave: `replay.m` prints `441 of 441 cells reproduced at the printed precision (6 decimals)`.

## Published vs generated values

First and last cell of each stretch, built from `compare.csv`; all 441 cells are there, and the 23 offset cells in `compare_offset.csv`.

<table>
<tr><th colspan='4'>Where</th><th colspan='2'>Value</th></tr>
<tr><th>column</th><th>cell</th><th>stream position</th><th>σ divisor</th><th>published</th><th>generated, rounded</th></tr>
<tr><td>male_HL</td><td>E28</td><td>0</td><td>1</td><td>0.015149</td><td>0.015149</td></tr>
<tr><td colspan='6'>…99 more…</td></tr>
<tr><td>male_HL</td><td>E135</td><td>107</td><td>1</td><td>0.015434</td><td>0.015434</td></tr>
<tr><td>male_HL</td><td>E242</td><td>214</td><td>1</td><td>0.013381</td><td>0.013381</td></tr>
<tr><td colspan='6'>…82 more…</td></tr>
<tr><td>male_HL</td><td>E327</td><td>299</td><td>1</td><td>0.011108</td><td>0.011108</td></tr>
<tr><td>female_HL</td><td>I51</td><td>108</td><td>1</td><td>0.016810</td><td>0.016810</td></tr>
<tr><td colspan='6'>…97 more…</td></tr>
<tr><td>female_HL</td><td>I155</td><td>212</td><td>1</td><td>0.013150</td><td>0.013150</td></tr>
<tr><td>female_HL</td><td>I156</td><td>300</td><td>2</td><td>0.014445</td><td>0.014445</td></tr>
<tr><td colspan='6'>…36 more…</td></tr>
<tr><td>female_HL</td><td>I196</td><td>340</td><td>2</td><td>0.013400</td><td>0.013400</td></tr>
<tr><td>female_HL</td><td>I241</td><td>385</td><td>2</td><td>0.015717</td><td>0.015717</td></tr>
<tr><td colspan='6'>…10 more…</td></tr>
<tr><td>female_HL</td><td>I257</td><td>401</td><td>2</td><td>0.014738</td><td>0.014738</td></tr>
<tr><td>male_HO</td><td>F45</td><td>600</td><td>4</td><td>0.008111</td><td>0.008111</td></tr>
<tr><td colspan='6'>…32 more…</td></tr>
<tr><td>male_HO</td><td>F87</td><td>642</td><td>4</td><td>0.007332</td><td>0.007332</td></tr>
<tr><td>male_HO</td><td>F209</td><td>764</td><td>4</td><td>0.008325</td><td>0.008325</td></tr>
<tr><td colspan='6'>…19 more…</td></tr>
<tr><td>male_HO</td><td>F229</td><td>784</td><td>4</td><td>0.008119</td><td>0.008119</td></tr>
<tr><td>female_HO</td><td>J116</td><td>600</td><td>4</td><td>0.008111</td><td>0.008111</td></tr>
<tr><td colspan='6'>…24 more…</td></tr>
<tr><td>female_HO</td><td>J146</td><td>630</td><td>4</td><td>0.007965</td><td>0.007965</td></tr>
<tr><td>female_HO</td><td>J82</td><td>866</td><td>4</td><td>0.007847</td><td>0.007847</td></tr>
<tr><td colspan='6'>…24 more…</td></tr>
<tr><td>female_HO</td><td>J115</td><td>899</td><td>4</td><td>0.007733</td><td>0.007733</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Men and women take turns along one stream** (`checks.py` item 3). The 341 HL cells (reproduced plus offset) use 341 distinct positions in 0–401: male 0–107, female 108–212, male 214–299, female 300–340, female 385–401. Nothing is reproduced above sheet row 28 in the male column or above row 51 in the female column.
2. **Same draws in two HO columns** (item 4). Stream positions 600–630 appear in both the male and the female HO column: of 27 shared positions, 19 hold identical published values (e.g. F45 and J116, both 0.008111). In each of the other 8, one of the two cells is an offset cell (next item).
3. **Offset cells** (item 7). 23 cells equal the generated value plus *n* × 0.00070727 (half of sigma), *n* a whole number from 2 to 14 (`compare_offset.csv`). At wrong stream positions such a coincidence occurs in 0.04% of cells, so about 0.07 are expected among the 184 cells examined. They are not counted as reproduced.
4. **Scales** (item 5). A free fit of the reproduced cells gives scales 0.0014145, 0.0007072 and 0.0003536, a ratio of 1 : ½ : ¼; the means are 0.0143886 (HL) and 0.0079427 (HO).
5. **Totals include these cells** (item 10). In `FigS3a_HL` the total equals `FigS3b + FigS3c + FigS3d + FigS3e` in all 585 rows (HO 419 of 419, OD 103 of 103; tolerance four printed steps), so the 334 reproduced HL cells are inside the HL totals.
6. **The totals match the paper's table** (item 11). Median (Q1, Q3) of `FigS3a` ×1000, with quartiles by the (n+1)p rule: HL 36.48 (26.36, 52.54), HO 28.45 (19.96, 42.96), OD 19.53 (11.00, 34.40); Supplementary Table 2 gives "HCA species" 36.48(26.36, 52.54), 28.45(19.96, 42.96), 19.53(11, 34.4) nM. The `FigS3e` medians also run HL > HO > OD (0.0139, 0.0077, 0.0023).
7. **OD and the unmatched runs** (`screen/`). `rngdetect screen` (CPU, default matchers: ordered, sorted, trend; no `--deep`) reported no hit for the three OD columns (103, 52, 51 values), nor for the 8 runs of at least 12 consecutive unreproduced cells of the HL and HO sex columns.

## Not explained

- **Everything outside the stretches.** 251 of the 585 HL cells and 312 of the 419 HO cells are not reproduced (7 and 16 of them are offset cells), including the first 26 male and 49 female HL rows and the first 43 male and 80 female HO rows. Their spread is wide and skewed (median 0.0041 for HL, 0.0035 for HO; `checks.py` item 8).
- **22 non-matching cells inside stretches** (`checks.py` item 6), e.g. E54 = 0.07486 where the generated value is 0.015417. They may be values that were not replaced.
- **Why the scale halves and quarters**, what the integer offsets are, why men and women interleave on one stream, and why HO men and women share positions 600–630.
- **Which panel and species `FigS3e` is**, and why stream position 213 and positions 341–384 appear in neither HL column.
- **Other sheets.** The "all" columns of `FigS3a`–`FigS3d` hold no six consecutive values that are an affine map of this stream (`checks.py` item 12). The other sheets of the workbook were not scanned here; the original screen flagged only `FigS3e`.

## Open checks

- `replay.m` was run here in Octave, which cannot produce MATLAB's `randn` and reads `matlab_randn_rng0.csv` instead. Running it in MATLAB (which compares `randn` with that file) is still to do.
- Earlier versions of the work (preprint, thesis) were not searched.
- The measured values behind the unmatched cells are not available, so whether the generated cells replaced missing, excluded or other values cannot be told from the files.

## Technical notes

- MATLAB's `randn` (a ziggurat on the Mersenne Twister) could not be re-implemented here, so `replay.py` reads `matlab_randn_rng0.csv`: the first 1000 values of `rng(0); randn(1000,1)`, exported from MATLAB R2026b. `replay.m` regenerates them in MATLAB and compares. The stream is MATLAB's default (Mersenne Twister, seed 5489); positions are 0-based.
- Cells are claimed only inside "stretches": at least 8 matching cells with at most 6 non-matching cells between them. A match is a difference of at most 5×10⁻⁷, half the printed step. The constants are the roundest ones that reproduce all 441 cells; nearby values would also work.
- The three copies of each column hold the same numbers, so each cell is listed once, with its sex-column and "all"-column address in `compare.csv`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 214–264 | — of 51 |
| F1B2 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 266–299 | — of 33 |
| F1B3 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 74–102 | — of 29 |
| F1B4 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 153–181 | — of 29 |
| F1B5 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 30–57 | — of 28 |
| F1B6 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 300–327 | — of 28 |
| F1B7 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 0–20 | — of 21 |
| F1B8 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HO' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 764–784 | — of 21 |
| F1B9 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 283–299 | — of 17 |
| F1B10 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 135–151 | — of 17 |
| F1B11 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 183–199 | — of 17 |
| F1B12 | 41467_2021_21744_MOESM3_ESM.xlsx [FigS3e], column 'HL' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 110–121 | — of 12 |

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
| `Nature-Communications-2021-PMC7935989-10.1038--s41467-021-21744-w-serum-bile-acid-levels.csv` | transcription of sheet `FigS3e` (all, male, female columns) |
| `FigS3a-e_all_columns.csv` | "all" columns of sheets `FigS3a`–`FigS3e` (observations 5, 6; `checks.py` 12) |
| `matlab_randn_rng0.csv` | first 1000 values of MATLAB `rng(0); randn(1000,1)` |
| `replay.py` | regenerates and compares every claimed cell (NumPy) |
| `replay.m` | the same in MATLAB (Octave reads the stream file) |
| `checks.py` | the supporting observations above |
| `compare.csv`, `compare_offset.csv` | published, generated, diff per cell |
| `screen/` | inputs and output of `rngdetect screen` (observation 7) |
| `requirements.txt`, `.gitignore` | `numpy`; `sources/` is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by the National Natural Science Foundation of China (31972935), National Key R&D Program of China (2019YFA0802300), and grants-in-aid from Shanghai Municipal Commission of Science and Technology (Grant No. 18DZ2260200)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

"""Regenerate the values of sheet FigS3e (source data of the paper) that equal draws of MATLAB's
default normal generator, and compare them with the published numbers.

Recipe (MATLAB):   rng(0); z = randn(1000, 1);
                   HL:  x = 0.01438862 + 0.00141454 * z(p+1)       (p = stream position, 0-based)
                   HL, second half of the female column:  x = 0.01438862 + (0.00141454/2) * z(p+1)
                   HO:  x = 0.00794265 + (0.00141454/4) * z(p+1)
                   published value = round(x, 6)

MATLAB's randn is a ziggurat transform of the Mersenne Twister that cannot be re-implemented from
the published literature, so this script reads the first 1000 draws from `matlab_randn_rng0.csv`
(written from a MATLAB R2026b session: rng(0); randn(1000,1)). `replay.m` regenerates that stream
in MATLAB itself and checks it against the same file.

Writes compare.csv (cells reproduced at the printed precision) and compare_offset.csv (cells that
equal the generated value plus a whole number of half-sigma units). Exits non-zero unless every
cell reported as reproduced equals its published value to within half the printed rounding step
(5e-7) and the counts equal the expected ones.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Nature-Communications-2021-PMC7935989-10.1038--s41467-021-21744-w-serum-bile-acid-levels.csv"
STREAM = HERE / "matlab_randn_rng0.csv"

SIGMA = 0.00141454            # b for HL; half of it for part of the female HL column, a quarter for HO
MEAN = {"HL": 0.01438862, "HO": 0.00794265}
UNIT = SIGMA / 2              # step of the integer offsets (offset cells only)
TOL = 5e-7 + 1e-12            # half the printed rounding step (values have 6 decimals)

# (group, sex column, stream position of the column's first row, divisor of SIGMA)
#   stream position of row i (0-based within the column) = i + shift
RECIPES = [
    ("HL", "male_HL", -26, 1),
    ("HL", "female_HL", 59, 1),
    ("HL", "female_HL", 146, 2),
    ("HO", "male_HO", 557, 4),
    ("HO", "female_HO", 486, 4),
    ("HO", "female_HO", 786, 4),
]
SEX_N = {"male": 329, "female": 256}
SEX_N_HO = {"male": 229, "female": 190}
COLS = {"male_HL": "E", "female_HL": "I", "male_HO": "F", "female_HO": "J"}
ALL_COL = {"HL": "A", "HO": "B"}
MIN_HITS, MAX_GAP, OFFSET_WINDOW, MAX_OFFSET = 8, 6, 8, 20
EXPECTED = {"exact": 441, "offset": 23}
STATS = {}


def load():
    with open(DATA, newline="") as f:
        rd = csv.DictReader(f)
        rows = list(rd)
    cols = {}
    for name in ("male_HL", "female_HL", "male_HO", "female_HO"):
        cols[name] = [(int(r["sheet_row"]), float(r[name])) for r in rows if r[name] != ""]
    with open(STREAM, newline="") as f:
        z = np.array([float(r["randn"]) for r in csv.DictReader(f)])
    return cols, z


def groups(hit):
    """Maximal groups of hit indices (gaps of at most MAX_GAP rows) with at least MIN_HITS hits."""
    idx = np.flatnonzero(hit)
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] - 1 > MAX_GAP:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return [(g[0], g[-1], len(g)) for g in out if len(g) >= MIN_HITS]


def cell_names(group, colname, i):
    sheet_row = i + 2
    sex = colname.split("_")[0]
    cell_sex = f"{COLS[colname]}{sheet_row}"
    n_male = (SEX_N if group == "HL" else SEX_N_HO)["male"]
    cell_all = f"{ALL_COL[group]}{sheet_row if sex == 'male' else n_male + sheet_row}"
    return cell_sex, cell_all


def analyse():
    """Return (exact, offset, other, cols, z): the cells reproduced at the printed precision, the cells
    equal to the generated value plus whole half-sigma units, and the cells inside the matched
    stretches that equal neither."""
    cols, z = load()
    exact, offset, other = [], [], []
    STATS["examined"] = 0                 # non-matching cells looked at as possible offset cells
    for group, colname, shift, div in RECIPES:
        vals = np.array([v for _, v in cols[colname]])
        n = len(vals)
        pos = np.arange(n) + shift
        ok = (pos >= 0) & (pos < len(z))
        gen = np.full(n, np.nan)
        gen[ok] = MEAN[group] + (SIGMA / div) * z[pos[ok]]
        diff = vals - gen
        hit = ok & (np.abs(diff) <= TOL)
        for lo, hi, nh in groups(hit):
            for i in range(lo, hi + 1):
                cs, ca = cell_names(group, colname, i)
                rec = dict(group=group, column=colname, cell_sex=cs, cell_all=ca, stream_position=int(pos[i]),
                           sigma_divisor=div, published=float(vals[i]), generated=float(gen[i]))
                if hit[i]:
                    exact.append(rec)
                    continue
                STATS["examined"] += 1
                k = (vals[i] - gen[i]) / UNIT
                if 1 <= round(k) <= MAX_OFFSET and abs(k - round(k)) * UNIT <= TOL:
                    rec.update(offset_units=int(round(k)), generated=float(gen[i] + round(k) * UNIT))
                    offset.append(rec)
                else:
                    other.append(rec)
        # integer-offset cells just outside a group (within OFFSET_WINDOW rows of its edges)
        for lo, hi, nh in groups(hit):
            for i in list(range(max(0, lo - OFFSET_WINDOW), lo)) + list(range(hi + 1, min(n, hi + 1 + OFFSET_WINDOW))):
                if not ok[i] or hit[i]:
                    continue
                STATS["examined"] += 1
                k = (vals[i] - gen[i]) / UNIT
                if 1 <= round(k) <= MAX_OFFSET and abs(k - round(k)) * UNIT <= TOL:
                    cs, ca = cell_names(group, colname, i)
                    offset.append(dict(group=group, column=colname, cell_sex=cs, cell_all=ca,
                                       stream_position=int(pos[i]), sigma_divisor=div, published=float(vals[i]),
                                       generated=float(gen[i] + round(k) * UNIT), offset_units=int(round(k))))
    # de-duplicate offset cells found twice (inside one group's span and in another's window)
    seen, off2 = set(), []
    for r in sorted(offset, key=lambda r: (r["column"], r["cell_sex"], r["stream_position"])):
        key = (r["column"], r["cell_sex"])
        if key not in seen:
            seen.add(key)
            off2.append(r)
    offset = off2
    return exact, offset, other, cols, z


def main():
    exact, offset, other, cols, z = analyse()

    def write(path, recs, extra=()):
        head = ["group", "column", "cell_sex", "cell_all", "stream_position", "sigma_divisor", *extra,
                "published", "generated", "diff"]
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            for r in sorted(recs, key=lambda r: (r["group"], r["column"], int(r["cell_sex"][1:]), r["stream_position"])):
                d = r["published"] - r["generated"]
                w.writerow([r["group"], r["column"], r["cell_sex"], r["cell_all"], r["stream_position"],
                            r["sigma_divisor"], *[r[e] for e in extra], repr(r["published"]), repr(r["generated"]),
                            0 if d == 0 else f"{d:.2e}"])

    write(HERE / "compare.csv", exact)
    write(HERE / "compare_offset.csv", offset, extra=("offset_units",))

    bad = [r for r in exact + offset if abs(r["published"] - r["generated"]) > TOL]
    per = {}
    for r in exact:
        per.setdefault(r["column"], 0)
        per[r["column"]] += 1
    for k, v in sorted(per.items()):
        print(f"  {k}: {v} cells reproduced")
    print(f"  integer-offset cells (generated + n * sigma/2): {len(offset)} (compare_offset.csv)")
    print(f"  cells inside the matched stretches that do not match: {len(other)} (listed by checks.py)")
    ok_counts = len(exact) == EXPECTED["exact"] and len(offset) == EXPECTED["offset"]
    if bad or not ok_counts:
        print(f"FAILED: {len(bad)} mismatches; counts {len(exact)}/{len(offset)} vs expected "
              f"{EXPECTED['exact']}/{EXPECTED['offset']}")
        sys.exit(1)
    print(f"{len(exact)} of {len(exact)} cells reproduced at the printed precision (6 decimals); "
          f"{len(offset)} of {len(offset)} offset cells reproduced")
    return 0


if __name__ == "__main__":
    main()

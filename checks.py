"""Checks on the sheet that need no random-number generator, plus a few that use the saved
MATLAB stream. Prints numbered observations; the README quotes them."""
import csv
from collections import Counter, defaultdict

import numpy as np

import replay

NAME = replay.DATA
rows = list(csv.DictReader(open(NAME, newline="")))


def col(name):
    return np.array([float(r[name]) for r in rows if r[name] != ""])


exact, offset, other, cols, z = replay.analyse()
HL_all, HO_all, OD_all = col("all_HL"), col("all_HO"), col("all_OD")
HL_m, HL_f, HO_m, HO_f = col("male_HL"), col("female_HL"), col("male_HO"), col("female_HO")

print("1. Layout of sheet FigS3e (three side-by-side copies of HL, HO, OD)")
for g, a, m, f in (("HL", HL_all, HL_m, HL_f), ("HO", HO_all, HO_m, HO_f),
                   ("OD", OD_all, col("male_OD"), col("female_OD"))):
    print(f"   {g}: all={len(a)}, male={len(m)}, female={len(f)}; "
          f"all == male followed by female: {np.array_equal(a, np.concatenate([m, f]))}")
print("   The paper's cohort sizes: 585 HL (329 men, 256 women), 419 HO (229, 190), 103 OD (52, 51).")
print("   Smallest value in any HL/HO/OD column:", min(HL_all.min(), HO_all.min(), OD_all.min()))

print("\n2. Cells reproduced at the printed precision (replay.py), by column and recipe")
for r in exact + offset:
    r["shift"] = int(r["stream_position"]) - (int(r["cell_sex"][1:]) - 2)
tot = Counter((r["column"], r["shift"], r["sigma_divisor"]) for r in exact)
for (c, sh, d), n in sorted(tot.items()):
    sel = [r for r in exact if r["column"] == c and r["shift"] == sh]
    stream = [r["stream_position"] for r in sel]
    rws = [int(r["cell_sex"][1:]) for r in sel]
    print(f"   {c:10s} stream = row index {sh:+d}, sigma/{d}: {n:3d} cells, sheet rows {min(rws)}-{max(rws)}, stream positions {min(stream)}-{max(stream)}")
for g, cols_, allcol in (("HL", ("male_HL", "female_HL"), HL_all), ("HO", ("male_HO", "female_HO"), HO_all)):
    n = sum(1 for r in exact if r["group"] == g)
    print(f"   {g}: {n} of {len(allcol)} values of the 'all' column reproduced ({100 * n / len(allcol):.1f}%); "
          f"OD: 0 of {len(OD_all)}")

for r in other:
    r["shift"] = int(r["stream_position"]) - (int(r["cell_sex"][1:]) - 2)
print("   Stretches (maximal runs of reproduced cells with at most 6 non-matching cells between them):")
by_s = defaultdict(list)
for r in exact:
    by_s[(r["column"], r["shift"], r["sigma_divisor"])].append(int(r["cell_sex"][1:]))
for (c, sh, d), v in sorted(by_s.items()):
    v = sorted(v)
    grp = [[v[0]]]
    for x in v[1:]:
        if x - grp[-1][-1] - 1 > replay.MAX_GAP:
            grp.append([x])
        else:
            grp[-1].append(x)
    for g in grp:
        lo, hi = g[0], g[-1]
        n_off = sum(1 for r in offset if r["column"] == c and r["shift"] == sh and lo - replay.OFFSET_WINDOW <= int(r["cell_sex"][1:]) <= hi + replay.OFFSET_WINDOW)
        n_oth = sum(1 for r in other if r["column"] == c and r["shift"] == sh and lo <= int(r["cell_sex"][1:]) <= hi)
        print(f"   {c:10s} sheet rows {lo}-{hi}, stream {lo - 2 + sh}-{hi - 2 + sh}, sigma/{d}: {len(g)} reproduced, {n_off} offset, {n_oth} other")

print("\n3. Order of the draws used (stream position, 0-based) in the HL columns")
runs = []
for r in sorted((r for r in exact + offset if r["group"] == "HL"), key=lambda r: int(r["stream_position"])):
    p = int(r["stream_position"])
    if runs and runs[-1][0] == r["column"] and p - runs[-1][2] <= 8:
        runs[-1][2] = p
    else:
        runs.append([r["column"], p, p])
print("  ", "; ".join(f"{c} {a}-{b}" for c, a, b in runs))
hl = [int(r["stream_position"]) for r in exact + offset if r["group"] == "HL"]
print(f"   {len(hl)} HL cells use {len(set(hl))} distinct stream positions: the male and female HL columns take turns along "
      f"one stream, positions {min(hl)}-{max(hl)}, with no position used twice.")

print("\n4. The same draws appear in the male and the female HO column")
by = defaultdict(list)
for r in exact + offset:
    if r["group"] == "HO":
        by[int(r["stream_position"])].append(r)
shared = {p: v for p, v in by.items() if len({x["column"] for x in v}) > 1}
equal = sum(1 for v in shared.values() if v[0]["published"] == v[1]["published"])
print(f"   {len(shared)} stream positions (600-630) are used by both male_HO and female_HO; "
      f"the two cells are identical at {equal} of them; the other {len(shared) - equal} differ "
      f"(they are the integer-offset cells below).")
print("   Example: stream position 600 -> male_HO F45 =",
      [x["published"] for x in shared[600] if x["column"] == "male_HO"][0], ", female_HO J116 =",
      [x["published"] for x in shared[600] if x["column"] == "female_HO"][0])

print("\n5. Scale of the draws: free least-squares fit of the reproduced cells (value = a + b*z)")
fits = {}
for (g, c, shift, div) in replay.RECIPES:
    rr = [r for r in exact if r["column"] == c and r["shift"] == shift]
    x = np.array([r["published"] for r in rr])
    zz = z[[r["stream_position"] for r in rr]]
    b, a = np.polyfit(zz, x, 1)
    fits[(c, div)] = (a, b)
    print(f"   {c:10s} shift {shift:+d}: a={a:.7f} b={b:.7f}  (b*{div}={b * div:.7f}, n={len(x)})")
print(f"   Recipe used by replay.py: HL a={replay.MEAN['HL']}, HO a={replay.MEAN['HO']}, b={replay.SIGMA}, "
      f"b/2 for part of the female HL column, b/4 for HO.")

print("\n6. Cells inside the matched stretches that are not reproduced (published, offset from the generated value in sigma)")
for r in sorted(other, key=lambda r: (r["column"], int(r["cell_sex"][1:]))):
    print(f"   {r['column']:10s} {r['cell_sex']:5s} published={r['published']:.6f} generated={r['generated']:.6f} "
          f"offset={(r['published'] - r['generated']) / (replay.SIGMA / r['sigma_divisor']):+.2f} sigma")
print(f"   {len(other)} cells; they sit between reproduced cells at the same stream shift.")

print("\n7. Integer-offset cells: published = generated + n * 0.00070727 (n whole), compare_offset.csv")
print("   n per cell:", ", ".join(f"{r['cell_sex']}:{r['offset_units']}" for r in offset))
# empirical chance rate: how often a cell looks like an offset cell at stream shifts that are not part of the recipes
hits = trials = 0
unit = replay.UNIT
for colname, mean, div in (("male_HL", replay.MEAN["HL"], 1), ("female_HL", replay.MEAN["HL"], 2),
                           ("male_HO", replay.MEAN["HO"], 4), ("female_HO", replay.MEAN["HO"], 4)):
    vals = np.array([v for _, v in cols[colname]])
    for shift in range(-26, 600, 7):
        pos = np.arange(len(vals)) + shift
        ok = (pos >= 0) & (pos < len(z))
        gen = mean + (replay.SIGMA / div) * z[pos[ok]]
        k = (vals[ok] - gen) / unit
        near = (np.abs(k - np.round(k)) * unit <= replay.TOL) & (np.round(k) >= 1) & (np.round(k) <= replay.MAX_OFFSET)
        hits += near.sum()
        trials += ok.sum()
rate = hits / trials
print(f"   Chance rate of a cell looking like an offset cell at a wrong stream shift: {hits}/{trials} = {100 * rate:.2f}% per cell "
      f"(rough, from shifts -26..600 in steps of 7).")
ex = replay.STATS["examined"]
print(f"   {len(offset)} offset cells were found among {ex + len(offset)} non-reproduced cells inside or within "
      f"{replay.OFFSET_WINDOW} rows of the matched stretches; about {rate * (ex + len(offset)):.2f} would be expected by chance.")

print("\n8. What the reproduced cells look like next to the others (same column, same rows)")
for g, m, f, a in (("HL", HL_m, HL_f, HL_all), ("HO", HO_m, HO_f, HO_all)):
    rep = np.array([r["published"] for r in exact if r["group"] == g])
    cl = {r["cell_sex"] for r in exact + offset if r["group"] == g}
    rest = []
    letter = {"male_HL": "E", "female_HL": "I", "male_HO": "F", "female_HO": "J"}
    for c in (("male_HL", "female_HL") if g == "HL" else ("male_HO", "female_HO")):
        rest += [v for rw, v in cols[c] if f"{letter[c]}{rw}" not in cl]
    rest = np.array(rest)
    print(f"   {g}: reproduced n={len(rep)} range {rep.min():.6f}-{rep.max():.6f}, sd {rep.std(ddof=1):.6f}, median {np.median(rep):.6f}; "
          f"others n={len(rest)} range {rest.min():.6f}-{rest.max():.6f}, sd {rest.std(ddof=1):.6f}, median {np.median(rest):.6f}")
for g, a in (("HL", HL_all), ("HO", HO_all), ("OD", OD_all)):
    q = np.percentile(a, [25, 50, 75])
    print(f"   {g} all: n={len(a)} median {q[1]:.6f} (IQR {q[0]:.6f}-{q[2]:.6f}); mean {a.mean():.6f}")

print("\n9. Rows before the first reproduced stretch (not reproduced)")
for c, letter_ in (("male_HL", "E"), ("female_HL", "I"), ("male_HO", "F"), ("female_HO", "J")):
    rws = sorted(int(r["cell_sex"][1:]) for r in exact if r["column"] == c)
    n = len(cols[c])
    print(f"   {c}: {n} rows (sheet rows 2-{n + 1}); reproduced cells lie in sheet rows {rws[0]}-{rws[-1]}; "
          f"{rws[0] - 2} rows above and {n + 1 - rws[-1]} rows below are not reproduced")


print("\n10. The total column of Supplementary Fig. 3 is the sum of the four individual columns, row by row")
ex = list(csv.DictReader(open(replay.HERE / "FigS3a-e_all_columns.csv", newline="")))
def ecol(name, n):
    return np.array([float(r[name]) if r[name] != "" else np.nan for r in ex])[:n]
for g, n in (("HL", 585), ("HO", 419), ("OD", 103)):
    tot_ = ecol(f"FigS3a_{g}", n)
    parts = sum(ecol(f"FigS3{k}_{g}", n) for k in "bcde")
    d = np.abs(tot_ - parts)
    print(f"   {g}: {np.sum(d <= 2.0e-6 + 1e-12)} of {n} rows have a = b + c + d + e within 4 printed steps (max difference {d.max():.1e});"
          f" without e: median difference {np.median(np.abs(tot_ - (parts - ecol(f'FigS3e_{g}', n)))):.6f}")
rep_rows = {int(r["cell_sex"][1:]) for r in exact if r["column"] == "male_HL"}
print(f"   FigS3e (HL, all) holds {sum(1 for r in exact if r['group'] == 'HL')} reproduced cells, so the totals in FigS3a contain them.")

print("\n11. Group medians and quartiles of the total column against the paper's Supplementary Table 2 (HCA species, nM)")
SUPP_TABLE_2 = {"HL": (36.48, 26.36, 52.54), "HO": (28.45, 19.96, 42.96), "OD": (19.53, 11.0, 34.4)}
allok = True
for g, n in (("HL", 585), ("HO", 419), ("OD", 103)):
    v = ecol(f"FigS3a_{g}", n) * 1000
    q = np.percentile(v, [50, 25, 75], method="weibull")
    ok = all(abs(a - b) <= 0.005 + 1e-9 for a, b in zip(q, SUPP_TABLE_2[g]))
    allok &= ok
    print(f"   {g}: sheet (x1000) median {q[0]:.3f} (Q1 {q[1]:.3f}, Q3 {q[2]:.3f}); table {SUPP_TABLE_2[g]}; agree to the printed digits: {ok}")
print("   (quartiles by the (n+1)p rule, numpy method='weibull'; the other numpy methods differ in the third digit)")

print("\n12. Scan of the 'all' columns of FigS3a-FigS3e for six consecutive values that are an affine map of the saved MATLAB stream")
from numpy.lib.stride_tricks import sliding_window_view as swv
L = 6
Zw = swv(z, L)
Zc = Zw - Zw.mean(1, keepdims=True)
Zn = np.sqrt((Zc ** 2).sum(1))
for sheet in ("FigS3a", "FigS3b", "FigS3c", "FigS3d", "FigS3e"):
    for g, n in (("HL", 585), ("HO", 419), ("OD", 103)):
        x = ecol(f"{sheet}_{g}", n)
        xw = swv(x, L)
        xc = xw - xw.mean(1, keepdims=True)
        xn = np.sqrt((xc ** 2).sum(1))
        found = 0
        for i in range(len(xw)):
            if xn[i] == 0:
                continue
            for o in np.flatnonzero((Zc @ xc[i]) / (Zn * xn[i]) > 0.999999):
                b = (Zc[o] @ xc[i]) / (Zc[o] @ Zc[o])
                a = xw[i].mean() - b * Zw[o].mean()
                if b > 0 and np.abs(xw[i] - (a + b * Zw[o])).max() <= 1.0e-6:
                    found += 1
        print(f"   {sheet}_{g}: {found} windows of {L} values match")
print("   Only the FigS3e HL and HO columns match (they are the positive control).")

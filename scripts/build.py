#!/usr/bin/env python3
"""Builds data/*.csv from archive/oghist.xlsx (World Bank historical income classification) and
archive/wb-countries.json (current classification from the World Bank country API).
Cross-checks the latest fiscal year against the API and archive/class.xlsx. Run from the dataset root."""
import csv, json, re, sys
from collections import Counter
import openpyxl

GROUPS = {"L": "low", "LM": "lower-middle", "UM": "upper-middle", "H": "high"}
API_GROUPS = {"Low income": "low", "Lower middle income": "lower-middle", "Upper middle income": "upper-middle", "High income": "high"}
ORDER = ["low", "lower-middle", "upper-middle", "high"]
BASE_YEAR = 2000  # data year for "moves since 2000"

def fail(msg):
    sys.exit("BUILD FAILED: " + msg)

wb = openpyxl.load_workbook("archive/oghist.xlsx", data_only=True)

# ---- classification history
ws = wb["Country Analytical History"]
rows = list(ws.iter_rows(values_only=True))
hdr = next(i for i, r in enumerate(rows) if r[1] == "Bank's fiscal year:")
fy_cols = {}
for c, (f, d) in enumerate(zip(rows[hdr], rows[hdr + 1])):
    if c >= 2 and isinstance(f, str) and re.fullmatch(r"FY\d\d", f):
        yy = int(f[2:]); fy = 2000 + yy if yy < 50 else 1900 + yy
        if d != fy - 2: fail(f"{f}: data year {d} is not fiscal year minus 2")
        fy_cols[c] = (fy, d)
fys = sorted(v[0] for v in fy_cols.values())
if fys != list(range(fys[0], fys[-1] + 1)): fail(f"fiscal years not contiguous: {fys}")
if fys[0] != 1989 or fys[-1] < 2027: fail(f"unexpected fiscal year range {fys[0]}-{fys[-1]}")

long, seen = [], set()
for r in rows[hdr + 2:]:
    code, name = r[0], r[1]
    if not code or not name: continue
    if code in seen: fail(f"duplicate code {code}")
    seen.add(code)
    for c, (fy, dy) in fy_cols.items():
        v = r[c]
        if v is None or v == "..": continue
        v = str(v).strip().rstrip("*")
        if v not in GROUPS: fail(f"{code} FY{fy}: unknown value {r[c]!r}")
        long.append((code, name, fy, dy, GROUPS[v]))
long.sort(key=lambda t: (t[0], t[2]))

# ---- thresholds
ts = wb["Thresholds"]
trows = list(ts.iter_rows(values_only=True))
th = next(i for i, r in enumerate(trows) if r[0] == "Bank's fiscal year:")
labels = {}
for i in range(th + 2, len(trows)):
    if trows[i][0] in ("Low income", "Lower middle income", "Upper middle income", "High income"):
        labels[trows[i][0]] = trows[i]
if len(labels) != 4: fail("threshold rows not found")
def num(s): return int(s.replace(",", ""))
thr = []
for c, f in enumerate(trows[th]):
    if not (isinstance(f, str) and re.fullmatch(r"FY\d\d", f)): continue
    yy = int(f[2:]); fy = 2000 + yy if yy < 50 else 1900 + yy
    if fy < 1989: continue
    dy = trows[th + 1][c]
    low = re.fullmatch(r"<=\s*([\d,]+)", labels["Low income"][c].strip())
    lm = re.fullmatch(r"([\d,]+)\s*-\s*([\d,]+)", labels["Lower middle income"][c].strip())
    um = re.fullmatch(r"([\d,]+)\s*-\s*([\d,]+)", labels["Upper middle income"][c].strip())
    hi = re.fullmatch(r">\s*([\d,]+)", labels["High income"][c].strip())
    if not (low and lm and um and hi): fail(f"{f}: cannot parse thresholds")
    a, b, c2, d2 = num(low[1]), (num(lm[1]), num(lm[2])), (num(um[1]), num(um[2])), num(hi[1])
    if not (b[0] == a + 1 and c2[0] == b[1] + 1 and d2 == c2[1]): fail(f"{f}: thresholds do not tile")
    thr.append((fy, dy, a, b[1], c2[1]))
if [t[0] for t in thr] != fys: fail("threshold years differ from classification years")

# ---- current classification from the API
api = json.load(open("archive/wb-countries.json"))[1]
cur = []
for x in api:
    if x["region"]["value"] == "Aggregates": continue
    cur.append((x["id"], x["name"].strip(), x["region"]["value"].strip(), API_GROUPS[x["incomeLevel"]["value"]], x["lendingType"]["value"].strip()))
cur.sort()
latest = fys[-1]
hist_latest = {t[0]: t[4] for t in long if t[2] == latest}
bad = [(c[0], c[3], hist_latest.get(c[0])) for c in cur if hist_latest.get(c[0]) != c[3]]
if bad: print("NOTE: API differs from OGHIST latest year:", bad)
if len(bad) > 3: fail("API and OGHIST disagree for more than 3 economies")
cw = openpyxl.load_workbook("archive/class.xlsx", data_only=True)["List of economies"]
cls = {r[1]: r for r in cw.iter_rows(min_row=2, values_only=True) if r[1] and r[2]}
for c in cur:
    if c[0] in cls and API_GROUPS[cls[c[0]][3]] != c[3]: print("NOTE: CLASS differs from API for", c[0])
if len(cur) < 200: fail("too few economies in API")

# ---- derived tables
counts = Counter((t[2], t[4]) for t in long)
fy_counts = [(fy, dy, *[counts[(fy, g)] for g in ORDER]) for fy, dy, *_ in thr]
rk = {g: i for i, g in enumerate(ORDER)}
base_fy = BASE_YEAR + 2
byc = {}
for t in long: byc.setdefault(t[0], {})[t[2]] = t
moves = Counter(); movers = []
for code, d in byc.items():
    if base_fy in d and latest in d:
        diff = rk[d[latest][4]] - rk[d[base_fy][4]]
        key = "up 2 or 3 groups" if diff >= 2 else "up 1 group" if diff == 1 else "down" if diff < 0 else "no change"
        moves[key] += 1; movers.append((code, d[latest][1], d[base_fy][4], d[latest][4], diff))
order = ["up 2 or 3 groups", "up 1 group", "no change", "down"]
def w(path, header, rows_):
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, lineterminator="\n"); wr.writerow(header); wr.writerows(rows_)
w("data/income-groups.csv", ["iso3", "economy", "fiscal_year", "data_year", "income_group"], long)
w("data/thresholds.csv", ["fiscal_year", "data_year", "low_max", "lower_middle_max", "upper_middle_max"], thr)
w("data/current-classification.csv", ["iso3", "economy", "region", "income_group", "lending_category"], cur)
w("data/economies-by-group.csv", ["fiscal_year", "data_year", *[g.replace("-", "_") for g in ORDER]], fy_counts)
w("data/moves-since-2000.csv", ["move", "economies"], [(k, moves[k]) for k in order])
w("data/moves-since-2000-by-economy.csv", ["iso3", "economy", "income_group_fy2002", f"income_group_fy{latest}", "groups_moved"], sorted(movers))
print(f"rows {len(long)}; economies {len(seen)}; FY{fys[0]}-FY{latest}; current {len(cur)}; moves {dict(moves)}")

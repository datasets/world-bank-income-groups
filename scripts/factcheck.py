#!/usr/bin/env python3
"""Recomputes every number quoted in README.md, datapackage.json descriptions and PROMOTION.md straight from data/*.csv. Run from the dataset root."""
import csv
L = list(csv.DictReader(open("data/income-groups.csv")))
G = {int(r["fiscal_year"]): r for r in csv.DictReader(open("data/economies-by-group.csv"))}
T = {int(r["fiscal_year"]): r for r in csv.DictReader(open("data/thresholds.csv"))}
M = list(csv.DictReader(open("data/moves-since-2000-by-economy.csv")))
C = list(csv.DictReader(open("data/current-classification.csv")))
for fy in (1989, 2002, 2003, 2027): print(fy, {k: int(v) for k, v in G[fy].items()})
print("low peak", max(G.items(), key=lambda kv: int(kv[1]["low"]))[0], max(int(v["low"]) for v in G.values()))
print("rows", len(L), "economies", len({r["iso3"] for r in L}), "current", len(C))
print("thresholds 1989", T[1989], "2027", T[2027])
print("both years", len(M), "up", sum(int(r["groups_moved"]) > 0 for r in M), "same", sum(int(r["groups_moved"]) == 0 for r in M),
      "down", [r["economy"] for r in M if int(r["groups_moved"]) < 0], "2+", [r["economy"] for r in M if int(r["groups_moved"]) >= 2])
by = {}
for r in L: by.setdefault(r["iso3"], {})[int(r["fiscal_year"])] = r["income_group"]
for k in ("CHN", "IND", "IDN", "VNM", "RUS"): print(k, {y: by[k].get(y) for y in (1989, 2002, 2027)})
print("high in current API list", sum(r["income_group"] == "high" for r in C))

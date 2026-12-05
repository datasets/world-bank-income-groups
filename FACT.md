# Fact check: world-bank-income-groups

Claims to verify: every number in README.md (lede, What stands out, Data, Caveats), the datapackage.json description and the two view descriptions and chart labels; PACK.md (`releases/datasets/world-bank-income-groups/PROMOTION.md` in the Factory repo) repeats them.

Recompute from the CSVs and the archived workbook (dataset root):

```sh
python3 scripts/factcheck.py
```

Check against the archive too: `archive/oghist.xlsx` sheet "Country Analytical History" (letters L, LM, UM, H per economy and fiscal year; `..` is unclassified) and sheet "Thresholds" (rows "Low income" ... "High income"); `archive/wb-countries.json` and `archive/class.xlsx` for current group, region and lending; the licence quotes against `archive/wb-terms-of-use-for-datasets.html` and `archive/wb-data-catalog-page.html`; `python3 scripts/build.py` reruns with its checks passing.

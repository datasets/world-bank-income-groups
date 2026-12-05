# Provenance

All files were fetched on 2026-12-04 by `scripts/fetch.mjs` with the User-Agent `datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)`. `archive/sources.json` lists the files of the latest fetch with sizes and SHA-256 hashes; each refresh replaces them. The table is the first release. No page needed redaction (no API tokens found).

| File | URL | sha256 |
|---|---|---|
| `wb-data-catalog-page.html` | https://datacatalog.worldbank.org/search/dataset/0037712 | `cad74727d7b859020092a633269d88a9706dd8bd4bcbdcb0f780695afc3c42a3` |
| `oghist.xlsx` | https://datacatalogfiles.worldbank.org/ddh-published/0037712/DR0095334/OGHIST_2026_10_08.xlsx | `a4024eb8052150155034559daf053aabbc16336d8290efeb5629e6eeb6515a60` |
| `class.xlsx` | https://datacatalogfiles.worldbank.org/ddh-published/0037712/DR0095333/CLASS_2026_10_08.xlsx | `f164422e0c9868d12775727c88fc5fc4242512acc4006cc501fbcc5792c96b5d` |
| `wb-countries.json` | https://api.worldbank.org/v2/country?format=json&per_page=400 | `c9acf3932785191a649cbc04c3056af4cf64a236e5c3b49d49be25ddb0440bce` |
| `wb-terms-of-use-for-datasets.html` | https://www.worldbank.org/ext/en/legal/terms-conditions/datasets | `59bab5d8c2577d27d52c8a8b96707ad0b510ddc1fbb84916937e22e130d4d008` |
| `wb-public-licenses.html` | https://datacatalog.worldbank.org/public-licenses | `f7106582fe705d8ea31c2bd7ef726636942b870104a88d882563b16bcece3910` |

## Which workbook

The brief's link `OGHIST.xlsx` (https://datacatalogfiles.worldbank.org/ddh-published/0037712/DR0090754/OGHIST.xlsx; HEAD gives 403, GET works) is the undated copy and is stale: its history stops at fiscal 2025 (data year 2023). The Data Catalog page links a dated copy, `OGHIST_2026_10_08.xlsx`, that reaches fiscal 2027 (data year 2025) and matches the country API for every economy. `scripts/fetch.mjs` reads the newest dated link from the catalog page. `class.xlsx` (CLASS_2026_10_08.xlsx, "current classification by income") is kept only as a cross-check of the API.

Sheets used from the workbook: "Country Analytical History" (income group per economy and fiscal year) and "Thresholds" (the "Analytical Classifications" rows). The "Parameters" sheet in the workbook is stale (it still shows FY21) and is not used. Operational category changes and the indebtedness history are not used.

## Licence

Terms of Use for Datasets (https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets, archived as `wb-terms-of-use-for-datasets.html`):

> Unless specifically labeled otherwise, these Datasets are provided to you under a Creative Commons Attribution 4.0 International License (CC BY 4.0), with the additional terms below. ... When you download or use the Datasets, you are agreeing to comply with the terms of a CC BY 4.0 license, and also agreeing to the following mandatory and binding addition: Any and all disputes arising under this License that cannot be settled amicably shall be resolved in accordance with the following procedure: [non-binding mediation, then arbitration under the UNCITRAL rules] ... You agree to provide attribution to The World Bank and its data providers in the following format: The World Bank: Dataset name: Data source (if known). When sharing or facilitating access to the Datasets, you agree to include the same acknowledgment requirement in any sub-licenses of the data that you grant, and a requirement that any sub-licensees do the same.

The dataset's own Data Catalog page (`wb-data-catalog-page.html`): "License : Creative Commons Attribution 4.0. This dataset is licensed under Creative Commons Attribution 4.0". The Data Catalog's licence page (`wb-public-licenses.html`) says CC BY 4.0 "allows users to copy, modify and distribute data in any format for any purpose, including commercial use." The same terms bar implying World Bank endorsement or association.

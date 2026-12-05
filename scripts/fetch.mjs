// Fetches the World Bank sources into archive/ and records size and SHA-256 in archive/sources.json.
//   - OGHIST xlsx: "Historical classification by income, lending, and fragile status" (the producer's own file).
//     The undated link OGHIST.xlsx lags the dated one (it stopped at FY25 when OGHIST_2026_10_08.xlsx reached FY27),
//     so the newest dated OGHIST_yyyy_mm_dd.xlsx link on the Data Catalog page is used.
//   - CLASS xlsx: current classification (cross-check only).
//   - Country API: current income group, region and lending category.
//   - Terms pages (archived for provenance; failing to refetch one is not fatal).
// Run from the dataset root: node scripts/fetch.mjs
import { writeFileSync, readFileSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";

const UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)";
const PAGE = "https://datacatalog.worldbank.org/search/dataset/0037712";

async function get(url, tries = 4) {
  let err;
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(url, { headers: { "User-Agent": UA }, signal: AbortSignal.timeout(90000) });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return Buffer.from(await res.arrayBuffer());
    } catch (e) { err = e; await new Promise((r) => setTimeout(r, 2000 * (i + 1))); }
  }
  throw new Error(`${url}: ${err.message}`);
}
const old = existsSync("archive/sources.json") ? JSON.parse(readFileSync("archive/sources.json", "utf8")) : { files: [] };
const files = [];
async function save(name, url, required = true) {
  let buf;
  try { buf = await get(url); } catch (e) {
    if (required) throw e;
    console.warn(`kept archived copy of ${name}: ${e.message}`);
    const prev = old.files.find((f) => f.name === name);
    if (prev) files.push(prev);
    return existsSync(`archive/${name}`) ? readFileSync(`archive/${name}`) : null;
  }
  writeFileSync(`archive/${name}`, buf);
  files.push({ name, url, bytes: buf.length, sha256: createHash("sha256").update(buf).digest("hex") });
  console.log(name, buf.length);
  return buf;
}

const page = (await save("wb-data-catalog-page.html", PAGE)).toString("utf8");
const links = [...new Set([...page.matchAll(/https:\/\/datacatalogfiles\.worldbank\.org\/ddh-published\/0037712\/[A-Za-z0-9]+\/(OGHIST[A-Za-z0-9_]*|CLASS[A-Za-z0-9_]*)\.xlsx/g)].map((m) => m[0]))];
const dated = (stem) => links.filter((u) => new RegExp(`/${stem}_\\d{4}_\\d{2}_\\d{2}\\.xlsx$`).test(u)).sort((a, b) => a.match(/(\d{4}_\d{2}_\d{2})\.xlsx/)[1].localeCompare(b.match(/(\d{4}_\d{2}_\d{2})\.xlsx/)[1])).pop();
const og = dated("OGHIST");
const cl = dated("CLASS");
if (!og || !cl) throw new Error(`no dated OGHIST/CLASS link found among ${JSON.stringify(links)}`);
await save("oghist.xlsx", og);
await save("class.xlsx", cl);
await save("wb-countries.json", "https://api.worldbank.org/v2/country?format=json&per_page=400");
await save("wb-terms-of-use-for-datasets.html", "https://www.worldbank.org/ext/en/legal/terms-conditions/datasets", false);
await save("wb-public-licenses.html", "https://datacatalog.worldbank.org/public-licenses", false);
writeFileSync("archive/sources.json", JSON.stringify({ files }, null, 2) + "\n");

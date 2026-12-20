# Data sources

Written by `python src/download.py`. Every number below was measured from the downloaded file, not typed by hand.
The raw files live in `data/raw/` and are not uploaded to GitHub (too big). Run the script to get them.

## File A: Medicare Part D Spending by Drug

| Item | Value |
|---|---|
| Publisher | Centers for Medicare & Medicaid Services (CMS), data.cms.gov |
| Data year | 2024 (file holds 5 years: 2020-2024) |
| Landing page | https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug/medicare-part-d-spending-by-drug |
| Download link | https://data.cms.gov/sites/default/files/2026-06/98218f98-166c-4723-8438-c344a4ef96a6/DSD_PTD_RY26_P04_V10_DY24_BGM.csv |
| File name | `data/raw/DSD_PTD_RY26_P04_V10_DY24_BGM.csv` |
| Downloaded on | 2026-12-16 |
| File size | 5.3 MB |
| Rows (not counting the header) | 14,536 |
| Columns | 46 |
| SHA-256 fingerprint | `5dcc9d7bd7d7f88d9f6b24485c06d961ed6d70f9aa6deffa50dd47a6854c2a55` |

**What one row means (grain):** One row per **brand name + generic name + manufacturer**. Each drug also has an **"Overall" row** (`Mftr_Name = Overall`) that adds up all its manufacturers. Use Overall rows for drug totals and manufacturer rows only for manufacturer questions; mixing them counts the same money twice.

## File B: Medicare Part D Prescribers - by Geography and Drug

| Item | Value |
|---|---|
| Publisher | Centers for Medicare & Medicaid Services (CMS), data.cms.gov |
| Data year | 2024 |
| Landing page | https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-geography-and-drug |
| Download link | https://data.cms.gov/sites/default/files/2026-05/3e80b44e-5a87-4414-959a-b6a7c8c18720/MUP_DPR_RY26_P04_V10_DY24_Geo.csv |
| File name | `data/raw/MUP_DPR_RY26_P04_V10_DY24_Geo.csv` |
| Downloaded on | 2026-12-16 |
| File size | 14.3 MB |
| Rows (not counting the header) | 117,661 |
| Columns | 22 |
| SHA-256 fingerprint | `c84a834ffb34fa1e46c6b8566d1e89d87f40390120393342e050f7203ef3ed68` |

**What one row means (grain):** One row per **place + brand name + generic name**, where the place is either the whole country (`Prscrbr_Geo_Lvl = National`) or one state (`State`). Careful: the `State` level also includes territories (e.g. Puerto Rico, Guam), Armed Forces codes, "Foreign Country" and "Unknown", so a 50-state comparison must filter those out. Small counts (1 to 10) are hidden by CMS and appear as blanks, mostly in `Tot_Benes` and the `GE65_*` (age 65+) columns.

## Things to remember about this data

- **Spending is gross**: it is before the secret discounts (rebates) drug makers pay back, so real net cost is lower.
- **Hidden small numbers**: CMS blanks out counts from 1 to 10 to protect privacy. We load blanks as NULL (unknown), never as 0.
- **No patient or doctor names**: File B is already added up to national and state level.
- **The SHA-256 fingerprint** changes if even one byte of a file changes, so it proves which exact file we used.

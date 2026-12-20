# Medicare Prescription Cost Analysis

Which drugs drive Medicare Part D spending, how much could switching from brand-name drugs to generics save, and how do states differ? This project answers those questions with SQL (DuckDB) and Python, using free data from CMS.

> **Status:** Phases 0-1 done (setup, data downloaded). Results, dashboard and memo come in later phases. Every number in this README will come from a file in `outputs/`.

## Questions
1. Which drugs drive spending, and which are getting more expensive fastest?
2. How much could be saved if brand-name drugs were replaced by generics?
3. How do states differ in generic use and opioid prescribing?
4. Is higher generic use linked to lower cost per prescription? (statistical test)

## Setup (Mac / Linux)
```bash
python3.12 -m venv .venv          # any Python 3.11+ works
source .venv/bin/activate
pip install -r requirements.txt
python -c "import duckdb, pandas, scipy; print('setup ok')"
```

## Get the data
```bash
python src/download.py            # downloads both CMS files into data/raw/ and writes data/SOURCES.md
```
The raw files are not stored on GitHub (too big). See [data/SOURCES.md](data/SOURCES.md) for exactly which files are used.

## Progress
- [x] Phase 0: Setup
- [x] Phase 1: Get the data
- [ ] Phase 2: Load, check and profile
- [ ] Phase 3: SQL staging, marts and tests
- [ ] Phase 4: Analysis and statistics
- [ ] Phase 5: Dashboard
- [ ] Phase 6: Memo, README, demo

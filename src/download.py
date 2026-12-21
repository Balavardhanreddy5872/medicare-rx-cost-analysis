"""
Phase 1: download the two CMS data files and write data/SOURCES.md.

Run from the project folder:
    python src/download.py            # downloads anything missing, then writes SOURCES.md
    python src/download.py --force    # downloads both files again

What it does, step by step:
  1. Downloads each CSV into data/raw/ (skips files that are already there).
  2. If a download fails, prints the steps to download it by hand.
  3. Checks each file looks right (has a header and the drug-name columns).
  4. Measures each file (size, rows, columns, SHA-256 fingerprint).
  5. Writes those real measurements into data/SOURCES.md.

The download links are pinned to the exact files this project uses, so anyone
who runs this gets the same data. To move to a newer release, open the landing
page, copy the new CSV link and paste it into SOURCES below.
"""

import argparse
import csv
import hashlib
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT / "data" / "raw"
SOURCES_MD = PROJECT / "data" / "SOURCES.md"

# The two datasets this project uses. "grain" = what one row means.
SOURCES = [
    {
        "key": "A",
        "title": "Medicare Part D Spending by Drug",
        "data_year": "2024 (file holds 5 years: 2020-2024)",
        "landing_page": "https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug/medicare-part-d-spending-by-drug",
        "url": "https://data.cms.gov/sites/default/files/2026-06/98218f98-166c-4723-8438-c344a4ef96a6/DSD_PTD_RY26_P04_V10_DY24_BGM.csv",
        "must_have_columns": ["Brnd_Name", "Gnrc_Name", "Mftr_Name"],
        "grain": (
            "One row per **brand name + generic name + manufacturer**. "
            "Each drug also has an **\"Overall\" row** (`Mftr_Name = Overall`) that adds up all its manufacturers. "
            "Use Overall rows for drug totals and manufacturer rows only for manufacturer questions; "
            "mixing them counts the same money twice."
        ),
    },
    {
        "key": "B",
        "title": "Medicare Part D Prescribers - by Geography and Drug",
        "data_year": "2024",
        "landing_page": "https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-geography-and-drug",
        "url": "https://data.cms.gov/sites/default/files/2026-05/3e80b44e-5a87-4414-959a-b6a7c8c18720/MUP_DPR_RY26_P04_V10_DY24_Geo.csv",
        "must_have_columns": ["Prscrbr_Geo_Lvl", "Brnd_Name", "Gnrc_Name"],
        "grain": (
            "One row per **place + brand name + generic name**, where the place is either the whole country "
            "(`Prscrbr_Geo_Lvl = National`) or one state (`State`). Careful: the `State` level also includes "
            "territories (e.g. Puerto Rico, Guam), Armed Forces codes, \"Foreign Country\" and \"Unknown\", "
            "so a 50-state comparison must filter those out. Small counts (1 to 10) are hidden by CMS and appear as "
            "blanks, mostly in `Tot_Benes` and the `GE65_*` (age 65+) columns."
        ),
    },
]


def file_name(source):
    """The file name is the last part of the download link."""
    return source["url"].rsplit("/", 1)[-1]


def download(source, dest):
    """Download one file. Saves to a temporary .part file first, so a broken
    download never leaves a half-finished CSV behind."""
    part = dest.with_suffix(dest.suffix + ".part")
    request = urllib.request.Request(source["url"], headers={"User-Agent": "medicare-rx-cost-analysis/1.0"})
    print(f"  Downloading {dest.name} ...")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            # A moved or broken link on data.cms.gov does not give an error: it
            # redirects to a normal web page. So we refuse anything that is HTML.
            content_type = response.headers.get("Content-Type", "")
            if "html" in content_type.lower():
                raise ValueError(f"the link returned a web page ({content_type}), not a CSV file; it has probably moved")
            with open(part, "wb") as out:
                done = 0
                next_report = 0
                while chunk := response.read(1024 * 1024):
                    out.write(chunk)
                    done += len(chunk)
                    if done >= next_report:
                        print(f"    {done / 1e6:,.0f} MB", flush=True)
                        next_report += 25 * 1024 * 1024
    except BaseException:
        part.unlink(missing_ok=True)  # never leave half a file behind
        raise
    part.rename(dest)
    print(f"  Saved {dest.relative_to(PROJECT)}")


def print_manual_steps(source, dest, error):
    print(f"\n  Could not download file {source['key']} automatically ({error}).")
    print("  Download it by hand instead:")
    print(f"    1. Open {source['landing_page']}")
    print(f"    2. Pick the {source['data_year'].split(' ')[0]} data and click Download (CSV).")
    print(f"    3. Save it as {dest.relative_to(PROJECT)}")
    print("    4. Run this script again. It will skip the download and fill in SOURCES.md.\n")


def measure(path, must_have_columns):
    """Read the file once and collect facts about it: size, rows, columns,
    a fingerprint (SHA-256) and whether the expected columns are there."""
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1024 * 1024):
            sha.update(block)

    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        reader = csv.reader(f)
        header = next(reader, [])
        rows = sum(1 for _ in reader)

    missing = [c for c in must_have_columns if c not in header]
    return {
        "size_mb": path.stat().st_size / 1e6,
        "rows": rows,
        "columns": len(header),
        "sha256": sha.hexdigest(),
        "downloaded_on": datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d"),
        "missing": missing,
    }


def write_sources_md(results):
    lines = [
        "# Data sources",
        "",
        "Written by `python src/download.py`. Every number below was measured from the downloaded file, not typed by hand.",
        "The raw files live in `data/raw/` and are not uploaded to GitHub (too big). Run the script to get them.",
        "",
    ]
    for source, facts in results:
        lines += [
            f"## File {source['key']}: {source['title']}",
            "",
            "| Item | Value |",
            "|---|---|",
            "| Publisher | Centers for Medicare & Medicaid Services (CMS), data.cms.gov |",
            f"| Data year | {source['data_year']} |",
            f"| Landing page | {source['landing_page']} |",
            f"| Download link | {source['url']} |",
            f"| File name | `data/raw/{file_name(source)}` |",
            f"| Downloaded on | {facts['downloaded_on']} |",
            f"| File size | {facts['size_mb']:,.1f} MB |",
            f"| Rows (not counting the header) | {facts['rows']:,} |",
            f"| Columns | {facts['columns']} |",
            f"| SHA-256 fingerprint | `{facts['sha256']}` |",
            "",
            f"**What one row means (grain):** {source['grain']}",
            "",
        ]
    lines += [
        "## Things to remember about this data",
        "",
        "- **Spending is gross**: it is before the secret discounts (rebates) drug makers pay back, so real net cost is lower.",
        "- **Hidden small numbers**: CMS blanks out counts from 1 to 10 to protect privacy. We load blanks as NULL (unknown), never as 0.",
        "- **No patient or doctor names**: File B is already added up to national and state level.",
        "- **The SHA-256 fingerprint** changes if even one byte of a file changes, so it proves which exact file we used.",
        "",
    ]
    SOURCES_MD.write_text("\n".join(lines))
    print(f"\nWrote {SOURCES_MD.relative_to(PROJECT)}")


def main():
    parser = argparse.ArgumentParser(description="Download the CMS files and write data/SOURCES.md")
    parser.add_argument("--force", action="store_true", help="download again even if the files exist")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    results, problems = [], []

    for source in SOURCES:
        dest = RAW_DIR / file_name(source)
        print(f"\nFile {source['key']}: {source['title']}")
        if dest.exists() and not args.force:
            print(f"  Already downloaded: {dest.relative_to(PROJECT)}")
        else:
            try:
                download(source, dest)
            except Exception as error:  # network down, link moved, etc.
                print_manual_steps(source, dest, error)
                problems.append(f"File {source['key']} is missing")
                continue

        facts = measure(dest, source["must_have_columns"])
        print(f"  {facts['size_mb']:,.1f} MB, {facts['rows']:,} rows, {facts['columns']} columns")
        if facts["rows"] == 0 or facts["missing"]:
            problems.append(
                f"File {source['key']} looks wrong (rows={facts['rows']}, missing columns={facts['missing']}). "
                "Run again with --force to download it fresh."
            )
        results.append((source, facts))

    if problems:
        print("\nNot finished:")
        for p in problems:
            print(f"  - {p}")
        print("SOURCES.md was not written. Fix the problems above and run again.")
        sys.exit(1)

    write_sources_md(results)
    print("Phase 1 check passed: both files are in data/raw/ and SOURCES.md is filled in.")


if __name__ == "__main__":
    main()

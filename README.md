# MILSTRIND — Military Strength Index RunBook

Automated pipeline that scrapes the [Global Firepower](https://www.globalfirepower.com/countries-listing.php) annual military strength ranking, extracts the PwrIndx score for all countries, updates the master dataset, and generates standardised SIMBA output files.

---

## What It Does

- Navigates GFP listing page using **Selenium stealth** (mimics human scrolling)
- Detects the **data year dynamically** from the page heading (e.g. "2026 Military Strength Ranking")
- Parses **all country cards** — extracts country name + PwrIndx value
- Maps each country name to its **ISO3 code** via `config.SITE_NAME_TO_ISO3`
- **Handles new countries automatically** — if GFP adds a new country not in config, it is appended as a new column at the end of the master with a temporary code and a clear warning in the logs
- **Updates the master CSV** — overwrites the year row if it exists, appends if new (always trusts the source)
- Generates **DATA CSV + DATA XLSX + META XLSX + ZIP** in a timestamped output subfolder
- Copies all files to an **`output/latest/`** folder that always holds the most recent run

---

## File Structure

```
MILSTRIND_RunBook/
├── config.py           # All constants: paths, series definitions, column mappings, metadata
├── scraper.py          # Selenium stealth browser — navigates + scrolls GFP page, saves HTML
├── extractor.py        # Parses HTML -> year + PwrIndx values -> updates master CSV
├── file_generator.py   # Generates DATA CSV, DATA XLSX, META XLSX, ZIP + copies to latest/
├── orchestrator.py     # Wires all steps together, logging, error handling
├── main.py             # Entry point: python main.py
│
├── Master Data/
│   └── Master_MILSTRIND_DATA.csv   # Source of truth — updated in-place each run
│
├── downloads/
│   └── {TIMESTAMP}/
│       └── GFP_listing_{TIMESTAMP}.html   # Raw HTML saved per run
│
├── output/
│   ├── {TIMESTAMP}/
│   │   ├── MILSTRIND_ANNUAL_DATA_{TIMESTAMP}.csv
│   │   ├── MILSTRIND_ANNUAL_DATA_{TIMESTAMP}.xlsx
│   │   ├── MILSTRIND_ANNUAL_META_{TIMESTAMP}.xlsx
│   │   └── MILSTRIND_ANNUAL_{TIMESTAMP}.zip
│   └── latest/                            # Always contains most recent run's files
│
└── Project_information/
    ├── MILSTRIND_RunBook.xlsx             # Manual data reference
    ├── MILSTRIND_DATA_20230907.xlsx       # Historical sample
    ├── MILSTRIND_DATA_20230907 - DATA.csv # Historical sample (CSV)
    ├── information.txt                    # Project brief / instructions
    ├── section.txt                        # Sample GFP HTML (country listing section)
    └── image1.png                         # GFP page screenshot reference
```

---

## Master CSV Layout

```
Row 0:  [empty] | MILSTRIND.USA.A | MILSTRIND.RUS.A | ... (series codes)
Row 1:  [empty] | Military Strength Index for country: United States | ... (descriptions)
Row 2:  2023    | 0.0712          | 0.0714          | ...
Row 3:  2024    | 0.0699          | 0.0702          | ...
Row 4:  2025    | 0.0744          | 0.0788          | ...
Row 5:  2026    | 0.0741          | 0.0791          | ...
```

- Rows 0 and 1 are **header rows** — only extended when a new country is detected
- Each run **only modifies the year row** that matches the scraped year
- All other year rows are **never touched**
- Column order is **absolute** — defined in `config.SERIES_DEFINITIONS`

---

## New Country Handling

When GFP adds a country that is not in `config.SERIES_DEFINITIONS`:

1. The pipeline **does not skip or crash** — it handles it automatically
2. A **new column is appended** to the end of the master with a temporary code (e.g. `MILSTRIND.WXX.A`)
3. The description is flagged: `Military Strength Index for country: Wakanda [NEW - assign ISO3]`
4. The PwrIndx value is written into the correct year row
5. **Clear warnings are logged:**

```
*** NEW COUNTRY/IES DETECTED: 1 ***
  These will be appended to the master as new columns.
  Add them to SERIES_DEFINITIONS in config.py with the correct ISO3 code.

  NEW: "Wakanda"  PwrIndx=0.9999
  NEW COUNTRY ADDED TO MASTER: "Wakanda" -> temp code "WXX"
  ACTION REQUIRED: Add proper ISO3 to SERIES_DEFINITIONS in config.py
```

**Action required after a new country appears:**
1. Find the correct ISO3 code for the country
2. Add it to `SERIES_DEFINITIONS` in `config.py` with the proper aliases
3. Rename the temp column header in `Master_MILSTRIND_DATA.csv` to the correct code
4. Next run it will be treated as a known country

---

## Output Files

| File | Description |
|---|---|
| `MILSTRIND_ANNUAL_DATA_{ts}.csv` | Same layout as master — 2 header rows + data rows |
| `MILSTRIND_ANNUAL_DATA_{ts}.xlsx` | Same as CSV but Excel format |
| `MILSTRIND_ANNUAL_META_{ts}.xlsx` | One row per series: CODE, DESCRIPTION, FREQUENCY, PROVIDER, etc. |
| `MILSTRIND_ANNUAL_{ts}.zip` | ZIP containing all three files above |

---

## Running

```bash
python main.py
```

**Requirements** (pre-installed in Docker):
- `selenium`, `selenium-stealth`
- `beautifulsoup4`, `lxml`
- `pandas`, `openpyxl`
- Google Chrome stable

**Docker environment:**
- Script folder mounted at `/app`
- Output folder mounted at `/app/output`
- `HEADLESS_MODE = True` always

---

## Key Design Decisions

| Decision | Reason |
|---|---|
| Selenium stealth only (no direct requests) | GFP blocks simple HTTP clients |
| Match by country long name, not GFP 3-letter code | GFP codes (`SKO`, `UKD`, `GER`) differ from ISO3 |
| `SERIES_DEFINITIONS` stored in `config.py` | Column order is absolute — must never change unless master changes |
| New countries auto-appended, not dropped | No data is silently lost — operator is alerted and can assign proper ISO3 |
| Overwrite year row, never delete other rows | Surgical master update — all other years untouched |
| Always trust source | GFP may update values within a year; re-running overwrites with latest |
| "Beliz" alias for Belize | GFP has a known typo on their site |

---

## Series Code Format

```
MILSTRIND.{ISO3}.A
```

Example: `MILSTRIND.USA.A` — Military Strength Index, United States, Annual

Temporary codes for new/unrecognised countries follow the pattern `MILSTRIND.{XXX}.A` where `XXX` is derived from the country name until a proper ISO3 is assigned.

---

## Cron Config Entry

```json
{
  "name": "MILSTRIND",
  "enabled": true,
  "schedule": {
    "days_of_week": ["monday", "thursday"],
    "hour": 15,
    "minute": 0
  },
  "description": "Scrapes Global Firepower annual military strength PwrIndx for all ranked countries"
}
```

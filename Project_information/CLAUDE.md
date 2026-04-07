# CLAUDE.md — MILSTRIND RunBook Context

This file gives Claude Code full context to resume work on this project without repeating prior conversation.

---

## Project Summary

**Runbook:** MILSTRIND — Military Strength Index  
**Source:** https://www.globalfirepower.com/countries-listing.php  
**Data:** Annual PwrIndx score per country (lower = stronger). 145 countries.  
**Architecture:** Follows the SIMBA pipeline standard (same pattern as `Runbook_RELPRCLVLINDX` and `JGBH_JMOF_BH_Runbook`)

---

## Reference Projects

| Project | Path | What to learn from it |
|---|---|---|
| RELPRCLVLINDX | `D:\Projects\SIMBA-RUNBOOKS\Runbook_RELPRCLVLINDX\` | Primary architecture model — `config.py` SERIES_DEFINITIONS pattern, `file_generator.py` DATA+META+ZIP layout |
| JGBH_JMOF_BH | `D:\Projects\SIMBA-RUNBOOKS\JGBH_JMOF_BH_Runbook\` | Master update pattern — surgical row update without disturbing other data |

---

## Pipeline Files

| File | Role |
|---|---|
| `config.py` | Single source of truth — all 145 `SERIES_DEFINITIONS`, paths, metadata defaults |
| `scraper.py` | Selenium stealth — navigates + scrolls GFP page, saves HTML to `downloads/{timestamp}/` |
| `extractor.py` | BeautifulSoup parser — extracts year from `h1.textJumbo`, PwrIndx from `.recordsetContainer` cards, updates master |
| `file_generator.py` | Generates DATA CSV + XLSX, META XLSX, ZIP; copies to `output/latest/` |
| `orchestrator.py` | Wires steps, logging via `logging.basicConfig(stream=sys.stdout)` |
| `main.py` | `sys.exit(main())` entry point |

---

## Master File

**Path:** `Master Data/Master_MILSTRIND_DATA.csv`  
**Layout:**
- Row 0: series codes (`MILSTRIND.USA.A`, `MILSTRIND.RUS.A`, ...)
- Row 1: descriptions (`Military Strength Index for country: United States`, ...)
- Row 2+: one row per year (2023, 2024, 2025, 2026, ...)

**Update rule:** Only the matching year row is modified. Rows 0 and 1 never touched. Always trust the source — re-running the same year overwrites with latest values.

---

## config.py Key Structures

```python
# 145 entries — (ISO3, [site_name_aliases], description_label)
SERIES_DEFINITIONS = [
    ('USA', ['United States'],       'United States'),
    ('RUS', ['Russia'],              'Russia'),
    ...
    ('BLZ', ['Belize', 'Beliz'],    'Belize'),   # GFP has typo "Beliz"
    ...
]

# Lookup: lowercase site name -> ISO3 (covers all aliases)
SITE_NAME_TO_ISO3 = {}   # built from SERIES_DEFINITIONS

# Series codes: MILSTRIND.USA.A
SERIES_CODES = [f'MILSTRIND.{iso3}.A' for iso3, _, _ in SERIES_DEFINITIONS]
```

---

## HTML Selectors (GFP site)

| Data point | Selector |
|---|---|
| Data year | `h1.textJumbo` → regex `\b(20\d{2})\b` from "2026 Military Strength Ranking" |
| Country cards | `div.picTrans.recordsetContainer` |
| Country long name | `.longFormName span` (e.g. "United States") |
| Country short code | `.shortFormName span` (GFP's own codes: USA, RUS, SKO, UKD, GER — NOT ISO3) |
| PwrIndx | `.pwrIndxContainer span` → regex `PwrIndx[:\s]*([\d.]+)` |

**Important:** GFP's short codes are NOT ISO3. Always match by long name via `SITE_NAME_TO_ISO3`.

---

## Validated Facts (from test run)

- **145/145 country names matched** to ISO3 — zero unmatched
- Direct HTTP fetch is **blocked by GFP** — Selenium stealth is the only working method
- Pipeline runs clean — exit code 0, no errors
- Year 2026 detected correctly from live site
- All 4 output files generated correctly per run

---

## Output Structure

```
output/
  {TIMESTAMP}/
    MILSTRIND_ANNUAL_DATA_{TIMESTAMP}.csv
    MILSTRIND_ANNUAL_DATA_{TIMESTAMP}.xlsx
    MILSTRIND_ANNUAL_META_{TIMESTAMP}.xlsx
    MILSTRIND_ANNUAL_{TIMESTAMP}.zip
  latest/              # always the freshest copy
downloads/
  {TIMESTAMP}/
    GFP_listing_{TIMESTAMP}.html
```

---

## SIMBA Pipeline Rules (from PIPELINE_PROMPT.md)

- **No `logger_setup.py`** — use `logging.basicConfig(stream=sys.stdout, ...)`
- **No `winreg` without Linux fallback** — scraper.py handles both
- **`HEADLESS_MODE = True`** always — Docker has no display
- **No timestamps in filenames** — timestamps go in subfolder names only
- **No `requirements.txt`** — all packages pre-installed in Docker image
- **No `os.getcwd()`** — always use `os.path.dirname(os.path.abspath(__file__))`
- **No absolute hardcoded paths** — always use `os.path.join(BASE_DIR, ...)`
- **Output:** timestamped subfolder per run + `latest/` folder always updated
- **Downloads:** timestamped subfolder per run

---

## What Was Done in This Session

1. Analysed reference projects (RELPRCLVLINDX + JGBH_JMOF_BH) for architecture
2. Analysed master CSV, manual data CSV/XLSX, and GFP HTML structure
3. Validated all 145 country names against real `section.txt` HTML — 145/145 matched
4. Found and fixed GFP typo: "Beliz" (missing 'e') — added as alias
5. Discovered GFP blocks direct HTTP — removed direct fetch, Selenium stealth only
6. Fixed Unicode arrow chars (`→`) in log messages — broke Windows cp1252 console
7. Pipeline tested twice — both runs exit code 0, clean logs

---

## What Could Come Next

- Scheduler / cron config entry (see README)
- Docker integration / Dockerfile if needed
- Additional data validation (e.g. alert if country count drops below 145)
- Historical backfill for years before 2023

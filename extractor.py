# extractor.py
# Parses the GFP HTML page -> extracts data year + country PwrIndx values.
# Updates the master CSV with the new year's data (or overwrites if year exists).
# NEW countries not in config are auto-added as new columns at the end of the master.
# Returns the full updated master as a DataFrame.

import os
import re
import logging

import pandas as pd
from bs4 import BeautifulSoup

import config

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# HTML parsing
# ─────────────────────────────────────────────────────────────────────────────

def _extract_year(soup):
    """
    Extract data year from the page heading.
    Looks for <h1 class="textJumbo">2026 Military Strength Ranking</h1>
    """
    h1 = soup.find('h1', class_='textJumbo')
    if h1:
        match = re.search(r'\b(20\d{2})\b', h1.get_text())
        if match:
            year = int(match.group(1))
            logger.info(f'Data year detected: {year}')
            return year

    # Fallback: search any heading
    for tag in soup.find_all(['h1', 'h2', 'h3']):
        match = re.search(r'\b(20\d{2})\b Military Strength', tag.get_text())
        if match:
            year = int(match.group(1))
            logger.info(f'Data year detected (fallback): {year}')
            return year

    raise ValueError('Could not detect data year from page — check HTML structure')


def _derive_temp_code(country_name, existing_codes):
    """
    Derive a provisional 3-letter code from a country name.
    Tries first 3 letters of each word until a unique code is found.
    Falls back to full sanitised name if needed.
    """
    words = re.sub(r'[^a-zA-Z ]', '', country_name).upper().split()
    # Try initials of words
    candidate = ''.join(w[0] for w in words)[:3].ljust(3, 'X')
    if f'MILSTRIND.{candidate}.A' not in existing_codes:
        return candidate
    # Try first 3 letters of first word
    candidate = words[0][:3] if words else 'UNK'
    if f'MILSTRIND.{candidate}.A' not in existing_codes:
        return candidate
    # Append digit until unique
    base = candidate
    for i in range(2, 99):
        candidate = f'{base}{i}'[:4]
        if f'MILSTRIND.{candidate}.A' not in existing_codes:
            return candidate
    return re.sub(r'[^A-Z0-9]', '', country_name.upper())[:6]


def _parse_countries(soup, existing_codes=None):
    """
    Parse all country cards from the GFP listing.
    Returns:
        matched:   dict {iso3: pwrindx_float}  — known countries
        unmatched: list of (country_name, pwrindx_float) — new/unknown countries
    """
    existing_codes = existing_codes or []
    cards = soup.find_all('div', class_='recordsetContainer')
    logger.info(f'Found {len(cards)} country cards on page')

    matched = {}
    unmatched = []

    for card in cards:
        # Country name
        name_el = card.select_one('.longFormName span')
        if not name_el:
            continue
        country_name = name_el.get_text(strip=True)

        # PwrIndx value
        pwr_el = card.select_one('.pwrIndxContainer span')
        if not pwr_el:
            continue
        pwr_text = pwr_el.get_text(strip=True)
        m = re.search(r'PwrIndx[:\s]*([\d.]+)', pwr_text)
        if not m:
            continue
        pwr_value = float(m.group(1))

        # Map to ISO3
        iso3 = config.SITE_NAME_TO_ISO3.get(country_name.lower())
        if iso3:
            matched[iso3] = pwr_value
            logger.debug(f'  {country_name} -> {iso3}: {pwr_value}')
        else:
            unmatched.append((country_name, pwr_value))

    if unmatched:
        logger.warning('=' * 60)
        logger.warning(f'  *** NEW COUNTRY/IES DETECTED: {len(unmatched)} ***')
        logger.warning('  These will be appended to the master as new columns.')
        logger.warning('  Add them to SERIES_DEFINITIONS in config.py with the')
        logger.warning('  correct ISO3 code to make them permanent.')
        logger.warning('=' * 60)
        for name, val in unmatched:
            logger.warning(f'  NEW: "{name}"  PwrIndx={val}')
        logger.warning('=' * 60)

    logger.info(f'Matched: {len(matched)} countries  |  New/unmatched: {len(unmatched)}')
    return matched, unmatched


def parse_html(html_path, existing_codes=None):
    """
    Parse the saved HTML file.
    Returns: (year: int, matched: dict, unmatched: list of (name, float))
    """
    logger.info(f'Parsing HTML: {html_path}')
    with open(html_path, encoding='utf-8') as f:
        html = f.read()

    soup = BeautifulSoup(html, 'lxml')
    year = _extract_year(soup)
    matched, unmatched = _parse_countries(soup, existing_codes=existing_codes)

    if not matched:
        raise ValueError('No country data extracted — check HTML structure')

    return year, matched, unmatched


# ─────────────────────────────────────────────────────────────────────────────
# Master update
# ─────────────────────────────────────────────────────────────────────────────

def _load_master():
    """
    Load master CSV.
    Returns DataFrame with rows: [header1(codes), header2(descriptions), ...data rows]
    The first column is unnamed (year / empty for header rows).
    """
    if not os.path.exists(config.MASTER_FILE):
        raise FileNotFoundError(f'Master file not found: {config.MASTER_FILE}')

    df = pd.read_csv(config.MASTER_FILE, header=None, dtype=str)
    logger.info(f'Master loaded: {df.shape[0]} rows x {df.shape[1]} cols')
    return df


def _get_existing_codes(df):
    """Extract series codes from master header row 0 (skip first empty cell)."""
    return list(df.iloc[0, 1:].fillna(''))


def _build_new_master_row(year, matched, new_country_codes, df_cols):
    """
    Build a full data row aligned to master columns.
    matched: {iso3: float}
    new_country_codes: [(temp_code, country_name, pwr_value)]
    df_cols: total column count of master (after new cols added)
    """
    # Build lookup: series_code -> value for matched countries
    code_to_val = {}
    for iso3, val in matched.items():
        code_to_val[f'MILSTRIND.{iso3}.A'] = str(val)
    # Add new countries
    for temp_code, _, val in new_country_codes:
        code_to_val[f'MILSTRIND.{temp_code}.A'] = str(val)

    row = [''] * df_cols
    row[0] = str(year)
    return row, code_to_val


def update_master(year, matched, unmatched):
    """
    Update master CSV with the new year's data.
    - Rows 0 and 1 are header rows — only extended if new countries appear.
    - If a row for this year already exists, overwrite its values.
    - If not, append a new row.
    - New (unmatched) countries get new columns appended at the end.
    - Always trust the source.

    Returns the updated DataFrame (all rows including headers).
    """
    df = _load_master()
    existing_codes = _get_existing_codes(df)

    # ── Handle new countries: add new columns to master ───────────────────────
    new_country_cols = []   # [(temp_code, country_name, pwr_value)]
    if unmatched:
        for country_name, pwr_value in unmatched:
            temp_code = _derive_temp_code(country_name, existing_codes)
            series_code = f'MILSTRIND.{temp_code}.A'
            description = f'Military Strength Index for country: {country_name} [NEW - assign ISO3]'

            # Add new column to DataFrame
            new_col_idx = len(df.columns)
            df[new_col_idx] = ''          # blank for all existing rows
            df.iloc[0, new_col_idx] = series_code
            df.iloc[1, new_col_idx] = description

            existing_codes.append(series_code)
            new_country_cols.append((temp_code, country_name, pwr_value))

            logger.warning(
                f'  NEW COUNTRY ADDED TO MASTER: "{country_name}" '
                f'-> temp code "{temp_code}" (series: {series_code})'
            )
            logger.warning(
                f'  ACTION REQUIRED: Add proper ISO3 to SERIES_DEFINITIONS in config.py'
            )

    # ── Build code -> column index map ────────────────────────────────────────
    code_to_col = {}
    for col_idx in range(1, len(df.columns)):
        code = str(df.iloc[0, col_idx]).strip()
        if code:
            code_to_col[code] = col_idx

    # ── Split header vs data rows ─────────────────────────────────────────────
    header_rows = df.iloc[:2].copy()
    data_rows   = df.iloc[2:].copy().reset_index(drop=True)

    # ── Build new row values ──────────────────────────────────────────────────
    # Start with blanks, fill matched + new countries by column position
    new_row_values = [''] * len(df.columns)
    new_row_values[0] = str(year)

    for iso3, val in matched.items():
        code = f'MILSTRIND.{iso3}.A'
        col = code_to_col.get(code)
        if col is not None:
            new_row_values[col] = str(val)

    for temp_code, _, val in new_country_cols:
        code = f'MILSTRIND.{temp_code}.A'
        col = code_to_col.get(code)
        if col is not None:
            new_row_values[col] = str(val)

    # ── Insert or overwrite year row ──────────────────────────────────────────
    year_str = str(year)
    existing_idx = data_rows.index[data_rows.iloc[:, 0] == year_str].tolist()

    if existing_idx:
        logger.info(f'Year {year} exists in master — overwriting {len(matched)} values')
        for col_idx, val in enumerate(new_row_values):
            if val:   # only overwrite non-empty (don't blank out existing years' other cols)
                data_rows.iloc[existing_idx[0], col_idx] = val
    else:
        logger.info(f'Year {year} not in master — appending new row')
        new_series = pd.Series(new_row_values, index=data_rows.columns if not data_rows.empty else range(len(new_row_values)))
        data_rows = pd.concat([data_rows, new_series.to_frame().T], ignore_index=True)

    # ── Reassemble and save ───────────────────────────────────────────────────
    updated = pd.concat([header_rows, data_rows], ignore_index=True)
    updated.to_csv(config.MASTER_FILE, index=False, header=False)
    logger.info(f'Master saved: {config.MASTER_FILE}  ({updated.shape[0]} rows x {updated.shape[1]} cols)')

    return updated


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def extract(html_path):
    """
    Full extraction pipeline:
      1. Load master to get existing series codes
      2. Parse HTML -> year + matched countries + unmatched (new) countries
      3. Update master — new countries get new columns appended
      4. Return (year, updated_master_df)
    """
    # Load existing codes first so parser can check for duplicates
    if os.path.exists(config.MASTER_FILE):
        df_check = pd.read_csv(config.MASTER_FILE, header=None, dtype=str, nrows=1)
        existing_codes = list(df_check.iloc[0, 1:].fillna(''))
    else:
        existing_codes = []

    year, matched, unmatched = parse_html(html_path, existing_codes=existing_codes)
    updated_df = update_master(year, matched, unmatched)
    return year, updated_df

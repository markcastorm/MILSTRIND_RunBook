# file_generator.py
# Generate DATA (CSV + XLSX), META (XLSX), and ZIP output files for MILSTRIND.
# Files saved in timestamped output subfolder + copied to 'latest' folder.

import os
import shutil
import zipfile
import logging

import pandas as pd
import openpyxl
from openpyxl import Workbook

import config

logger = logging.getLogger(__name__)


class MILSTRINDFileGenerator:
    """
    Generates the SIMBA-standard output files:
      - DATA CSV:  2 header rows (codes + descriptions) + year data rows
      - DATA XLSX: same layout as CSV, as an Excel file
      - META XLSX: one row per series with standard metadata columns
      - ZIP:       contains all three files
    """

    # ─────────────────────────────────────────────────────────────────────
    # DATA files (CSV + XLSX)
    # ─────────────────────────────────────────────────────────────────────

    def _build_data_frame(self, master_df):
        """
        Build output DataFrame from master (already has header rows + data rows).
        Drop any fully-empty rows (row 7 blank row in master).
        """
        df = master_df.copy()
        # Drop rows where ALL values are empty/NaN/whitespace
        df = df[~df.apply(lambda r: r.astype(str).str.strip().eq('').all(), axis=1)]
        df = df.reset_index(drop=True)
        return df

    def create_data_csv(self, master_df, output_path):
        """Save DATA as CSV (no pandas header, no index)."""
        df = self._build_data_frame(master_df)
        df.to_csv(output_path, index=False, header=False)
        logger.info(f'DATA CSV saved: {output_path}')
        return output_path

    def create_data_xlsx(self, master_df, output_path):
        """
        Save DATA as XLSX.
        Row 0 → series codes, Row 1 → descriptions, Row 2+ → year data.
        """
        df = self._build_data_frame(master_df)

        wb = Workbook()
        ws = wb.active
        ws.title = 'DATA'

        for row_idx, row in enumerate(df.itertuples(index=False, name=None)):
            for col_idx, val in enumerate(row):
                # Try to write numeric values as numbers (data rows from row 2 onward)
                if row_idx >= 2 and col_idx > 0:
                    try:
                        ws.cell(row=row_idx + 1, column=col_idx + 1, value=float(val))
                        continue
                    except (ValueError, TypeError):
                        pass
                if row_idx >= 2 and col_idx == 0:
                    try:
                        ws.cell(row=row_idx + 1, column=col_idx + 1, value=int(val))
                        continue
                    except (ValueError, TypeError):
                        pass
                ws.cell(row=row_idx + 1, column=col_idx + 1, value=str(val) if val is not None else '')

        wb.save(output_path)
        logger.info(f'DATA XLSX saved: {output_path}')
        return output_path

    # ─────────────────────────────────────────────────────────────────────
    # META file (XLSX)
    # ─────────────────────────────────────────────────────────────────────

    def create_meta_xlsx(self, output_path):
        """Create META XLSX — one row per series."""
        wb = Workbook()
        ws = wb.active
        ws.title = 'META'

        # Header row
        for col_idx, col_name in enumerate(config.METADATA_COLUMNS):
            ws.cell(row=1, column=col_idx + 1, value=col_name)

        # One data row per series
        for series_idx, (iso3, _, _) in enumerate(config.SERIES_DEFINITIONS):
            row_num = series_idx + 2
            row_data = {
                'CODE':                 config.SERIES_CODES[series_idx],
                'CODE_MNEMONIC':        config.SERIES_CODE_MNEMONICS[series_idx],
                'DESCRIPTION':          config.SERIES_DESCRIPTIONS[series_idx],
                'FREQUENCY':            config.METADATA_DEFAULTS['FREQUENCY'],
                'MULTIPLIER':           config.METADATA_DEFAULTS['MULTIPLIER'],
                'AGGREGATION_TYPE':     config.METADATA_DEFAULTS['AGGREGATION_TYPE'],
                'UNIT_TYPE':            config.METADATA_DEFAULTS['UNIT_TYPE'],
                'DATA_TYPE':            config.METADATA_DEFAULTS['DATA_TYPE'],
                'DATA_UNIT':            config.METADATA_DEFAULTS['DATA_UNIT'],
                'SEASONALLY_ADJUSTED':  config.METADATA_DEFAULTS['SEASONALLY_ADJUSTED'],
                'ANNUALIZED':           config.METADATA_DEFAULTS['ANNUALIZED'],
                'PROVIDER_MEASURE_URL': config.METADATA_DEFAULTS['PROVIDER_MEASURE_URL'],
                'PROVIDER':             config.METADATA_DEFAULTS['PROVIDER'],
                'SOURCE':               config.METADATA_DEFAULTS['SOURCE'],
                'SOURCE_DESCRIPTION':   config.METADATA_DEFAULTS['SOURCE_DESCRIPTION'],
                'COUNTRY':              iso3,
                'DATASET':              config.METADATA_DEFAULTS['DATASET'],
            }
            for col_idx, col_name in enumerate(config.METADATA_COLUMNS):
                ws.cell(row=row_num, column=col_idx + 1, value=row_data.get(col_name, ''))

        wb.save(output_path)
        logger.info(f'META XLSX saved: {output_path}  ({len(config.SERIES_DEFINITIONS)} series)')
        return output_path

    # ─────────────────────────────────────────────────────────────────────
    # ZIP file
    # ─────────────────────────────────────────────────────────────────────

    def create_zip(self, files, zip_path):
        """Bundle all output files into a single ZIP."""
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for fpath in files:
                if fpath and os.path.exists(fpath):
                    zf.write(fpath, os.path.basename(fpath))
                    logger.debug(f'  Added to ZIP: {os.path.basename(fpath)}')
        logger.info(f'ZIP saved: {zip_path}')
        return zip_path

    # ─────────────────────────────────────────────────────────────────────
    # Copy to latest
    # ─────────────────────────────────────────────────────────────────────

    def _copy_to_latest(self, files):
        """Clear latest dir and copy fresh files."""
        os.makedirs(config.LATEST_OUTPUT_DIR, exist_ok=True)

        # Clear old files
        for item in os.listdir(config.LATEST_OUTPUT_DIR):
            item_path = os.path.join(config.LATEST_OUTPUT_DIR, item)
            if os.path.isfile(item_path):
                os.remove(item_path)

        # Copy new files
        latest_paths = {}
        for key, fpath in files.items():
            if fpath and os.path.exists(fpath):
                dest = os.path.join(config.LATEST_OUTPUT_DIR, os.path.basename(fpath))
                shutil.copy2(fpath, dest)
                latest_paths[key] = dest
                logger.debug(f'  Copied to latest: {os.path.basename(fpath)}')

        logger.info(f'Latest folder updated: {config.LATEST_OUTPUT_DIR}')
        return latest_paths

    # ─────────────────────────────────────────────────────────────────────
    # Main generate
    # ─────────────────────────────────────────────────────────────────────

    def generate_files(self, master_df):
        """
        Generate all output files and copy to latest.

        Args:
            master_df: Updated master DataFrame (from extractor.update_master)

        Returns:
            dict with paths for: data_csv, data_xlsx, meta_xlsx, zip_file,
            and latest_* equivalents.
        """
        os.makedirs(config.OUTPUT_RUN_DIR, exist_ok=True)
        ts = config.RUN_TIMESTAMP

        data_csv_path  = os.path.join(config.OUTPUT_RUN_DIR, config.DATA_FILE_PATTERN.format(timestamp=ts))
        data_xlsx_path = os.path.join(config.OUTPUT_RUN_DIR, config.XLSX_FILE_PATTERN.format(timestamp=ts))
        meta_xlsx_path = os.path.join(config.OUTPUT_RUN_DIR, config.META_FILE_PATTERN.format(timestamp=ts))
        zip_path       = os.path.join(config.OUTPUT_RUN_DIR, config.ZIP_FILE_PATTERN.format(timestamp=ts))

        self.create_data_csv(master_df, data_csv_path)
        self.create_data_xlsx(master_df, data_xlsx_path)
        self.create_meta_xlsx(meta_xlsx_path)
        self.create_zip([data_csv_path, data_xlsx_path, meta_xlsx_path], zip_path)

        output_files = {
            'data_csv':   data_csv_path,
            'data_xlsx':  data_xlsx_path,
            'meta_xlsx':  meta_xlsx_path,
            'zip_file':   zip_path,
        }

        latest_paths = self._copy_to_latest(output_files)
        output_files.update({f'latest_{k}': v for k, v in latest_paths.items()})

        return output_files

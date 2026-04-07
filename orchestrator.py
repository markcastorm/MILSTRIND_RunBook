# orchestrator.py
# Wires together: scraper -> extractor -> file_generator for MILSTRIND.

import sys
import logging

import config
from scraper import fetch
from extractor import extract
from file_generator import MILSTRINDFileGenerator


logger = logging.getLogger(__name__)


def main():
    """Run the full MILSTRIND pipeline. Returns 0 on success, 1 on failure."""
    logging.basicConfig(
        stream=sys.stdout,
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
    )

    try:
        logger.info('=' * 70)
        logger.info(' MILSTRIND pipeline started')
        logger.info(f' Run timestamp: {config.RUN_TIMESTAMP}')
        logger.info('=' * 70)

        # ── Step 1: Fetch page ────────────────────────────────────────────
        logger.info('STEP 1: Fetching GFP listing page...')
        html_path = fetch()
        logger.info(f'  -> {html_path}')

        # ── Step 2: Extract + update master ──────────────────────────────
        logger.info('STEP 2: Extracting data and updating master...')
        year, master_df = extract(html_path)
        logger.info(f'  -> Data year: {year}  |  Master shape: {master_df.shape}')

        if master_df is None or master_df.empty:
            logger.error('No data extracted — aborting')
            return 1

        # ── Step 3: Generate output files ─────────────────────────────────
        logger.info('STEP 3: Generating output files...')
        generator = MILSTRINDFileGenerator()
        output_files = generator.generate_files(master_df)

        # ── Summary ───────────────────────────────────────────────────────
        logger.info('=' * 70)
        logger.info(' MILSTRIND pipeline completed successfully')
        logger.info(f'  Data year:   {year}')
        logger.info(f'  DATA CSV:    {output_files.get("data_csv")}')
        logger.info(f'  DATA XLSX:   {output_files.get("data_xlsx")}')
        logger.info(f'  META XLSX:   {output_files.get("meta_xlsx")}')
        logger.info(f'  ZIP:         {output_files.get("zip_file")}')
        logger.info(f'  Latest dir:  {config.LATEST_OUTPUT_DIR}')
        logger.info(f'  Master:      {config.MASTER_FILE}')
        logger.info('=' * 70)

        return 0

    except Exception as e:
        logger.exception(f'Pipeline failed: {e}')
        return 1

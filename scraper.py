# scraper.py
# Fetches the Global Firepower country listing page using Selenium stealth.
# Mimics human behaviour (scroll, random delays) to avoid bot detection.
# Returns path to saved HTML file in the timestamped downloads folder.

import os
import sys
import time
import random
import logging
import subprocess

import config

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Chrome version detection  (Windows dev + Linux Docker)
# ─────────────────────────────────────────────────────────────────────────────

def get_chrome_version():
    """Detect Chrome major version — works on Windows (winreg) and Linux (CLI)."""
    if sys.platform == 'win32':
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r'Software\Google\Chrome\BLBeacon',
            )
            version = winreg.QueryValueEx(key, 'version')[0]
            logger.debug(f'Chrome version (winreg): {version}')
            return version.split('.')[0]
        except Exception:
            pass
    for cmd in ['google-chrome', 'google-chrome-stable',
                'chromium', 'chromium-browser']:
        try:
            out = subprocess.check_output(
                [cmd, '--version'], stderr=subprocess.DEVNULL
            ).decode()
            version = out.strip().split()[-1].split('.')[0]
            logger.debug(f'Chrome version ({cmd}): {version}')
            return version
        except Exception:
            continue
    return None


# ─────────────────────────────────────────────────────────────────────────────
# Human-like delay helpers
# ─────────────────────────────────────────────────────────────────────────────

def _human_delay(lo=0.5, hi=1.5):
    time.sleep(random.uniform(lo, hi))


# ─────────────────────────────────────────────────────────────────────────────
# Selenium stealth driver
# ─────────────────────────────────────────────────────────────────────────────

def _build_driver():
    """Create a Selenium stealth Chrome driver."""
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options

    try:
        from selenium_stealth import stealth
    except ImportError:
        stealth = None

    opts = Options()
    if config.HEADLESS_MODE:
        opts.add_argument('--headless=new')
        opts.add_argument('--disable-gpu')

    opts.add_argument('--no-sandbox')
    opts.add_argument('--disable-dev-shm-usage')
    opts.add_argument('--window-size=1920,1080')
    opts.add_argument('--disable-blink-features=AutomationControlled')
    opts.add_argument(
        'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/131.0.0.0 Safari/537.36'
    )
    opts.add_experimental_option('excludeSwitches', ['enable-automation'])
    opts.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(options=opts)
    driver.set_page_load_timeout(config.WAIT_TIMEOUT * 2)

    if stealth is not None:
        stealth(
            driver,
            languages=['en-US', 'en'],
            vendor='Google Inc.',
            platform='Win32',
            webgl_vendor='Intel Inc.',
            renderer='Intel Iris OpenGL Engine',
            fix_hairline=True,
        )
        logger.info('selenium-stealth applied')

    # Remove webdriver flag
    driver.execute_cdp_cmd(
        'Page.addScriptToEvaluateOnNewDocument',
        {'source': 'Object.defineProperty(navigator,"webdriver",{get:()=>undefined})'},
    )

    return driver


def _scroll_page(driver):
    """Scroll the page gradually to mimic human reading + trigger lazy loads."""
    total_height = driver.execute_script('return document.body.scrollHeight')
    step = 400
    current = 0
    while current < total_height:
        driver.execute_script(f'window.scrollTo(0, {current});')
        _human_delay(0.3, 0.7)
        current += step + random.randint(-50, 50)
    # Scroll back to top
    _human_delay(0.5, 1.0)
    driver.execute_script('window.scrollTo(0, 0);')
    _human_delay(0.5, 1.0)


# ─────────────────────────────────────────────────────────────────────────────
# Save HTML to disk
# ─────────────────────────────────────────────────────────────────────────────

def _save_html(html):
    """Save the HTML string to the timestamped download directory."""
    os.makedirs(config.DOWNLOAD_RUN_DIR, exist_ok=True)
    filename = f'GFP_listing_{config.RUN_TIMESTAMP}.html'
    path = os.path.join(config.DOWNLOAD_RUN_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    logger.info(f'HTML saved: {path}  ({len(html):,} chars)')
    return path


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def fetch():
    """
    Navigate to the GFP listing page using Selenium stealth.
    Mimics human interaction: waits for load, scrolls full page.
    Returns local path to the saved HTML file, or raises RuntimeError.
    """
    os.makedirs(config.DOWNLOAD_RUN_DIR, exist_ok=True)

    driver = None
    try:
        logger.info('Building Selenium stealth driver...')
        driver = _build_driver()

        logger.info(f'Navigating to: {config.BASE_URL}')
        driver.get(config.BASE_URL)
        time.sleep(config.PAGE_LOAD_DELAY)
        logger.info('Page loaded')

        # Mimic human reading — scroll the full page
        logger.info('Scrolling page (human simulation)...')
        _scroll_page(driver)
        _human_delay(1.0, 2.0)

        html = driver.page_source

        # Sanity check
        if 'recordsetContainer' not in html or 'PwrIndx' not in html:
            raise RuntimeError('Page loaded but missing expected GFP content — site may have changed')

        return _save_html(html)

    except Exception as e:
        logger.error(f'Fetch failed: {e}')
        raise
    finally:
        if driver:
            driver.quit()
            logger.info('Browser closed')

# config.py
# MILSTRIND — Military Strength Index (Global Firepower PwrIndx)
# All constants, paths, column mappings, and settings

import os
from datetime import datetime

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR  = os.path.join(BASE_DIR, 'downloads')
OUTPUT_DIR    = os.path.join(BASE_DIR, 'output')
MASTER_DIR    = os.path.join(BASE_DIR, 'Master Data')
MASTER_FILE   = os.path.join(MASTER_DIR, 'Master_MILSTRIND_DATA.csv')

# ── Timestamped folders ──────────────────────────────────────────────────────
RUN_TIMESTAMP = datetime.now().strftime('%Y%m%d_%H%M%S')

DOWNLOAD_RUN_DIR  = os.path.join(DOWNLOAD_DIR, RUN_TIMESTAMP)
OUTPUT_RUN_DIR    = os.path.join(OUTPUT_DIR, RUN_TIMESTAMP)
LATEST_OUTPUT_DIR = os.path.join(OUTPUT_DIR, 'latest')

# ── Source ────────────────────────────────────────────────────────────────────
BASE_URL      = 'https://www.globalfirepower.com/countries-listing.php'
PROVIDER_NAME = 'Global Firepower'
DATASET_NAME  = 'MILSTRIND'
DATA_UNIT     = 'INDEX'

# ── Browser ───────────────────────────────────────────────────────────────────
HEADLESS_MODE      = True   # always True — Docker has no display
WAIT_TIMEOUT       = 60
PAGE_LOAD_DELAY    = 4
SCROLL_PAUSE_TIME  = 1.5

# ── Output filenames ──────────────────────────────────────────────────────────
DATA_FILE_PATTERN = 'MILSTRIND_ANNUAL_DATA_{timestamp}.csv'
XLSX_FILE_PATTERN = 'MILSTRIND_ANNUAL_DATA_{timestamp}.xlsx'
META_FILE_PATTERN = 'MILSTRIND_ANNUAL_META_{timestamp}.xlsx'
ZIP_FILE_PATTERN  = 'MILSTRIND_ANNUAL_{timestamp}.zip'

# =============================================================================
# SERIES DEFINITIONS  (absolute — exact order matches master/manual data)
#
# Each entry: (iso3, site_country_name, description_label)
#   iso3              → used to build series code  MILSTRIND.{iso3}.A
#   site_country_name → matched against scraped country names (case-insensitive)
#   description_label → exact text for header row 2 in DATA output
#
# site_country_name lists all known aliases the GFP site may use.
# The first alias is the canonical one; extras handle year-to-year label changes.
# =============================================================================

SERIES_DEFINITIONS = [
    ('USA', ['United States'],                              'United States'),
    ('RUS', ['Russia'],                                     'Russia'),
    ('CHN', ['China'],                                      'China'),
    ('IND', ['India'],                                      'India'),
    ('GBR', ['United Kingdom'],                             'United Kingdom'),
    ('KOR', ['South Korea'],                                'South Korea'),
    ('PAK', ['Pakistan'],                                   'Pakistan'),
    ('JPN', ['Japan'],                                      'Japan'),
    ('FRA', ['France'],                                     'France'),
    ('ITA', ['Italy'],                                      'Italy'),
    ('TUR', ['Turkiye', 'Turkey'],                          'Turkiye'),
    ('BRA', ['Brazil'],                                     'Brazil'),
    ('IDN', ['Indonesia'],                                  'Indonesia'),
    ('EGY', ['Egypt'],                                      'Egypt'),
    ('UKR', ['Ukraine'],                                    'Ukraine'),
    ('AUS', ['Australia'],                                  'Australia'),
    ('IRN', ['Iran'],                                       'Iran'),
    ('ISR', ['Israel'],                                     'Israel'),
    ('VNM', ['Vietnam'],                                    'Vietnam'),
    ('POL', ['Poland'],                                     'Poland'),
    ('ESP', ['Spain'],                                      'Spain'),
    ('SAU', ['Saudi Arabia'],                               'Saudi Arabia'),
    ('TWN', ['Taiwan'],                                     'Taiwan'),
    ('THA', ['Thailand'],                                   'Thailand'),
    ('DEU', ['Germany'],                                    'Germany'),
    ('DZA', ['Algeria'],                                    'Algeria'),
    ('CAN', ['Canada'],                                     'Canada'),
    ('ARG', ['Argentina'],                                  'Argentina'),
    ('SGP', ['Singapore'],                                  'Singapore'),
    ('GRC', ['Greece'],                                     'Greece'),
    ('MEX', ['Mexico'],                                     'Mexico'),
    ('PHL', ['Philippines'],                                'Philippines'),
    ('ZAF', ['South Africa'],                               'South Africa'),
    ('PRK', ['North Korea'],                                'North Korea'),
    ('NOR', ['Norway'],                                     'Norway'),
    ('NGA', ['Nigeria'],                                    'Nigeria'),
    ('SWE', ['Sweden'],                                     'Sweden'),
    ('MMR', ['Myanmar'],                                    'Myanmar'),
    ('NLD', ['Netherlands'],                                'Netherlands'),
    ('BGD', ['Bangladesh'],                                 'Bangladesh'),
    ('PRT', ['Portugal'],                                   'Portugal'),
    ('MYS', ['Malaysia'],                                   'Malaysia'),
    ('COL', ['Colombia'],                                   'Colombia'),
    ('CHE', ['Switzerland'],                                'Switzerland'),
    ('IRQ', ['Iraq'],                                       'Iraq'),
    ('CHL', ['Chile'],                                      'Chile'),
    ('ROU', ['Romania'],                                    'Romania'),
    ('CZE', ['Czechia', 'Czech Republic'],                  'Czechia'),
    ('ETH', ['Ethiopia'],                                   'Ethiopia'),
    ('DNK', ['Denmark'],                                    'Denmark'),
    ('FIN', ['Finland'],                                    'Finland'),
    ('VEN', ['Venezuela'],                                  'Venezuela'),
    ('PER', ['Peru'],                                       'Peru'),
    ('HUN', ['Hungary'],                                    'Hungary'),
    ('AGO', ['Angola'],                                     'Angola'),
    ('ARE', ['United Arab Emirates'],                       'United Arab Emirates'),
    ('AZE', ['Azerbaijan'],                                 'Azerbaijan'),
    ('SRB', ['Serbia'],                                     'Serbia'),
    ('BGR', ['Bulgaria'],                                   'Bulgaria'),
    ('BLR', ['Belarus'],                                    'Belarus'),
    ('MAR', ['Morocco'],                                    'Morocco'),
    ('UZB', ['Uzbekistan'],                                 'Uzbekistan'),
    ('KAZ', ['Kazakhstan'],                                 'Kazakhstan'),
    ('SYR', ['Syria'],                                      'Syria'),
    ('QAT', ['Qatar'],                                      'Qatar'),
    ('CUB', ['Cuba'],                                       'Cuba'),
    ('SVK', ['Slovakia'],                                   'Slovakia'),
    ('BEL', ['Belgium'],                                    'Belgium'),
    ('HRV', ['Croatia'],                                    'Croatia'),
    ('ECU', ['Ecuador'],                                    'Ecuador'),
    ('LKA', ['Sri Lanka'],                                  'Sri Lanka'),
    ('COD', ['Democratic Republic of the Congo', 'DR Congo', 'DRC'], 'Democratic Republic of the Congo'),
    ('TUN', ['Tunisia'],                                    'Tunisia'),
    ('YEM', ['Yemen'],                                      'Yemen'),
    ('SDN', ['Sudan'],                                      'Sudan'),
    ('OMN', ['Oman'],                                       'Oman'),
    ('BOL', ['Bolivia'],                                    'Bolivia'),
    ('KWT', ['Kuwait'],                                     'Kuwait'),
    ('BHR', ['Bahrain'],                                    'Bahrain'),
    ('LBY', ['Libya'],                                      'Libya'),
    ('JOR', ['Jordan'],                                     'Jordan'),
    ('TKM', ['Turkmenistan'],                               'Turkmenistan'),
    ('UGA', ['Uganda'],                                     'Uganda'),
    ('AUT', ['Austria'],                                    'Austria'),
    ('GEO', ['Georgia'],                                    'Georgia'),
    ('SVN', ['Slovenia'],                                   'Slovenia'),
    ('KEN', ['Kenya'],                                      'Kenya'),
    ('PRY', ['Paraguay'],                                   'Paraguay'),
    ('ZMB', ['Zambia'],                                     'Zambia'),
    ('IRL', ['Ireland'],                                    'Ireland'),
    ('ALB', ['Albania'],                                    'Albania'),
    ('HND', ['Honduras'],                                   'Honduras'),
    ('LTU', ['Lithuania'],                                  'Lithuania'),
    ('ARM', ['Armenia'],                                    'Armenia'),
    ('LVA', ['Latvia'],                                     'Latvia'),
    ('URY', ['Uruguay'],                                    'Uruguay'),
    ('TCD', ['Chad'],                                       'Chad'),
    ('ZWE', ['Zimbabwe'],                                   'Zimbabwe'),
    ('MNG', ['Mongolia'],                                   'Mongolia'),
    ('CMR', ['Cameroon'],                                   'Cameroon'),
    ('TZA', ['Tanzania'],                                   'Tanzania'),
    ('GTM', ['Guatemala'],                                  'Guatemala'),
    ('NZL', ['New Zealand'],                                'New Zealand'),
    ('EST', ['Estonia'],                                    'Estonia'),
    ('CIV', ['Ivory Coast', "Cote d'Ivoire", 'Côte d\'Ivoire'], 'Ivory Coast'),
    ('KHM', ['Cambodia'],                                   'Cambodia'),
    ('KGZ', ['Kyrgyzstan'],                                 'Kyrgyzstan'),
    ('MKD', ['North Macedonia', 'Macedonia'],               'North Macedonia'),
    ('GHA', ['Ghana'],                                      'Ghana'),
    ('MLI', ['Mali'],                                       'Mali'),
    ('LBN', ['Lebanon'],                                    'Lebanon'),
    ('MOZ', ['Mozambique'],                                 'Mozambique'),
    ('ERI', ['Eritrea'],                                    'Eritrea'),
    ('AFG', ['Afghanistan'],                                'Afghanistan'),
    ('LAO', ['Laos'],                                       'Laos'),
    ('SSD', ['South Sudan'],                                'South Sudan'),
    ('NIC', ['Nicaragua'],                                  'Nicaragua'),
    ('DOM', ['Dominican Republic'],                         'Dominican Republic'),
    ('NER', ['Niger'],                                      'Niger'),
    ('TJK', ['Tajikistan'],                                 'Tajikistan'),
    ('BFA', ['Burkina Faso'],                               'Burkina Faso'),
    ('COG', ['Republic of the Congo', 'Congo'],             'Republic of the Congo'),
    ('NAM', ['Namibia'],                                    'Namibia'),
    ('BWA', ['Botswana'],                                   'Botswana'),
    ('SEN', ['Senegal'],                                    'Senegal'),
    ('LUX', ['Luxembourg'],                                 'Luxembourg'),
    ('SLV', ['El Salvador'],                                'El Salvador'),
    ('MNE', ['Montenegro'],                                 'Montenegro'),
    ('NPL', ['Nepal'],                                      'Nepal'),
    ('MDG', ['Madagascar'],                                 'Madagascar'),
    ('GAB', ['Gabon'],                                      'Gabon'),
    ('MRT', ['Mauritania'],                                 'Mauritania'),
    ('BIH', ['Bosnia and Herzegovina', 'Bosnia'],           'Bosnia and Herzegovina'),
    ('XKX', ['Kosovo'],                                     'Kosovo'),
    ('PAN', ['Panama'],                                     'Panama'),
    ('CAF', ['Central African Republic'],                   'Central African Republic'),
    ('ISL', ['Iceland'],                                    'Iceland'),
    ('SLE', ['Sierra Leone'],                               'Sierra Leone'),
    ('BLZ', ['Belize', 'Beliz'],                             'Belize'),   # GFP typo: "Beliz"
    ('SUR', ['Suriname'],                                   'Suriname'),
    ('LBR', ['Liberia'],                                    'Liberia'),
    ('SOM', ['Somalia'],                                    'Somalia'),
    ('MDA', ['Moldova'],                                    'Moldova'),
    ('BEN', ['Benin'],                                      'Benin'),
    ('BTN', ['Bhutan'],                                     'Bhutan'),
]

# ── Derived structures (built from SERIES_DEFINITIONS) ────────────────────────

# Series codes:  MILSTRIND.USA.A
SERIES_CODES = [
    f'MILSTRIND.{iso3}.A' for iso3, _, _ in SERIES_DEFINITIONS
]

# Series mnemonics: MILSTRIND.USA
SERIES_CODE_MNEMONICS = [
    f'MILSTRIND.{iso3}' for iso3, _, _ in SERIES_DEFINITIONS
]

# Descriptions: "Military Strength Index for country: United States"
SERIES_DESCRIPTIONS = [
    f'Military Strength Index for country: {desc}' for _, _, desc in SERIES_DEFINITIONS
]

# ISO3 list in order
SERIES_ISO3 = [iso3 for iso3, _, _ in SERIES_DEFINITIONS]

# Lookup: lowercase site name → ISO3  (covers all aliases)
SITE_NAME_TO_ISO3 = {}
for iso3, aliases, _ in SERIES_DEFINITIONS:
    for alias in aliases:
        SITE_NAME_TO_ISO3[alias.lower()] = iso3

# ISO3 → column index
ISO3_TO_INDEX = {iso3: idx for idx, (iso3, _, _) in enumerate(SERIES_DEFINITIONS)}

# =============================================================================
# META FILE CONFIGURATION
# =============================================================================

METADATA_COLUMNS = [
    'CODE',
    'CODE_MNEMONIC',
    'DESCRIPTION',
    'FREQUENCY',
    'MULTIPLIER',
    'AGGREGATION_TYPE',
    'UNIT_TYPE',
    'DATA_TYPE',
    'DATA_UNIT',
    'SEASONALLY_ADJUSTED',
    'ANNUALIZED',
    'PROVIDER_MEASURE_URL',
    'PROVIDER',
    'SOURCE',
    'SOURCE_DESCRIPTION',
    'COUNTRY',
    'DATASET',
]

METADATA_DEFAULTS = {
    'FREQUENCY':            'A',
    'MULTIPLIER':           0.0,
    'AGGREGATION_TYPE':     'END_OF_PERIOD',
    'UNIT_TYPE':            'LEVEL',
    'DATA_TYPE':            'INDEX',
    'DATA_UNIT':            DATA_UNIT,
    'SEASONALLY_ADJUSTED':  'NSA',
    'ANNUALIZED':           False,
    'PROVIDER_MEASURE_URL': BASE_URL,
    'PROVIDER':             'AfricaAI',
    'SOURCE':               'GFP',
    'SOURCE_DESCRIPTION':   PROVIDER_NAME,
    'DATASET':              DATASET_NAME,
}

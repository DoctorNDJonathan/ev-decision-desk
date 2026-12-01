"""Business assumptions and paths for EV Decision Desk.
All money values are illustrative assumptions and are labelled as such in the app."""
from pathlib import Path

SEED = 42
ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
RAW_TRAIN = ROOT / "playground-series-s6e9" / "train.csv"   # Kaggle S6E9 (not committed)
TRAIN_CSV = DATA_DIR / "train.csv"          # "this quarter": students model on this
NEXT_CSV = DATA_DIR / "next_month.csv"      # hidden until Round 6 reveal

TARGET = "Will_Buy_EV"
ID_COL = "id"
LEAK_COL = "Followup_Calls_Logged"          # planted: recorded AFTER the purchase decision
MNAR_COL = "Annual_Income_USD"              # planted missing-not-at-random values
MNAR_P_BUYER = 0.03                         # share of buyers with income left blank
MNAR_P_NONBUYER = 0.25                      # share of non-buyers with income left blank

SAMPLE_ROWS = 20_000                        # app-sized sample of the 668,665 Kaggle rows
NEXT_SHARE = 0.20

MARGIN_PER_SALE = 48_000    # INR dealer margin per EV sold (assumption)
COST_PER_CALL = 12_000      # INR per lead: home test drive + voucher (assumption)
# No hard call budget: a top-k cap hides the leakage damage (see docs/verified_numbers.md).
INSTRUCTOR_CODE = "bana2026"   # hides trap notes from students, not a security control

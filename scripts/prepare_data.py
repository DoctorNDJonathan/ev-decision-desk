"""Phase 1: build the app's frozen datasets from the Kaggle S6E9 training file.

Steps (all seeded, so re-running gives identical files):
1. Stratified sample of SAMPLE_ROWS rows from the 668,665-row Kaggle train.csv.
2. Stratified split into data/train.csv ("this quarter") and data/next_month.csv (hidden).
3. Plant the leakage trap: Followup_Calls_Logged, logged by the sales team AFTER a lead
   bought or walked away. Strongly tied to the outcome in train; blank in next_month
   because, at decision time, no follow-up calls have happened yet.
4. Plant missing-not-at-random values in Annual_Income_USD: non-buyers skip the
   income question more often, so "missingness" itself carries signal.
5. Encode the target as 0/1.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C

rng = np.random.default_rng(C.SEED)

raw = pd.read_csv(C.RAW_TRAIN)
raw[C.TARGET] = (raw[C.TARGET] == "Yes").astype(int)

sample, _ = train_test_split(raw, train_size=C.SAMPLE_ROWS, stratify=raw[C.TARGET],
                             random_state=C.SEED)
train, nxt = train_test_split(sample, test_size=C.NEXT_SHARE, stratify=sample[C.TARGET],
                              random_state=C.SEED)
train, nxt = train.copy(), nxt.copy()

# 3. Leakage column: buyers had many follow-ups (delivery, paperwork), non-buyers few.
y = train[C.TARGET].to_numpy()
train[C.LEAK_COL] = np.where(y == 1, rng.poisson(4.0, len(y)) + 1, rng.poisson(0.6, len(y)))
nxt[C.LEAK_COL] = np.nan

# 4. MNAR income: 3% of buyers vs 25% of non-buyers left it blank (both splits).
def blank_income(df):
    p = np.where(df[C.TARGET] == 1, C.MNAR_P_BUYER, C.MNAR_P_NONBUYER)
    mask = rng.random(len(df)) < p
    df.loc[mask, C.MNAR_COL] = np.nan
    return df
train, nxt = blank_income(train), blank_income(nxt)

C.DATA_DIR.mkdir(exist_ok=True)
train.sort_values(C.ID_COL).to_csv(C.TRAIN_CSV, index=False)
nxt.sort_values(C.ID_COL).to_csv(C.NEXT_CSV, index=False)
print("train", train.shape, "next_month", nxt.shape)

"""Loading and splitting. Kept free of Streamlit so tests and notebooks can reuse it."""
import pandas as pd
from sklearn.model_selection import train_test_split
import config as C


def load():
    return pd.read_csv(C.TRAIN_CSV), pd.read_csv(C.NEXT_CSV)


def features(df, drop_leak=True, drop=()):
    cols = [c for c in df.columns if c not in (C.TARGET, C.ID_COL, *drop)]
    if drop_leak:
        cols = [c for c in cols if c != C.LEAK_COL]
    return df[cols]


def validation_split(train):
    """Hold out 25% of 'this quarter' for honest validation."""
    return train_test_split(train, test_size=0.25, stratify=train[C.TARGET],
                            random_state=C.SEED)

# Verified numbers — locked 30 Nov 2026

Source: Kaggle Playground S6E9 train.csv (668,665 rows, 17.46% buyers, no missing values).
Produced by `scripts/prepare_data.py` then `scripts/verify_numbers.py` (seed 42).
Machine-readable copy: `docs/verified_numbers.json` (asserted by `tests/test_engine.py`).
Money: INR, Indian digit grouping. All "next month" figures are on the 4,000 hidden leads.

## Data
| Item | Value |
| --- | --- |
| App sample (stratified) | 20,000 rows |
| train.csv / of which validation | 16,000 / 4,000 |
| next_month.csv (hidden) | 4,000 (699 buyers) |
| Buy rate train / next month | 17.46% / 17.48% |
| Planted leakage | Followup_Calls_Logged: buyers Poisson(4)+1, non-buyers Poisson(0.6); blank in next month |
| Planted missing (MNAR) | Annual_Income_USD blank for 3% of buyers, 25% of non-buyers |
| Call budget | None (a top-k cap hides the leakage damage — see Design notes) |

## Business assumptions (illustrative)
Margin per sale 48,000 · cost per lead 12,000 · Elkan threshold = 12,000 / 48,000 = **0.25**.

## Acceptance checks
| Lesson | Evidence | Pass |
| --- | --- | --- |
| Accuracy paradox | "Nobody buys": 82.5% accuracy, profit 0. "Call everyone": -1,44,48,000 | Yes |
| Leakage | Logistic + leak: validation accuracy 98.1%, AUC 0.997 → next-month profit 10,80,000 at 0.5 (clean: 1,42,20,000). Calls only 159 leads at 0.25. Tree + leak: profit 0 | Yes |
| Threshold | Logistic clean: 1,42,20,000 at 0.5 → 1,68,24,000 at 0.21 (validation-tuned); 1,67,16,000 at Elkan 0.25 | Yes |
| Missing values | Logistic at 0.25: median 1,67,16,000 → median + missing flag 1,76,64,000 (+9,48,000) | Yes |

## Next-month results by model (clean features)
| Model | Val AUC | Next AUC | Profit @0.5 | Best t (val) | Profit @best t | Profit @0.25 |
| --- | --- | --- | --- | --- | --- | --- |
| Logistic + missing flag | 0.946 | 0.948 | 1,50,96,000 | 0.19 | 1,76,76,000 | 1,76,64,000 |
| Random forest | 0.938 | 0.943 | 1,41,84,000 | 0.23 | 1,70,16,000 | 1,72,20,000 |
| Logistic (median) | 0.937 | 0.939 | 1,42,20,000 | 0.21 | 1,68,24,000 | 1,67,16,000 |
| Tree depth 4 | 0.922 | 0.929 | 1,54,44,000 | 0.32 | 1,54,44,000 | 1,56,84,000 |
| Tree depth 2 | 0.841 | 0.846 | 1,17,48,000 | 0.26 | 1,17,48,000 | 1,21,44,000 |
| Baseline (nobody buys) | 0.500 | 0.500 | 0 | — | 0 | 0 |

Perfect foresight (call only the 699 buyers): 2,51,64,000.

## Design notes
1. No hard budget: with a top-700 cap the leaked model ranks almost as well as the clean one
   (1,45,92,000 vs 1,47,36,000 in the Phase 1 run); it fails through over-confident probabilities,
   which only the threshold round exposes.
2. MNAR strength 3% / 25% chosen over 4% / 12% (flag gain was only ~2 lakh) and 2% / 35% (30% overall
   missing felt implausible).

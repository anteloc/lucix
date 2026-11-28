# E1 – noise injection (156 states, 12 base chunks, model jev-1.14.0)

## Spearman ρ with true signal share (pairwise = ordering accuracy within a chunk)

|                 | expected   |   overall |   filler |   repetition |   off_topic |   boilerplate |   pairwise |
|:----------------|:-----------|----------:|---------:|-------------:|------------:|--------------:|-----------:|
| density         | +          |      0.53 |     0.97 |         0.96 |        0.27 |          0.94 |       0.89 |
| noise_share     | -          |     -0.94 |    -0.97 |        -0.97 |       -0.96 |         -0.96 |       1.00 |
| importance      | ?          |      0.41 |     0.23 |         0.40 |        0.81 |          0.63 |     nan    |
| has_filler      | -          |     -0.24 |    -0.93 |        -0.66 |       -0.23 |         -0.78 |       0.80 |
| has_repetition  | -          |     -0.04 |    -0.71 |        -0.79 |        0.57 |         -0.25 |       0.62 |
| has_off_topic   | -          |     -0.34 |    -0.66 |        -0.25 |       -0.76 |         -0.84 |       0.79 |
| has_boilerplate | -          |     -0.37 |    -0.80 |        -0.84 |       -0.44 |         -0.82 |       0.83 |
| usefulness      | +          |      0.86 |     0.97 |         0.91 |        0.95 |          0.93 |       0.99 |
| signal_share_v0 | +          |      0.53 |     0.91 |         0.92 |        0.45 |          0.94 |       0.90 |
| signal_share    | +          |      0.94 |     0.97 |         0.97 |        0.96 |          0.96 |       1.00 |

## Noise Nouls: ROC-AUC, clean vs own noise type

|                 |   AUC@0.25 |   AUC@0.5 |   AUC@0.75 |
|:----------------|-----------:|----------:|-----------:|
| has_filler      |       1.00 |      1.00 |       1.00 |
| has_repetition  |       1.00 |      1.00 |       1.00 |
| has_off_topic   |       1.00 |      1.00 |       1.00 |
| has_boilerplate |       1.00 |      1.00 |       1.00 |

## Mean Noul value by noise type (all shares); the diagonal should stand out

|                 |   clean |   filler |   repetition |   off_topic |   boilerplate |
|:----------------|--------:|---------:|-------------:|------------:|--------------:|
| has_filler      |    0.05 |     0.97 |         0.18 |        0.20 |          0.83 |
| has_repetition  |    0.15 |     0.41 |         0.99 |        0.08 |          0.13 |
| has_off_topic   |    0.05 |     0.47 |         0.06 |        0.99 |          0.98 |
| has_boilerplate |    0.04 |     0.58 |         0.24 |        0.54 |          0.98 |

## Mean answers per noise level

|                       |   true_signal_share |   signal_share |   usefulness |   noise_share |   density |
|:----------------------|--------------------:|---------------:|-------------:|--------------:|----------:|
| ('boilerplate', 0.25) |                0.70 |           0.71 |         0.62 |          0.53 |      0.69 |
| ('boilerplate', 0.5)  |                0.48 |           0.39 |         0.52 |          0.88 |      0.52 |
| ('boilerplate', 0.75) |                0.24 |           0.14 |         0.41 |          0.98 |      0.39 |
| ('clean', 0.0)        |                1.00 |           0.99 |         0.97 |          0.04 |      0.98 |
| ('filler', 0.25)      |                0.73 |           0.70 |         0.65 |          0.55 |      0.65 |
| ('filler', 0.5)       |                0.49 |           0.44 |         0.55 |          0.86 |      0.38 |
| ('filler', 0.75)      |                0.25 |           0.12 |         0.44 |          0.98 |      0.33 |
| ('off_topic', 0.25)   |                0.73 |           0.65 |         0.60 |          0.62 |      0.70 |
| ('off_topic', 0.5)    |                0.49 |           0.35 |         0.45 |          0.91 |      0.80 |
| ('off_topic', 0.75)   |                0.25 |           0.15 |         0.38 |          0.98 |      0.90 |
| ('repetition', 0.25)  |                0.65 |           0.70 |         0.66 |          0.55 |      0.66 |
| ('repetition', 0.5)   |                0.50 |           0.60 |         0.65 |          0.69 |      0.59 |
| ('repetition', 0.75)  |                0.25 |           0.32 |         0.52 |          0.93 |      0.40 |

## Calibration of noise_share (the points lucix.jev uses)

|    |   noise_share answer |   true noise share |
|---:|---------------------:|-------------------:|
|  0 |                0.000 |              0.000 |
|  1 |                0.037 |              0.000 |
|  2 |                0.559 |              0.297 |
|  3 |                0.834 |              0.511 |
|  4 |                0.970 |              0.753 |
|  5 |                1.000 |              1.000 |

Mean absolute error of the estimated signal share:

|                                     |   MAE |
|:------------------------------------|------:|
| signal_share_v0                     | 0.150 |
| 1 - noise_share (raw)               | 0.249 |
| signal_share (calibrated, held-out) | 0.084 |

## Verdicts

- T1 signal_share_v0 (pre-registered composite) ρ ≥ 0.7 overall and per type: overall 0.53, worst 0.45 → FAILED
- T3 signal_share_v0 beats holistic usefulness: ρ 0.53 vs 0.86 → FAILED
- T1 signal_share (replacement, chosen after seeing E1) ρ ≥ 0.7 overall and per type: overall 0.94, worst 0.94 → HELD
- T3 signal_share beats holistic usefulness: ρ 0.94 vs 0.86 → HELD
- T2 every noise Noul AUC@0.25 ≥ 0.8: worst 1.00 → HELD

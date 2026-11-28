# E5 – task relevance against human gold labels (model jev-1.14.0)

## qasper: 60 documents, 191 answerable and 11 unanswerable tasks, 981 chunks

|                |   ROC-AUC pooled | ROC-AUC per document   |
|:---------------|-----------------:|:-----------------------|
| needed         |            0.898 | 0.908 [0.886, 0.926]   |
| on_subject     |            0.901 | 0.909 [0.886, 0.927]   |
| relevant_share |            0.86  | 0.884 [0.862, 0.905]   |

|                         |   tokens_kept |   recall |   precision |   median kept_vs_gold |
|:------------------------|--------------:|---------:|------------:|----------------------:|
| ('needed', 0.3)         |         0.411 |    0.895 |       0.362 |                 3.113 |
| ('needed', 0.5)         |         0.315 |    0.826 |       0.430 |                 2.282 |
| ('needed', 0.7)         |         0.222 |    0.743 |       0.510 |                 1.496 |
| ('on_subject', 0.3)     |         0.444 |    0.933 |       0.329 |                 3.409 |
| ('on_subject', 0.5)     |         0.329 |    0.845 |       0.410 |                 2.317 |
| ('on_subject', 0.7)     |         0.234 |    0.749 |       0.499 |                 1.571 |
| ('relevant_share', 0.3) |         0.311 |    0.766 |       0.416 |                 2.050 |
| ('relevant_share', 0.5) |         0.132 |    0.408 |       0.498 |                 0.799 |
| ('relevant_share', 0.7) |         0.056 |    0.209 |       0.540 |                 0.000 |

Keep rule needed ≥ 0.3, per document mean [95% CI]: recall 0.91 [0.88, 0.94], tokens kept 0.41 [0.37, 0.46], kept/gold 3.94 [3.30, 4.95]

Unanswerable tasks: nothing kept for 27%; mean tokens kept 23.6% (answerable tasks: 41.1%)

Post hoc, human agreement on evidence chunks (120 questions with 2+ annotators): one annotator's chunks recover 0.73 of another's, with precision 0.73. Jev at needed ≥ 0.3 against the union of annotators: recall 0.89, precision 0.36.

## squad: 35 documents, 279 answerable and 140 unanswerable tasks, 501 chunks

|                |   ROC-AUC pooled | ROC-AUC per document   |
|:---------------|-----------------:|:-----------------------|
| needed         |            0.992 | 0.991 [0.981, 0.995]   |
| on_subject     |            0.991 | 0.989 [0.977, 0.994]   |
| relevant_share |            0.924 | 0.925 [0.899, 0.946]   |

|                         |   tokens_kept |   recall |   precision |   median kept_vs_gold |
|:------------------------|--------------:|---------:|------------:|----------------------:|
| ('needed', 0.3)         |         0.172 |    0.989 |       0.749 |                 1.000 |
| ('needed', 0.5)         |         0.140 |    0.978 |       0.819 |                 1.000 |
| ('needed', 0.7)         |         0.111 |    0.932 |       0.861 |                 1.000 |
| ('on_subject', 0.3)     |         0.183 |    0.989 |       0.729 |                 1.000 |
| ('on_subject', 0.5)     |         0.142 |    0.968 |       0.799 |                 1.000 |
| ('on_subject', 0.7)     |         0.110 |    0.935 |       0.871 |                 1.000 |
| ('relevant_share', 0.3) |         0.067 |    0.136 |       0.300 |                 0.000 |
| ('relevant_share', 0.5) |         0.012 |    0.022 |       0.181 |                 0.000 |
| ('relevant_share', 0.7) |         0.003 |    0.007 |       0.214 |                 0.000 |

Keep rule needed ≥ 0.3, per document mean [95% CI]: recall 0.99 [0.97, 1.00], tokens kept 0.17 [0.15, 0.20], kept/gold 1.39 [1.21, 1.67]

Unanswerable tasks: nothing kept for 42%; mean tokens kept 8.6% (answerable tasks: 17.2%)

## Verdicts

- T11 qasper: needed ROC-AUC ≥ 0.9: 0.898 → FAILED
- T12 qasper: recall ≥ 0.9 and kept/gold ≤ 2 at needed ≥ 0.3: recall 0.89, kept/gold 3.11 → FAILED
- T13 qasper: nothing kept for ≥ 50% of unanswerable questions: 27% → FAILED
- T11 squad: needed ROC-AUC ≥ 0.9: 0.992 → HELD
- T12 squad: recall ≥ 0.9 and kept/gold ≤ 2 at needed ≥ 0.3: recall 0.99, kept/gold 1.00 → HELD

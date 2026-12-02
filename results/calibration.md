# Calibration of `needed` (model jev-1.14.0)

Fitted on 12,035 labelled (task, chunk) pairs: QASPER 3,353, SQuAD 2.0 6,002, 11 documents 2,680.
45 points in skills/lucix/scripts/lucix/needed_calibration.json.

## Reliability: how often a chunk with this answer is labelled needed

| needed      |   chunks |   mean_needed |   labelled_needed |   p_needed (calibrated) |
|:------------|---------:|--------------:|------------------:|------------------------:|
| [0.0, 0.1)  | 7645.000 |         0.041 |             0.000 |                   0.000 |
| [0.1, 0.3)  | 2101.000 |         0.167 |             0.018 |                   0.014 |
| [0.3, 0.5)  |  625.000 |         0.390 |             0.062 |                   0.054 |
| [0.5, 0.7)  |  541.000 |         0.592 |             0.113 |                   0.121 |
| [0.7, 0.9)  |  473.000 |         0.804 |             0.239 |                   0.276 |
| [0.9, 0.95) |  252.000 |         0.922 |             0.448 |                   0.489 |
| [0.95, 1.0) |  398.000 |         0.967 |             0.799 |                   0.843 |

## Held out: each dataset estimated by a calibration fitted on the other two

Cells: labelled / estimated / mean absolute error per task (answerable tasks whose estimate is defined). `kept t` = share of needed tokens kept at needed ≥ t; density = needed tokens / tokens.

|                                             | QASPER             | SQuAD 2.0          | 11 documents       |
|:--------------------------------------------|:-------------------|:-------------------|:-------------------|
| density before                              | 0.13 / 0.14 / 0.08 | 0.08 / 0.08 / 0.03 | 0.10 / 0.08 / 0.04 |
| kept 0.1                                    | 0.99 / 1.00 / 0.01 | 1.00 / 1.00 / 0.00 | 1.00 / 1.00 / 0.00 |
| kept 0.3                                    | 0.95 / 0.96 / 0.07 | 1.00 / 0.96 / 0.04 | 0.97 / 0.95 / 0.07 |
| density after 0.3                           | 0.37 / 0.33 / 0.21 | 0.74 / 0.59 / 0.21 | 0.61 / 0.42 / 0.23 |
| kept 0.5                                    | 0.92 / 0.92 / 0.11 | 1.00 / 0.93 / 0.07 | 0.92 / 0.89 / 0.12 |
| kept 0.7                                    | 0.86 / 0.80 / 0.19 | 0.98 / 0.90 / 0.10 | 0.85 / 0.82 / 0.18 |
| tasks estimated (skipped: top needed < 0.7) | 166 (25)           | 264 (15)           | 55 (3)             |

|                  |   QASPER |   SQuAD 2.0 |   11 documents |
|:-----------------|---------:|------------:|---------------:|
| Brier raw        |    0.131 |       0.038 |          0.054 |
| Brier calibrated |    0.056 |       0.013 |          0.029 |

## Keep rules on held-out datasets

Means over answerable tasks. `needed kept`: labelled needed tokens kept; `estimated`: the tool's estimate of it (tasks whose top needed ≥ 0.7); `removed`: share of the document's tokens left out; `complete`: tasks that kept every labelled chunk, then after also reading back the 1 or 3 most-needed chunks left out; `removed, reading back on demand`: what stays removed when the agent reads those 3 back, best first, only while something is missing (an upper bound: it assumes the agent always notices). Targets (not adopted) fall back to needed ≥ 0.3 where the top needed < 0.7.

| dataset      | rule                     |   needed kept |   estimated | removed   | complete   | complete, reading back 1   | complete, reading back 3   | removed, reading back on demand   |
|:-------------|:-------------------------|--------------:|------------:|:----------|:-----------|:---------------------------|:---------------------------|:----------------------------------|
| QASPER       | needed ≥ 0.1             |          0.99 |        1    | 32%       | 98%        | 100%                       | 100%                       | 32%                               |
| QASPER       | needed ≥ 0.3             |          0.89 |        0.96 | 59%       | 86%        | 93%                        | 96%                        | 57%                               |
| QASPER       | needed ≥ 0.5             |          0.83 |        0.92 | 68%       | 78%        | 87%                        | 94%                        | 65%                               |
| QASPER       | needed ≥ 0.7             |          0.75 |        0.8  | 78%       | 69%        | 79%                        | 92%                        | 72%                               |
| QASPER       | target 80% (not adopted) |          0.86 |        0.88 | 71%       | 78%        | 88%                        | 94%                        | 68%                               |
| QASPER       | target 90% (not adopted) |          0.9  |        0.95 | 64%       | 84%        | 92%                        | 96%                        | 62%                               |
| QASPER       | target 95% (not adopted) |          0.9  |        0.97 | 58%       | 86%        | 92%                        | 96%                        | 56%                               |
| QASPER       | target 99% (not adopted) |          0.92 |        1    | 48%       | 90%        | 95%                        | 99%                        | 47%                               |
| SQuAD 2.0    | needed ≥ 0.1             |          1    |        1    | 72%       | 100%       | 100%                       | 100%                       | 72%                               |
| SQuAD 2.0    | needed ≥ 0.3             |          0.99 |        0.96 | 83%       | 99%        | 100%                       | 100%                       | 83%                               |
| SQuAD 2.0    | needed ≥ 0.5             |          0.98 |        0.93 | 86%       | 98%        | 100%                       | 100%                       | 86%                               |
| SQuAD 2.0    | needed ≥ 0.7             |          0.93 |        0.9  | 89%       | 93%        | 100%                       | 100%                       | 88%                               |
| SQuAD 2.0    | target 80% (not adopted) |          0.99 |        0.93 | 86%       | 99%        | 100%                       | 100%                       | 86%                               |
| SQuAD 2.0    | target 90% (not adopted) |          0.99 |        0.97 | 82%       | 99%        | 100%                       | 100%                       | 82%                               |
| SQuAD 2.0    | target 95% (not adopted) |          0.99 |        0.98 | 79%       | 99%        | 100%                       | 100%                       | 79%                               |
| SQuAD 2.0    | target 99% (not adopted) |          0.99 |        1    | 71%       | 99%        | 100%                       | 100%                       | 71%                               |
| 11 documents | needed ≥ 0.1             |          1    |        1    | 59%       | 100%       | 100%                       | 100%                       | 59%                               |
| 11 documents | needed ≥ 0.3             |          0.96 |        0.95 | 76%       | 84%        | 95%                        | 98%                        | 75%                               |
| 11 documents | needed ≥ 0.5             |          0.9  |        0.89 | 82%       | 78%        | 86%                        | 97%                        | 81%                               |
| 11 documents | needed ≥ 0.7             |          0.81 |        0.82 | 88%       | 59%        | 74%                        | 86%                        | 85%                               |
| 11 documents | target 80% (not adopted) |          0.88 |        0.89 | 83%       | 64%        | 81%                        | 90%                        | 81%                               |
| 11 documents | target 90% (not adopted) |          0.93 |        0.94 | 77%       | 74%        | 90%                        | 93%                        | 76%                               |
| 11 documents | target 95% (not adopted) |          0.96 |        0.97 | 71%       | 86%        | 91%                        | 97%                        | 71%                               |
| 11 documents | target 99% (not adopted) |          0.98 |        1    | 61%       | 95%        | 100%                       | 100%                       | 61%                               |

## Coverage: does the top `needed` tell answerable tasks from absent ones? (descriptive, no fitting)

|              |   absent tasks |   answerable tasks | top < 0.3: absent / answerable   | top < 0.7: absent / answerable   | top < 0.9: absent / answerable   |   ROC-AUC (top needed) |
|:-------------|---------------:|-------------------:|:---------------------------------|:---------------------------------|:---------------------------------|-----------------------:|
| 11 documents |             12 |                 58 | 100% / 0%                        | 100% / 5%                        | 100% / 17%                       |                   1    |
| QASPER       |             11 |                191 | 27% / 4%                         | 64% / 13%                        | 82% / 38%                        |                   0.84 |
| SQuAD 2.0    |            140 |                279 | 42% / 1%                         | 79% / 5%                         | 94% / 12%                        |                   0.96 |


# Is Jev worth it? Jev against truncation, keyword search, embeddings and a reranker

## Summary: share of tasks that kept every labelled chunk, for the same token budget

|                                                                         | truncation   | BM25   | embeddings   | reranker   | Jev   |
|:------------------------------------------------------------------------|:-------------|:-------|:-------------|:-----------|:------|
| ("Jev's own (needed ≥ 0.3)", 'SQuAD 2.0 (human labels), 279 tasks')     | 25%          | 92%    | 80%          | 94%        | 99%   |
| ('25% of tokens', 'SQuAD 2.0 (human labels), 279 tasks')                | 26%          | 93%    | 84%          | 95%        | 100%  |
| ("Jev's own (needed ≥ 0.3)", 'QASPER papers (human labels), 191 tasks') | 39%          | 55%    | 64%          | 62%        | 86%   |
| ('25% of tokens', 'QASPER papers (human labels), 191 tasks')            | 14%          | 41%    | 48%          | 50%        | 73%   |
| ("Jev's own (needed ≥ 0.3)", '11 documents (Claude labels), 58 tasks')  | 16%          | 64%    | 76%          | 72%        | 84%   |
| ('25% of tokens', '11 documents (Claude labels), 58 tasks')             | 16%          | 62%    | 76%          | 79%        | 88%   |

Cells below: needed text kept, mean over documents [95% CI]; complete = tasks that kept every labelled chunk. Last row: ROC-AUC per task of each ranking.

## SQuAD 2.0 (human labels): 279 answerable tasks

|                          | truncation                      | BM25                            | embeddings                      | reranker                        | Jev                              |
|:-------------------------|:--------------------------------|:--------------------------------|:--------------------------------|:--------------------------------|:---------------------------------|
| 10% of tokens            | 0.05 [0.03, 0.09]; complete 5%  | 0.56 [0.43, 0.68]; complete 57% | 0.45 [0.35, 0.54]; complete 45% | 0.58 [0.44, 0.70]; complete 58% | 0.64 [0.49, 0.77]; complete 65%  |
| 25% of tokens            | 0.26 [0.21, 0.32]; complete 26% | 0.93 [0.89, 0.96]; complete 93% | 0.84 [0.79, 0.89]; complete 84% | 0.95 [0.91, 0.98]; complete 95% | 1.00 [0.98, 1.00]; complete 100% |
| 50% of tokens            | 0.53 [0.46, 0.62]; complete 53% | 0.98 [0.95, 1.00]; complete 98% | 0.95 [0.91, 0.97]; complete 95% | 0.98 [0.95, 0.99]; complete 98% | 1.00 [1.00, 1.00]; complete 100% |
| Jev's own (needed ≥ 0.3) | 0.25 [0.19, 0.31]; complete 25% | 0.92 [0.89, 0.95]; complete 92% | 0.80 [0.75, 0.84]; complete 80% | 0.94 [0.91, 0.97]; complete 94% | 0.99 [0.97, 1.00]; complete 99%  |
| ROC-AUC                  | 0.533 [0.493, 0.577]            | 0.960 [0.937, 0.973]            | 0.916 [0.891, 0.934]            | 0.969 [0.947, 0.982]            | 0.995 [0.990, 0.997]             |

## QASPER papers (human labels): 191 answerable tasks

|                          | truncation                      | BM25                            | embeddings                      | reranker                        | Jev                             |
|:-------------------------|:--------------------------------|:--------------------------------|:--------------------------------|:--------------------------------|:--------------------------------|
| 10% of tokens            | 0.05 [0.02, 0.09]; complete 3%  | 0.22 [0.16, 0.30]; complete 16% | 0.26 [0.20, 0.34]; complete 23% | 0.21 [0.14, 0.28]; complete 18% | 0.39 [0.31, 0.47]; complete 33% |
| 25% of tokens            | 0.25 [0.18, 0.34]; complete 14% | 0.49 [0.40, 0.57]; complete 41% | 0.55 [0.47, 0.62]; complete 48% | 0.56 [0.48, 0.65]; complete 50% | 0.81 [0.75, 0.86]; complete 73% |
| 50% of tokens            | 0.49 [0.41, 0.57]; complete 41% | 0.73 [0.65, 0.79]; complete 63% | 0.79 [0.72, 0.85]; complete 73% | 0.78 [0.70, 0.84]; complete 73% | 0.94 [0.90, 0.97]; complete 91% |
| Jev's own (needed ≥ 0.3) | 0.46 [0.37, 0.55]; complete 39% | 0.68 [0.60, 0.75]; complete 55% | 0.66 [0.58, 0.73]; complete 64% | 0.67 [0.59, 0.74]; complete 62% | 0.91 [0.88, 0.94]; complete 86% |
| ROC-AUC                  | 0.531 [0.481, 0.580]            | 0.742 [0.701, 0.779]            | 0.749 [0.694, 0.790]            | 0.748 [0.699, 0.786]            | 0.925 [0.902, 0.943]            |

## 11 documents (Claude labels): 58 answerable tasks

|                          | truncation                      | BM25                            | embeddings                      | reranker                        | Jev                             |
|:-------------------------|:--------------------------------|:--------------------------------|:--------------------------------|:--------------------------------|:--------------------------------|
| 10% of tokens            | 0.08 [0.03, 0.16]; complete 3%  | 0.48 [0.34, 0.62]; complete 33% | 0.59 [0.41, 0.74]; complete 47% | 0.54 [0.37, 0.68]; complete 40% | 0.62 [0.44, 0.75]; complete 52% |
| 25% of tokens            | 0.20 [0.10, 0.36]; complete 16% | 0.73 [0.59, 0.85]; complete 62% | 0.85 [0.73, 0.93]; complete 76% | 0.87 [0.74, 0.95]; complete 79% | 0.91 [0.77, 0.97]; complete 88% |
| 50% of tokens            | 0.51 [0.34, 0.61]; complete 38% | 0.88 [0.81, 0.94]; complete 74% | 0.96 [0.91, 0.99]; complete 91% | 0.97 [0.93, 0.99]; complete 90% | 0.99 [0.98, 1.00]; complete 95% |
| Jev's own (needed ≥ 0.3) | 0.26 [0.13, 0.38]; complete 16% | 0.82 [0.72, 0.89]; complete 64% | 0.89 [0.83, 0.95]; complete 76% | 0.90 [0.82, 0.95]; complete 72% | 0.96 [0.90, 0.99]; complete 84% |
| ROC-AUC                  | 0.451 [0.372, 0.532]            | 0.866 [0.780, 0.920]            | 0.946 [0.886, 0.975]            | 0.938 [0.893, 0.970]            | 0.978 [0.954, 0.989]            |

Local scoring time for 9,399 (task, chunk) pairs on this machine: BM25 0 s, embeddings 175 s, reranker 766 s.


# E3 – injected noise on new documents, calibration frozen from E1 (model jev-1.14.0)

## Pilot: 10 documents, one per genre (508 states)

|                     | genre                      |   ρ signal_share |   ρ usefulness |   pairwise |   MAE |   clean signal_share |
|:--------------------|:---------------------------|-----------------:|---------------:|-----------:|------:|---------------------:|
| codex_prompt        | system prompt              |             0.85 |           0.70 |       1.00 |  0.10 |                 0.96 |
| jev_skill           | agent skill                |             0.75 |           0.55 |       0.99 |  0.11 |                 0.97 |
| httpx_quickstart    | tutorial                   |             0.89 |           0.93 |       1.00 |  0.09 |                 0.97 |
| typesafe_client_api | API reference              |             0.80 |           0.77 |       0.99 |  0.19 |                 0.91 |
| pandas_readme       | project README             |             0.87 |           0.60 |       0.99 |  0.12 |                 0.90 |
| httpx_changelog     | changelog                  |             0.82 |           0.77 |       1.00 |  0.10 |                 0.99 |
| rfc7519             | specification (plain text) |             0.89 |           0.82 |       1.00 |  0.16 |                 0.77 |
| json_encoder        | source code                |             0.93 |           0.70 |       1.00 |  0.09 |                 0.99 |
| agpl                | legal text                 |             0.88 |           0.80 |       1.00 |  0.14 |                 0.88 |
| pydantic_issue      | issue thread               |             0.83 |           0.75 |       1.00 |  0.15 |                 0.88 |

Pooled: ρ 0.83, pairwise 1.00, MAE 0.124

## Sample: 72 documents in 9 genres (3596 states)

Mean over documents [95% bootstrap interval over documents]:

|                    |   documents | ρ signal_share    | ρ usefulness      | pairwise          | MAE               | clean read as     |
|:-------------------|------------:|:------------------|:------------------|:------------------|:------------------|:------------------|
| agent_instructions |           8 | 0.86 [0.79, 0.89] | 0.81 [0.76, 0.84] | 1.00 [1.00, 1.00] | 0.09 [0.07, 0.10] | 0.98 [0.97, 0.99] |
| issue_thread       |           8 | 0.85 [0.82, 0.88] | 0.69 [0.60, 0.77] | 1.00 [0.99, 1.00] | 0.13 [0.10, 0.15] | 0.88 [0.84, 0.92] |
| readme             |           8 | 0.77 [0.74, 0.79] | 0.62 [0.55, 0.69] | 0.99 [0.99, 1.00] | 0.15 [0.14, 0.16] | 0.87 [0.84, 0.92] |
| changelog          |           8 | 0.75 [0.68, 0.83] | 0.72 [0.65, 0.79] | 1.00 [1.00, 1.00] | 0.13 [0.09, 0.16] | 0.99 [0.97, 0.99] |
| docs_page          |           8 | 0.83 [0.78, 0.87] | 0.77 [0.71, 0.82] | 1.00 [0.99, 1.00] | 0.11 [0.10, 0.12] | 0.97 [0.96, 0.98] |
| source_code        |           8 | 0.90 [0.87, 0.92] | 0.77 [0.71, 0.82] | 1.00 [0.99, 1.00] | 0.11 [0.10, 0.13] | 0.95 [0.93, 0.97] |
| encyclopedia       |           8 | 0.75 [0.73, 0.77] | 0.60 [0.54, 0.63] | 1.00 [0.99, 1.00] | 0.12 [0.11, 0.13] | 0.95 [0.92, 0.97] |
| rfc                |           8 | 0.83 [0.77, 0.86] | 0.67 [0.63, 0.72] | 0.98 [0.96, 0.99] | 0.18 [0.17, 0.19] | 0.80 [0.77, 0.83] |
| license            |           8 | 0.74 [0.68, 0.82] | 0.65 [0.58, 0.75] | 0.99 [0.99, 1.00] | 0.13 [0.12, 0.14] | 0.90 [0.87, 0.93] |
| ALL                |          72 | 0.81 [0.79, 0.83] | 0.70 [0.68, 0.73] | 1.00 [0.99, 1.00] | 0.13 [0.12, 0.13] | 0.92 [0.90, 0.94] |

Pooled over all sampled states: ρ 0.78, pairwise 1.00, MAE 0.126

### Sample, per noise type

|             |    ρ |   MAE |
|:------------|-----:|------:|
| filler      | 0.92 |  0.15 |
| repetition  | 0.84 |  0.10 |
| off_topic   | 0.92 |  0.13 |
| boilerplate | 0.93 |  0.14 |

### Sample, noise Nouls: ROC-AUC, clean vs own noise type

|                 |   AUC@0.25 |   AUC@0.5 |   AUC@0.75 |
|:----------------|-----------:|----------:|-----------:|
| has_filler      |       1.00 |      1.00 |       1.00 |
| has_repetition  |       1.00 |      1.00 |       1.00 |
| has_off_topic   |       1.00 |      1.00 |       1.00 |
| has_boilerplate |       0.99 |      1.00 |       1.00 |

### Sample, mean answers per noise level

|                       |   true_signal_share |   signal_share |   noise_share |
|:----------------------|--------------------:|---------------:|--------------:|
| ('boilerplate', 0.25) |                0.71 |           0.59 |          0.69 |
| ('boilerplate', 0.5)  |                0.49 |           0.33 |          0.92 |
| ('boilerplate', 0.75) |                0.25 |           0.16 |          0.98 |
| ('clean', 0.0)        |                1.00 |           0.92 |          0.17 |
| ('filler', 0.25)      |                0.75 |           0.58 |          0.71 |
| ('filler', 0.5)       |                0.51 |           0.36 |          0.90 |
| ('filler', 0.75)      |                0.27 |           0.15 |          0.98 |
| ('off_topic', 0.25)   |                0.73 |           0.55 |          0.75 |
| ('off_topic', 0.5)    |                0.50 |           0.34 |          0.91 |
| ('off_topic', 0.75)   |                0.26 |           0.23 |          0.97 |
| ('repetition', 0.25)  |                0.67 |           0.64 |          0.63 |
| ('repetition', 0.5)   |                0.50 |           0.51 |          0.78 |
| ('repetition', 0.75)  |                0.25 |           0.32 |          0.92 |

## Verdicts

- T6 (pilot) ρ ≥ 0.7 pooled and per document, pairwise ≥ 0.9: pooled 0.83, worst jev_skill 0.75, pairwise 1.00 → HELD
- T7 (pilot) MAE ≤ 0.12: 0.124 → FAILED
- T8 (pilot) every noise Noul AUC@0.25 ≥ 0.8: worst 1.00 → HELD
- T6s (sample) pooled ρ ≥ 0.7, every genre's mean ρ ≥ 0.7, pairwise ≥ 0.9: pooled 0.78, worst genre license 0.74, pairwise 1.00 → HELD
- T7s (sample) MAE ≤ 0.12: 0.126 → FAILED
- T8s (sample) every noise Noul AUC@0.25 ≥ 0.8: worst 0.99 → HELD

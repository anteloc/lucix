# Would it work? Distillation metrics

Task mode: keep chunks with `needed` ≥ threshold. Means over documents [95% bootstrap CI]; 'tasks complete' = share of tasks that kept every gold chunk.

|                                                |   tasks | tokens removed    | signal kept       | tasks complete   | density before → after (median)   | lift (median)   | SNR before → after (median)   | oracle: tokens removed   | absent tasks: tokens removed   |
|:-----------------------------------------------|--------:|:------------------|:------------------|:-----------------|:----------------------------------|:----------------|:------------------------------|:-------------------------|:-------------------------------|
| ('SQuAD 2.0 (human gold)', 0.1)                |     279 | 0.72 [0.68, 0.76] | 1.00 [1.00, 1.00] | 100%             | 0.08 → 0.50                       | 6.4×            | 0.08 → 1.02                   | 92%                      | 74%                            |
| ('SQuAD 2.0 (human gold)', 0.3)                |     279 | 0.83 [0.80, 0.85] | 0.99 [0.97, 1.00] | 99%              | 0.08 → 1.00                       | 8.6×            | 0.08 → inf                    | 92%                      | 91%                            |
| ('SQuAD 2.0 (human gold)', 0.5)                |     279 | 0.86 [0.83, 0.88] | 0.98 [0.95, 0.99] | 98%              | 0.08 → 1.00                       | 9.6×            | 0.08 → inf                    | 92%                      | 95%                            |
| ('SQuAD 2.0 (human gold)', 0.7)                |     279 | 0.89 [0.87, 0.90] | 0.93 [0.90, 0.96] | 93%              | 0.08 → 1.00                       | 10.8×           | 0.08 → inf                    | 92%                      | 98%                            |
| ('QASPER papers (human gold)', 0.1)            |     191 | 0.32 [0.28, 0.37] | 0.99 [0.97, 1.00] | 98%              | 0.11 → 0.18                       | 1.4×            | 0.13 → 0.21                   | 86%                      | 42%                            |
| ('QASPER papers (human gold)', 0.3)            |     191 | 0.59 [0.54, 0.63] | 0.91 [0.88, 0.94] | 86%              | 0.11 → 0.29                       | 2.3×            | 0.13 → 0.43                   | 86%                      | 76%                            |
| ('QASPER papers (human gold)', 0.5)            |     191 | 0.69 [0.65, 0.73] | 0.83 [0.75, 0.88] | 78%              | 0.11 → 0.34                       | 2.8×            | 0.13 → 0.56                   | 86%                      | 86%                            |
| ('QASPER papers (human gold)', 0.7)            |     191 | 0.79 [0.75, 0.81] | 0.74 [0.66, 0.81] | 69%              | 0.11 → 0.47                       | 3.8×            | 0.13 → 1.32                   | 86%                      | 95%                            |
| ('11 documents, 10 genres (Claude gold)', 0.1) |      58 | 0.52 [0.35, 0.68] | 1.00 [1.00, 1.00] | 100%             | 0.08 → 0.32                       | 3.6×            | 0.09 → 0.46                   | 90%                      | 88%                            |
| ('11 documents, 10 genres (Claude gold)', 0.3) |      58 | 0.72 [0.61, 0.81] | 0.96 [0.90, 0.99] | 84%              | 0.08 → 0.59                       | 5.2×            | 0.09 → 1.42                   | 90%                      | 100%                           |
| ('11 documents, 10 genres (Claude gold)', 0.5) |      58 | 0.80 [0.71, 0.87] | 0.91 [0.85, 0.96] | 78%              | 0.08 → 0.84                       | 7.3×            | 0.09 → 6.65                   | 90%                      | 100%                           |
| ('11 documents, 10 genres (Claude gold)', 0.7) |      58 | 0.87 [0.82, 0.91] | 0.82 [0.70, 0.91] | 59%              | 0.08 → 1.00                       | 7.7×            | 0.09 → inf                    | 90%                      | 100%                           |

## Per document of the 11 (needed ≥ 0.3)

| doc                 | genre                      |   tasks |   tokens_removed |   signal_kept |   complete |   density_before |   density_after |   lift |
|:--------------------|:---------------------------|--------:|-----------------:|--------------:|-----------:|-----------------:|----------------:|-------:|
| sukarno             | encyclopedia article       |      18 |             0.88 |          0.96 |       0.72 |             0.06 |            0.86 |  14.72 |
| codex_prompt        | system prompt              |       4 |             0.73 |          1.00 |       1.00 |             0.13 |            0.40 |   2.96 |
| jev_skill           | agent skill                |       4 |             0.54 |          1.00 |       1.00 |             0.11 |            0.45 |   4.23 |
| httpx_quickstart    | tutorial                   |       4 |             0.91 |          1.00 |       1.00 |             0.07 |            1.00 |  14.17 |
| typesafe_client_api | API reference              |       4 |             0.70 |          1.00 |       1.00 |             0.17 |            0.65 |   3.86 |
| pandas_readme       | project README             |       4 |             0.79 |          1.00 |       1.00 |             0.06 |            0.41 |   6.63 |
| httpx_changelog     | changelog                  |       4 |             0.95 |          0.79 |       0.75 |             0.05 |            0.89 |  18.34 |
| rfc7519             | specification (plain text) |       4 |             0.85 |          1.00 |       1.00 |             0.05 |            0.32 |   6.28 |
| json_encoder        | source code                |       4 |             0.45 |          0.95 |       0.75 |             0.21 |            0.53 |   2.48 |
| agpl                | legal text                 |       4 |             0.73 |          0.86 |       0.75 |             0.11 |            0.72 |   6.26 |
| pydantic_issue      | issue thread               |       4 |             0.44 |          0.98 |       0.75 |             0.07 |            0.15 |   2.10 |

## No task: filtering natural boilerplate on the 38 sampled web pages

Keep chunks with score ≥ threshold. Means over pages [95% CI]. `value` = signal_share × importance (`lucix profile`'s ranking).

|                       | tokens removed    | content kept (trafilatura)   | boilerplate removed (trafilatura)   | content kept (jusText)   | boilerplate removed (jusText)   | content density trafilatura (median)   | content density jusText (median)   |
|:----------------------|:------------------|:-----------------------------|:------------------------------------|:-------------------------|:--------------------------------|:---------------------------------------|:-----------------------------------|
| ('value', 0.1)        | 0.15 [0.10, 0.21] | 0.97 [0.95, 0.98]            | 0.26 [0.18, 0.35]                   | 0.96 [0.84, 0.99]        | 0.24 [0.17, 0.32]               | 0.57 → 0.66                            | 0.54 → 0.61                        |
| ('value', 0.2)        | 0.22 [0.16, 0.29] | 0.94 [0.90, 0.96]            | 0.36 [0.27, 0.46]                   | 0.93 [0.82, 0.97]        | 0.34 [0.26, 0.44]               | 0.57 → 0.73                            | 0.54 → 0.64                        |
| ('value', 0.3)        | 0.35 [0.27, 0.43] | 0.84 [0.76, 0.89]            | 0.55 [0.46, 0.64]                   | 0.87 [0.78, 0.92]        | 0.55 [0.46, 0.64]               | 0.57 → 0.76                            | 0.54 → 0.70                        |
| ('value', 0.5)        | 0.52 [0.43, 0.62] | 0.66 [0.56, 0.75]            | 0.76 [0.69, 0.82]                   | 0.72 [0.61, 0.80]        | 0.75 [0.66, 0.82]               | 0.57 → 0.91                            | 0.54 → 0.84                        |
| ('signal_share', 0.1) | 0.00 [0.00, 0.01] | 1.00 [1.00, 1.00]            | 0.00 [0.00, 0.02]                   | 1.00 [1.00, 1.00]        | 0.00 [0.00, 0.01]               | 0.57 → 0.58                            | 0.54 → 0.54                        |
| ('signal_share', 0.2) | 0.02 [0.01, 0.04] | 1.00 [1.00, 1.00]            | 0.03 [0.01, 0.06]                   | 1.00 [1.00, 1.00]        | 0.02 [0.01, 0.05]               | 0.57 → 0.58                            | 0.54 → 0.54                        |
| ('signal_share', 0.3) | 0.04 [0.02, 0.06] | 1.00 [0.99, 1.00]            | 0.08 [0.05, 0.14]                   | 1.00 [1.00, 1.00]        | 0.07 [0.04, 0.12]               | 0.57 → 0.58                            | 0.54 → 0.56                        |
| ('signal_share', 0.5) | 0.10 [0.06, 0.15] | 0.98 [0.96, 0.99]            | 0.17 [0.11, 0.25]                   | 0.96 [0.85, 0.99]        | 0.17 [0.11, 0.26]               | 0.57 → 0.63                            | 0.54 → 0.59                        |

Oracle by trafilatura (keep chunks it rates ≥ 0.5 content): tokens removed 47%, content kept 90%.
Oracle by jusText (keep chunks it rates ≥ 0.5 content): tokens removed 72%, content kept 90%.

## Noise alerts: share of chunks where any noise Noul passes the cut-off (E3, 72 sampled documents)

|                                            |   flagged at > 0.5 |   flagged at > 0.7 |   flagged at > 0.9 |
|:-------------------------------------------|-------------------:|-------------------:|-------------------:|
| clean chunks (false alarms, or real noise) |               0.33 |               0.18 |               0.04 |
| 25% injected noise                         |               1.00 |               1.00 |               0.98 |
| 50% injected noise                         |               1.00 |               1.00 |               1.00 |
| 75% injected noise                         |               1.00 |               1.00 |               1.00 |

## Cost of a single-task distillation (measured, Jev at $0.042 per million input tokens)

|                                                            |   document tokens |   Jev input tokens |   Jev cost ($) |   agent tokens saved |   agent tokens saved per Jev token |   break-even agent price ($/Mtok) |
|:-----------------------------------------------------------|------------------:|-------------------:|---------------:|---------------------:|-----------------------------------:|----------------------------------:|
| Sukarno.md — Summarize Sukarno's foreign policy            |             19892 |              46906 |        0.00197 |                11292 |                               0.24 |                             0.174 |
| data/corpus/httpx_quickstart.md — Upload a file with httpx |              3648 |              11863 |        0.0005  |                 3245 |                               0.27 |                             0.154 |


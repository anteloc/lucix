# E2 – task relevance (58 tasks with gold sections, 12 absent tasks, 11 documents, model jev-1.14.0)

## Gold vs non-gold separation, all documents

|                |   ROC-AUC (pooled) |   ROC-AUC (mean per task) |   average precision |
|:---------------|-------------------:|--------------------------:|--------------------:|
| needed         |              0.962 |                     0.981 |               0.705 |
| on_subject     |              0.965 |                     0.984 |               0.722 |
| relevant_share |              0.959 |                     0.976 |               0.645 |

## Distillation: keep chunks with answer ≥ threshold (mean over tasks)

|                         |   tokens_kept |   recall |   precision |   median kept_vs_gold |
|:------------------------|--------------:|---------:|------------:|----------------------:|
| ('needed', 0.3)         |         0.240 |    0.952 |       0.618 |                 1.590 |
| ('needed', 0.5)         |         0.179 |    0.892 |       0.709 |                 1.154 |
| ('needed', 0.7)         |         0.117 |    0.780 |       0.831 |                 1.000 |
| ('on_subject', 0.3)     |         0.225 |    0.955 |       0.627 |                 1.555 |
| ('on_subject', 0.5)     |         0.160 |    0.910 |       0.739 |                 1.000 |
| ('on_subject', 0.7)     |         0.124 |    0.785 |       0.799 |                 1.000 |
| ('relevant_share', 0.3) |         0.156 |    0.871 |       0.701 |                 1.000 |
| ('relevant_share', 0.5) |         0.077 |    0.684 |       0.882 |                 1.000 |
| ('relevant_share', 0.7) |         0.034 |    0.434 |       0.922 |                 0.261 |

## Per document (keep rule needed ≥ 0.3)

|                     |   chunks |   tokens |   ROC-AUC needed |   AP relevant_share |   recall@0.3 |   tokens kept@0.3 |   kept_vs_gold (median) |   absent max needed |
|:--------------------|---------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------------------:|--------------------:|
| sukarno             |    55.00 | 19892.00 |             0.99 |                0.92 |         0.91 |              0.12 |                    1.20 |                0.03 |
| codex_prompt        |    14.00 |  4522.00 |             0.99 |                1.00 |         1.00 |              0.27 |                    2.59 |                0.19 |
| jev_skill           |    13.00 |  3970.00 |             0.99 |                0.53 |         1.00 |              0.46 |                    3.24 |                0.17 |
| httpx_quickstart    |    18.00 |  3648.00 |             1.00 |                1.00 |         1.00 |              0.09 |                    1.00 |                0.05 |
| typesafe_client_api |    14.00 |  4673.00 |             0.98 |                0.81 |         1.00 |              0.30 |                    1.55 |                0.24 |
| pandas_readme       |    14.00 |  2424.00 |             0.98 |                1.00 |         1.00 |              0.21 |                    2.91 |                0.08 |
| httpx_changelog     |    54.00 |  4443.00 |             1.00 |                0.91 |         0.92 |              0.05 |                    1.00 |                0.06 |
| rfc7519             |    41.00 | 17269.00 |             0.99 |                0.87 |         1.00 |              0.15 |                    3.31 |                0.07 |
| json_encoder        |    11.00 |  3628.00 |             0.92 |                0.73 |         0.95 |              0.55 |                    2.00 |                0.06 |
| agpl                |    17.00 |  7257.00 |             0.93 |                0.91 |         0.88 |              0.27 |                    1.65 |                0.03 |
| pydantic_issue      |   120.00 | 24179.00 |             0.87 |                0.44 |         0.96 |              0.56 |                    6.55 |                0.11 |

## Per task, needed ≥ 0.3

|                                         |   gold |   tokens_kept |   recall |   precision |   kept_vs_gold | missed                                                               |
|:----------------------------------------|-------:|--------------:|---------:|------------:|---------------:|:---------------------------------------------------------------------|
| ('sukarno', 'birth')                    |      2 |          0.08 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('sukarno', 'pancasila')                |      2 |          0.04 |     0.50 |        1.00 |           0.66 | Proclamation of Indonesian Independence                              |
| ('sukarno', 'proclamation')             |      3 |          0.12 |     1.00 |        0.60 |           3.57 |                                                                      |
| ('sukarno', 'colonial_detention')       |      4 |          0.07 |     1.00 |        0.67 |           1.41 |                                                                      |
| ('sukarno', 'japan')                    |      2 |          0.17 |     0.50 |        0.25 |           3.17 | Background and invasion                                              |
| ('sukarno', 'dutch_agreements')         |      6 |          0.13 |     0.83 |        1.00 |           0.94 | President of the United States of Indonesia                          |
| ('sukarno', 'guided_democracy')         |      4 |          0.24 |     0.75 |        0.50 |           2.97 | Instability and rebellions                                           |
| ('sukarno', 'foreign_policy')           |      5 |          0.34 |     1.00 |        0.50 |           3.02 |                                                                      |
| ('sukarno', 'west_papua')               |      1 |          0.03 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('sukarno', 'g30s')                     |      6 |          0.15 |     0.83 |        0.71 |           1.82 | House arrest and death                                               |
| ('sukarno', 'economy')                  |      2 |          0.20 |     1.00 |        0.33 |           3.50 |                                                                      |
| ('sukarno', 'marriages')                |      2 |          0.16 |     1.00 |        0.50 |           1.82 |                                                                      |
| ('sukarno', 'children')                 |      2 |          0.09 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('sukarno', 'architecture')             |      2 |          0.06 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('sukarno', 'foreign_honours')          |      2 |          0.19 |     1.00 |        0.40 |           7.44 |                                                                      |
| ('sukarno', 'depictions')               |      2 |          0.04 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('sukarno', 'name')                     |      1 |          0.02 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('sukarno', 'rehabilitation')           |      2 |          0.08 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('sukarno', 'absent_food')              |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('sukarno', 'absent_code')              |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('codex_prompt', 'file_refs')           |      1 |          0.49 |     1.00 |        0.25 |           2.14 |                                                                      |
| ('codex_prompt', 'edit_files')          |      1 |          0.22 |     1.00 |        0.33 |           3.67 |                                                                      |
| ('codex_prompt', 'planning')            |      3 |          0.21 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('codex_prompt', 'agents_md')           |      1 |          0.18 |     1.00 |        0.50 |           3.03 |                                                                      |
| ('codex_prompt', 'absent_web')          |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('jev_skill', 'pricing')                |      1 |          0.19 |     1.00 |        0.50 |           1.44 |                                                                      |
| ('jev_skill', 'python_first_call')      |      1 |          0.89 |     1.00 |        0.09 |          13.40 |                                                                      |
| ('jev_skill', 'which_subskill')         |      2 |          0.37 |     1.00 |        0.67 |           1.27 |                                                                      |
| ('jev_skill', 'not_chat')               |      1 |          0.39 |     1.00 |        0.25 |           5.04 |                                                                      |
| ('jev_skill', 'absent_streaming')       |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('httpx_quickstart', 'upload')          |      1 |          0.09 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('httpx_quickstart', 'redirects')       |      1 |          0.05 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('httpx_quickstart', 'timeouts')        |      1 |          0.04 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('httpx_quickstart', 'errors')          |      2 |          0.19 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('httpx_quickstart', 'absent_http2')    |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('typesafe_client_api', 'constructor')  |      1 |          0.34 |     1.00 |        0.50 |           1.44 |                                                                      |
| ('typesafe_client_api', 'exceptions')   |      2 |          0.26 |     1.00 |        0.67 |           1.66 |                                                                      |
| ('typesafe_client_api', 'list_models')  |      2 |          0.14 |     1.00 |        0.40 |           1.11 |                                                                      |
| ('typesafe_client_api', 'images')       |      2 |          0.47 |     1.00 |        0.40 |           2.66 |                                                                      |
| ('typesafe_client_api', 'absent_async') |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('pandas_readme', 'install')            |      1 |          0.12 |     1.00 |        0.50 |           1.75 |                                                                      |
| ('pandas_readme', 'dependencies')       |      1 |          0.05 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('pandas_readme', 'help')               |      2 |          0.42 |     1.00 |        0.40 |           4.06 |                                                                      |
| ('pandas_readme', 'license_origin')     |      2 |          0.24 |     1.00 |        0.67 |          11.72 |                                                                      |
| ('pandas_readme', 'absent_parquet')     |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('httpx_changelog', 'proxies')          |      3 |          0.07 |     0.67 |        0.67 |           0.76 | 0.28.0 (28th November, 2024)                                         |
| ('httpx_changelog', 'python_versions')  |      2 |          0.01 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('httpx_changelog', 'redirects')        |      2 |          0.13 |     1.00 |        0.67 |           1.28 |                                                                      |
| ('httpx_changelog', 'zstd')             |      1 |          0.01 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('httpx_changelog', 'absent_http3')     |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('rfc7519', 'registered_claims')        |      2 |          0.21 |     1.00 |        0.25 |           4.14 |                                                                      |
| ('rfc7519', 'exp_leeway')               |      1 |          0.02 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('rfc7519', 'validate')                 |      2 |          0.24 |     1.00 |        0.22 |           4.62 |                                                                      |
| ('rfc7519', 'security')                 |      2 |          0.13 |     1.00 |        0.40 |           2.48 |                                                                      |
| ('rfc7519', 'absent_refresh')           |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('json_encoder', 'nan')                 |      2 |          0.42 |     1.00 |        0.50 |           2.48 |                                                                      |
| ('json_encoder', 'custom_type')         |      1 |          0.85 |     1.00 |        0.11 |           6.38 |                                                                      |
| ('json_encoder', 'circular')            |      5 |          0.56 |     0.80 |        0.67 |           0.92 | part 03                                                              |
| ('json_encoder', 'sort_keys')           |      2 |          0.39 |     1.00 |        0.67 |           1.52 |                                                                      |
| ('json_encoder', 'absent_decoder')      |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('agpl', 'network_use')                 |      1 |          0.66 |     1.00 |        0.09 |          10.10 |                                                                      |
| ('agpl', 'patents')                     |      2 |          0.06 |     0.50 |        1.00 |           0.45 | part 13                                                              |
| ('agpl', 'termination')                 |      2 |          0.12 |     1.00 |        1.00 |           1.00 |                                                                      |
| ('agpl', 'warranty')                    |      2 |          0.25 |     1.00 |        0.40 |           2.31 |                                                                      |
| ('agpl', 'absent_copyright_office')     |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |
| ('pydantic_issue', 'cause')             |     11 |          0.72 |     1.00 |        0.13 |           7.14 |                                                                      |
| ('pydantic_issue', 'pip_fix')           |     13 |          0.45 |     0.85 |        0.27 |           2.60 | Comment 77 by user39 (2024-02-11), Comment 86 by user47 (2024-04-04) |
| ('pydantic_issue', 'python_version')    |      8 |          0.82 |     1.00 |        0.10 |          45.43 |                                                                      |
| ('pydantic_issue', 'debug')             |      2 |          0.28 |     1.00 |        0.10 |           5.96 |                                                                      |
| ('pydantic_issue', 'absent_datetime')   |      0 |          0.00 |   nan    |      nan    |         nan    |                                                                      |

Informational: task SNR from relevant_share vs true, Spearman ρ across tasks = 0.53

## Verdicts

- T4a′ needed ROC-AUC ≥ 0.9 pooled and ≥ 0.8 per document: pooled 0.962, worst pydantic_issue 0.869 → HELD
- T4b′ needed ≥ 0.3: mean recall ≥ 0.9 and median kept/gold tokens ≤ 2: recall 0.95, kept/gold 1.59 → HELD
- T4c nothing kept for ≥ 80% of absent tasks: 100% → HELD

# Profile of 11 documents (371 chunks, model jev-1.14.0)

Noise columns: share of the document's tokens in chunks where that Noul is above 0.7.

|                     | genre                      |   chunks |   tokens |   est. signal share |   SNR |   filler (tokens) |   repetition (tokens) |   off_topic (tokens) |   boilerplate (tokens) |   mean importance |
|:--------------------|:---------------------------|---------:|---------:|--------------------:|------:|------------------:|----------------------:|---------------------:|-----------------------:|------------------:|
| sukarno             | encyclopedia article       |       55 |    19892 |                0.94 | 14.86 |              0.00 |                  0.17 |                 0.00 |                   0.00 |              0.68 |
| codex_prompt        | system prompt              |       14 |     4522 |                0.95 | 18.52 |              0.00 |                  0.52 |                 0.00 |                   0.00 |              0.88 |
| jev_skill           | agent skill                |       13 |     3970 |                0.93 | 12.91 |              0.00 |                  0.13 |                 0.00 |                   0.03 |              0.84 |
| httpx_quickstart    | tutorial                   |       18 |     3648 |                0.97 | 38.81 |              0.05 |                  0.11 |                 0.00 |                   0.00 |              0.78 |
| typesafe_client_api | API reference              |       14 |     4673 |                0.86 |  5.90 |              0.00 |                  0.52 |                 0.11 |                   0.39 |              0.79 |
| pandas_readme       | project README             |       14 |     2424 |                0.91 |  9.82 |              0.00 |                  0.00 |                 0.00 |                   0.32 |              0.48 |
| httpx_changelog     | changelog                  |       54 |     4443 |                0.98 | 56.00 |              0.00 |                  0.07 |                 0.00 |                   0.01 |              0.61 |
| rfc7519             | specification (plain text) |       41 |    17269 |                0.82 |  4.48 |              0.03 |                  0.03 |                 0.00 |                   0.52 |              0.52 |
| json_encoder        | source code                |       11 |     3628 |                0.97 | 29.05 |              0.00 |                  0.00 |                 0.00 |                   0.00 |              0.82 |
| agpl                | legal text                 |       17 |     7257 |                0.89 |  8.26 |              0.00 |                  0.00 |                 0.00 |                   0.22 |              0.81 |
| pydantic_issue      | issue thread               |      120 |    24179 |                0.81 |  4.37 |              0.30 |                  0.12 |                 0.00 |                   0.01 |              0.55 |

## Lowest-signal chunks per document

- **sukarno**: `Education` 0.70 (no flag); `Biographical details` 0.78 (repetition); `Proclamation of Indonesian Independence` 0.79 (no flag)
- **codex_prompt**: `apply_patch` 0.91 (repetition); `Task execution` 0.91 (repetition); `Ambition vs. precision` 0.92 (repetition)
- **jev_skill**: `HTTP` 0.84 (no flag); `Which subskill` 0.85 (no flag); `Python` 0.88 (no flag)
- **httpx_quickstart**: `Sending Form Encoded Data` 0.94 (no flag); `JSON Response Content` 0.94 (no flag); `Exceptions` 0.94 (repetition)
- **typesafe_client_api**: `system\_one (part 6)` 0.79 (no flag); `list` 0.81 (repetition, off_topic, boilerplate); `system\_one (part 1)` 0.82 (boilerplate)
- **pandas_readme**: `pandas README #2` 0.79 (boilerplate); `pandas README #1` 0.82 (no flag); `Contributing to pandas` 0.86 (boilerplate)
- **httpx_changelog**: `HTTPX changelog` 0.79 (boilerplate); `0.21.0 (15th November, 2021) > Removed` 0.88 (no flag); `0.18.0 (27th April, 2021)` 0.94 (no flag)
- **rfc7519**: `part 02` 0.37 (boilerplate); `part 41` 0.56 (boilerplate); `part 01` 0.57 (boilerplate)
- **json_encoder**: `part 05` 0.93 (no flag); `part 10` 0.93 (no flag); `part 01` 0.94 (no flag)
- **agpl**: `part 16` 0.67 (boilerplate); `part 17` 0.71 (boilerplate); `part 14` 0.80 (no flag)
- **pydantic_issue**: `Comment 70 by user35 (2024-02-06) (part 2)` 0.49 (no flag); `Comment 70 by user35 (2024-02-06) (part 6)` 0.53 (no flag); `Comment 70 by user35 (2024-02-06) (part 3)` 0.53 (no flag)

## Expectations

- P1 badge table is the lowest-signal chunk of the pandas README: lowest: pandas README #2 → HELD
- P2 the pasted pip log averages below the thread's median: log 0.63 (14 parts) vs median 0.91 → HELD
- P3 signature-markup parts score below the API reference's other chunks: markup 0.83 vs others 0.90 → HELD

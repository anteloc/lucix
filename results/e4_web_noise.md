# E4 – natural boilerplate in raw web pages (model jev-1.14.0)

## pilot: 4 pages, 170 chunks (94 mostly boilerplate by the reference)

Agreement with trafilatura, pooled over chunks:

|                 |   ρ with reference |   AUC mostly-boilerplate |
|:----------------|-------------------:|-------------------------:|
| signal_share    |               0.50 |                     0.84 |
| value           |               0.71 |                     0.95 |
| usefulness      |               0.73 |                     0.96 |
| importance      |               0.72 |                     0.95 |
| has_boilerplate |              -0.39 |                     0.73 |
| has_off_topic   |              -0.59 |                     0.87 |

Per page, mean [95% CI over pages]: ρ signal_share 0.52 [0.26, 0.78], ρ value 0.71 [0.54, 0.82]

|                   |   chunks |   tokens |   reference content share |   estimated content share |   ρ signal_share |   ρ value |
|:------------------|---------:|---------:|--------------------------:|--------------------------:|-----------------:|----------:|
| wiki_espresso     |    85.00 | 36272.00 |                      0.39 |                      0.82 |             0.23 |      0.47 |
| python_textwrap   |    19.00 |  3769.00 |                      0.82 |                      0.86 |             0.28 |      0.73 |
| go_blog_errors    |     6.00 |  4316.00 |                      0.66 |                      0.67 |             0.76 |      0.88 |
| mdn_cache_control |    60.00 | 18125.00 |                      0.31 |                      0.70 |             0.79 |      0.76 |

## sample: 38 pages, 1003 chunks (478 mostly boilerplate by the reference)

Agreement with trafilatura, pooled over chunks:

|                 |   ρ with reference |   AUC mostly-boilerplate |
|:----------------|-------------------:|-------------------------:|
| signal_share    |               0.35 |                     0.71 |
| value           |               0.56 |                     0.83 |
| usefulness      |               0.56 |                     0.83 |
| importance      |               0.54 |                     0.81 |
| has_boilerplate |              -0.31 |                     0.68 |
| has_off_topic   |              -0.29 |                     0.68 |

Per page, mean [95% CI over pages]: ρ signal_share 0.40 [0.30, 0.50], ρ value 0.50 [0.40, 0.58]

|                                                            |   chunks |   tokens |   reference content share |   estimated content share |   ρ signal_share |   ρ value |
|:-----------------------------------------------------------|---------:|---------:|--------------------------:|--------------------------:|-----------------:|----------:|
| hn_generativehistory_substack_com                          |    14.00 |  7505.00 |                      0.77 |                      0.83 |             0.82 |      0.69 |
| hn_infohawk_com                                            |    17.00 |  2870.00 |                      0.89 |                      0.87 |            -0.06 |     -0.16 |
| hn_citroenet_org_uk                                        |    17.00 |  4980.00 |                      0.91 |                      0.90 |            -0.05 |     -0.04 |
| hn_virtuallyfun_com                                        |    12.00 |  3037.00 |                      0.46 |                      0.84 |             0.30 |      0.85 |
| hn_cr_yp_to                                                |    43.00 | 18804.00 |                      0.06 |                      0.91 |            -0.43 |      0.68 |
| hn_arstechnica_com                                         |     8.00 |  4175.00 |                      0.17 |                      0.64 |             0.71 |      0.76 |
| hn_tylermw_com                                             |    39.00 | 16930.00 |                      0.84 |                      0.85 |             0.10 |     -0.03 |
| hn_oag_state_va_us                                         |     9.00 |  2643.00 |                      0.50 |                      0.75 |             0.00 |      0.09 |
| hn_construct22_com                                         |     6.00 |  1085.00 |                      0.94 |                      0.90 |             0.32 |      0.20 |
| hn_theguardian_com                                         |    14.00 |  6114.00 |                      0.41 |                      0.72 |             0.62 |      0.66 |
| hn_en_wikipedia_org                                        |    19.00 |  7219.00 |                      0.40 |                      0.73 |             0.45 |      0.62 |
| hn_janlukas_blog                                           |     9.00 |  2972.00 |                      0.63 |                      0.78 |             0.82 |      0.73 |
| hn_dansinker_com                                           |    19.00 |  1943.00 |                      0.71 |                      0.73 |            -0.05 |      0.38 |
| hn_spritefusion_com                                        |    14.00 |  3493.00 |                      0.36 |                      0.69 |             0.57 |      0.21 |
| hn_blainehansen_me                                         |     4.00 |  1703.00 |                      0.97 |                      0.91 |             0.21 |      0.74 |
| hn_herecomesthemoon_net                                    |    14.00 |  5249.00 |                      0.56 |                      0.73 |             0.78 |      0.62 |
| hn_runtimenotes_com                                        |    20.00 |  9223.00 |                      0.90 |                      0.88 |             0.59 |      0.29 |
| hn_worksinprogress_co                                      |    13.00 |  4829.00 |                      0.29 |                      0.79 |             0.29 |      0.69 |
| hn_webosarchive_org                                        |    10.00 |  2760.00 |                      0.72 |                      0.91 |             0.47 |      0.89 |
| hn_krebsonsecurity_com                                     |    13.00 |  5666.00 |                      0.38 |                      0.73 |             0.65 |      0.70 |
| hn_eff_org                                                 |    28.00 |  8361.00 |                      0.39 |                      0.75 |             0.31 |      0.75 |
| hn_tracingwoodgrains_com                                   |    32.00 | 13651.00 |                      0.75 |                      0.85 |             0.87 |      0.87 |
| hn_blog_ktz_me                                             |     9.00 |  3030.00 |                      0.74 |                      0.84 |             0.62 |      0.58 |
| hn_emergent_sh                                             |    12.00 |  2797.00 |                      0.26 |                      0.45 |             0.84 |      0.78 |
| hn_techstackups_com                                        |    10.00 |  2645.00 |                      0.85 |                      0.86 |             0.90 |      0.61 |
| hn_lia_mg                                                  |    13.00 |  2410.00 |                      0.49 |                      0.72 |             0.50 |      0.43 |
| hn_buynothingday_co_uk                                     |     9.00 |  1774.00 |                      0.47 |                      0.81 |             0.14 |      0.29 |
| hn_blog_terraformindustries_com                            |     4.00 |  1746.00 |                      0.60 |                      0.75 |             1.00 |      0.80 |
| hn_chrhenning_com                                          |    20.00 |  9150.00 |                      0.74 |                      0.93 |             0.48 |     -0.06 |
| hn_blog_pimalaya_org                                       |    22.00 |  6040.00 |                      0.92 |                      0.92 |             0.43 |      0.72 |
| wiki_november_11_1943_parade_in_oyonnax                    |    30.00 | 14751.00 |                      0.79 |                      0.77 |             0.44 |      0.24 |
| wiki_mike_harcourt                                         |    46.00 | 18350.00 |                      0.43 |                      0.81 |             0.42 |      0.51 |
| wiki_molle                                                 |    39.00 | 13855.00 |                      0.58 |                      0.75 |             0.51 |      0.62 |
| wiki_north_carolina_tar_heels_baseball_statistical_leaders |    79.00 | 36045.00 |                      0.64 |                      0.76 |             0.19 |      0.26 |
| wiki_2008_uefa_women_s_under_17_championship               |    46.00 | 26341.00 |                      0.42 |                      0.81 |             0.15 |      0.77 |
| wiki_2016_17_as_saint_tienne_season                        |   137.00 | 55562.00 |                      0.50 |                      0.82 |             0.23 |      0.34 |
| wiki_2017_18_uefa_champions_league_knockout_phase          |    95.00 | 40005.00 |                      0.27 |                      0.83 |             0.06 |      0.37 |
| wiki_370th_infantry_regiment                               |    58.00 | 26455.00 |                      0.28 |                      0.82 |             0.16 |      0.51 |

## Post hoc: reliability of the reference (all 42 pages)

ρ and AUC (mostly-boilerplate by the second argument). Both extractors agree on 718 of 1173 chunks.

|                                                  |    ρ |   AUC |
|:-------------------------------------------------|-----:|------:|
| trafilatura vs jusText                           | 0.55 |  0.76 |
| signal_share vs jusText                          | 0.30 |  0.73 |
| value vs jusText                                 | 0.57 |  0.88 |
| usefulness vs jusText                            | 0.57 |  0.87 |
| signal_share, chunks where both extractors agree | 0.37 |  0.82 |
| value, chunks where both extractors agree        | 0.66 |  0.95 |
| usefulness, chunks where both extractors agree   | 0.67 |  0.95 |

## Largest disagreements on the sample (value vs reference, for spot-checks)

| page                                | chunk                      |   tokens |   reference_share |   signal_share |   importance |
|:------------------------------------|:---------------------------|---------:|------------------:|---------------:|-------------:|
| hn_citroenet_org_uk                 | citroenet.org.uk (part 14) |        4 |              1.00 |           0.28 |         0.00 |
| wiki_370th_infantry_regiment        | World War II               |       33 |              1.00 |           0.33 |         0.03 |
| wiki_2016_17_as_saint_tienne_season | Statistics                 |       45 |              1.00 |           0.37 |         0.03 |
| hn_oag_state_va_us                  | oag.state.va.us (part 6)   |       14 |              1.00 |           0.68 |         0.03 |
| hn_spritefusion_com                 | Other bits                 |       23 |              1.00 |           0.77 |         0.03 |
| wiki_2016_17_as_saint_tienne_season | Disciplinary record        |       48 |              1.00 |           0.42 |         0.06 |

| page                                              | chunk                             |   tokens |   reference_share |   signal_share |   importance |
|:--------------------------------------------------|:----------------------------------|---------:|------------------:|---------------:|-------------:|
| wiki_2017_18_uefa_champions_league_knockout_phase | Semi-finals > Matches (part 2)    |      388 |              0.03 |           0.92 |         0.87 |
| wiki_2017_18_uefa_champions_league_knockout_phase | Semi-finals > Matches (part 3)    |      369 |              0.00 |           0.95 |         0.81 |
| wiki_2017_18_uefa_champions_league_knockout_phase | Semi-finals > Matches (part 4)    |      352 |              0.03 |           0.95 |         0.85 |
| wiki_2017_18_uefa_champions_league_knockout_phase | Quarter-finals > Matches (part 2) |      464 |              0.03 |           0.96 |         0.89 |
| hn_arstechnica_com                                | What a mess (part 1)              |      455 |              0.03 |           0.98 |         0.88 |
| hn_theguardian_com                                | Sarah Wynn-Williams (part 1)      |      413 |              0.01 |           0.99 |         0.90 |

## Verdicts

- T9 (pilot) signal_share ρ ≥ 0.7: 0.50 → FAILED
- T10 (pilot) signal_share AUC ≥ 0.8: 0.84 → HELD
- T9s (sample) signal_share ρ ≥ 0.7: 0.35 → FAILED
- T10s (sample) signal_share AUC ≥ 0.8: 0.71 → FAILED
- T14 (sample) value ρ ≥ 0.7, AUC ≥ 0.8 and ρ above signal_share: ρ 0.56, AUC 0.83, vs signal_share ρ 0.35 → FAILED

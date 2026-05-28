# Data Dictionary

## `demographics_30_participants.csv`

| Column | Description |
| --- | --- |
| `participant` | De-identified participant identifier. |
| `Age` | Participant age in years. |
| `Gender` | Participant-reported gender. |
| `handedness` | Participant-reported handedness. |
| `instruments` | Instruments reported by participant. |
| `years formal` | Years of formal musical training. |
| `years informal` | Years of informal musical experience. |
| `currently playing` | Whether the participant was currently playing an instrument. |
| `ensemble` | Whether the participant reported ensemble experience. |
| `tapper` | Human tapper used for matching where applicable. |
| `humanMatch alpha` | Human-matched alpha parameter. |
| `humanMatch beta` | Human-matched beta parameter. |
| `humanMatch tknoise` | Human-matched tapper noise parameter. |

## `ratings_long_30_participants.csv`

| Column | Description |
| --- | --- |
| `participant` | De-identified participant identifier. |
| `trial` | Trial number. |
| `condition` | Numeric condition code. See `metadata/condition_codes.csv`. |
| `recorded_condition` | Condition code recorded in the source ratings workbook. |
| `condition_label` | Human-readable condition label. |
| `how_human` | Rating of how human the tapper sounded. |
| `enjoyment` | Participant enjoyment rating. |

## `tapping_trial_summary_30_participants.csv`

| Column | Description |
| --- | --- |
| `participant` | De-identified participant identifier. |
| `block` | Experimental block number. |
| `trial` | Trial number within block. |
| `condition` | Numeric condition code. See `metadata/condition_codes.csv`. |
| `condition_label` | Human-readable condition label. |
| `file` | Source tapping file path within the full project. |
| `tap_count` | Number of taps detected in the trial file. |
| `complete_trial` | Whether the expected number of taps was present. |
| `missing_user_taps` | Whether participant taps were missing. |
| `max_abs_async_s` | Maximum absolute asynchrony in seconds. |
| `excluded_by_rule` | Whether the trial was flagged by the preprocessing exclusion rule. |
| `mean_abs_async_s` | Mean absolute asynchrony in seconds after preprocessing. |
| `sd_abs_async_s` | Standard deviation of absolute asynchrony in seconds after preprocessing. |
| `mean_iti_s` | Mean inter-tap interval in seconds. |
| `sd_iti_s` | Standard deviation of inter-tap interval in seconds. |
| `logged_p1_alpha12` | Alpha value exported by the tapping system for player 1 to player 2 coupling. |
| `logged_p2_alpha21` | Alpha value exported by the tapping system for player 2 to player 1 coupling. |
| `logged_p1_beta12` | Beta value exported by the tapping system for player 1 to player 2 coupling. |
| `logged_p2_beta21` | Beta value exported by the tapping system for player 2 to player 1 coupling. |
| `participant_tk_std` | Participant tapper timing-noise standard deviation value. |
| `other_tapper_tk_std` | Other tapper timing-noise standard deviation value. |

## `condition_summary_30_participants.csv`

| Column | Description |
| --- | --- |
| `condition` | Numeric condition code. See `metadata/condition_codes.csv`. |
| `condition_label` | Human-readable condition label. |
| `n_rating_trials` | Number of rating trials contributing to the condition. |
| `mean_humanness` | Mean humanness rating for the condition. |
| `sd_humanness` | Standard deviation of humanness ratings for the condition. |
| `mean_enjoyment` | Mean enjoyment rating for the condition. |
| `sd_enjoyment` | Standard deviation of enjoyment ratings for the condition. |
| `n_included_tapping_trials` | Number of tapping trials not flagged by the preprocessing exclusion rule. |
| `mean_abs_async_s` | Mean absolute asynchrony in seconds. |
| `sd_abs_async_s` | Standard deviation of absolute asynchrony in seconds. |
| `mean_tapping_variability_s` | Mean tapping variability in seconds. |
| `mean_iti_s` | Mean inter-tap interval in seconds. |
| `mean_logged_p1_alpha12` | Mean logged alpha value for player 1 to player 2 coupling. |
| `mean_logged_p2_alpha21` | Mean logged alpha value for player 2 to player 1 coupling. |

## `data_audit_30_participants.json`

Machine-readable audit file created during the rebuild process. It documents
sample inclusion, detected mismatches, and preprocessing checks.

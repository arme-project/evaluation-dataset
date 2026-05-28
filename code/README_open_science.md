# Open Science and Reproducibility Notes

This folder documents the analysis sample and provides a lightweight rebuild
script for auditable, shareable tables derived from the raw repository files.

## Final sample

The manuscript uses 30 participants: `s01` to `s30`.

The repository also contains placeholder files for `s31`, but `s31` is not in
the final sample because there is no corresponding demographics row and no
tapping data folder. The rebuild script reports this explicitly in the audit
JSON and excludes `s31` from all analysis tables.

## Validate the released package

From the dataset repository root:

```bash
python3 code/validate_repository.py
```

This check uses only the Python standard library. It verifies the manifest
hashes, expected table row counts, condition-code count, and audit totals.

## Rebuild command from private raw files

The raw rebuild requires the full private project workspace. From the dataset
repository root, run:

```bash
python3 code/rebuild_open_science_tables.py \
  --project-root "../Plugin Evaluation Project" \
  --out-dir data
```

The script writes the following files to the requested output directory:

- `demographics_30_participants.csv`
- `ratings_long_30_participants.csv`
- `tapping_trial_summary_30_participants.csv`
- `condition_summary_30_participants.csv`
- `data_audit_30_participants.json`

Ratings are joined to the condition schedule encoded in the tapping file names.
The original condition column from each ratings workbook is preserved as
`recorded_condition`, and any mismatches are listed in the audit JSON.

## Trial-level preprocessing

The tapping summary excludes the first four taps of each trial from summary
statistics, matching the manuscript draft. A trial is flagged for exclusion
when it has an incomplete tap count, a missing participant tap, or a maximum
absolute asynchrony greater than 200 ms.

These flags are written as `excluded_by_rule`; the raw and summarized rows are
kept so reviewers can audit decisions rather than only seeing a filtered file.
The current raw-file audit flags 54 trials. The earlier manuscript draft says
53, so this is a specific item to resolve when regenerating the final
mixed-effects models.

Columns beginning `logged_` are values exported by the tapping system. They are
kept for auditability, but the final manuscript's model-estimated alpha and
beta values should be regenerated in the final statistical analysis script.

## Condition coding

| Code | Condition |
| --- | --- |
| 1 | mid alpha, low noise |
| 2 | low alpha, low noise |
| 3 | high alpha, low noise |
| 4 | mid alpha, high noise |
| 5 | low alpha, high noise |
| 6 | high alpha, high noise |
| 7 | metronomic partner: zero alpha and zero noise |
| 8 | human tapper |
| 9 | human-matched virtual tapper |

## Manuscript-facing note

For submission, include a short data availability statement saying that
de-identified ratings, trial-level tapping summaries, analysis code, and the
condition mapping will be deposited in a public repository on acceptance or
made available at review via a private link.

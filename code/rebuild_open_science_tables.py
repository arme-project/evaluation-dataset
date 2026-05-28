#!/usr/bin/env python3
"""Rebuild auditable open-science tables for the plugin evaluation study.

The script intentionally uses only raw repository files and keeps the final
analysis sample fixed at participants s01-s30. The s31 ratings/log files in
the repository are placeholders and are reported in the audit output, but not
included in analysis tables.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECT_ROOT = PACKAGE_ROOT.parent / "Plugin Evaluation Project"
ROOT = DEFAULT_PROJECT_ROOT
DATA = ROOT / "data"
OUT = ROOT / "outputs" / "analysis"
PARTICIPANTS = [f"s{i:02d}" for i in range(1, 31)]

CONDITION_LABELS = {
    1: "mid_alpha_low_noise",
    2: "low_alpha_low_noise",
    3: "high_alpha_low_noise",
    4: "mid_alpha_high_noise",
    5: "low_alpha_high_noise",
    6: "high_alpha_high_noise",
    7: "metronomic_zero_alpha_zero_noise",
    8: "human_tapper",
    9: "human_matched_virtual_tapper",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Rebuild open-science tables from the private raw project files. "
            "The released dataset package already includes rebuilt tables; use "
            "validate_repository.py to check those files."
        )
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=DEFAULT_PROJECT_ROOT,
        help=(
            "Path to the full private project folder containing data/demographic, "
            "data/ratings, and data/tapping. Defaults to the sibling "
            "'Plugin Evaluation Project' folder used in the original workspace."
        ),
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help=(
            "Directory for rebuilt outputs. Defaults to "
            "<project-root>/outputs/analysis."
        ),
    )
    return parser.parse_args()


def configure_paths(project_root: Path, out_dir: Path | None) -> None:
    global ROOT, DATA, OUT
    ROOT = project_root.resolve()
    DATA = ROOT / "data"
    OUT = out_dir.resolve() if out_dir else ROOT / "outputs" / "analysis"


def require_raw_inputs() -> None:
    required = [
        DATA / "demographic" / "plugineval_demographics.xlsx",
        DATA / "ratings",
        DATA / "tapping",
    ]
    missing = [path for path in required if not path.exists()]
    if missing:
        print(
            "This rebuild script needs the private raw project files, which are "
            "not part of the released dataset package.",
            file=sys.stderr,
        )
        print("Missing required inputs:", file=sys.stderr)
        for path in missing:
            print(f"  - {path}", file=sys.stderr)
        print(
            "\nTo verify the released dataset package instead, run:\n"
            "  python3 code/validate_repository.py",
            file=sys.stderr,
        )
        raise SystemExit(2)


def require_python_packages() -> None:
    global pd
    try:
        import pandas as pandas
    except ModuleNotFoundError as exc:
        print(
            "Missing Python package needed for raw rebuild: pandas. Install the "
            "dependencies listed in requirements-rebuild.txt, then rerun.",
            file=sys.stderr,
        )
        raise SystemExit(2) from exc
    pd = pandas


def as_float(value: str) -> float:
    value = str(value).strip()
    if value == "" or value.lower() in {"nan", "none"}:
        return math.nan
    if value.lower() == "true":
        return 1.0
    if value.lower() == "false":
        return 0.0
    return float(value)


def load_demographics() -> pd.DataFrame:
    path = DATA / "demographic" / "plugineval_demographics.xlsx"
    df = pd.read_excel(path)
    df["participant"] = df["participant"].astype(str).str.lower()
    return df[df["participant"].isin(PARTICIPANTS)].copy()


def build_tapping_condition_lookup() -> dict[tuple[str, int], int]:
    lookup: dict[tuple[str, int], int] = {}
    for participant in PARTICIPANTS:
        participant_num = participant[1:]
        participant_dir = DATA / "tapping" / f"{participant_num}_PARTICIPANT_DATA"
        for path in sorted(participant_dir.glob("*.csv")):
            parts = path.stem.split("_")
            if len(parts) < 4:
                continue
            block = int(parts[1])
            trial_in_block = int(parts[2])
            condition = int(parts[3])
            global_trial = ((block - 1) * 12) + trial_in_block
            lookup[(participant, global_trial)] = condition
    return lookup


def load_ratings(condition_lookup: dict[tuple[str, int], int]) -> pd.DataFrame:
    rows: list[pd.DataFrame] = []
    for participant in PARTICIPANTS:
        path = DATA / "ratings" / f"{participant}_ratings.xlsx"
        df = pd.read_excel(path)
        df = df[["Trial", "howHuman", "Condition", "enjoyment"]].copy()
        df["participant"] = participant
        df = df.dropna(subset=["Condition", "howHuman", "enjoyment"])
        df["trial"] = df["Trial"].astype(int)
        df["recorded_condition"] = df["Condition"].astype(int)
        df["condition"] = [
            condition_lookup.get((participant, int(trial)), int(recorded))
            for trial, recorded in zip(df["trial"], df["recorded_condition"])
        ]
        df["condition_label"] = df["condition"].map(CONDITION_LABELS)
        df["how_human"] = df["howHuman"].astype(float)
        df["enjoyment"] = df["enjoyment"].astype(float)
        rows.append(
            df[
                [
                    "participant",
                    "trial",
                    "condition",
                    "recorded_condition",
                    "condition_label",
                    "how_human",
                    "enjoyment",
                ]
            ]
        )
    return pd.concat(rows, ignore_index=True)


def read_tap_csv(path: Path) -> pd.DataFrame:
    with path.open(newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        rows = list(reader)

    numeric = []
    for row in rows:
        if not row:
            continue
        numeric.append([as_float(value) for value in row])

    cols = [
        "tap_n",
        "p1_onset",
        "p2_onset",
        "_blank_1",
        "p1_iti",
        "p2_iti",
        "_blank_2",
        "p1_user_input",
        "p2_user_input",
        "_blank_3",
        "p1_delay",
        "p2_delay",
        "_blank_4",
        "p1_motor_var",
        "p2_motor_var",
        "_blank_5",
        "p1_timekeeper_var",
        "p2_timekeeper_var",
        "_blank_6",
        "async_11",
        "async_12",
        "async_21",
        "async_22",
        "_blank_7",
        "alpha_11",
        "alpha_12",
        "alpha_21",
        "alpha_22",
        "_blank_8",
        "beta_11",
        "beta_12",
        "beta_21",
        "beta_22",
        "_blank_9",
        "p1_timekeeper_std",
        "p2_timekeeper_std",
        "_blank_10",
        "p1_motor_std",
        "p2_motor_std",
        "_blank_11",
        "p1_volume",
        "p2_volume",
    ]
    df = pd.DataFrame(numeric, columns=cols[: len(numeric[0])])
    return df


def summarize_tapping() -> pd.DataFrame:
    rows = []
    for participant in PARTICIPANTS:
        participant_num = participant[1:]
        participant_dir = DATA / "tapping" / f"{participant_num}_PARTICIPANT_DATA"
        for path in sorted(participant_dir.glob("*.csv")):
            parts = path.stem.split("_")
            if len(parts) < 4:
                continue
            block = int(parts[1])
            trial = int(parts[2])
            condition = int(parts[3])
            df = read_tap_csv(path)
            analysis_df = df[df["tap_n"] >= 4].copy()
            expected_rows = 48
            tap_count = int(df.shape[0])
            max_abs_async = float(analysis_df["async_12"].abs().max())
            complete = tap_count >= expected_rows
            missing_user_taps = bool((analysis_df["p1_user_input"] == 0).any())
            excluded = (not complete) or missing_user_taps or (max_abs_async > 0.200)
            rows.append(
                {
                    "participant": participant,
                    "block": block,
                    "trial": trial,
                    "condition": condition,
                    "condition_label": CONDITION_LABELS.get(condition, ""),
                    "file": str(path.relative_to(ROOT)),
                    "tap_count": tap_count,
                    "complete_trial": complete,
                    "missing_user_taps": missing_user_taps,
                    "max_abs_async_s": max_abs_async,
                    "excluded_by_rule": excluded,
                    "mean_abs_async_s": float(analysis_df["async_12"].abs().mean()),
                    "sd_abs_async_s": float(analysis_df["async_12"].abs().std(ddof=1)),
                    "mean_iti_s": float(analysis_df["p1_iti"].mean()),
                    "sd_iti_s": float(analysis_df["p1_iti"].std(ddof=1)),
                    "logged_p1_alpha12": float(analysis_df["alpha_12"].mean()),
                    "logged_p2_alpha21": float(analysis_df["alpha_21"].mean()),
                    "logged_p1_beta12": float(analysis_df["beta_12"].mean()),
                    "logged_p2_beta21": float(analysis_df["beta_21"].mean()),
                    "participant_tk_std": float(analysis_df["p1_timekeeper_std"].mean()),
                    "other_tapper_tk_std": float(analysis_df["p2_timekeeper_std"].mean()),
                }
            )
    return pd.DataFrame(rows)


def build_audit(demographics: pd.DataFrame, ratings: pd.DataFrame, tapping: pd.DataFrame) -> dict:
    ratings_files = sorted((DATA / "ratings").glob("s*_ratings.xlsx"))
    tap_dirs = sorted((DATA / "tapping").glob("*_PARTICIPANT_DATA"))
    log_files = sorted((DATA / "experiment logs").glob("experimental_log_s*.docx"))
    s31_rating_rows = 0
    s31_file = DATA / "ratings" / "s31_ratings.xlsx"
    if s31_file.exists():
        s31 = pd.read_excel(s31_file)
        s31_rating_rows = int(
            s31[["howHuman", "Condition", "enjoyment"]].dropna(how="all").shape[0]
        )

    mismatches = ratings[ratings["condition"] != ratings["recorded_condition"]]

    return {
        "analysis_sample": PARTICIPANTS,
        "analysis_n_participants": len(PARTICIPANTS),
        "demographics_rows_for_sample": int(demographics.shape[0]),
        "ratings_rows_for_sample": int(ratings.shape[0]),
        "tapping_trials_for_sample": int(tapping.shape[0]),
        "tapping_trials_excluded_by_rule": int(tapping["excluded_by_rule"].sum()),
        "condition_counts_ratings": {
            str(k): int(v) for k, v in sorted(Counter(ratings["condition"]).items())
        },
        "condition_counts_tapping": {
            str(k): int(v) for k, v in sorted(Counter(tapping["condition"]).items())
        },
        "repository_contains_rating_files": [path.name for path in ratings_files],
        "repository_contains_tapping_dirs": [path.name for path in tap_dirs],
        "repository_contains_log_files": [path.name for path in log_files],
        "s31_status": {
            "included_in_analysis": False,
            "reason": "placeholder: no demographics row and no tapping folder in final sample",
            "nonempty_rating_rows_detected": s31_rating_rows,
        },
        "rating_condition_source": "tapping file schedule; original spreadsheet condition retained as recorded_condition",
        "rating_condition_mismatches_corrected": mismatches[
            ["participant", "trial", "recorded_condition", "condition"]
        ].to_dict("records"),
    }


def summarize_conditions(ratings: pd.DataFrame, tapping: pd.DataFrame) -> pd.DataFrame:
    rating_summary = (
        ratings.groupby(["condition", "condition_label"], as_index=False)
        .agg(
            n_rating_trials=("trial", "count"),
            mean_humanness=("how_human", "mean"),
            sd_humanness=("how_human", "std"),
            mean_enjoyment=("enjoyment", "mean"),
            sd_enjoyment=("enjoyment", "std"),
        )
    )
    tap_included = tapping[~tapping["excluded_by_rule"]].copy()
    tapping_summary = (
        tap_included.groupby(["condition", "condition_label"], as_index=False)
        .agg(
            n_included_tapping_trials=("trial", "count"),
            mean_abs_async_s=("mean_abs_async_s", "mean"),
            sd_abs_async_s=("mean_abs_async_s", "std"),
            mean_tapping_variability_s=("sd_abs_async_s", "mean"),
            mean_iti_s=("mean_iti_s", "mean"),
            mean_logged_p1_alpha12=("logged_p1_alpha12", "mean"),
            mean_logged_p2_alpha21=("logged_p2_alpha21", "mean"),
        )
    )
    return rating_summary.merge(tapping_summary, on=["condition", "condition_label"], how="outer")


def main() -> None:
    args = parse_args()
    configure_paths(args.project_root, args.out_dir)
    require_raw_inputs()
    require_python_packages()

    OUT.mkdir(parents=True, exist_ok=True)
    condition_lookup = build_tapping_condition_lookup()
    demographics = load_demographics()
    ratings = load_ratings(condition_lookup)
    tapping = summarize_tapping()
    condition_summary = summarize_conditions(ratings, tapping)
    audit = build_audit(demographics, ratings, tapping)

    demographics.to_csv(OUT / "demographics_30_participants.csv", index=False)
    ratings.to_csv(OUT / "ratings_long_30_participants.csv", index=False)
    tapping.to_csv(OUT / "tapping_trial_summary_30_participants.csv", index=False)
    condition_summary.to_csv(OUT / "condition_summary_30_participants.csv", index=False)
    (OUT / "data_audit_30_participants.json").write_text(
        json.dumps(audit, indent=2), encoding="utf-8"
    )

    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()

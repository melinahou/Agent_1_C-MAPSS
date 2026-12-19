"""Revision 8 / R8.3 — FD001 reporting-only update.

Run from the repository root. Creates a NEW sibling folder FD001_R83_updates.
No fitting, prediction, test-data access, Git commands or source-file writes.
Requires numpy, pandas, matplotlib. Python 3.11+.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import tempfile

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

RESULTS = Path("cmapss_results_v3")
CV = RESULTS / "cross_validation"
TUNE = CV / "hyperparameter_search"
FROZEN = RESULTS / "frozen_artifacts"
PACKAGE = Path("agent1_cmapss_package_v3_1")
NOTEBOOK = Path("Agent_1_C-MAPSS.ipynb")
METRICS = {"RMSE": "RMSE", "MAE": "MAE", "R2": "R2",
           "NASA": "NASA_Score", "Best_Epoch": "Best_Epoch"}
EXPECTED = "XGBoost / tuned 4"
METHOD = (
    "Cross-validation results are summarized as mean ± sample standard "
    "deviation (SD, ddof=1) over the recorded runs: five folds for ML "
    "and 15 fold–seed runs for DL (five folds × three seeds); "
    "within-seed summaries use five folds. SD is descriptive dispersion, "
    "not a standard error or confidence interval. Under the one-SD rule, "
    "candidates with mean endpoint RMSE no greater than the minimum mean "
    "RMSE plus that candidate's sample SD are eligible; the lowest "
    "complexity rank wins, breaking ties by mean RMSE, mean MAE and candidate name. "
    "StandardScaler population-variance checks are unaffected."
)


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def close(x, y, label):
    require(np.allclose(x, y, rtol=1e-10, atol=1e-10, equal_nan=False),
            "Mismatch in " + label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_csv(root, path):
    return pd.read_csv(root / path, float_precision="round_trip")


def put_bytes(stage, path, data):
    dest = stage / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def put_csv(stage, path, frame):
    put_bytes(stage, path, frame.to_csv(index=False, lineterminator="\n").encode("utf-8"))


def put_json(stage, path, data):
    put_bytes(stage, path, (json.dumps(data, ensure_ascii=True, indent=2,
                                      allow_nan=False) + "\n").encode("utf-8"))


def read_json(root, path):
    return json.loads((root / path).read_bytes())


def correct_sd(old, raw, keys, label):
    """Check original means/counts; replace only SD columns using raw runs."""
    result = old.copy()
    require(not old.duplicated(keys).any(), f"Duplicate summary keys: {label}")
    group = raw.groupby(keys, dropna=False)
    index = pd.Index(old[keys[0]]) if len(keys) == 1 else pd.MultiIndex.from_frame(old[keys])
    counts = group.size().reindex(index).to_numpy()
    require(np.isfinite(counts).all() and (counts > 1).all(), f"Missing runs: {label}")
    for col in ("N_Runs", "N_Folds"):
        if col in old:
            close(old[col], counts, label + "/" + col)
    for name, source in METRICS.items():
        avg, sd = name + "_Mean", name + "_SD"
        if avg in old:
            close(old[avg], group[source].mean().reindex(index).to_numpy(), label + "/" + avg)
        if sd in old:
            values = group[source].std(ddof=1).reindex(index).to_numpy()
            require(np.isfinite(values).all(), f"Nonfinite SD: {label}/{sd}")
            result[sd] = values
    return result


def ensure_runs(df, keys, n_groups, n_per_group, label):
    require(not df.duplicated(keys + ["Fold", "Seed"]).any(), f"Duplicate runs: {label}")
    counts = df.groupby(keys).size()
    require(len(counts) == n_groups and (counts == n_per_group).all(),
            f"Incomplete CV run counts: {label}")


def verify_manifest_entry(root, folder, manifest, filename):
    require(filename in manifest, f"Missing original hash: {folder / filename}")
    data = (root / folder / filename).read_bytes()
    if sha(data) != manifest[filename]:
        # Windows checkout may transform text LF -> CRLF. Never accept
        # any other difference, nor update a hash for a model/scaler.
        require(sha(data.replace(b"\r\n", b"\n")) == manifest[filename],
                f"Original reporting-file hash mismatch: {folder / filename}")
        print(f"NOTICE: Windows CRLF checkout: {folder / filename}")


def patch_metadata(root, stage, folder, best, chosen, limit, selection=None):
    metadata = read_json(root, folder / "model_metadata.json")
    hashes = read_json(root, folder / "integrity_hashes.json")
    require(metadata["dataset"] == "NASA C-MAPSS FD001", "Not FD001 metadata")
    require(metadata["selected_candidate"] == chosen["Candidate"], "Selected model differs")
    require(metadata["best_candidate"] == best["Candidate"], "Best candidate differs")
    close(metadata["selected_rmse"], chosen["RMSE_Mean"], "metadata selected mean")
    close(metadata["best_rmse"], best["RMSE_Mean"], "metadata best mean")
    names = ["model_metadata.json"]
    if selection is not None:
        names.append("final_selection_table.csv")
    for name in names:
        verify_manifest_entry(root, folder, hashes, name)
    metadata.update(best_rmse_sd=float(best["RMSE_SD"]),
                    selected_rmse_sd=float(chosen["RMSE_SD"]),
                    one_sd_threshold=float(limit),
                    cv_sd_ddof=1)
    put_json(stage, folder / names[0], metadata)
    if selection is not None:
        put_csv(stage, folder / names[1], selection)
    # The only changed hashes refer to the corrected reporting files.
    for name in names:
        hashes[name] = sha((stage / folder / name).read_bytes())
    put_json(stage, folder / "integrity_hashes.json", hashes)
    print(f"Reporting metadata and its hashes staged: {folder}")


def patch_notebook(root, stage, chosen, best, limit):
    notebook = read_json(root, NOTEBOOK)
    pattern = re.compile(r"np\.std\(x,\s*ddof\s*=\s*0\)")
    changed = 0
    affected = re.compile(r"---\s*(5\.4|5\.5|6\.7|6\.8|6\.9|6\.10|7\.3|7\.4|7\.5|8\.1|8\.4)\s")
    for cell in notebook["cells"]:
        source = "".join(cell.get("source", []))
        if cell["cell_type"] != "code":
            continue
        corrected, count = pattern.subn("np.std(x, ddof=1)", source)
        changed += count
        if "'best_rmse_sd': float(best_sd)" in corrected and "'cv_sd_ddof'" not in corrected:
            corrected = corrected.replace("'best_rmse_sd': float(best_sd),",
                                          "'best_rmse_sd': float(best_sd),\n    'cv_sd_ddof': 1,")
        if corrected != source:
            cell["source"] = corrected.splitlines(keepends=True)
        if count or affected.search(source):
            # For 7.3 preserve stream logs (per-run progress and counts).
            # Other stale report/plot outputs are removed, not falsely
            # presented as a fresh executed cell. All raw CSVs stay intact.
            if re.search(r"---\s*7\.3\s", source):
                cell["outputs"] = [o for o in cell.get("outputs", [])
                                   if o["output_type"] == "stream"]
            else:
                cell["outputs"] = []
                cell["execution_count"] = None
    require(changed == 15, f"Expected 15 CV SD replacements; found {changed}. "
            "Notebook version differs; no files will be published.")
    intro = next(c for c in notebook["cells"] if c["cell_type"] == "markdown")
    note = (
        "\n\n### Revision 8 — R8.3: CV dispersion convention\n\n" + METHOD +
        f"\n\n**Reporting-only recalculation from the saved CV runs:** "
        f"{best['Candidate']} has the lowest mean RMSE "
        f"({best['RMSE_Mean']:.4f} ± {best['RMSE_SD']:.4f} cycles); "
        f"the one-SD threshold is {limit:.4f} cycles. "
        f"{chosen['Candidate']} remains selected "
        f"({chosen['RMSE_Mean']:.4f} ± {chosen['RMSE_SD']:.4f} cycles). "
        "No retraining or new test evaluation was performed. "
        "Affected historical cell outputs were removed; corrected CSVs and "
        "figures were independently regenerated from the original runs. "
        "Do not rerun this notebook merely to refresh these outputs.\n"
    )
    intro["source"] = ("".join(intro["source"]) + note).splitlines(keepends=True)
    put_json(stage, NOTEBOOK, notebook)
    print(f"Notebook: {changed} CV SD expressions updated; scaling checks preserved")


def plots(stage, baseline, initial, tuning):
    # Same six-by-four-inch scientific figure style as the notebook.
    palette = ["#0173B2", "#DE8F05", "#029E73", "#D55E00", "#CC78BC", "#CA9161"]
    plt.rcParams.update({"figure.figsize": (6, 4), "axes.titlesize": 13,
                         "axes.labelsize": 11, "xtick.labelsize": 10,
                         "ytick.labelsize": 10, "font.size": 10})
    out = stage / RESULTS / "figures"
    out.mkdir(parents=True, exist_ok=True)

    def finish(fig, ax, name, title):
        ax.invert_yaxis()
        ax.set_xlabel("Endpoint RMSE (cycles)")
        ax.set_title(title)
        ax.set_xlim(left=0)
        ax.grid(axis="x", alpha=0.3)
        ax.grid(axis="y", visible=False)
        fig.tight_layout()
        for ext in ("pdf", "svg", "png"):
            fig.savefig(out / f"{name}.{ext}", dpi=300, bbox_inches=None)
        plt.close(fig)

    fig, ax = plt.subplots()
    ax.barh(baseline["Model"], baseline["RMSE_Mean"], xerr=baseline["RMSE_SD"],
            color=palette[:len(baseline)], capsize=4, edgecolor="black", linewidth=0.5)
    ax.set_ylabel("Model")
    finish(fig, ax, "baseline_cv_rmse", "Baseline Model Performance — 5-Fold CV")

    fig, ax = plt.subplots()
    colors = {"Machine Learning": palette[0], "Deep Learning": palette[2]}
    ax.barh(initial["Model"], initial["RMSE_Mean"], xerr=initial["RMSE_SD"],
            color=initial["Family"].map(colors), capsize=4, edgecolor="black", linewidth=0.5)
    ax.set_ylabel("Model")
    ax.legend(handles=[Patch(facecolor=c, label=f) for f, c in colors.items()],
              loc="upper right", fontsize=9)
    finish(fig, ax, "initial_model_cv_comparison", "Initial Model Comparison — 5-Fold CV")

    fig, ax = plt.subplots()
    y = np.arange(len(tuning))
    for offset, prefix, color, label in [
        (-0.17, "Initial", palette[0], "Initial configuration"),
        (0.17, "Best", palette[2], "Best configuration"),
    ]:
        ax.barh(y + offset, tuning[prefix + "_RMSE"], height=0.34,
                xerr=tuning[prefix + "_SD"], color=color, capsize=3, label=label)
    ax.set_yticks(y, tuning["Model"])
    ax.legend(loc="upper right", fontsize=9)
    finish(fig, ax, "hyperparameter_optimization_comparison", "Hyperparameter Optimization Comparison")


def build(root, stage):
    baseline_raw = read_csv(root, CV / "baseline_cv_results.csv")
    dl_raw = read_csv(root, CV / "dl_cv_results.csv")
    runs = read_csv(root, TUNE / "all_cv_runs.csv")
    ensure_runs(baseline_raw, ["Model"], 4, 5, "baseline")
    ensure_runs(dl_raw, ["Model"], 2, 15, "DL initial")
    require(len(runs) == 165 and runs["Candidate"].nunique() == 21,
            "Expected 165 runs and 21 candidates")
    require(not runs.duplicated(["Candidate", "Fold", "Seed"]).any(), "Duplicate tuning runs")
    require((runs.groupby("Candidate").size().isin([5, 15])).all(), "Incomplete tuning runs")
    # Keep historical pooled fold–seed aggregation; change only the divisor.
    initial_raw = pd.concat([baseline_raw, dl_raw], ignore_index=True)
    baseline = correct_sd(read_csv(root, CV / "baseline_cv_summary.csv"),
                          baseline_raw, ["Model"], "baseline")
    dl = correct_sd(read_csv(root, CV / "dl_cv_summary.csv"), dl_raw, ["Model"], "DL")
    seeds = correct_sd(read_csv(root, CV / "dl_seed_summary.csv"),
                       dl_raw, ["Model", "Seed"], "DL seeds")
    initial = correct_sd(read_csv(root, CV / "initial_cv_comparison.csv"),
                         initial_raw, ["Model"], "initial")
    summary = correct_sd(read_csv(root, TUNE / "search_summary.csv"),
                         runs, ["Candidate"], "search")
    best_per = correct_sd(read_csv(root, TUNE / "best_per_model.csv"),
                          runs, ["Candidate"], "best per model")
    old_selection = read_csv(root, TUNE / "final_selection_table.csv")
    selection = correct_sd(old_selection, runs, ["Candidate"], "selection")
    best = selection.sort_values(["RMSE_Mean", "MAE_Mean", "Candidate"]).iloc[0]
    limit = float(best["RMSE_Mean"] + best["RMSE_SD"])
    eligible = selection["RMSE_Mean"] <= limit
    chosen = selection.loc[eligible].sort_values(
        ["Complexity_Rank", "RMSE_Mean", "MAE_Mean", "Candidate"]).iloc[0]
    require(chosen["Candidate"] == EXPECTED, "The selected model changed! Review required.")
    require((eligible == old_selection["Within_One_SD"]).all(), "Eligibility changed! Review required.")
    require((old_selection["Selected"] == (selection["Candidate"] == EXPECTED)).all(),
            "Original selection differs")
    selection["Within_One_SD"] = eligible
    selection["Selected"] = selection["Candidate"] == chosen["Candidate"]

    tuning = read_csv(root, TUNE / "tuning_comparison.csv")
    first = summary.loc[summary["Configuration"] == "Initial"].set_index("Model")
    by_candidate = summary.set_index("Candidate")
    require(len(first) == 6 and len(tuning) == 6, "Unexpected tuning comparison")
    close(tuning["Initial_RMSE"], tuning["Model"].map(first["RMSE_Mean"]), "initial tuning mean")
    close(tuning["Best_RMSE"], tuning["Candidate"].map(by_candidate["RMSE_Mean"]), "best tuning mean")
    tuning["Initial_SD"] = tuning["Model"].map(first["RMSE_SD"])
    tuning["Best_SD"] = tuning["Candidate"].map(by_candidate["RMSE_SD"])

    cap = read_csv(root, CV / "cap_ablation/cap_ablation_summary.csv")
    cap_raw = read_csv(root, CV / "cap_ablation/cap_ablation_folds.csv")
    checked = correct_sd(cap, cap_raw, ["Training_Target"], "cap ablation")
    for col in ("RMSE_SD", "MAE_SD"):
        close(cap[col], checked[col], "cap already sample SD " + col)
    capped = cap.loc[cap["Training_Target"] == "Capped training target"].iloc[0]
    close(capped["RMSE_Mean"], chosen["RMSE_Mean"], "capped vs selected mean")
    close(capped["RMSE_SD"], chosen["RMSE_SD"], "capped vs selected sample SD")
    print("Cap ablation: already ddof=1, unchanged; selected RMSE agrees exactly")

    frames = {CV / "baseline_cv_summary.csv": baseline,
              CV / "dl_cv_summary.csv": dl,
              CV / "dl_seed_summary.csv": seeds,
              CV / "initial_cv_comparison.csv": initial,
              TUNE / "search_summary.csv": summary,
              TUNE / "best_per_model.csv": best_per,
              TUNE / "final_selection_table.csv": selection,
              TUNE / "tuning_comparison.csv": tuning}
    for path, frame in frames.items():
        put_csv(stage, path, frame)

    frozen_table = read_csv(root, FROZEN / "final_selection_table.csv")
    pd.testing.assert_frame_equal(old_selection, frozen_table, check_exact=True)
    patch_metadata(root, stage, FROZEN, best, chosen, limit, selection)
    patch_metadata(root, stage, PACKAGE, best, chosen, limit)
    patch_notebook(root, stage, chosen, best, limit)
    plots(stage, baseline, initial, tuning)
    old_best = old_selection.loc[old_selection["Candidate"] == best["Candidate"]].iloc[0]
    old_chosen = old_selection.loc[old_selection["Candidate"] == chosen["Candidate"]].iloc[0]
    report = {
        "scope": "R8.3 reporting only; original files untouched",
        "runs": len(runs), "candidates": len(summary), "cv_sd_ddof": 1,
        "methodology": METHOD,
        "minimum_rmse_candidate": str(best["Candidate"]),
        "minimum_rmse": float(best["RMSE_Mean"]),
        "minimum_rmse_sd_old": float(old_best["RMSE_SD"]),
        "minimum_rmse_sd_new": float(best["RMSE_SD"]),
        "one_sd_threshold_old": float(old_best["RMSE_Mean"] + old_best["RMSE_SD"]),
        "one_sd_threshold_new": limit,
        "selected_candidate": str(chosen["Candidate"]),
        "selected_rmse": float(chosen["RMSE_Mean"]),
        "selected_rmse_sd_old": float(old_chosen["RMSE_SD"]),
        "selected_rmse_sd_new": float(chosen["RMSE_SD"]),
        "eligible_candidates_unchanged": selection.loc[eligible, "Candidate"].tolist(),
        "cap_ablation": "Existing sample SD verified and unchanged",
        "retrained": False, "official_test_evaluated": False,
        "changed_reporting_files": sorted(p.relative_to(stage).as_posix()
                                          for p in stage.rglob("*") if p.is_file()),
        "integrity_scope": "Verified original hashes of reporting files being "
                           "replaced; only those entries rehashed. All other "
                           "hashes and artifact bytes remain unchanged.",
    }
    put_json(stage, Path("R83_reporting_check.json"), report)
    print(f"Best: {best['Candidate']} | {best['RMSE_Mean']:.4f} +/- {best['RMSE_SD']:.4f}")
    print(f"One-SD threshold: {report['one_sd_threshold_old']:.4f} -> {limit:.4f}")
    print(f"Selected: {chosen['Candidate']} | {chosen['RMSE_Mean']:.4f} +/- {chosen['RMSE_SD']:.4f}")
    print("Same eligible candidates and same winner: PASSED")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.repo.resolve()
    out = (args.output or root.parent / "FD001_R83_updates").resolve()
    require((root / NOTEBOOK).is_file() and (root / PACKAGE).is_dir(),
            "Run from the repository root (not inside the package folder).")
    require(not out.exists(), f"Output already exists: {out}. Choose a new --output folder.")
    require(root not in out.parents and out != root, "Output must be outside the repository.")
    require(out.parent.is_dir(), "Output parent folder does not exist.")
    temp = Path(tempfile.mkdtemp(prefix=".r83_staging_", dir=out.parent))
    try:
        build(root, temp)
        require(not out.exists(), "Output unexpectedly created; stopping.")
        temp.rename(out)
    except BaseException:
        shutil.rmtree(temp, ignore_errors=True)
        raise
    print("R8.3 reporting-only correction: PASSED")
    print("Original repository unchanged. Review generated files before copying.")
    print("Output:", out)


if __name__ == "__main__":
    main()

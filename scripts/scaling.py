import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

BASELINES = {"dot": "seq", "matmul": "blocked"}
PARALLEL = {"dot": ("omp",), "matmul": ("rows", "tiles")}
CONFIG_KEYS = ("problem", "m", "k", "n", "seed", "block", "simd", "build_id")
METRICS = ("compute_s", "total_s")
MIN_RUNS = 5
SERIES_COLORS = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17")
LINE_STYLES = ("-", "--", ":", "-.")
INK = "#2b2b2b"
MUTED = "#8a8a8a"

OUTPUT_COLUMNS = [
    "problem", "algorithm", "m", "k", "n", "seed", "block", "simd", "build_id",
    "requested_threads", "actual_threads", "runs", "baseline_runs",
    "baseline_compute_s", "median_compute_s", "speedup_compute", "efficiency_compute",
    "baseline_total_s", "median_total_s", "speedup_total", "efficiency_total",
    "speedup_vs_1thread_compute", "speedup_vs_1thread_total",
]


def read_rows(paths):
    rows = []
    seen = set()
    for path in paths:
        with path.open(newline="", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                row.setdefault("build_id", "unrecorded")
                if row.get("valid") != "1":
                    raise ValueError(f"{path}: invalid measurement in raw data: {row}")
                identity = (row["algorithm"], config_key(row), row["requested_threads"], row["repeat"])
                if identity in seen:
                    raise ValueError(f"{path}: duplicate measurement (same configuration and repeat): {row}")
                seen.add(identity)
                rows.append(row)
    if not rows:
        raise ValueError("No measurements found")
    return rows


def config_key(row):
    return tuple(row[key] for key in CONFIG_KEYS)


def group_samples(rows):
    baselines = defaultdict(list)
    parallel = defaultdict(list)
    for row in rows:
        problem, algorithm = row["problem"], row["algorithm"]
        if problem not in BASELINES:
            raise ValueError(f"Unknown problem: {problem}")
        if algorithm == BASELINES[problem]:
            if row["actual_threads"] != "1":
                raise ValueError(f"Sequential baseline must use one thread: {row}")
            baselines[config_key(row)].append(row)
        elif algorithm in PARALLEL[problem]:
            key = (algorithm, config_key(row), int(row["requested_threads"]), int(row["actual_threads"]))
            parallel[key].append(row)
    return baselines, parallel


def medians(samples):
    return {metric: statistics.median(float(row[metric]) for row in samples) for metric in METRICS}


def compute_scaling(rows):
    baselines, parallel = group_samples(rows)
    missing = sorted({key[1] for key in parallel if key[1] not in baselines})
    if missing:
        raise ValueError("Missing sequential baseline for: " + "; ".join(
            ", ".join(f"{name}={value}" for name, value in zip(CONFIG_KEYS, key)) for key in missing))
    warnings = []
    results = []
    for (algorithm, key, requested, actual), samples in sorted(
            parallel.items(), key=lambda item: (item[0][1][0], item[0][0], sort_config(item[0][1]), item[0][3], item[0][2])):
        base_samples = baselines[key]
        for label, count in (("parallel", len(samples)), ("baseline", len(base_samples))):
            if count < MIN_RUNS:
                warnings.append(f"{algorithm} {dict(zip(CONFIG_KEYS, key))} threads={actual}: "
                                f"only {count} {label} runs (expected {MIN_RUNS})")
        base = medians(base_samples)
        current = medians(samples)
        result = dict(zip(CONFIG_KEYS, key))
        result.update(algorithm=algorithm, requested_threads=requested, actual_threads=actual,
                      runs=len(samples), baseline_runs=len(base_samples))
        for metric in METRICS:
            name = metric[:-2]
            speedup = base[metric] / current[metric]
            result[f"baseline_{metric}"] = base[metric]
            result[f"median_{metric}"] = current[metric]
            result[f"speedup_{name}"] = speedup
            result[f"efficiency_{name}"] = speedup / actual
        results.append(result)
    single = {(r["algorithm"], config_key_of(r)): r for r in results if r["actual_threads"] == 1}
    for result in results:
        reference = single.get((result["algorithm"], config_key_of(result)))
        for metric in METRICS:
            column = f"speedup_vs_1thread_{metric[:-2]}"
            result[column] = reference[f"median_{metric}"] / result[f"median_{metric}"] if reference else ""
    return results, warnings


def sort_config(key):
    values = dict(zip(CONFIG_KEYS, key))
    return tuple(int(values[name]) for name in ("m", "k", "n", "block", "seed"))


def write_csv(results, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        for result in results:
            writer.writerow({column: format_value(result[column]) for column in OUTPUT_COLUMNS})


def format_value(value):
    return f"{value:.9g}" if isinstance(value, float) else value


def series_label(result):
    if result["problem"] == "dot":
        return f"n={result['n']}"
    shape = (f"{result['m']}" if result["m"] == result["k"] == result["n"]
             else f"{result['m']}x{result['k']}x{result['n']}")
    return f"size={shape}, block={result['block']}"


def plot(results, directory, sources, prefix):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    directory.mkdir(parents=True, exist_ok=True)
    figures = []
    groups = defaultdict(list)
    for result in results:
        groups[(result["problem"], result["algorithm"])].append(result)
    for (problem, algorithm), items in sorted(groups.items()):
        sizes = sorted({(int(r["m"]), int(r["k"]), int(r["n"])) for r in items})
        blocks = sorted({int(r["block"]) for r in items})
        if len(sizes) > len(SERIES_COLORS) or len(blocks) > len(LINE_STYLES):
            raise ValueError(f"Too many series for one chart: {problem} {algorithm}")
        series = defaultdict(list)
        for result in items:
            series[series_label(result)].append(result)
        max_threads = max(r["actual_threads"] for r in items)
        fig, axes = plt.subplots(2, 2, figsize=(11, 7.5), sharex=True, constrained_layout=True)
        for column, metric in enumerate(("compute", "total")):
            speed_ax, eff_ax = axes[0][column], axes[1][column]
            speed_ax.plot([1, max_threads], [1, max_threads], color=MUTED, linewidth=1, linestyle=(0, (4, 4)),
                          label="ideal")
            eff_ax.axhline(1.0, color=MUTED, linewidth=1, linestyle=(0, (4, 4)), label="ideal")
            for label, points in sorted(series.items(), key=lambda item: sort_config(config_key_of(item[1][0]))):
                points = sorted(points, key=lambda r: r["actual_threads"])
                first = points[0]
                color = SERIES_COLORS[sizes.index((int(first["m"]), int(first["k"]), int(first["n"])))]
                style = LINE_STYLES[blocks.index(int(first["block"]))]
                threads = [r["actual_threads"] for r in points]
                for ax, field in ((speed_ax, f"speedup_{metric}"), (eff_ax, f"efficiency_{metric}")):
                    ax.plot(threads, [r[field] for r in points], color=color, linestyle=style, linewidth=2,
                            marker="o", markersize=7, markeredgecolor="white", markeredgewidth=2, label=label)
            speed_ax.set_title(f"Speedup theo median {metric}_s", color=INK, fontsize=11, loc="left")
            eff_ax.set_title(f"Efficiency theo median {metric}_s", color=INK, fontsize=11, loc="left")
            speed_ax.set_ylabel("speedup = T_tuần tự / T_song song", color=INK)
            eff_ax.set_ylabel("efficiency = speedup / số luồng", color=INK)
            eff_ax.set_xlabel("số luồng thực tế (actual_threads)", color=INK)
            eff_ax.set_ylim(bottom=0)
            speed_ax.set_ylim(bottom=0)
            for ax in (speed_ax, eff_ax):
                ax.set_xticks(sorted({r["actual_threads"] for r in items}))
                ax.grid(True, color="#e6e6e6", linewidth=0.8)
                ax.set_axisbelow(True)
                for side in ("top", "right"):
                    ax.spines[side].set_visible(False)
                for side in ("left", "bottom"):
                    ax.spines[side].set_color("#c8c8c8")
                ax.tick_params(colors=MUTED, labelcolor=INK)
        handles, labels = axes[0][0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncol=min(len(labels), 4), frameon=False,
                   handlelength=4)
        builds = sorted({r["build_id"] for r in items})
        if len(builds) > 1:
            raise ValueError(f"Plot one build at a time: {problem} {algorithm} has builds {builds}")
        fig.text(0.99, 0.995, f"Nguồn: {sources} · build {builds[0]}", ha="right", va="top",
                 color=MUTED, fontsize=8)
        baseline = BASELINES[problem]
        fig.suptitle(f"{problem} · {algorithm} so với mốc tuần tự {baseline}", color=INK, fontsize=13,
                     x=0.01, ha="left")
        path = directory / f"{prefix}_{problem}_{algorithm}.png"
        if path.exists():
            raise FileExistsError(f"Figure exists; choose a new output name: {path}")
        fig.savefig(path, dpi=150, facecolor="white")
        plt.close(fig)
        figures.append(path)
    return figures


def config_key_of(result):
    return tuple(str(result[key]) for key in CONFIG_KEYS)


def main():
    parser = argparse.ArgumentParser(
        description="Tính speedup và efficiency từ CSV đo gốc, ghép mỗi bản song song với mốc tuần tự cùng cấu hình.")
    parser.add_argument("inputs", nargs="+", type=Path, help="Một hoặc nhiều CSV gốc theo cột chung G01")
    parser.add_argument("--output", type=Path, required=True, help="CSV kết quả speedup/efficiency")
    parser.add_argument("--plot-dir", type=Path, help="Thư mục lưu biểu đồ; bỏ qua để không vẽ")
    args = parser.parse_args()
    try:
        results, warnings = compute_scaling(read_rows(args.inputs))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"scaling.py: {error}\n")
    if not results:
        parser.exit(1, "scaling.py: no parallel measurements found\n")
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if args.output.exists():
        parser.exit(1, f"scaling.py: output exists; choose a new name: {args.output}\n")
    write_csv(results, args.output)
    print(f"{len(results)} scaling rows -> {args.output}")
    if args.plot_dir:
        sources = ", ".join(path.name for path in args.inputs)
        for path in plot(results, args.plot_dir, sources, args.output.stem):
            print(f"figure -> {path}")


if __name__ == "__main__":
    main()

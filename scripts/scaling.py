import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

BASELINES = {"dot": "seq", "matmul": "blocked"}
PARALLEL = {"dot": ("omp",), "matmul": ("rows", "tiles")}
CONFIG_KEYS = ("problem", "m", "k", "n", "seed", "block", "simd", "build_id")
PAIR_KEYS = ("problem", "m", "k", "n", "seed", "build_id")
VARIANT_KEYS = ("algorithm", "block", "simd", "requested_threads", "actual_threads")
SELECTOR_KEYS = ("problem", "algorithm", "m", "k", "n", "block", "simd", "requested_threads", "actual_threads",
                 "source")
INTEGER_SELECTOR_KEYS = ("m", "k", "n", "block", "requested_threads", "actual_threads")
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

COMPARISON_COLUMNS = [
    "problem", "m", "k", "n", "seed", "build_id",
    "baseline_algorithm", "baseline_block", "baseline_simd",
    "algorithm", "block", "simd", "requested_threads", "actual_threads", "runs", "baseline_runs",
    "baseline_compute_s", "median_compute_s", "speedup_compute",
    "baseline_total_s", "median_total_s", "speedup_total",
]
EFFICIENCY_COLUMNS = ["efficiency_compute", "efficiency_total"]


def read_rows(paths):
    rows = []
    for path in paths:
        with path.open(newline="", encoding="utf-8") as source:
            for row in csv.DictReader(source):
                row.setdefault("build_id", "unrecorded")
                if row.get("valid") != "1":
                    raise ValueError(f"{path}: invalid measurement in raw data: {row}")
                row["_source"] = path.name
                rows.append(row)
    if not rows:
        raise ValueError("No measurements found")
    return rows


def check_duplicates(rows):
    seen = {}
    for row in rows:
        identity = (row["algorithm"], config_key(row), row["requested_threads"], row["repeat"])
        if identity in seen:
            raise ValueError(
                f"duplicate measurement (same configuration and repeat) in {seen[identity]} and {row['_source']}: "
                f"{public(row)}; keep one measurement set, e.g. add source=<file> to the selector")
        seen[identity] = row["_source"]


def public(row):
    return {key: value for key, value in row.items() if not key.startswith("_")}


def config_key(row):
    return tuple(row[key] for key in CONFIG_KEYS)


def group_samples(rows):
    for row in rows:
        if row["problem"] not in BASELINES:
            raise ValueError(f"Unknown problem: {row['problem']}")
    check_duplicates([row for row in rows if row["algorithm"] == BASELINES[row["problem"]]
                      or row["algorithm"] in PARALLEL[row["problem"]]])
    baselines = defaultdict(list)
    parallel = defaultdict(list)
    for row in rows:
        problem, algorithm = row["problem"], row["algorithm"]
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


def parse_selector(text):
    selector = {}
    for part in text.split(","):
        key, separator, value = (piece.strip() for piece in part.partition("="))
        if not separator or not key or not value:
            raise ValueError(f"selector must look like key=value[,key=value]: {text!r}")
        if key not in SELECTOR_KEYS:
            raise ValueError(f"unknown selector key {key!r} in {text!r}; use one of: {', '.join(SELECTOR_KEYS)}")
        if key in selector:
            raise ValueError(f"selector key {key!r} repeated in {text!r}")
        if key in INTEGER_SELECTOR_KEYS:
            try:
                value = str(int(value))
            except ValueError:
                raise ValueError(f"selector key {key!r} needs an integer, got {value!r}") from None
        selector[key] = value
    return selector


def describe_selector(selector):
    return ",".join(f"{key}={value}" for key, value in selector.items())


def matches(row, selector):
    for key, value in selector.items():
        field = row["_source"] if key == "source" else row[key]
        if key in INTEGER_SELECTOR_KEYS:
            field = str(int(field))
        if field != value:
            return False
    return True


def pair_key(row):
    return tuple(str(row[key]) for key in PAIR_KEYS)


def variant_key(row):
    return (row["algorithm"], int(row["block"]), row["simd"], int(row["requested_threads"]),
            int(row["actual_threads"]))


def sort_pair(key):
    values = dict(zip(PAIR_KEYS, key))
    return (values["problem"], int(values["m"]), int(values["k"]), int(values["n"]), int(values["seed"]),
            values["build_id"])


def describe_pair(key):
    return ", ".join(f"{name}={value}" for name, value in zip(PAIR_KEYS, key))


def compute_comparison(rows, baseline, compares):
    baseline_rows = [row for row in rows if matches(row, baseline)]
    compare_rows = [row for row in rows if any(matches(row, selector) for selector in compares)]
    if not baseline_rows:
        raise ValueError(f"no measurement matches --baseline {describe_selector(baseline)}")
    if not compare_rows:
        raise ValueError("no measurement matches --compare " +
                         " / ".join(describe_selector(selector) for selector in compares))
    overlap = [row for row in compare_rows if matches(row, baseline)]
    if overlap:
        raise ValueError(f"measurement matches both --baseline and --compare: {public(overlap[0])}")
    check_duplicates(baseline_rows + compare_rows)
    baselines = defaultdict(lambda: defaultdict(list))
    for row in baseline_rows:
        baselines[pair_key(row)][variant_key(row)].append(row)
    for key, variants in baselines.items():
        if len(variants) > 1:
            raise ValueError(f"--baseline {describe_selector(baseline)} matches several variants for "
                             f"{describe_pair(key)}: {sorted(variants)}; narrow it with block=, simd= or threads")
        variant = next(iter(variants))
        if variant[4] != 1:
            raise ValueError(f"baseline must use one thread: {describe_pair(key)} variant {variant}")
    groups = defaultdict(list)
    for row in compare_rows:
        groups[(pair_key(row), variant_key(row))].append(row)
    missing = sorted({key for key, _ in groups if key not in baselines}, key=sort_pair)
    if missing:
        raise ValueError("missing baseline for: " + "; ".join(describe_pair(key) for key in missing))
    warnings = []
    results = []
    for (key, variant), samples in sorted(groups.items(), key=lambda item: (sort_pair(item[0][0]), item[0][1])):
        (base_variant, base_samples), = baselines[key].items()
        for label, count in (("compared", len(samples)), ("baseline", len(base_samples))):
            if count < MIN_RUNS:
                warnings.append(f"{variant} {describe_pair(key)}: only {count} {label} runs (expected {MIN_RUNS})")
        base = medians(base_samples)
        current = medians(samples)
        result = dict(zip(PAIR_KEYS, key))
        result.update(baseline_algorithm=base_variant[0], baseline_block=base_variant[1],
                      baseline_simd=base_variant[2], algorithm=variant[0], block=variant[1], simd=variant[2],
                      requested_threads=variant[3], actual_threads=variant[4],
                      runs=len(samples), baseline_runs=len(base_samples))
        for metric in METRICS:
            name = metric[:-2]
            speedup = base[metric] / current[metric]
            result[f"baseline_{metric}"] = base[metric]
            result[f"median_{metric}"] = current[metric]
            result[f"speedup_{name}"] = speedup
            result[f"efficiency_{name}"] = speedup / variant[4]
        results.append(result)
    multi_threaded = any(result["actual_threads"] > 1 for result in results)
    columns = COMPARISON_COLUMNS + (EFFICIENCY_COLUMNS if multi_threaded else [])
    return results, warnings, columns


def write_csv(results, path, columns=OUTPUT_COLUMNS):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        for result in results:
            writer.writerow({column: format_value(result[column]) for column in columns})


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


def size_of(result):
    return int(result["m"]), int(result["k"]), int(result["n"])


def size_label(size):
    m, k, n = size
    if m == 0 and k == 0:
        return str(n)
    return str(m) if m == k == n else f"{m}x{k}x{n}"


def variant_label(algorithm, block, simd, threads):
    parts = [algorithm]
    if int(block):
        parts.append(f"block={block}")
    if simd != "default":
        parts.append(f"simd={simd}")
    if int(threads) > 1:
        parts.append(f"{threads} luồng")
    return " ".join(parts)


def block_of(result):
    return result["block"]


def series_by_size(result):
    return size_of(result), result["algorithm"], result["simd"], result["actual_threads"]


def name_by_size(key):
    size, algorithm, simd, threads = key
    return f"size={size_label(size)} · {variant_label(algorithm, 0, simd, threads)}"


def series_by_variant(result):
    return result["algorithm"], result["block"], result["simd"], result["actual_threads"]


def name_by_variant(key):
    return variant_label(*key)


def style_axis(ax):
    ax.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#c8c8c8")
    ax.tick_params(colors=MUTED, labelcolor=INK)


def plot_comparison(results, directory, sources, prefix, x_axis):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    groups = defaultdict(list)
    for result in results:
        groups[result["problem"]].append(result)
    planned = []
    for problem, items in sorted(groups.items()):
        builds = sorted({r["build_id"] for r in items})
        if len(builds) > 1:
            raise ValueError(f"Plot one build at a time: {problem} has builds {builds}")
        if x_axis == "block":
            if any(r["block"] == 0 for r in items):
                raise ValueError("--x-axis block needs compared variants with block > 0")
            x_of, series_of, name_of = block_of, series_by_size, name_by_size
            x_label = "kích thước block"
        else:
            x_of, series_of, name_of = size_of, series_by_variant, name_by_variant
            x_label = "kích thước bài toán (n)" if problem == "dot" else "kích thước ma trận (m=k=n hoặc m×k×n)"
        xs = sorted({x_of(r) for r in items})
        series = defaultdict(dict)
        for result in items:
            points = series[series_of(result)]
            if x_of(result) in points:
                raise ValueError(f"Several results share one point of series {name_of(series_of(result))} at "
                                 f"{x_of(result)}; plot one seed at a time")
            points[x_of(result)] = result
        if len(series) > len(SERIES_COLORS):
            raise ValueError(f"Too many series for one chart ({len(series)} > {len(SERIES_COLORS)}): {problem}")
        path = directory / f"{prefix}_{problem}_speedup_by_{x_axis}.png"
        if path.exists():
            raise FileExistsError(f"Figure exists; choose a new output name: {path}")
        planned.append((problem, items, builds[0], xs, x_of, series, name_of, x_label, path))

    directory.mkdir(parents=True, exist_ok=True)
    figures = []
    for problem, items, build, xs, x_of, series, name_of, x_label, path in planned:
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), constrained_layout=True)
        for ax, metric in zip(axes, ("compute", "total")):
            ax.axhline(1.0, color=MUTED, linewidth=1, linestyle=(0, (4, 4)), label="bằng mốc")
            for index, (key, points) in enumerate(sorted(series.items())):
                ordered = sorted(points.items())
                ax.plot([xs.index(x) for x, _ in ordered], [r[f"speedup_{metric}"] for _, r in ordered],
                        color=SERIES_COLORS[index], linewidth=2, marker="o", markersize=7,
                        markeredgecolor="white", markeredgewidth=2, label=name_of(key))
            ax.set_title(f"Speedup theo median {metric}_s", color=INK, fontsize=11, loc="left")
            ax.set_ylabel("speedup = T_mốc / T_phương án", color=INK)
            ax.set_xlabel(x_label, color=INK)
            ax.set_xticks(range(len(xs)))
            ax.set_xticklabels([size_label(x) if isinstance(x, tuple) else str(x) for x in xs])
            ax.set_xlim(-0.4, len(xs) - 0.6)
            ax.set_ylim(bottom=0)
            style_axis(ax)
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncol=min(len(labels), 4), frameon=False,
                   handlelength=3)
        fig.text(0.99, 0.995, f"Nguồn: {sources} · build {build}", ha="right", va="top", color=MUTED, fontsize=8)
        baselines = sorted({variant_label(r["baseline_algorithm"], r["baseline_block"], r["baseline_simd"], 1)
                            for r in items})
        fig.suptitle(f"{problem} · speedup so với mốc {', '.join(baselines)}", color=INK, fontsize=13,
                     x=0.01, ha="left")
        fig.savefig(path, dpi=150, facecolor="white")
        plt.close(fig)
        figures.append(path)
    return figures


def partition_panels(results):
    panels = {}
    for problem in sorted({r["problem"] for r in results}):
        items = [r for r in results if r["problem"] == problem]
        algorithms = [a for a in PARALLEL[problem] if any(r["algorithm"] == a for r in items)]
        if len(algorithms) < 2:
            continue
        builds = sorted({r["build_id"] for r in items})
        if len(builds) > 1:
            raise ValueError(f"Plot one build at a time: {problem} has builds {builds}")
        blocks = sorted({int(r["block"]) for r in items})
        if len(blocks) > len(LINE_STYLES):
            raise ValueError(f"Too many blocks for one chart ({len(blocks)} > {len(LINE_STYLES)}): {problem}")
        sizes = defaultdict(lambda: defaultdict(list))
        for result in items:
            if int(result["seed"]) != int(items[0]["seed"]):
                raise ValueError(f"Plot one seed at a time: {problem}")
            sizes[size_of(result)][(result["algorithm"], int(result["block"]))].append(
                (result["actual_threads"], result["speedup_compute"], result["efficiency_compute"]))
        for series in sizes.values():
            for key, points in series.items():
                points.sort()
                threads = [point[0] for point in points]
                if len(threads) != len(set(threads)):
                    raise ValueError(f"Several results share one thread count in series {key}: {problem}")
        panels[problem] = {"algorithms": algorithms, "blocks": blocks, "build": builds[0],
                           "sizes": {size: dict(series) for size, series in sorted(sizes.items())}}
    return panels


def plot_partitions(results, directory, sources, prefix):
    panels = partition_panels(results)
    planned = []
    for problem, panel in panels.items():
        path = directory / f"{prefix}_{problem}_partitions.png"
        if path.exists():
            raise FileExistsError(f"Figure exists; choose a new output name: {path}")
        planned.append((problem, panel, path))
    if not planned:
        return []

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    directory.mkdir(parents=True, exist_ok=True)
    figures = []
    for problem, panel, path in planned:
        algorithms, blocks, sizes = panel["algorithms"], panel["blocks"], panel["sizes"]
        fig, axes = plt.subplots(2, len(sizes), figsize=(3.3 * len(sizes) + 1.2, 7), sharex=True,
                                 squeeze=False, constrained_layout=True)
        every_point = [point for series in sizes.values() for points in series.values() for point in points]
        max_threads = max(point[0] for point in every_point)
        efficiency_top = max(1.0, *(point[2] for point in every_point)) * 1.08
        for column, (size, series) in enumerate(sizes.items()):
            speed_ax, eff_ax = axes[0][column], axes[1][column]
            speed_ax.plot([1, max_threads], [1, max_threads], color=MUTED, linewidth=1, linestyle=(0, (4, 4)),
                          label="ideal")
            eff_ax.axhline(1.0, color=MUTED, linewidth=1, linestyle=(0, (4, 4)), label="ideal")
            top = 1.0
            for algorithm in algorithms:
                for block in blocks:
                    points = series.get((algorithm, block))
                    if not points:
                        continue
                    threads = [point[0] for point in points]
                    style = dict(color=SERIES_COLORS[PARALLEL[problem].index(algorithm)],
                                 linestyle=LINE_STYLES[blocks.index(block)], linewidth=2, marker="o", markersize=7,
                                 markeredgecolor="white", markeredgewidth=2, label=f"{algorithm}, block={block}")
                    speed_ax.plot(threads, [point[1] for point in points], **style)
                    eff_ax.plot(threads, [point[2] for point in points], **style)
                    top = max(top, *(point[1] for point in points))
            speed_ax.set_ylim(0, top * 1.15)
            eff_ax.set_ylim(0, efficiency_top)
            speed_ax.set_title(f"size={size_label(size)}", color=INK, fontsize=11, loc="left")
            eff_ax.set_xlabel("số luồng thực tế", color=INK)
            for ax in (speed_ax, eff_ax):
                ax.set_xticks(sorted({point[0] for points in series.values() for point in points}))
                style_axis(ax)
        axes[0][0].set_ylabel("speedup = T_tuần tự / T_song song", color=INK)
        axes[1][0].set_ylabel("efficiency = speedup / số luồng", color=INK)
        handles, labels = axes[0][0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncol=min(len(labels), 5), frameon=False,
                   handlelength=4)
        fig.text(0.99, 0.995, f"Nguồn: {sources} · build {panel['build']}", ha="right", va="top",
                 color=MUTED, fontsize=8)
        fig.suptitle(f"{problem} · {' và '.join(algorithms)} theo median compute_s, mốc {BASELINES[problem]} 1 luồng"
                     " · trục speedup riêng từng kích thước, efficiency chung", color=INK, fontsize=12,
                     x=0.01, ha="left")
        fig.savefig(path, dpi=150, facecolor="white")
        plt.close(fig)
        figures.append(path)
    return figures


def config_key_of(result):
    return tuple(str(result[key]) for key in CONFIG_KEYS)


def main():
    parser = argparse.ArgumentParser(
        description="Tính speedup và efficiency từ CSV đo gốc. Mặc định ghép mỗi bản song song với mốc tuần tự "
                    "cùng cấu hình; với --baseline/--compare thì so các phương án đã chọn với một mốc.")
    parser.add_argument("inputs", nargs="+", type=Path, help="Một hoặc nhiều CSV gốc theo cột chung G01")
    parser.add_argument("--output", type=Path, required=True, help="CSV kết quả speedup/efficiency")
    parser.add_argument("--plot-dir", type=Path, help="Thư mục lưu biểu đồ; bỏ qua để không vẽ")
    parser.add_argument("--baseline", metavar="KEY=VALUE[,...]",
                        help="Mốc so sánh, ví dụ algorithm=ijk, algorithm=blocked,simd=off hoặc "
                             "algorithm=ijk,n=2048,source=ijk_2048_raw.csv. Khóa: "
                             + ", ".join(SELECTOR_KEYS) + "; source là tên file CSV đầu vào")
    parser.add_argument("--compare", metavar="KEY=VALUE[,...]", action="append",
                        help="Phương án so với mốc, lặp lại để chọn nhiều nhóm, ví dụ --compare algorithm=ikj")
    parser.add_argument("--x-axis", choices=("size", "block"),
                        help="Trục ngang của biểu đồ khi dùng --baseline (mặc định size)")
    args = parser.parse_args()
    comparison = args.baseline is not None or args.compare is not None
    if comparison and (args.baseline is None or not args.compare):
        parser.error("--baseline and --compare must be used together")
    if args.x_axis and not comparison:
        parser.error("--x-axis only applies with --baseline and --compare")
    try:
        rows = read_rows(args.inputs)
        if comparison:
            baseline = parse_selector(args.baseline)
            compares = [parse_selector(text) for text in args.compare]
            check_sources([baseline, *compares], args.inputs)
            results, warnings, columns = compute_comparison(rows, baseline, compares)
        else:
            results, warnings = compute_scaling(rows)
            columns = OUTPUT_COLUMNS
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"scaling.py: {error}\n")
    if not results:
        parser.exit(1, "scaling.py: no parallel measurements found\n")
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if args.output.exists():
        parser.exit(1, f"scaling.py: output exists; choose a new name: {args.output}\n")
    sources = ", ".join(path.name for path in args.inputs)
    try:
        if args.plot_dir and comparison:
            figures = plot_comparison(results, args.plot_dir, sources, args.output.stem, args.x_axis or "size")
    except (OSError, ValueError) as error:
        parser.exit(1, f"scaling.py: {error}\n")
    write_csv(results, args.output, columns)
    print(f"{len(results)} {'comparison' if comparison else 'scaling'} rows -> {args.output}")
    if args.plot_dir:
        if not comparison:
            try:
                figures = plot(results, args.plot_dir, sources, args.output.stem)
                figures += plot_partitions(results, args.plot_dir, sources, args.output.stem)
            except (OSError, ValueError) as error:
                parser.exit(1, f"scaling.py: {error}\n")
        for path in figures:
            print(f"figure -> {path}")


def check_sources(selectors, inputs):
    names = [path.name for path in inputs]
    wanted = {selector["source"] for selector in selectors if "source" in selector}
    if not wanted:
        return
    if len(set(names)) != len(names):
        raise ValueError("source= needs input files with distinct names")
    unknown = sorted(wanted - set(names))
    if unknown:
        raise ValueError(f"source= names no input file: {', '.join(unknown)}; inputs: {', '.join(names)}")


if __name__ == "__main__":
    main()

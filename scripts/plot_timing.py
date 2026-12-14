"""Render per-configuration median timing and min/max error bars."""
import argparse
import csv
import math
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--metric', choices=['init_s', 'compute_s', 'io_s', 'total_s'], default='compute_s')
    args = parser.parse_args()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with args.input.open(newline='', encoding='utf-8-sig') as source:
        rows = list(csv.DictReader(source))
    if not rows:
        raise ValueError('No summary rows')
    rows.sort(key=lambda r: (r['problem'],r['algorithm'],int(r['m']),int(r['k']),int(r['n']),
                            int(r['block']),int(r['requested_threads']),int(r['actual_threads']),
                            r['simd'],r['seed'],r['build_id']))
    medians = [float(row[args.metric+'_median']) for row in rows]
    lows = [float(row[args.metric+'_min']) for row in rows]
    highs = [float(row[args.metric+'_max']) for row in rows]
    if any(not all(math.isfinite(v) for v in (low, med, high)) or not 0 <= low <= med <= high
           for low, med, high in zip(lows, medians, highs)):
        raise ValueError('Invalid summary time ranges')
    labels = [f"{r['problem']}/{r['algorithm']} " +
              (f"N={r['n']}" if r['problem']=='dot' else f"{r['m']}x{r['k']}x{r['n']}") +
              f" | B={r['block']} "
              f"P={r['requested_threads']}/{r['actual_threads']} SIMD={r['simd']} "
              f"seed={r['seed']} build={r['build_id']}" for r in rows]
    fig, ax = plt.subplots(figsize=(14, max(4, .33*len(rows))))
    ax.errorbar(medians, range(len(rows)),
                xerr=[[m-low for m, low in zip(medians, lows)],
                      [high-m for m, high in zip(medians, highs)]], fmt='o', capsize=3)
    ax.set_yticks(range(len(rows)), labels, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel(args.metric+' (seconds)')
    ax.set_title('Measured time: median and min–max')
    ax.grid(axis='x', alpha=.3)
    fig.tight_layout()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        raise FileExistsError(args.output)
    fig.savefig(args.output, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    main()

"""Plot median compute time with min/max error bars from real summary CSV."""
import argparse
import csv
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--output', type=Path, default=Path('results/dot_timing.png'))
    args = parser.parse_args()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with args.input.open(newline='', encoding='utf-8') as source:
        rows = list(csv.DictReader(source))
    if not rows:
        raise ValueError('No summary rows')
    fig, ax = plt.subplots(figsize=(9, 5))
    labels = sorted({(r['algorithm'], r['requested_threads'], r['actual_threads'], r['seed']) for r in rows})
    for algorithm, requested, actual, seed in labels:
        selected = sorted([r for r in rows if (r['algorithm'], r['requested_threads'],
                          r['actual_threads'], r['seed']) == (algorithm, requested, actual, seed)],
                          key=lambda r: int(r['n']))
        medians = [float(r['compute_s_median']) for r in selected]
        ax.errorbar([int(r['n']) for r in selected], medians,
                    yerr=[[m-float(r['compute_s_min']) for m,r in zip(medians,selected)],
                          [float(r['compute_s_max'])-m for m,r in zip(medians,selected)]],
                    marker='o', capsize=3,
                    label=f'{algorithm}: requested={requested}, actual={actual}, seed={seed}')
    ax.set(xscale='log', yscale='log', xlabel='Vector length N', ylabel='Compute time (s)',
           title='Dot product: median and min-max across repetitions')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=.3)
    fig.tight_layout()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    main()

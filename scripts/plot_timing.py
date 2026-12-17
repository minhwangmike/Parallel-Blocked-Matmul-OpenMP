import argparse
import csv
import math
import sys
from pathlib import Path


def stacked_data(rows):
    """Preserve component medians; their sum need not equal median(total)."""
    if not rows:
        raise ValueError('No summary rows')
    columns = ['init_s', 'compute_s', 'io_s', 'total_s']
    values = {key: [float(row[key+'_median']) for row in rows] for key in columns}
    if any(not math.isfinite(value) or value < 0 for items in values.values() for value in items):
        raise ValueError('Component medians must be finite and nonnegative')
    sums = [sum(parts) for parts in zip(*(values[key] for key in columns[:3]))]
    relative_gaps = [abs(parts-total)/total if total else (0.0 if parts == 0 else math.inf)
                     for parts, total in zip(sums, values['total_s'])]
    return values, sums, relative_gaps


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--metric', choices=['init_s', 'compute_s', 'io_s', 'total_s'], default='compute_s')
    parser.add_argument('--mode', choices=['timing', 'stacked'], default='timing',
                        help='stacked: median init + compute + I/O, with independent total markers')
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
    if args.mode == 'stacked':
        values, sums, gaps = stacked_data(rows)
        left = [0.0]*len(rows)
        for key, color, label in [('init_s','#4488cc','Initialization'),
                                   ('compute_s','#ee9933','Compute'), ('io_s','#44aa88','I/O')]:
            ax.barh(range(len(rows)), values[key], left=left, color=color, label=label)
            left = [a+b for a,b in zip(left, values[key])]
        ax.plot(values['total_s'],range(len(rows)), 'k|', markersize=10, label='Median total')
        ax.legend(loc='best')
        print(f'Max relative gap between component sum and total median: {max(gaps):.2%}')
        if any(gap > .05 for gap in gaps):
            print('Warning: component sum differs from total median by >5% for some configurations; '
                  'medians are not additive and total includes timing overhead.', file=sys.stderr)
        ax.set_xlabel('Time (seconds)')
        ax.set_title('Median initialization + compute + I/O; markers show median total')
    else:
        ax.errorbar(medians, range(len(rows)),
                    xerr=[[m-low for m, low in zip(medians, lows)],
                          [high-m for m, high in zip(medians, highs)]], fmt='o', capsize=3)
        ax.set_xlabel(args.metric+' (seconds)')
        ax.set_title('Measured time: median and min–max')
    ax.set_yticks(range(len(rows)), labels, fontsize=7)
    ax.invert_yaxis()
    ax.grid(axis='x', alpha=.3)
    fig.tight_layout()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        raise FileExistsError(args.output)
    fig.savefig(args.output, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    main()

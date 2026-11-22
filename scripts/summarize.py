"""Summarize repetitions without mixing seeds or actual OpenMP team sizes."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import statistics

KEYS = ['algorithm', 'n', 'seed', 'requested_threads', 'actual_threads']
TIMES = ['init_s', 'compute_s', 'io_s', 'total_s']


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--output', type=Path, default=Path('results/dot_summary.csv'))
    args = parser.parse_args()
    groups = defaultdict(list)
    with args.input.open(newline='', encoding='utf-8') as source:
        for row in csv.DictReader(source):
            if row['valid'] != '1':
                raise ValueError('Invalid measurement found')
            groups[tuple(row[k] for k in KEYS)].append(row)
    if not groups:
        raise ValueError('No measurements')
    result = []
    for key, rows in sorted(groups.items()):
        summary = dict(zip(KEYS, key))
        summary['samples'] = len(rows)
        for column in TIMES:
            values = [float(row[column]) for row in rows]
            summary.update({column + '_median': statistics.median(values),
                            column + '_min': min(values), column + '_max': max(values)})
        result.append(summary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    print(f'Saved {len(result)} groups to {args.output}')


if __name__ == '__main__':
    main()

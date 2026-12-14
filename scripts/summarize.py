"""Aggregate valid measured runs without mixing builds, shapes, blocks or SIMD."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import statistics
import sys

from bench_common import KEYS, TIMES, validate_row


def summarize(paths):
    groups = defaultdict(list)
    for path in paths:
        metadata = path.with_suffix('.environment.json')
        experiment = None
        if metadata.exists():
            import json
            experiment = json.loads(metadata.read_text(encoding='utf-8'))
            if experiment['status'] != 'complete':
                raise ValueError(f'Incomplete experiment: {path}')
        with path.open(newline='', encoding='utf-8-sig') as source:
            count = 0
            reader = csv.DictReader(source)
            if not set([k for k in KEYS if k != 'build_id'] + TIMES + ['repeat', 'valid', 'abs_error']).issubset(reader.fieldnames or []):
                raise ValueError('Missing configuration/provenance columns')
            if 'build_id' not in reader.fieldnames:
                print(f'Warning: {path} has no build_id; verify a common build before combining CSV files', file=sys.stderr)
            for row in reader:
                row.setdefault('build_id', 'unrecorded')
                validate_row(row)
                if experiment and row['build_id'] != experiment['build_id']:
                    raise ValueError('Build ID does not match environment metadata')
                groups[tuple(row[key] for key in KEYS)].append(row)
                count += 1
            if experiment and (count != experiment['measured_runs'] or
                               count != experiment.get('expected_runs', count)):
                raise ValueError(f'Missing measured rows: {path}')
    if not groups:
        raise ValueError('No measured samples')
    result = []
    for key, rows in sorted(groups.items()):
        repeats = [int(row['repeat']) for row in rows]
        if len(rows) < 5 or len(repeats) != len(set(repeats)):
            raise ValueError(f'Need at least five unique valid repetitions: {key}')
        item = dict(zip(KEYS, key))
        item['samples'] = len(rows)
        for column in TIMES:
            values = [float(row[column]) for row in rows]
            for suffix, value in [('median', statistics.median(values)), ('min', min(values)), ('max', max(values))]:
                item[column+'_'+suffix] = value
        result.append(item)
    return result


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('inputs', nargs='+', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    rows = summarize(args.inputs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f'Saved {len(rows)} configuration summaries')


if __name__ == '__main__':
    main()

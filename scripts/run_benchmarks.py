"""Run dot_bench processes; preserve every measured sample and environment."""
import argparse
import csv
import datetime
import io
import json
import os
from pathlib import Path
import platform
import random
import subprocess


def positive_int(value):
    return type(value) is int and value > 0


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--exe', required=True, type=Path)
    parser.add_argument('--config', type=Path, default=Path('configs/dot.json'))
    parser.add_argument('--output', type=Path, default=Path('results/dot_raw.csv'))
    parser.add_argument('--compiler', default='g++')
    parser.add_argument('--flags', default='-std=c++17 -O3 -fopenmp')
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding='utf-8'))
    if (not config.get('sizes') or not config.get('threads')
            or not all(positive_int(x) for x in config['sizes'] + config['threads'])
            or not positive_int(config.get('repeats')) or config['repeats'] < 5
            or type(config.get('warmups')) is not int or config['warmups'] < 0
            or type(config.get('seed')) is not int or not 0 <= config['seed'] < 2**64):
        parser.error('Invalid config: positive sizes/threads, repeats >= 5, warmups >= 0, uint64 seed')
    exe = str(args.exe.resolve(strict=True))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    environment_path = args.output.with_suffix('.environment.json')
    if args.output.exists() or environment_path.exists():
        parser.error('Output exists; choose a new --output to preserve measurements')

    def run(job):
        algorithm, n, threads = job
        process = subprocess.run([exe, algorithm, str(n), str(threads), str(config['seed'])],
                                 check=True, capture_output=True, text=True)
        rows = list(csv.DictReader(io.StringIO(process.stdout)))
        if len(rows) != 1 or rows[0]['valid'] != '1':
            raise RuntimeError('Missing or invalid benchmark result')
        row = rows[0]
        if (row['algorithm'], int(row['n']), int(row['requested_threads'])) != job:
            raise RuntimeError('Benchmark output does not match request')
        return row

    jobs = [(a, n, t) for n in config['sizes']
            for a, t in [('seq', 1)] + [('omp', t) for t in config['threads']]]
    for job in jobs:
        for _ in range(config['warmups']):
            run(job)
    samples = [(job, repeat) for repeat in range(1, config['repeats'] + 1) for job in jobs]
    random.Random(config['seed']).shuffle(samples)
    try:
        compiler = subprocess.run([args.compiler, '--version'], check=True, text=True,
                                  capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError):
        compiler = 'Unavailable; record compiler manually'
    environment = dict(timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       platform=platform.platform(), cpu=platform.processor(),
                       logical_cpus=os.cpu_count(), compiler=compiler, flags=args.flags,
                       executable=exe, config=config,
                       omp_environment={k: v for k, v in os.environ.items() if k.startswith('OMP_')},
                       note='CPU only. Add physical cores and installed RAM manually before reporting.')
    environment_path.write_text(json.dumps(environment, indent=2), encoding='utf-8')
    with args.output.open('x', newline='', encoding='utf-8') as output:
        writer = None
        for job, repeat in samples:
            row = run(job)
            row['repeat'] = repeat
            if writer is None:
                writer = csv.DictWriter(output, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            output.flush()
    print(f'Saved {len(samples)} real samples to {args.output}')


if __name__ == '__main__':
    main()

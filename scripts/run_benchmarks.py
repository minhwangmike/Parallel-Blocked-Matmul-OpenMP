import argparse
import csv
import datetime
import hashlib
import io
import itertools
import json
import math
import os
from pathlib import Path
import platform
import random
import subprocess

from bench_common import FIELDS, validate_row
from environment_info import collect_environment


def integers(value, name, minimum=1):
    values = value if isinstance(value, list) else [value]
    if not values or any(type(x) is not int or x < minimum for x in values):
        raise ValueError(f'{name} must contain integers >= {minimum}')
    return values


def jobs_from_config(config, study=None):
    spec = dict(config)
    if config.get('studies'):
        if study not in config['studies']:
            raise ValueError('Choose --study from: ' + ', '.join(config['studies']))
        spec.update(config['studies'][study])
    elif study:
        raise ValueError('This configuration has no studies')
    algorithms = spec.get('algorithms', [spec.get('algorithm')])
    # A study with one algorithm overrides the top-level list.
    if study and 'algorithm' in config['studies'][study]:
        algorithms = [spec['algorithm']]
    if not isinstance(algorithms, list) or not algorithms:
        raise ValueError('algorithms must be a nonempty list')
    algorithms = list(algorithms)
    if spec.get('baseline') is not None:
        if spec['baseline'] != 'blocked':
            raise ValueError('Matrix baseline must be blocked or null')
        if 'blocked' not in algorithms:
            algorithms.append('blocked')
    problem = spec.get('problem', 'matmul' if any(a in ('rows', 'tiles', 'blocked', 'ijk', 'ikj') for a in algorithms) else 'dot')
    allowed = ['seq', 'omp'] if problem == 'dot' else ['ijk', 'ikj', 'blocked', 'rows', 'tiles']
    if problem not in ('dot', 'matmul') or any(a not in allowed for a in algorithms):
        raise ValueError('Unknown problem or algorithm')
    seed = integers(spec.get('seed', 42), 'seed', 0)[0]
    if seed >= 2**64:
        raise ValueError('seed exceeds uint64')
    threads = integers(spec.get('threads', [1]), 'threads')
    sizes = spec.get('sizes', [])
    if not sizes:
        raise ValueError('sizes must not be empty')
    jobs = []
    for algorithm, size in itertools.product(algorithms, sizes):
        dims = integers(size, 'size', 0 if problem == 'dot' else 1)
        if problem == 'dot':
            if len(dims) != 1:
                raise ValueError('Vector size must be an integer')
            m, k, n = 0, 0, dims[0]
        else:
            if len(dims) not in (1, 3):
                raise ValueError('Matrix size must be N or [M,K,N]')
            m, k, n = dims * 3 if len(dims) == 1 else dims
        blocked = algorithm in ('blocked', 'rows', 'tiles')
        if study and 'blocked_block' in spec:
            blocks = [spec['blocked_block']] if blocked else [0]
        elif study and 'block' in config['studies'][study]:
            blocks = integers(spec['block'], 'block') if blocked else [0]
        else:
            blocks = integers(spec.get('blocks', [64]), 'blocks') if blocked else [0]
        simd = spec.get('simd', spec.get('simd_modes', ['default'])) if algorithm == 'blocked' else 'default'
        modes = simd if isinstance(simd, list) else [simd]
        if any(mode not in ('default', 'off', 'on') for mode in modes):
            raise ValueError('Unknown SIMD mode')
        for block, thread, mode in itertools.product(blocks, threads if algorithm in ('omp', 'rows', 'tiles') else [1], modes):
            jobs.append(dict(problem=problem, algorithm=algorithm, m=m, k=k, n=n, seed=seed,
                             block=block, requested_threads=thread, simd=mode))
    unique = {json.dumps(job, sort_keys=True): job for job in jobs}
    if not unique:
        raise ValueError('No benchmark configurations selected')
    return list(unique.values())


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def build_identity(provenance, mode):
    identity = dict(provenance, measurement_mode=mode) if mode == 'repeated' else dict(provenance)
    return hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:16]


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--exe', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--study')
    parser.add_argument('--compiler', default='g++')
    parser.add_argument('--build-flags', required=True, help='Exact flags used to build the executable')
    parser.add_argument('--timeout', type=float, default=3600)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--mode', choices=['process', 'repeated'], default='process',
                        help='repeated: vector only, one process per configuration with in-process warmups')
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding='utf-8-sig'))
    jobs = jobs_from_config(config, args.study)
    repeats = integers(config.get('repeats', 5), 'repeats')[0]
    warmups = integers(config.get('warmups', 1), 'warmups', 0)[0]
    if repeats < 5 or not 0 < args.timeout < float('inf'):
        parser.error('At least five repetitions and positive timeout required')
    if args.mode == 'repeated' and any(job['problem'] != 'dot' for job in jobs):
        parser.error('Repeated mode currently supports vectors only')
    if args.dry_run:
        print(json.dumps(dict(configurations=len(jobs), measured_runs=len(jobs)*repeats,
                              warmup_runs=len(jobs)*warmups, jobs=jobs), indent=2))
        return
    exe = args.exe.resolve(strict=True)
    metadata_path = args.output.with_suffix('.environment.json')
    if args.output.exists() or metadata_path.exists():
        parser.error('Output exists; use a new filename to preserve measurements')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        compiler = subprocess.run([args.compiler, '--version'], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        parser.error('Cannot record compiler version; pass --compiler pointing to the actual compiler')
    environment = collect_environment(args.compiler, exe)
    provenance = dict(binary_sha256=file_hash(exe), compiler=compiler, build_flags=args.build_flags,
                      openmp_runtime=environment['openmp'],
                      omp_environment={k: v for k, v in os.environ.items() if k.startswith('OMP_')})
    build_id = build_identity(provenance, args.mode)
    metadata = dict(provenance, build_id=build_id, executable=str(exe), config=config, study=args.study,
                    platform=platform.platform(), cpu=platform.processor(), logical_cpus=os.cpu_count(),
                    timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    expected_runs=len(jobs)*repeats,
                    measurement_mode=args.mode,
                    status='running', measured_runs=0,
                    environment=environment,
                    note='Verify declared compiler/build flags. Unavailable fields include reasons; '
                         'fill them before official measurements. Power is sampled before warmups. '
                         + ('Repeated mode: init_s=0, total_s is per-call after setup/warmup; '
                            'setup_s is recorded once per configuration and repeated as a label, '
                            'not a per-sample allocation cost.' if args.mode == 'repeated' else
                            'Process mode: init_s includes input allocation/generation per process.'))

    def save_metadata():
        metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding='utf-8')

    def run(job, repeat, batch=False):
        command = [str(exe), '--algorithm', job['algorithm'], '--n', str(job['n']),
                   '--seed', str(job['seed']), '--threads', str(job['requested_threads']), '--repeat', str(repeat)]
        if job['problem'] == 'matmul':
            for option in ['m', 'k', 'block', 'simd']:
                command.extend(['--'+option, str(job[option])])
        if batch:
            command.extend(['--mode','repeated','--samples',str(repeats),'--warmups',str(warmups)])
        process = subprocess.run(command, capture_output=True, text=True, timeout=args.timeout, check=True)
        reader = csv.DictReader(io.StringIO(process.stdout))
        rows = list(reader)
        expected_fields = FIELDS+['measurement_mode','setup_s'] if batch else FIELDS
        if reader.fieldnames != expected_fields or len(rows) != (repeats if batch else 1):
            raise ValueError('Unexpected sample count or CSV header')
        for index,row in enumerate(rows):
            validate_row(row)
            if any(row[key] != str(value) for key, value in job.items()) or row['repeat'] != str(repeat+index):
                raise ValueError('Sample configuration does not match requested job')
            if batch:
                if row['measurement_mode'] != 'repeated' or not math.isfinite(float(row['setup_s'])) or float(row['setup_s'])<0:
                    raise ValueError('Invalid repeated sample metadata')
        return [dict(row, build_id=build_id) for row in rows]

    save_metadata()
    try:
        with args.output.open('x', newline='', encoding='utf-8') as output:
            extra_fields = ['measurement_mode','setup_s'] if args.mode == 'repeated' else []
            writer = csv.DictWriter(output, fieldnames=FIELDS+extra_fields+['build_id'])
            writer.writeheader()
            if args.mode == 'process':
                for job in jobs:
                    for _ in range(warmups):
                        run(job, 1)
            samples = ([(job,1) for job in jobs] if args.mode == 'repeated' else
                       [(job, repeat) for repeat in range(1, repeats+1) for job in jobs])
            random.Random(config.get('seed', 42)).shuffle(samples)
            for job, repeat in samples:
                batch_rows=run(job, repeat, batch=args.mode == 'repeated')
                writer.writerows(batch_rows)
                output.flush()
                metadata['measured_runs'] += len(batch_rows)
        metadata['status'] = 'complete'
    except (Exception, KeyboardInterrupt) as error:
        metadata['status'] = 'incomplete'
        metadata['error'] = str(error)
        raise
    finally:
        save_metadata()
    print(f"Saved {metadata['measured_runs']} measured samples ({len(jobs)} configurations)")


if __name__ == '__main__':
    main()

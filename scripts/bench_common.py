"""Shared CSV contract and validation for measurement tools."""
import math

FIELDS = ('problem,algorithm,m,k,n,seed,block,requested_threads,actual_threads,'
          'simd,repeat,init_s,compute_s,io_s,total_s,abs_error,valid').split(',')
KEYS = ['build_id', 'problem', 'algorithm', 'm', 'k', 'n', 'seed', 'block',
        'requested_threads', 'actual_threads', 'simd']
TIMES = ['init_s', 'compute_s', 'io_s', 'total_s']


def validate_row(row):
    if row.get('valid') != '1' or None in row:
        raise ValueError('Invalid result or malformed CSV')
    for key in ['m', 'k', 'n', 'seed', 'block', 'requested_threads', 'actual_threads', 'repeat']:
        text = row[key]
        if not text.isascii() or not text.isdigit():
            raise ValueError(f'Invalid integer: {key}')
    if not 1 <= int(row['actual_threads']) <= int(row['requested_threads']) or int(row['repeat']) < 1:
        raise ValueError('Invalid team size or repetition ID')
    for key in TIMES + ['abs_error']:
        value = float(row[key])
        if not math.isfinite(value) or value < 0:
            raise ValueError(f'Invalid numeric value: {key}')
    if float(row['total_s']) + 1e-9 < float(row['init_s']) + float(row['compute_s']) + float(row['io_s']):
        raise ValueError('Inconsistent time scopes')

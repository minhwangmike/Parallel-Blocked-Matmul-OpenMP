"""Check configuration expansion and statistical isolation without timed assertions."""
import csv
import json
from pathlib import Path
import statistics
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from bench_common import FIELDS
from run_benchmarks import jobs_from_config
from summarize import summarize


class BenchmarkToolsTest(unittest.TestCase):
    def test_vector_jobs(self):
        config = json.loads((ROOT/'configs/dot.json').read_text())
        jobs = jobs_from_config(config)
        self.assertEqual(len(jobs), 12)
        self.assertEqual({j['n'] for j in jobs}, {65536, 1048576, 16777216})
        self.assertTrue(all(j['requested_threads'] == 1 for j in jobs if j['algorithm'] == 'seq'))

    def test_matrix_studies(self):
        config = json.loads((ROOT/'configs/matmul_seq.json').read_text())
        expected = {'loop_order': 9, 'block_sweep': 12, 'simd_pair': 6, 'omp_baseline': 6}
        for study, count in expected.items():
            jobs = jobs_from_config(config, study)
            self.assertEqual(len(jobs), count, study)
        with self.assertRaises(ValueError):
            jobs_from_config(config)
        pairs = jobs_from_config(config, 'simd_pair')
        self.assertEqual({j['simd'] for j in pairs}, {'off', 'on'})

    def test_rectangular_matrix(self):
        jobs = jobs_from_config(dict(problem='matmul', algorithms=['rows', 'tiles'],
                                    sizes=[[5,7,9]], blocks=[4], threads=[1,2]))
        self.assertEqual(len(jobs), 4)
        self.assertEqual((jobs[0]['m'],jobs[0]['k'],jobs[0]['n']), (5,7,9))

    def test_statistics_and_rejections(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'raw.csv'
            base = dict(problem='matmul', algorithm='blocked', m='5', k='7', n='9',
                        seed='42', block='4', requested_threads='1', actual_threads='1',
                        simd='off', init_s='0', compute_s='1', io_s='0', total_s='10',
                        abs_error='0', valid='1', build_id='build-a')
            def write(rows):
                with path.open('w', newline='') as output:
                    writer = csv.DictWriter(output, fieldnames=FIELDS+['build_id'])
                    writer.writeheader()
                    writer.writerows(rows)
            rows = [dict(base, repeat=str(i), compute_s=str(value))
                    for i, value in enumerate([5,1,4,2,3],1)]
            write(rows)
            result = summarize([path])[0]
            self.assertEqual(result['compute_s_median'], statistics.median([5,1,4,2,3]))
            self.assertEqual(result['compute_s_min'], 1)
            self.assertEqual(result['compute_s_max'], 5)
            for key in ['simd', 'build_id', 'block', 'm', 'k', 'requested_threads']:
                other = dict(rows[-1])
                other[key] = {'simd':'on','build_id':'build-b','block':'8', 'm':'6',
                              'k':'8','requested_threads':'2'}[key]
                write(rows[:-1]+[other])
                with self.assertRaises(ValueError, msg=key):
                    summarize([path])  # Separate configurations must not be pooled to reach five.
            for bad in [dict(rows[-1], repeat='1'), dict(rows[-1], valid='0'),
                        dict(rows[-1], compute_s='nan')]:
                write(rows[:-1]+[bad])
                with self.assertRaises(ValueError):
                    summarize([path])
            write(rows)
            path.with_suffix('.environment.json').write_text(json.dumps(
                dict(status='complete', build_id='build-a', measured_runs=6, expected_runs=6)))
            with self.assertRaises(ValueError):
                summarize([path])
            path.with_suffix('.environment.json').write_text('{"status":"incomplete"}')
            with self.assertRaises(ValueError):
                summarize([path])


if __name__ == '__main__':
    unittest.main()

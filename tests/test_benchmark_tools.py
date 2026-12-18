"""Check configuration expansion and statistical isolation without timed assertions."""
import csv
import json
from pathlib import Path
import statistics
import sys
import tempfile
import unittest
import struct
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from bench_common import FIELDS
from run_benchmarks import build_identity, jobs_from_config
from summarize import summarize
from environment_info import core_classes, collect_environment, openmp_info
from plot_timing import stacked_data


class BenchmarkToolsTest(unittest.TestCase):
    def test_build_identity_matches_recorded_runs(self):
        keys = ('binary_sha256', 'compiler', 'build_flags', 'openmp_runtime', 'omp_environment')
        cases = [('dot/dot_raw', 'process'), ('matmul_omp/matmul_omp_raw', 'process'),
                 ('matmul_seq/loop_order_raw', 'process'), ('matmul_seq/ijk_2048_raw', 'process'),
                 ('dot_recheck/control_repeated_raw', 'repeated'),
                 ('dot_recheck/optimized_repeated_raw', 'repeated')]
        for name, mode in cases:
            with self.subTest(name=name):
                path = ROOT / 'results' / f'{name}.environment.json'
                metadata = json.loads(path.read_text(encoding='utf-8'))
                provenance = {key: metadata[key] for key in keys}
                self.assertEqual(build_identity(provenance, mode), metadata['build_id'])

    def test_build_identity_separates_repeated_mode(self):
        provenance = dict(binary_sha256='a', compiler='g++', build_flags='-O3', openmp_runtime={}, omp_environment={})
        self.assertNotEqual(build_identity(provenance, 'process'), build_identity(provenance, 'repeated'))
        self.assertEqual(build_identity(provenance, 'process'), build_identity(dict(provenance), 'process'))

    def test_stacked_components(self):
        row = dict(init_s_median='2',compute_s_median='3',io_s_median='1',total_s_median='6')
        values, sums, gaps = stacked_data([row])
        self.assertEqual(sums,[6])
        self.assertEqual(gaps,[0])
        # Component medians must not be rescaled to force an additive total.
        row['total_s_median']='8'
        values, sums, gaps = stacked_data([row])
        self.assertEqual(sums,[6])
        self.assertEqual(gaps,[.25])
        self.assertEqual(values['compute_s'],[3])
        zero = {key:'0' for key in row}
        self.assertEqual(stacked_data([zero])[2],[0])
        for value in ['nan','inf','-1']:
            with self.assertRaises(ValueError):
                stacked_data([dict(row,io_s_median=value)])
        with self.assertRaises(ValueError):
            stacked_data([])

    def test_plot_cli_modes(self):
        import subprocess
        with tempfile.TemporaryDirectory() as directory:
            for mode in ['timing','stacked']:
                target=Path(directory)/(mode+'.png')
                subprocess.run([sys.executable,str(ROOT/'scripts/plot_timing.py'),
                                str(ROOT/'results/verification/dot_summary.csv'),
                                '--output',str(target),'--mode',mode],check=True,capture_output=True)
                self.assertEqual(target.read_bytes()[:8],b'\x89PNG\r\n\x1a\n')

    def test_physical_core_classes(self):
        def core(efficiency):
            return struct.pack('<II',0,32)+bytes([1,efficiency])+bytes(22)
        self.assertEqual(core_classes(core(1)*2+core(0)*8),{0:8,1:2})
        self.assertEqual(core_classes(core(0)*4),{0:4})
        for data in [b'', b'abc', struct.pack('<II',0,0), struct.pack('<II',0,100)]:
            with self.assertRaises(ValueError):
                core_classes(data)

    def test_environment_failures_are_explicit(self):
        with mock.patch('environment_info.os.name','nt'), \
             mock.patch('environment_info.windows_hardware',side_effect=OSError('access denied')), \
             mock.patch('environment_info.windows_power',return_value={'ac_connected':False}), \
             mock.patch('environment_info.openmp_info',side_effect=ValueError('compiler unavailable')):
            info=collect_environment('g++',ROOT/'build'/'unused.exe')
        self.assertIn('access denied',info['hardware']['unavailable'])
        self.assertFalse(info['power']['ac_connected'])
        self.assertIn('compiler unavailable',info['openmp']['unavailable'])

    def test_runtime_probe_metadata_and_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            dll=root/'libgomp-1.dll'
            dll.write_bytes(b'test runtime')
            with mock.patch('environment_info.subprocess.run') as run, \
                 mock.patch('environment_info.powershell',return_value='{"FileVersion":null,"ProductVersion":null}'):
                run.side_effect=[mock.Mock(),mock.Mock(stdout='201511\n'+str(dll)+'\n')]
                info=openmp_info('g++',root/'benchmark.exe')
            self.assertEqual(info['compiler_openmp_macro'],201511)
            self.assertEqual(info['libgomp']['path'],str(dll))
            self.assertEqual(len(info['libgomp']['sha256']),64)
            self.assertIn('version_note',info['libgomp'])
            self.assertEqual(list(root.iterdir()),[dll])

    def test_vector_jobs(self):
        config = json.loads((ROOT/'configs/dot.json').read_text())
        jobs = jobs_from_config(config)
        self.assertEqual(len(jobs), 18)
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

    def test_parallel_baseline(self):
        config = json.loads((ROOT/'configs/matmul_omp.json').read_text())
        jobs = jobs_from_config(config)
        baselines = [j for j in jobs if j['algorithm'] == 'blocked']
        self.assertEqual(len(baselines), len(config['sizes'])*len(config['blocks']))
        self.assertTrue(all(j['requested_threads']==1 and j['simd']=='default' for j in baselines))
        grid = len(config['sizes'])*len(config['blocks'])
        self.assertEqual(len(jobs), grid + len(config['algorithms'])*grid*len(config['threads']))

    def test_shared_csv_without_build_id(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'raw.csv'
            with path.open('w', newline='') as output:
                writer = csv.DictWriter(output, fieldnames=FIELDS)
                writer.writeheader()
                for i in range(1,6):
                    writer.writerow(dict(problem='dot',algorithm='seq',m=0,k=0,n=17,seed=42,
                                         block=0,requested_threads=1,actual_threads=1,simd='default',
                                         repeat=i,init_s=0,compute_s=1,io_s=0,total_s=1,abs_error=0,valid=1))
            self.assertEqual(summarize([path])[0]['build_id'],'unrecorded')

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

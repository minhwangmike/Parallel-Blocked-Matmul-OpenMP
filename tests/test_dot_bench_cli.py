import csv
import io
import math
import os
from pathlib import Path
import subprocess
import sys
import unittest

if __name__ == '__main__' and len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
    EXE = Path(sys.argv.pop(1)).resolve()
elif os.environ.get('DOT_BENCH_EXE'):
    EXE = Path(os.environ['DOT_BENCH_EXE']).resolve()
else:
    EXE = None


@unittest.skipIf(EXE is None, 'Set DOT_BENCH_EXE or pass the dot_bench path')
class DotBenchCliTest(unittest.TestCase):
    def test_protocols(self):
        for algorithm, threads in [('seq',1),('omp',1),('omp',4)]:
            for n in [0,17,100003]:
                for mode in ['single','repeated']:
                    command=[str(EXE),'--algorithm',algorithm,'--threads',str(threads),'--n',str(n)]
                    if mode=='repeated':
                        command+=['--mode',mode,'--warmups','2','--samples','5','--repeat','7']
                    process=subprocess.run(command,capture_output=True,text=True,check=True)
                    rows=list(csv.DictReader(io.StringIO(process.stdout)))
                    self.assertEqual(len(rows),5 if mode=='repeated' else 1)
                    for index,row in enumerate(rows):
                        self.assertEqual(row['valid'],'1')
                        self.assertTrue(1<=int(row['actual_threads'])<=threads)
                        for key in ['init_s','compute_s','io_s','total_s']:
                            self.assertTrue(math.isfinite(float(row[key])) and float(row[key])>=0)
                        self.assertGreaterEqual(float(row['total_s'])+1e-9,
                                                float(row['init_s'])+float(row['compute_s']))
                        if mode=='repeated':
                            self.assertEqual(int(row['repeat']),7+index)
                            self.assertEqual(row['measurement_mode'],'repeated')
                            self.assertEqual(float(row['init_s']),0)
                            self.assertGreaterEqual(float(row['setup_s']),0)
                        else:
                            self.assertNotIn('measurement_mode',row)

    def test_invalid_batch_options(self):
        for options in [['--samples','5'],['--warmups','1'],['--mode','bad'],
                        ['--mode','repeated','--samples','0'],
                        ['--mode','repeated','--samples','1000001'],
                        ['--mode','repeated','--warmups','-1'],
                        ['--mode','repeated','--samples','5','--repeat','18446744073709551615']]:
            result=subprocess.run([str(EXE)]+options,capture_output=True,text=True)
            self.assertEqual(result.returncode,1)
            self.assertEqual(result.stdout,'')
            self.assertTrue(result.stderr)


if __name__=='__main__':
    unittest.main()

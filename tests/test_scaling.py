import csv
import statistics
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import scaling

FIELDS = ["problem", "algorithm", "m", "k", "n", "seed", "block", "requested_threads", "actual_threads", "simd",
          "repeat", "init_s", "compute_s", "io_s", "total_s", "abs_error", "valid", "build_id"]


def measurement(algorithm, size, compute, repeat, block=0, simd="default", threads=1, actual=None, problem="matmul",
                build="b1", seed=42):
    m, k, n = (0, 0, size) if problem == "dot" else (size, size, size)
    return {"problem": problem, "algorithm": algorithm, "m": m, "k": k, "n": n, "seed": seed, "block": block,
            "requested_threads": threads, "actual_threads": threads if actual is None else actual, "simd": simd,
            "repeat": repeat, "init_s": 0.5, "compute_s": compute, "io_s": 0, "total_s": compute + 1.0,
            "abs_error": 0, "valid": 1, "build_id": build}


def series(algorithm, size, times, **options):
    return [measurement(algorithm, size, value, repeat, **options) for repeat, value in enumerate(times, 1)]


def write_raw(path, rows):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def selector(text):
    return scaling.parse_selector(text)


class ScalingTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.dir = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def raw(self, name, rows):
        return write_raw(self.dir / name, rows)

    def compare(self, paths, baseline, *compares):
        rows = scaling.read_rows([Path(p) for p in paths])
        return scaling.compute_comparison(rows, selector(baseline), [selector(text) for text in compares])

    def run_cli(self, *arguments):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "scaling.py"), *map(str, arguments)],
                              capture_output=True, text=True, encoding="utf-8")

    def test_default_mode_reproduces_committed_m09_output(self):
        source = ROOT / "results" / "m09" / "matmul_omp_small_raw.csv"
        expected = ROOT / "results" / "m09" / "matmul_omp_small_scaling.csv"
        results, warnings = scaling.compute_scaling(scaling.read_rows([source]))
        output = self.dir / "scaling.csv"
        scaling.write_csv(results, output)
        self.assertEqual(warnings, [])
        self.assertEqual(output.read_bytes(), expected.read_bytes())

    def test_default_mode_known_values(self):
        path = self.raw("omp.csv", series("blocked", 64, [10.0] * 5, block=32)
                        + series("rows", 64, [10.0] * 5, block=32)
                        + series("rows", 64, [5.0] * 5, block=32, threads=2)
                        + series("rows", 64, [4.0] * 5, block=32, threads=4))
        results, warnings = scaling.compute_scaling(scaling.read_rows([path]))
        by_threads = {r["actual_threads"]: r for r in results}
        self.assertEqual(warnings, [])
        self.assertAlmostEqual(by_threads[2]["speedup_compute"], 2.0)
        self.assertAlmostEqual(by_threads[4]["efficiency_compute"], 0.625)
        self.assertAlmostEqual(by_threads[4]["speedup_total"], 11.0 / 5.0)
        self.assertAlmostEqual(by_threads[4]["speedup_vs_1thread_compute"], 2.5)

    def test_comparison_uses_medians_and_omits_efficiency_for_one_thread(self):
        path = self.raw("loop.csv", series("ijk", 256, [8, 9, 10, 11, 100])
                        + series("ikj", 256, [4, 5, 5, 6, 7])
                        + series("blocked", 256, [2, 2.5, 2.5, 3, 9], block=64))
        results, warnings, columns = self.compare([path], "algorithm=ijk", "algorithm=ikj", "algorithm=blocked")
        speedups = {r["algorithm"]: r for r in results}
        self.assertEqual(warnings, [])
        self.assertEqual(columns, scaling.COMPARISON_COLUMNS)
        self.assertAlmostEqual(speedups["ikj"]["speedup_compute"], 2.0)
        self.assertAlmostEqual(speedups["blocked"]["speedup_compute"], 4.0)
        self.assertAlmostEqual(speedups["blocked"]["speedup_total"], 11.0 / 3.5)
        self.assertEqual((speedups["blocked"]["baseline_algorithm"], speedups["blocked"]["block"]), ("ijk", 64))

    def test_comparison_matches_independent_medians_on_verification_data(self):
        source = ROOT / "results" / "verification" / "matrix_raw.csv"
        with source.open(newline="", encoding="utf-8") as handle:
            raw = list(csv.DictReader(handle))
        results, _, _ = self.compare([source], "algorithm=ijk", "algorithm=ikj")
        self.assertEqual(len(results), 3)
        for result in results:
            def median(algorithm, metric):
                return statistics.median(float(r[metric]) for r in raw
                                         if r["algorithm"] == algorithm and r["m"] == result["m"])
            for metric in ("compute_s", "total_s"):
                self.assertEqual(result[f"speedup_{metric[:-2]}"], median("ijk", metric) / median("ikj", metric))

    def test_simd_pair(self):
        path = self.raw("simd.csv", series("blocked", 512, [6.0] * 5, block=64, simd="off")
                        + series("blocked", 512, [3.0] * 5, block=64, simd="on"))
        results, _, _ = self.compare([path], "algorithm=blocked,simd=off", "simd=on")
        self.assertEqual(len(results), 1)
        self.assertAlmostEqual(results[0]["speedup_compute"], 2.0)
        self.assertEqual(results[0]["baseline_simd"], "off")

    def test_block_sweep_across_files_needs_source(self):
        loop = self.raw("loop.csv", series("ijk", 256, [16.0] * 5)
                        + series("blocked", 256, [9.0] * 5, block=64))
        sweep = self.raw("sweep.csv", [row for block, value in ((16, 8.0), (32, 4.0), (64, 2.0), (128, 4.0))
                                       for row in series("blocked", 256, [value] * 5, block=block)])
        with self.assertRaisesRegex(ValueError, "source="):
            self.compare([loop, sweep], "algorithm=ijk", "algorithm=blocked")
        results, _, _ = self.compare([loop, sweep], "algorithm=ijk", "algorithm=blocked,source=sweep.csv")
        self.assertEqual({r["block"]: r["speedup_compute"] for r in results}, {16: 2.0, 32: 4.0, 64: 8.0, 128: 4.0})

    def test_efficiency_columns_when_compared_variant_is_parallel(self):
        path = self.raw("mixed.csv", series("blocked", 128, [8.0] * 5, block=32)
                        + series("tiles", 128, [2.0] * 5, block=32, threads=4))
        results, _, columns = self.compare([path], "algorithm=blocked", "algorithm=tiles")
        self.assertEqual(columns, scaling.COMPARISON_COLUMNS + scaling.EFFICIENCY_COLUMNS)
        self.assertAlmostEqual(results[0]["efficiency_compute"], 1.0)

    def test_comparison_rejections(self):
        path = self.raw("bad.csv", series("ijk", 64, [2.0] * 5) + series("ijk", 128, [2.0] * 5)
                        + series("ikj", 64, [1.0] * 5) + series("ikj", 256, [1.0] * 5)
                        + series("blocked", 64, [1.0] * 5, block=16) + series("blocked", 64, [1.0] * 5, block=32)
                        + series("rows", 64, [1.0] * 5, block=16, threads=2))
        cases = {
            "several variants": ("algorithm=blocked", "algorithm=ikj"),
            "both --baseline and --compare": ("algorithm=ijk", "problem=matmul"),
            "missing baseline": ("algorithm=ijk", "algorithm=ikj"),
            "one thread": ("algorithm=rows", "algorithm=ikj"),
            "no measurement matches --baseline": ("algorithm=seq", "algorithm=ikj"),
            "no measurement matches --compare": ("algorithm=ijk", "algorithm=tiles"),
        }
        for message, (baseline, compare) in cases.items():
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                self.compare([path], baseline, compare)

    def test_selector_parsing(self):
        self.assertEqual(selector(" algorithm = blocked , block=064 "), {"algorithm": "blocked", "block": "64"})
        for text, message in (("algorithm", "key=value"), ("speed=1", "unknown selector key"),
                              ("block=x", "integer"), ("algorithm=ijk,algorithm=ikj", "repeated"),
                              ("algorithm=", "key=value")):
            with self.subTest(text), self.assertRaisesRegex(ValueError, message):
                selector(text)

    def test_warns_about_short_series(self):
        path = self.raw("short.csv", series("ijk", 64, [2.0] * 3) + series("ikj", 64, [1.0] * 5))
        _, warnings, _ = self.compare([path], "algorithm=ijk", "algorithm=ikj")
        self.assertEqual(len(warnings), 1)
        self.assertIn("only 3 baseline runs", warnings[0])

    def test_plot_by_size_and_by_block(self):
        rows = [row for size in (256, 1024) for row in series("ijk", size, [16.0] * 5)]
        rows += [row for size in (256, 1024) for block in (16, 64)
                 for row in series("blocked", size, [block / 8] * 5, block=block)]
        path = self.raw("sweep.csv", rows)
        results, _, _ = self.compare([path], "algorithm=ijk", "algorithm=blocked")
        by_size = scaling.plot_comparison(results, self.dir / "fig", "sweep.csv", "out", "size")
        by_block = scaling.plot_comparison(results, self.dir / "fig", "sweep.csv", "out", "block")
        self.assertEqual([p.name for p in by_size + by_block],
                         ["out_matmul_speedup_by_size.png", "out_matmul_speedup_by_block.png"])
        self.assertTrue(all(p.stat().st_size > 0 for p in by_size + by_block))
        with self.assertRaises(FileExistsError):
            scaling.plot_comparison(results, self.dir / "fig", "sweep.csv", "out", "size")

    def test_plot_rejections(self):
        rows = series("ijk", 64, [4.0] * 5) + series("ikj", 64, [2.0] * 5)
        rows += [row for block in range(1, 8) for row in series("blocked", 64, [1.0] * 5, block=block)]
        results, _, _ = self.compare([self.raw("many.csv", rows)], "algorithm=ijk", "algorithm=ikj")
        with self.assertRaisesRegex(ValueError, "block > 0"):
            scaling.plot_comparison(results, self.dir / "fig", "many.csv", "out", "block")
        results, _, _ = self.compare([self.dir / "many.csv"], "algorithm=ijk", "algorithm=blocked")
        with self.assertRaisesRegex(ValueError, "Too many series"):
            scaling.plot_comparison(results, self.dir / "fig", "many.csv", "out", "size")
        self.assertFalse((self.dir / "fig").exists())

    def test_cli(self):
        path = self.raw("loop.csv", series("ijk", 64, [4.0] * 5) + series("ikj", 64, [2.0] * 5))
        output = self.dir / "speedup.csv"
        done = self.run_cli(path, "--baseline", "algorithm=ijk", "--compare", "algorithm=ikj",
                            "--output", output, "--plot-dir", self.dir / "fig")
        self.assertEqual(done.returncode, 0, done.stderr)
        with output.open(newline="", encoding="utf-8") as handle:
            written = list(csv.DictReader(handle))
        self.assertEqual(written[0]["speedup_compute"], "2")
        self.assertNotIn("efficiency_compute", written[0])
        self.assertTrue((self.dir / "fig" / "speedup_matmul_speedup_by_size.png").exists())
        failures = {
            "exists": [path, "--baseline", "algorithm=ijk", "--compare", "algorithm=ikj", "--output", output],
            "together": [path, "--baseline", "algorithm=ijk", "--output", self.dir / "a.csv"],
            "--x-axis only": [path, "--x-axis", "block", "--output", self.dir / "b.csv"],
            "names no input": [path, "--baseline", "algorithm=ijk", "--compare", "algorithm=ikj,source=x.csv",
                               "--output", self.dir / "c.csv"],
        }
        for message, arguments in failures.items():
            with self.subTest(message):
                done = self.run_cli(*arguments)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn(message, done.stderr)
        self.assertFalse((self.dir / "a.csv").exists() or (self.dir / "c.csv").exists())


if __name__ == "__main__":
    unittest.main()

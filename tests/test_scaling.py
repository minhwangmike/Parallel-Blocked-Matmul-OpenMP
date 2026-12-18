import csv
import statistics
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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

    def test_default_mode_reproduces_committed_matmul_omp_output(self):
        source = ROOT / "results" / "matmul_omp" / "matmul_omp_raw.csv"
        expected = ROOT / "results" / "matmul_omp" / "matmul_omp_scaling.csv"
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

    def test_comparison_matches_independent_medians_on_loop_order_data(self):
        source = ROOT / "results" / "matmul_seq" / "loop_order_raw.csv"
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

    def test_size_selector_uses_a_rerun_as_baseline_for_one_size(self):
        loop = self.raw("loop.csv", [row for size, ijk, blocked in ((256, 8.0, 1.0), (2048, 90.0, 2.0))
                                     for row in series("ijk", size, [ijk] * 5)
                                     + series("blocked", size, [blocked] * 5, block=64)])
        rerun = self.raw("rerun.csv", series("ijk", 2048, [100.0] * 5))
        with self.assertRaisesRegex(ValueError, "missing baseline for: problem=matmul, m=256"):
            self.compare([loop, rerun], "algorithm=ijk,source=rerun.csv", "algorithm=blocked")
        results, _, _ = self.compare([loop, rerun], "algorithm=ijk,n=2048,source=rerun.csv",
                                     "algorithm=blocked,n=2048")
        self.assertEqual([(r["m"], r["speedup_compute"]) for r in results], [("2048", 50.0)])
        results, _, _ = self.compare([loop, rerun], "algorithm=ijk,source=loop.csv", "algorithm=blocked")
        self.assertEqual([(r["m"], r["speedup_compute"]) for r in results], [("256", 8.0), ("2048", 45.0)])
        results, _, _ = self.compare([loop], "algorithm=ijk,m=256,k=256", "algorithm=blocked,n=256")
        self.assertEqual([r["m"] for r in results], ["256"])

    def test_size_selector_reads_each_dimension(self):
        def shaped(algorithm, m, k, n, value, **options):
            return [dict(row, m=m, k=k, n=n) for row in series(algorithm, 0, [value] * 5, **options)]
        shapes = ((64, 32, 16, 8.0), (16, 64, 32, 4.0), (32, 16, 64, 2.0))
        path = self.raw("shapes.csv", [row for m, k, n, value in shapes
                                       for row in shaped("ijk", m, k, n, 16.0) + shaped("ikj", m, k, n, value)])
        for key, value, expected in (("m", 64, (64, 32, 16)), ("k", 64, (16, 64, 32)), ("n", 64, (32, 16, 64))):
            with self.subTest(key):
                results, _, _ = self.compare([path], f"algorithm=ijk,{key}={value}", f"algorithm=ikj,{key}={value}")
                self.assertEqual([(int(r["m"]), int(r["k"]), int(r["n"])) for r in results], [expected])

    def test_size_selector_on_sequential_rerun_data(self):
        folder = ROOT / "results" / "matmul_seq"
        loop, rerun = folder / "loop_order_raw.csv", folder / "ijk_2048_raw.csv"
        if not rerun.exists():
            self.skipTest("results/matmul_seq/ijk_2048_raw.csv not present")

        def median(path, algorithm):
            with path.open(newline="", encoding="utf-8") as handle:
                return statistics.median(float(r["compute_s"]) for r in csv.DictReader(handle)
                                         if r["algorithm"] == algorithm and r["n"] == "2048")
        results, warnings, _ = self.compare([loop, rerun], "algorithm=ijk,n=2048,source=ijk_2048_raw.csv",
                                            "algorithm=blocked,n=2048,source=loop_order_raw.csv")
        self.assertEqual(warnings, [])
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["speedup_compute"], median(rerun, "ijk") / median(loop, "blocked"))

    def test_selector_parsing(self):
        self.assertEqual(selector(" algorithm = blocked , block=064 "), {"algorithm": "blocked", "block": "64"})
        self.assertEqual(selector("m=1024,k=0512,n=2048"), {"m": "1024", "k": "512", "n": "2048"})
        for text, message in (("algorithm", "key=value"), ("speed=1", "unknown selector key"),
                              ("block=x", "integer"), ("n=2k", "integer"),
                              ("algorithm=ijk,algorithm=ikj", "repeated"),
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

    def partition_rows(self, build="b1"):
        rows = []
        for size, base in ((64, 8.0), (256, 16.0)):
            for block in (16, 32):
                rows += series("blocked", size, [base] * 5, block=block, build=build)
                for algorithm, factor in (("rows", 1.0), ("tiles", 2.0)):
                    for threads in (1, 2, 4):
                        rows += series(algorithm, size, [base * factor / threads] * 5, block=block,
                                       threads=threads, build=build)
        return rows

    def test_partition_panels_hold_scaling_values(self):
        path = self.raw("omp.csv", self.partition_rows() + series("seq", 1024, [4.0] * 5, problem="dot")
                        + series("omp", 1024, [2.0] * 5, problem="dot", threads=2))
        results, _ = scaling.compute_scaling(scaling.read_rows([path]))
        panels = scaling.partition_panels(results)
        self.assertEqual(list(panels), ["matmul"])
        panel = panels["matmul"]
        self.assertEqual((panel["algorithms"], panel["blocks"], panel["build"]), (["rows", "tiles"], [16, 32], "b1"))
        self.assertEqual(list(panel["sizes"]), [(64, 64, 64), (256, 256, 256)])
        expected = {(r["algorithm"], scaling.size_of(r), int(r["block"]), r["actual_threads"]):
                    (r["speedup_compute"], r["efficiency_compute"]) for r in results if r["problem"] == "matmul"}
        drawn = {(algorithm, size, block, threads): (speedup, efficiency)
                 for size, series_map in panel["sizes"].items()
                 for (algorithm, block), points in series_map.items()
                 for threads, speedup, efficiency in points}
        self.assertEqual(drawn, expected)
        self.assertEqual(panel["sizes"][(64, 64, 64)][("tiles", 32)], [(1, 0.5, 0.5), (2, 1.0, 0.5), (4, 2.0, 0.5)])

    def test_partition_plot_and_rejections(self):
        results, _ = scaling.compute_scaling(scaling.read_rows([self.raw("omp.csv", self.partition_rows())]))
        figures = scaling.plot_partitions(results, self.dir / "fig", "omp.csv", "out")
        self.assertEqual([p.name for p in figures], ["out_matmul_partitions.png"])
        self.assertGreater(figures[0].stat().st_size, 0)
        with self.assertRaises(FileExistsError):
            scaling.plot_partitions(results, self.dir / "fig", "omp.csv", "out")
        only_rows = [r for r in results if r["algorithm"] == "rows"]
        self.assertEqual(scaling.plot_partitions(only_rows, self.dir / "none", "omp.csv", "out"), [])
        mixed, _ = scaling.compute_scaling(scaling.read_rows([
            self.raw("b1.csv", self.partition_rows("b1")), self.raw("b2.csv", self.partition_rows("b2"))]))
        with self.assertRaisesRegex(ValueError, "one build"):
            scaling.plot_partitions(mixed, self.dir / "mixed", "b1.csv, b2.csv", "out")
        many = [dict(r, block=block) for r in results for block in range(1, 6)]
        with self.assertRaisesRegex(ValueError, "Too many blocks"):
            scaling.plot_partitions(many, self.dir / "many", "omp.csv", "out")
        self.assertFalse(any((self.dir / name).exists() for name in ("none", "mixed", "many")))

    def test_partition_plot_axes_show_every_point(self):
        results, _ = scaling.compute_scaling(scaling.read_rows([self.raw("omp.csv", self.partition_rows())]))
        for result in results:
            if result["m"] == "256" and result["algorithm"] == "rows" and result["actual_threads"] == 2:
                result.update(speedup_compute=3.4, efficiency_compute=1.7)
        captured = []
        with mock.patch("matplotlib.pyplot.close", side_effect=captured.append):
            scaling.plot_partitions(results, self.dir / "fig", "omp.csv", "out")
        (figure,) = captured
        layout = sorted(figure.axes, key=lambda ax: (-round(ax.get_position().y0, 3), ax.get_position().x0))
        speed_axes, eff_axes = layout[:2], layout[2:]
        for column, size in enumerate(("64", "256")):
            items = [r for r in results if r["m"] == size]
            self.assertEqual(speed_axes[column].get_title(loc="left"), f"size={size}")
            self.assertEqual(speed_axes[column].get_ylim()[0], 0)
            self.assertGreaterEqual(speed_axes[column].get_ylim()[1], max(r["speedup_compute"] for r in items))
            self.assertEqual(eff_axes[column].get_ylim()[0], 0)
            self.assertGreaterEqual(eff_axes[column].get_ylim()[1], 1.7)
            self.assertEqual(len([line for line in speed_axes[column].get_lines() if line.get_marker() == "o"]), 4)

    def test_cli_default_mode_draws_partition_figure(self):
        path = self.raw("omp.csv", self.partition_rows())
        done = self.run_cli(path, "--output", self.dir / "s.csv", "--plot-dir", self.dir / "fig")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(sorted(p.name for p in (self.dir / "fig").iterdir()),
                         ["s_matmul_partitions.png", "s_matmul_rows.png", "s_matmul_tiles.png"])
        done = self.run_cli(path, "--output", self.dir / "t.csv", "--plot-dir", self.dir / "fig")
        self.assertEqual(done.returncode, 0, done.stderr)
        (self.dir / "fig" / "u_matmul_partitions.png").write_bytes(b"")
        done = self.run_cli(path, "--output", self.dir / "u.csv", "--plot-dir", self.dir / "fig")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("Figure exists", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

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

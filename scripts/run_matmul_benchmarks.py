import argparse
import csv
import io
import itertools
import json
import random
import subprocess
from pathlib import Path


def load_config(path):
    config = json.loads(path.read_text(encoding="utf-8"))
    if sorted(config["algorithms"]) != ["rows", "tiles"]:
        raise ValueError("Expected both rows and tiles")
    if config.get("baseline", "blocked") not in ("blocked", None):
        raise ValueError("Baseline must be blocked or null")
    for key in ("sizes", "blocks", "threads"):
        values = config[key]
        if not values or any(type(x) is not int or x < 1 for x in values) or len(set(values)) != len(values):
            raise ValueError(f"Expected distinct positive integers for {key}")
    for key, minimum in (("seed", 0), ("warmups", 1), ("repeats", 5)):
        if type(config[key]) is not int or config[key] < minimum:
            raise ValueError(f"Invalid {key}")
    if config["seed"] >= 2**64:
        raise ValueError("Seed exceeds uint64 range")
    return config


def run_sample(exe, job, seed, repeat):
    size, block, threads, algorithm = job
    fields = dict(algorithm=algorithm, m=size, k=size, n=size, block=block,
                  threads=threads, seed=seed, repeat=repeat)
    command = [str(exe)]
    for key, value in fields.items():
        command.extend([f"--{key}", str(value)])
    process = subprocess.run(command, capture_output=True, text=True)
    if process.returncode:
        raise RuntimeError(f"{command}: {process.stderr or process.stdout or process.returncode}")
    rows = list(csv.DictReader(io.StringIO(process.stdout)))
    if len(rows) != 1:
        raise ValueError(f"Expected one CSV row for {job}")
    row = rows[0]
    fields["requested_threads"] = fields.pop("threads")
    fields.update(problem="matmul", valid=1, simd="default")
    if any(row.get(key) != str(value) for key, value in fields.items()):
        raise ValueError(f"CSV does not match request: {row}")
    if int(row["actual_threads"]) != threads:
        raise ValueError(f"Requested {threads} threads, got {row['actual_threads']}; check OpenMP limits")
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exe", required=True, type=Path)
    parser.add_argument("--config", type=Path, default=Path("configs/matmul_omp.json"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    cfg = load_config(args.config)
    exe = args.exe.resolve(strict=True)
    jobs = list(itertools.product(cfg["sizes"], cfg["blocks"], cfg["threads"], cfg["algorithms"]))
    if cfg.get("baseline", "blocked"):
        jobs += [(size, block, 1, cfg.get("baseline", "blocked"))
                 for size, block in itertools.product(cfg["sizes"], cfg["blocks"])]
    samples = list(itertools.product(jobs, range(1, cfg["repeats"] + 1)))
    print(f"{len(jobs)} configurations, {len(jobs) * cfg['warmups']} warmups, {len(samples)} measured runs")
    if args.dry_run:
        return
    if args.output.exists():
        parser.error(f"Output already exists: {args.output}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    for job in jobs:
        for _ in range(cfg["warmups"]):
            run_sample(exe, job, cfg["seed"], 1)
    random.Random(cfg["seed"]).shuffle(samples)
    rows = [run_sample(exe, job, cfg["seed"], repeat) for job, repeat in samples]
    with args.output.open("x", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

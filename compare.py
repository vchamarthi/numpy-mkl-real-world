"""Runs every job on stock and Intel NumPy, taking turns, and writes a table to results/.

    python compare.py                    everything, 10 rounds, all cores
    python compare.py --cores 1          the same on a single core
    python compare.py --rounds 2         a quick look

Needs only Python's standard library. Every run is a fresh process. The setups take turns within
each round, in a shuffled order, so a slow spell on the machine hits all of them.
"""
import argparse
import json
import os
import platform
import random
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOBS = {"solar_farm": "Solar farm wear", "bike_trips": "Bike trip regression",
        "webb_image": "Webb telescope images", "trip_groups": "Trip grouping (control)"}
PATCHES = "jobs/with_intel_patches.py"
# setup: (label, environment, runs through this first, extra arguments)
SETUPS = {"stock": ("Stock NumPy", "stock", [], []),
          "intel": ("Intel NumPy", "intel", [PATCHES], []),
          "mkl_only": ("MKL without Intel's patches", "intel", [], []),
          "numba": ("Stock NumPy + pvlib's numba option", "stock", [], ["--numba"])}


def find_python(env):
    conda = os.environ.get("CONDA_EXE") or shutil.which("conda") or shutil.which("mamba") or os.environ.get("MAMBA_EXE")
    if conda:
        for path in json.loads(subprocess.check_output([conda, "env", "list", "--json"]))["envs"]:
            if Path(path).name == env:
                return str(Path(path) / "bin" / "python")
    sys.exit(f"Can't find the conda environment {env}. Create it first, or pass its Python with --{env[6:]}-python.")


def run(python, setup, job, cores):
    _, _, before, extra = SETUPS[setup]
    env = {**os.environ, "PYTHONWARNINGS": "ignore"}
    pin = None
    if cores:
        env.update({v: str(cores) for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS")})
        use = sorted(os.sched_getaffinity(0))[:cores]
        pin = lambda: os.sched_setaffinity(0, use)
    start = time.perf_counter()
    done = subprocess.run([python, *before, f"jobs/{job}.py", *extra], cwd=HERE, env=env, preexec_fn=pin,
                          capture_output=True, text=True)
    wall = time.perf_counter() - start
    if done.returncode:
        sys.exit(f"{job} failed on {setup}:\n{done.stderr[-2000:]}")
    line = next(x for x in done.stdout.splitlines() if x.startswith("RESULT "))
    return {"job": job, "setup": setup, "whole_run": wall, **json.loads(line[7:])}


def machine(cores):
    cpu = next((x.split(":")[1].strip() for x in open("/proc/cpuinfo") if x.startswith("model name")), platform.processor())
    return {"cpu": cpu, "cores_used": cores or len(os.sched_getaffinity(0)), "system": platform.platform(),
            "load_at_start": round(os.getloadavg()[0], 2), "date": time.strftime("%Y-%m-%d")}


def same(a, b):
    return all(abs(a[k] - b[k]) <= 1e-6 * max(abs(a[k]), abs(b[k])) for k in a)


def table(info, runs):
    lines = [f"{info['cpu']}, {info['cores_used']} core{'s' if info['cores_used'] > 1 else ''}, {info['date']}. Seconds: middle run, with the fastest and slowest in brackets.", "",
             "| Job | Setup | Whole run | Analysis only | Whole run vs stock | Same answer |", "| --- | --- | --- | --- | --- | --- |"]
    show = lambda v: f"{statistics.median(v):.2f} ({min(v):.2f} to {max(v):.2f})"
    for job, title in JOBS.items():
        by = {s: [r for r in runs if r["job"] == job and r["setup"] == s] for s in SETUPS}
        if not by["stock"]:
            continue
        base = statistics.median(r["whole_run"] for r in by["stock"])
        for setup, rows in by.items():
            if rows:
                whole = [r["whole_run"] for r in rows]
                ok = all(same(r["answer"], by["stock"][0]["answer"]) for r in rows)
                lines.append(f"| {title} | {SETUPS[setup][0]} | {show(whole)} | {show([r['seconds']['analysis'] for r in rows])} "
                             f"| {base / statistics.median(whole):.2f}x | {'yes' if ok else 'NO'} |")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rounds", type=int, default=10)
    p.add_argument("--cores", type=int, help="use only this many cores")
    p.add_argument("--jobs", nargs="+", default=list(JOBS), choices=list(JOBS))
    p.add_argument("--name", help="name for the result files")
    p.add_argument("--stock-python")
    p.add_argument("--intel-python")
    a = p.parse_args()
    if not sys.platform.startswith("linux"):
        sys.exit("This script needs Linux. On Windows, use WSL.")
    if not (HERE / "data").exists():
        sys.exit("No data yet. Run: python download_data.py")
    pythons = {"stock": a.stock_python or find_python("numpy-stock"), "intel": a.intel_python or find_python("numpy-intel")}
    info, runs = machine(a.cores), []
    if info["load_at_start"] > 0.5:
        print(f"warning: the machine is already busy (load {info['load_at_start']}), so timings may be off")
    order = [(j, s) for j in a.jobs for s in SETUPS if s != "numba" or j == "solar_farm"]
    for job, setup in order:                                   # one untimed pass, to load files into memory
        run(pythons[SETUPS[setup][1]], setup, job, a.cores)
    name = a.name or f"my-{info['cores_used']}-core"
    (HERE / "results").mkdir(exist_ok=True)
    for n in range(1, a.rounds + 1):
        random.Random(n).shuffle(order)
        for job, setup in order:
            runs.append({"round": n, **run(pythons[SETUPS[setup][1]], setup, job, a.cores)})
        print(f"round {n} of {a.rounds} done", flush=True)
        (HERE / "results" / f"{name}.json").write_text(json.dumps({"machine": info, "runs": runs}, indent=1) + "\n")
    text = table(info, runs)
    (HERE / "results" / f"{name}.md").write_text(text)
    print("\n" + text)


if __name__ == "__main__":
    main()

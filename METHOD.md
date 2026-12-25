# How it was measured

## Setup

- Both environments have the same versions of Python, NumPy, SciPy and every tool, all from conda-forge except RdTools,
  which is on PyPI. The Intel one swaps the math library from OpenBLAS to MKL and adds Intel's NumPy patches (`mkl_fft`,
  `mkl_random`, `mkl_umath`). [`environments/exact/`](environments/exact) lists every conda package used.
- The job files are the same for both. [A small launcher](jobs/with_intel_patches.py) turns the patches on.
- Every run is a new process. The setups take turns in shuffled order, so a slow spell on the machine hits all of them.
- Times are for the whole run, from starting Python to the answer, including reading files. The result tables also show the
  analysis alone. They give the middle run, the fastest and the slowest. Every single timing is in `results/*.json`.
- Every run's answer is checked against stock NumPy's. All matched to at least six digits.

`python compare.py` repeats the full study in 25 to 30 minutes. Add `--cores 1` for the single-core version. It needs
Linux, about 4 GB of disk and 8 GB of memory.

## Where the gains come from

- **Solar farm.** Finding the sun's position at every 5-minute step takes a great many sines and cosines. The gain comes from
  `mkl_umath`. MKL alone changed nothing.
- **Bike trips.** statsmodels solves the regression with a singular value decomposition of a tall table, which MKL does
  faster without any patch.
- **Webb images.** The blur uses large Fourier transforms. The gain comes from `mkl_fft`.
- **Trip grouping.** The time goes to matrix multiplication, where OpenBLAS and MKL are about equal. This job is the control.

## Limits

- I picked the first three jobs because earlier tests suggested they would gain, and the fourth because it should not. This
  is not a random sample of NumPy programs.
- It is one shared cloud machine, and its timings wobble. Two short reruns later that day gave 1.8x (solar),
  1.7x and 1.8x (bikes), 1.5x and 1.3x (Webb) and 0.95x (control). AMD processors, laptops and large servers were not
  tested.
- On a single core the speedups were 1.4x (solar), 1.9x (bikes), 1.2x (Webb) and 0.94x (control).
- `mkl_random` makes the old `np.random` functions give different numbers for the same seed. The study has it on, but no job
  uses random numbers. The README leaves it out.
- The solar job uses RdTools' `csi` clear-sky filter, because the default needs data without gaps.

## Data

The data is downloaded from its publishers and is not stored here.

- **Solar farm:** system 2107 in the PV Data Acquisition (PVDAQ) data set, CC BY 4.0,
  [doi.org/10.25984/1846021](https://doi.org/10.25984/1846021).
- **Webb images:** NASA, ESA, CSA, STScI, Webb Early Release Observations,
  [doi.org/10.17909/67ft-nb86](https://doi.org/10.17909/67ft-nb86), Pontoppidan et al. 2022. Sharpness values from
  [Dicken et al. 2024](https://www.aanda.org/articles/aa/full_html/2024/09/aa49451-24/aa49451-24.html).
- **Bike trips:** Jersey City, July to September 2025, from [the publisher's data page](https://ride.citibikenyc.com/system-data).
  Its terms allow published analysis for non-commercial purposes only. The publisher has no part in this study.

## Advice followed

Gernot Heiser's [Systems Benchmarking Crimes](https://gernot-heiser.org/benchmarking-crimes.html), Gabriel Scherer's
[How to benchmark](https://gallium.inria.fr/~scherer/drafts/how-to-benchmark-2026.html), the
[pyperf documentation](https://pyperf.readthedocs.io/en/latest/run_benchmark.html),
[ClickBench](https://github.com/ClickHouse/ClickBench/) and [Ibis-bench](https://ibis-project.org/posts/ibis-bench/).

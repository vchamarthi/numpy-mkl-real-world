# Does Intel's NumPy speed up real work?

NumPy hands its heavy math to a library underneath. By default on conda-forge and PyPI that library is OpenBLAS.
Intel offers its own, MKL, plus three small packages that patch more of NumPy to use it. Intel publishes speedups for
single operations. I wanted to know what is left of them in a whole job, start to finish, on real data.

**Yes for some jobs, no for others.** On a 4-core cloud machine, a seven-year solar farm analysis dropped from 32 to 15
seconds, a regression on 316,000 bike trips from 4.9 to 3.1, and matching two Webb telescope images from 1.3 to
0.9. A fourth job, chosen because it should not gain, came out 4% slower.

![Time for each job on stock and Intel NumPy](results/chart.svg)

Whole run on 4 cores, middle of 10 runs, with the fastest and slowest in brackets:

| Job | Stock NumPy | Intel NumPy | Speedup |
| --- | --- | --- | --- |
| Solar farm wear | 32.1 s (28.4 to 42.2) | 15.5 s (14.8 to 16.4) | **2.1x** |
| Bike trip regression | 4.9 s (4.4 to 5.5) | 3.1 s (2.9 to 3.5) | **1.6x** |
| Webb telescope images | 1.27 s (1.23 to 1.31) | 0.90 s (0.85 to 0.96) | **1.4x** |
| Trip grouping (control) | 2.42 s (2.30 to 2.79) | 2.52 s (2.44 to 2.83) | 0.96x |

On a single core (middle of 5 runs) the speedups were 1.4x, 1.9x, 1.2x and 0.94x.

Full tables, with MKL alone and pvlib's own fast option: [4 cores](results/4-core.md), [1 core](results/1-core.md).

"Whole run" is everything from starting Python to the answer, including reading the files. The full tables also show the
analysis without startup and file reading, where the speedups are larger. All setups gave the same answers, to at least six digits.

## The jobs

| Job | Question | Data | Tool |
| --- | --- | --- | --- |
| [Solar farm wear](jobs/solar_farm.py) | How much output does a solar farm lose each year? | Seven years of sensor and meter readings from an 893 kW farm in Arbuckle, California | RdTools, pvlib |
| [Bike trip regression](jobs/bike_trips.py) | What makes a bike-share trip take longer? | 316,107 trips starting in Jersey City, July to September 2025 | statsmodels |
| [Webb telescope images](jobs/webb_image.py) | How do two images look at the same sharpness, so their colours can be compared? | Two infrared images of the galaxy group Stephan's Quintet | Astropy |
| [Trip grouping (control)](jobs/trip_groups.py) | Which kinds of trip are there? | The same bike trips | scikit-learn |

The tools are the published versions, unmodified. I picked the first three because earlier tests suggested they would
gain, and the fourth because it should not. So this is not a random sample of NumPy programs. Many would look like the
fourth.

## Run it yourself

You need Linux on an Intel or AMD processor, git, conda (or mamba), about 4 GB of disk, and 8 GB of memory.

```bash
git clone https://github.com/vchamarthi/numpy-mkl-real-world
cd numpy-mkl-real-world
conda env create -f environments/stock.yml
conda env create -f environments/intel.yml
python download_data.py
python compare.py
```

The last step takes 25 to 30 minutes and writes the table to `results/`. For a quick look, use
`python compare.py --rounds 2`. For one core, add `--cores 1`. Close other programs first.

To run a single job by hand:

```bash
conda run -n numpy-stock python jobs/solar_farm.py
conda run -n numpy-intel python jobs/with_intel_patches.py jobs/solar_farm.py
```

## How the comparison works

- Both environments have the same versions of Python, NumPy, SciPy and every tool. The Intel one swaps the math library
  and adds Intel's patches (`mkl_fft`, `mkl_random`, `mkl_umath`).
- The job files are the same for both. [A small launcher](jobs/with_intel_patches.py) turns the patches on.
- The exact packages used are listed in `environments/stock.lock.txt` and `environments/intel.lock.txt`.
- Every run is a new process. The setups take turns in shuffled order, so a slow spell on the machine hits all of them.
- The tables show the middle run with the fastest and slowest. Every single timing is in [`results/`](results).
- Every run's answer is checked against stock NumPy's.

## Where the time goes

- **Solar farm.** Working out where the sun was at every 5-minute step takes millions of sines and cosines. The gain comes
  from `mkl_umath`. MKL on its own does little here.
- **Bike trips.** statsmodels solves the regression with a singular value decomposition of a tall table. MKL does that
  faster on its own, with no patches.
- **Webb images.** The blur is done with large Fourier transforms. The gain comes from `mkl_fft`.
- **Trip grouping.** The time goes to matrix multiplication, where OpenBLAS and MKL are about equal.

## Before you switch

- **Check for a faster option in your tool first.** pvlib has one, built on Numba. On stock NumPy it took the
  solar job from 32 to 18 seconds, most of the way to Intel's 15. On one core it helped less: 28 seconds, against Intel's 22.
- **Installing MKL alone is often not enough.** Two of the three gains need the patches, and the patches have to be
  turned on.
- **`mkl_random` changes random numbers.** The same seed gives different numbers from the old `np.random` functions. If
  you need to reproduce earlier results, leave that patch out. No job here uses random numbers.
- **Measure your own job.** Short scripts, matrix multiplication and many small Fourier transforms gain little or nothing.

## Use it in your own work

```bash
conda install -c conda-forge "libblas=*=*mkl" mkl_fft mkl_random mkl_umath
```

Then at the top of your script:

```python
import mkl_fft, mkl_umath
mkl_fft.patch_numpy_fft()
mkl_umath.patch_numpy_umath()
```

## Limits

- One machine: a shared cloud virtual machine with 4 cores of an Intel Xeon. Timings on shared machines wobble, which is
  why the ranges are shown. Not tested on AMD processors, laptops or large servers.
- One run of each job uses one process. If your program already keeps every core busy, look at the one-core table.
- The solar job uses RdTools' `csi` clear-sky filter, because the default one needs data without gaps.

## Who wrote this

I contribute code to `mkl_fft`, `mkl_random` and `mkl_umath`, the packages tested here, so I am not a neutral party. That
is why the control job, the competing option and every raw timing are included. Results from other machines are welcome,
especially ones that disagree.

## Data and credits

The data is downloaded from its publishers and is not stored in this repository.

- Solar farm: system 2107 in the PV Data Acquisition (PVDAQ) data set, CC BY 4.0,
  [doi.org/10.25984/1846021](https://doi.org/10.25984/1846021).
- Webb images: NASA, ESA, CSA, STScI, Webb Early Release Observations,
  [doi.org/10.17909/67ft-nb86](https://doi.org/10.17909/67ft-nb86) and Pontoppidan et al. 2022. Image sharpness values:
  [Dicken et al. 2024](https://www.aanda.org/articles/aa/full_html/2024/09/aa49451-24/aa49451-24.html).
- Bike trips: [the publisher's system data page](https://ride.citibikenyc.com/system-data). Its terms allow published
  analysis for non-commercial purposes only. This study is not endorsed by or connected with the publisher.

The method follows advice from Gernot Heiser's [Systems Benchmarking Crimes](https://gernot-heiser.org/benchmarking-crimes.html),
Gabriel Scherer's [How to benchmark](https://gallium.inria.fr/~scherer/drafts/how-to-benchmark-2026.html), and the
[pyperf documentation](https://pyperf.readthedocs.io/en/latest/run_benchmark.html). The layout owes a lot to
[ClickBench](https://github.com/ClickHouse/ClickBench/) and [Ibis-bench](https://ibis-project.org/posts/ibis-bench/).

Code: MIT licence.

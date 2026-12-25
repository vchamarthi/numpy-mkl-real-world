# Does Intel's NumPy speed up real work?

I timed four real jobs from start to finish, on real public data, with the usual NumPy and with Intel's. Three got
1.4 to 2.1 times faster. One didn't. The answers stayed the same.

![Time for each job on stock and Intel NumPy](results/chart.svg)

## Will it help you?

| Your time goes to | Speedup here | Example job |
| --- | --- | --- |
| `sin`, `cos`, `exp` or `log` on big arrays | **2.1x** | [Seven years of solar farm data](jobs/solar_farm.py) (RdTools, pvlib) |
| Least squares or SVD on tall tables | **1.6x** | [Regression on 316,000 bike trips](jobs/bike_trips.py) (statsmodels) |
| Large Fourier transforms | **1.4x** | [Two Webb telescope images](jobs/webb_image.py) (Astropy) |
| Matrix multiplication | none | [Sorting the bike trips into groups](jobs/trip_groups.py) (scikit-learn) |

Check your tool for its own fast mode first. pvlib has one, and it gets the solar job to 1.8x without Intel.

## Try it

With conda, on Linux with an Intel or AMD processor:

```bash
conda install -c conda-forge "libblas=*=*mkl" mkl_fft mkl_umath
```

At the top of your script:

```python
import mkl_fft, mkl_umath
mkl_fft.patch_numpy_fft()
mkl_umath.patch_numpy_umath()
```

Don't skip the Python part. Without it, only the bike trip job got faster.

## Check my numbers

```bash
git clone https://github.com/vchamarthi/numpy-mkl-real-world
cd numpy-mkl-real-world
conda env create -f environments/stock.yml
conda env create -f environments/intel.yml
python download_data.py
python compare.py --rounds 2
```

This takes about 10 minutes and writes your table to `results/`. The study used 10 rounds, on one shared 4-core cloud
machine with an Intel Xeon. Results from other machines are welcome in the issues, especially if they disagree.

More: [full results](results/4-core.md), [on a single core](results/1-core.md), and
[how it was measured, limits and data credits](METHOD.md).

**Disclosure:** I contribute code to `mkl_fft`, `mkl_random` and `mkl_umath`, the Intel packages tested here.

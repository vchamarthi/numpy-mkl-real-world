"""Runs a job with Intel's NumPy patches on. The job file itself is not changed.

    python jobs/with_intel_patches.py jobs/solar_farm.py
"""
import runpy
import sys
import mkl_fft
import mkl_random
import mkl_umath

mkl_fft.patch_numpy_fft()
mkl_random.patch_numpy_random()
mkl_umath.patch_numpy_umath()
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")

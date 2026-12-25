Intel(R) Xeon(R) Processor @ 2.30GHz, 4 cores, 2026-12-25. Seconds: middle run, with the fastest and slowest in brackets.

| Job | Setup | Whole run | Analysis only | Whole run vs stock | Same answer |
| --- | --- | --- | --- | --- | --- |
| Solar farm wear | Stock NumPy | 32.06 (28.38 to 42.18) | 29.88 (26.37 to 39.93) | 1.00x | yes |
| Solar farm wear | Intel NumPy | 15.47 (14.80 to 16.36) | 13.41 (12.76 to 14.11) | 2.07x | yes |
| Solar farm wear | MKL without Intel's patches | 31.97 (28.06 to 39.07) | 29.88 (26.07 to 36.92) | 1.00x | yes |
| Solar farm wear | Stock NumPy + pvlib's numba option | 17.86 (16.54 to 21.37) | 15.62 (14.43 to 18.91) | 1.80x | yes |
| Bike trip regression | Stock NumPy | 4.90 (4.41 to 5.46) | 3.24 (2.92 to 3.80) | 1.00x | yes |
| Bike trip regression | Intel NumPy | 3.05 (2.93 to 3.52) | 1.50 (1.45 to 1.80) | 1.61x | yes |
| Bike trip regression | MKL without Intel's patches | 3.15 (2.98 to 3.34) | 1.56 (1.50 to 1.71) | 1.55x | yes |
| Webb telescope images | Stock NumPy | 1.27 (1.23 to 1.31) | 0.80 (0.77 to 0.83) | 1.00x | yes |
| Webb telescope images | Intel NumPy | 0.90 (0.85 to 0.96) | 0.40 (0.38 to 0.42) | 1.41x | yes |
| Webb telescope images | MKL without Intel's patches | 1.31 (1.24 to 1.32) | 0.82 (0.79 to 0.86) | 0.97x | yes |
| Trip grouping (control) | Stock NumPy | 2.42 (2.30 to 2.79) | 0.97 (0.91 to 1.25) | 1.00x | yes |
| Trip grouping (control) | Intel NumPy | 2.52 (2.44 to 2.83) | 1.07 (1.03 to 1.29) | 0.96x | yes |
| Trip grouping (control) | MKL without Intel's patches | 2.46 (2.39 to 2.96) | 0.99 (0.92 to 1.34) | 0.99x | yes |

Intel(R) Xeon(R) Processor @ 2.30GHz, 1 core, 2026-12-25. Seconds: middle run, with the fastest and slowest in brackets.

| Job | Setup | Whole run | Analysis only | Whole run vs stock | Same answer |
| --- | --- | --- | --- | --- | --- |
| Solar farm wear | Stock NumPy | 30.93 (29.22 to 33.37) | 28.86 (27.13 to 31.08) | 1.00x | yes |
| Solar farm wear | Intel NumPy | 21.90 (21.86 to 27.83) | 19.79 (19.56 to 25.49) | 1.41x | yes |
| Solar farm wear | MKL without Intel's patches | 30.62 (29.82 to 35.86) | 28.52 (27.72 to 33.81) | 1.01x | yes |
| Solar farm wear | Stock NumPy + pvlib's numba option | 27.99 (26.13 to 33.20) | 25.74 (23.98 to 30.64) | 1.11x | yes |
| Bike trip regression | Stock NumPy | 9.37 (9.26 to 9.91) | 7.84 (7.75 to 8.24) | 1.00x | yes |
| Bike trip regression | Intel NumPy | 4.95 (4.84 to 6.05) | 3.40 (3.34 to 4.32) | 1.89x | yes |
| Bike trip regression | MKL without Intel's patches | 4.90 (4.84 to 5.36) | 3.38 (3.33 to 3.67) | 1.91x | yes |
| Webb telescope images | Stock NumPy | 1.30 (1.24 to 1.56) | 0.83 (0.78 to 1.00) | 1.00x | yes |
| Webb telescope images | Intel NumPy | 1.11 (1.10 to 1.15) | 0.62 (0.62 to 0.63) | 1.17x | yes |
| Webb telescope images | MKL without Intel's patches | 1.31 (1.28 to 1.31) | 0.83 (0.81 to 0.84) | 0.99x | yes |
| Trip grouping (control) | Stock NumPy | 2.58 (2.52 to 3.05) | 1.09 (1.06 to 1.47) | 1.00x | yes |
| Trip grouping (control) | Intel NumPy | 2.74 (2.66 to 3.01) | 1.29 (1.27 to 1.53) | 0.94x | yes |
| Trip grouping (control) | MKL without Intel's patches | 2.57 (2.57 to 2.62) | 1.14 (1.10 to 1.15) | 1.00x | yes |

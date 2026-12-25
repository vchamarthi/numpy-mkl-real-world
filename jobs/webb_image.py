"""Matching the sharpness of two Webb telescope images.

Webb's images are sharper at some wavelengths than others. Before comparing colours, astronomers blur
the sharper images to match. This does that for two mid-infrared images of the galaxy group
Stephan's Quintet, using Astropy.
"""
import warnings
import numpy as np
from astropy.convolution import Gaussian2DKernel, convolve_fft
from astropy.io import fits
from common import DATA, report, step

warnings.filterwarnings("ignore", module="astropy")
# Width of a point of light in arcseconds, measured in flight (Dicken et al. 2024, table 2)
SHARPNESS, TARGET = {"f770w": 0.269, "f1000w": 0.328}, 0.488   # target: the F1500W filter

images = {}
with step("read files"):
    for name in SHARPNESS:
        with fits.open(DATA / f"jw02732-o002_t001_miri_{name}_i2d.fits") as f:
            image = f["SCI"].data.astype(float)
            image[f["WHT"].data == 0] = np.nan                  # no exposure here
            images[name] = image, f["SCI"].header["PIXAR_A2"] ** 0.5

answer = {}
with step("analysis"):
    for name, (image, pixel) in images.items():
        sigma = (TARGET ** 2 - SHARPNESS[name] ** 2) ** 0.5 / 2.3548 / pixel
        smooth = convolve_fft(image, Gaussian2DKernel(sigma), preserve_nan=True)
        answer[f"{name}, brightest pixel after matching"] = float(np.nanmax(smooth))
report(answer)

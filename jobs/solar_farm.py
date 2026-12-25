"""How fast is a real solar farm wearing out?

Seven years of 5-minute sunlight readings and 15-minute meter readings from an 893 kW farm in
Arbuckle, California, analysed with RdTools, an open source tool built for this question. RdTools
and pvlib are used as published.
"""
import sys
import pandas as pd
import pvlib
from rdtools import TrendAnalysis
from common import DATA, report, step

# From the data set's own metadata file
SITE = pvlib.location.Location(38.996306, -122.134111, altitude=10)
TILT, AZIMUTH, DC_WATTS = 25, 180, 893_000


def read(name):
    parts = [pd.read_csv(DATA / f"2107_{name}{year}.csv", index_col=0, parse_dates=True) for year in ("", "_2024")]
    table = pd.concat(parts).sort_index()
    table = table[~table.index.duplicated()]
    table.index = table.index.tz_localize("PST8PDT", ambiguous="NaT", nonexistent="NaT")
    return table[table.index.notna()]


with step("read files"):
    sunlight = read("irradiance_data").iloc[:, 0]
    power = read("meter_15m_data").iloc[:, 0] * 1000           # kW to W
    weather = read("environment_data")
    air = (weather["ambient_temperature_o_149575"] - 32) / 1.8  # °F to °C
    wind = weather["wind_speed_o_149576"] * 0.44704             # mph to m/s

with step("analysis"):
    trend = TrendAnalysis(power, poa_global=sunlight, temperature_ambient=air, windspeed=wind,
                          gamma_pdc=-0.004, power_dc_rated=DC_WATTS, interp_freq="5min")
    trend.set_clearsky(pvlib_location=SITE, pv_tilt=TILT, pv_azimuth=AZIMUTH,
                       solar_position_method="nrel_numba" if "--numba" in sys.argv else "nrel_numpy")
    trend.filter_params["clearsky_filter"] = {"model": "csi"}   # the default needs gap-free data
    trend.clearsky_analysis()

rate = trend.results["clearsky"]["yoy_degradation"]["p50_rd"]
report({"output change, % per year": float(rate)})

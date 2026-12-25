"""What makes a bike-share trip take longer?

Bike-share trips starting in Jersey City, New Jersey, from July to September 2025. A regression
explains trip time by distance, bike type, membership, hour, weekday and starting station, with
standard errors that allow for uneven noise. Done with statsmodels.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from common import report, step
from trips import load_trips, trip_table

with step("read files"):
    trips = load_trips()

with step("analysis"):
    X = sm.add_constant(trip_table(trips))
    fit = sm.OLS(np.log(trips["minutes"]), X).fit(cov_type="HC1")
    fit.summary()

report({"trips": len(trips), "R squared": float(fit.rsquared),
        "electric bike, % change in trip time": float(100 * (np.exp(fit.params["electric"]) - 1)),
        "member, % change in trip time": float(100 * (np.exp(fit.params["member"]) - 1))})

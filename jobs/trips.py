"""Loads the bike trips. Shared by bike_trips.py and trip_groups.py."""
import zipfile
import numpy as np
import pandas as pd
from common import DATA


def read_month(path):
    with zipfile.ZipFile(path) as z, z.open(path.name.removesuffix(".zip")) as f:
        return pd.read_csv(f, parse_dates=["started_at", "ended_at"])


def load_trips():
    files = sorted(DATA.glob("JC-2025*-citibike-tripdata.csv.zip"))
    t = pd.concat([read_month(f) for f in files], ignore_index=True)
    t["minutes"] = (t["ended_at"] - t["started_at"]).dt.total_seconds() / 60
    lat1, lat2 = np.radians(t["start_lat"]), np.radians(t["end_lat"])
    dlon = np.radians(t["end_lng"] - t["start_lng"])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    t["km"] = 2 * 6371 * np.arcsin(np.sqrt(a))
    # Drop round trips, trips with no station, and trips under a minute or over two hours
    return t[t["minutes"].between(1, 120) & t["km"].between(0.1, 20) & t["start_station_id"].notna()]


def trip_table(t):
    dummies = [pd.get_dummies(column, prefix=name, drop_first=True) for name, column in (
        ("hour", t["started_at"].dt.hour), ("weekday", t["started_at"].dt.dayofweek), ("from", t["start_station_id"]))]
    return pd.concat([np.log(t["km"]).rename("log_km"),
                      (t["rideable_type"] == "electric_bike").rename("electric"),
                      (t["member_casual"] == "member").rename("member"), *dummies], axis=1).astype(float)

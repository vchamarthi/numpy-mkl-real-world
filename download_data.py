"""Downloads the public data (about 170 MB) into data/. Needs only Python's standard library."""
import hashlib
import urllib.request
from pathlib import Path

FOLDER = Path(__file__).resolve().parent / "data"
SOLAR = "https://oedi-data-lake.s3.amazonaws.com/pvdaq/2023-solar-data-prize/2107_OEDI/data/"
BIKES = "https://s3.amazonaws.com/tripdata/"
WEBB = "https://stpubdata.s3.amazonaws.com/jwst/public/jw02732/L3/t/o002/"
# Each file and its SHA-256 at the time of the study
FILES = {
    SOLAR + "2107_irradiance_data.csv":
        "f3820b3c705eecabdc76a9a0363b576cae68bc77492891c5da91017d1489031f",
    SOLAR + "2107_irradiance_data_2024.csv":
        "fd5acea27608b348b98d0e57d6e8a16f75031cfd6813f7a23caf15211caaec29",
    SOLAR + "2107_meter_15m_data.csv":
        "7f6c7cf80aae5dd8dd3687a7df95e35d03ffdc5bc0848256a1d76147bce9eb47",
    SOLAR + "2107_meter_15m_data_2024.csv":
        "bdef5026a5715f5a2b114580dd767a02bf35c4986bbffe496c4b89e85789eb98",
    SOLAR + "2107_environment_data.csv":
        "669f59c7bbcecc6d621788041188454986be1bf8a68c34ef544c2ef640404e06",
    SOLAR + "2107_environment_data_2024.csv":
        "6e66f9a75ad879d7f0444ba108b352920a7e6458c6a6b9dcb74e6828c47977bd",
    BIKES + "JC-202507-citibike-tripdata.csv.zip":
        "84f69ef475f460d7e7f76d35f46287d8cdffba85c5c81dcdfb3fd327ee52822d",
    BIKES + "JC-202508-citibike-tripdata.csv.zip":
        "908ebdebd8aec67dcf86d8afb13462070406569b1eb18ae623c596e163d21e7c",
    BIKES + "JC-202509-citibike-tripdata.csv.zip":
        "df0838152df101009227cc3f7eca312c9f10a67c9b39e33edbba279d9a1f2bbb",
    WEBB + "jw02732-o002_t001_miri_f770w_i2d.fits":
        "8e28730e2d4db0ae5cbd8bbf087b6729ca9ca8f5039d4b2679fd5538f8726453",
    WEBB + "jw02732-o002_t001_miri_f1000w_i2d.fits":
        "dbb5c0204cc0c73d0e01fb4e84fffaaba1d564b2bf955219c5811c50f7c5ac63",
}


def main():
    FOLDER.mkdir(exist_ok=True)
    for url, expected in FILES.items():
        path = FOLDER / url.rsplit("/", 1)[1]
        if not path.exists():
            print("downloading", path.name)
            part = path.with_suffix(".part")
            urllib.request.urlretrieve(url, part)
            part.rename(path)
        with open(path, "rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                print(f"  note: {path.name} differs from the study's copy, so answers may differ a little")
    print(f"{len(FILES)} files ready in {FOLDER}")


if __name__ == "__main__":
    main()

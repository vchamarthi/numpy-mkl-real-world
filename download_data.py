"""Downloads the public data (about 170 MB) into data/. Needs only Python's standard library."""
import hashlib
import json
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOLAR = "https://oedi-data-lake.s3.amazonaws.com/pvdaq/2023-solar-data-prize/2107_OEDI/data/"
BIKES = "https://s3.amazonaws.com/tripdata/"
WEBB = "https://stpubdata.s3.amazonaws.com/jwst/public/jw02732/L3/t/o002/"
FILES = (
    [SOLAR + f"2107_{n}{y}.csv" for n in ("irradiance_data", "meter_15m_data", "environment_data") for y in ("", "_2024")]
    + [BIKES + f"JC-2025{m}-citibike-tripdata.csv.zip" for m in ("07", "08", "09")]
    + [WEBB + f"jw02732-o002_t001_miri_{f}_i2d.fits" for f in ("f770w", "f1000w")]
)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    folder = HERE / "data"
    folder.mkdir(exist_ok=True)
    known_file = HERE / "data_checksums.json"
    known = json.loads(known_file.read_text()) if known_file.exists() else {}
    found = {}
    for url in FILES:
        path = folder / url.rsplit("/", 1)[1]
        if not path.exists():
            print("downloading", path.name)
            part = path.with_suffix(".part")
            urllib.request.urlretrieve(url, part)
            part.rename(path)
        found[path.name] = sha256(path)
        if known and known.get(path.name) != found[path.name]:
            print(f"  note: the publisher has changed {path.name} since the study, so answers may differ a little")
    if not known:
        known_file.write_text(json.dumps(found, indent=1) + "\n")
    print(f"{len(found)} files ready in {folder}")


if __name__ == "__main__":
    main()

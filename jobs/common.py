"""Timing and output shared by every job."""
import json
import time
from contextlib import contextmanager
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
_seconds = {}


@contextmanager
def step(name):
    start = time.perf_counter()
    yield
    _seconds[name] = time.perf_counter() - start


def report(answer):
    from threadpoolctl import threadpool_info
    blas = sorted({lib["internal_api"] for lib in threadpool_info() if lib["user_api"] == "blas"})
    print("RESULT " + json.dumps({"seconds": _seconds, "answer": answer, "blas": blas}))

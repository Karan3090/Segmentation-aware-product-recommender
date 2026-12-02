"""Response time of the API over 1,000 requests for random customers."""
import os
import time

import numpy as np

os.environ.setdefault("ARTEFACTS", os.path.join(os.path.dirname(__file__), "outputs", "artefacts.json"))
from fastapi.testclient import TestClient

import api

client = TestClient(api.app)
ids = np.random.default_rng(42).choice(list(api.A["segment_of"]), 1000)
times = []
for c in ids:
    t0 = time.perf_counter()
    r = client.get(f"/recommend/{c}", params={"k": 10})
    times.append((time.perf_counter() - t0) * 1000)
    assert r.status_code == 200
print(f"requests: {len(times)} | median: {np.median(times):.2f} ms | p95: {np.percentile(times, 95):.2f} ms | max: {max(times):.2f} ms")

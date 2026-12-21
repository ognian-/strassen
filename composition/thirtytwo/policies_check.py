"""Reconstruct every price-fourteen policy on literal clean and spent replies."""

import json
from concurrent.futures import ProcessPoolExecutor

from ..thirty.knots import word


def run(times, inputs):
    panel = json.loads((inputs / "knots.json").read_text())["words"]
    prefixes = [
        [panel["words"][j] for j in q]
        for q, fee, _ in panel["rows"]
        if fee == panel["best"][0]
    ]
    with ProcessPoolExecutor(4) as workers:
        policies = list(workers.map(word, prefixes))
    assert len(policies) == 24
    for t in policies:
        assert sum(map(len, t["prefix"])) + t["bills"][-1][0] == 14
    from hashlib import sha256

    for t in policies:
        rules = t.pop("rules")
        t["count"] = len(rules)
        t["digest"] = sha256(
            json.dumps(rules, separators=(",", ":")).encode()
        ).hexdigest()
    return policies

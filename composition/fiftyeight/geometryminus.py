"""Recompute the fixed-unit classes and their negative-sign prices."""

import json
from pathlib import Path
from time import perf_counter

from ..lvii_pilot.gln import stable as st

OLD = Path(__file__).resolve().parents[2] / "artifacts/campaign57_pilot/gln_stable.json"


def audit(record, previous):
    assert record["initial"] == previous["initial"]
    assert record["minimum"] == previous["minimum"]
    assert record["least_depth"] == previous["least_depth"]
    first = record["classes"][0]
    assert all(first[k] == v for k, v in previous["representative"].items())
    for i, v in enumerate(record["classes"]):
        assert v["length"] == record["minimum"] == sum(v["exponents"])
        assert v["depth"] == max(v["prices"]) == max(v["exponents"])
        assert sum(v["prices"]) == record["least_price_sum"]
        assert v["check"]["whole_slack"] == 0
        assert all(i in record["classes"][j]["neighbours"] for j in v["neighbours"])
        match = v["minimum_sum_assignment"]
        assert sorted(match) == list(range(20))
        assert all(a in v["cross_minimizers_by_column"][j] for j, a in enumerate(match))


def run(times, inputs):
    old = json.loads(OLD.read_text())
    out = []
    for prev in old["cases"]:
        if prev["t"] >= 0:
            continue
        p = prev["p"]
        begin = perf_counter()
        record = st.compute(p, -3, prev["seed_power"])
        audit(record, prev)
        times[f"p{p}"] = perf_counter() - begin
        out.append({"p": p, "t": -3, **record})
    return {"labels": old["labels"], "cases": out}

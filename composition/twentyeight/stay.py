"""Follow-up after the two fresh windows. Hold each fitted initial order fixed."""

from .common import XXV, XXVI, get
from .primes import replay


def run(times, inputs):
    p = get("primes", inputs)
    prior = (
        get("primes", XXV)["windows"] + get("primes", XXVI)["fresh"] + get("windows")
    )
    out = {}
    for d, study in p.items():
        training = [r for r in prior if r["degree"] == int(d)]
        held = [r for r in get("windows", inputs) if r["degree"] == int(d)]
        _, _, rule, sample = study["training"][-1]
        baseline = (rule[0], rule[0], rule[2])
        rows = []
        for window, observed in zip(
            training + held, sample + study["held"][-1], strict=True
        ):
            fixed = replay(window, baseline)
            if not observed["change"]:
                for k in ("hits", "points", "worst", "area", "partial"):
                    assert fixed[k] == observed[k]
            rows.append(
                [
                    window["start"],
                    observed["change"],
                    observed["worst"],
                    fixed["worst"],
                    observed["area"] - fixed["area"],
                ]
            )
        out[d] = dict(initial=rule[0], training=rows[:-2], held=rows[-2:])
    return out

"""Frozen XLVII admission on the next compatible native temporal populations."""

from hashlib import sha256

from ..fiftytwo.founders import R, bound, read, replay, score
from .common import past

COHORTS = (
    "larch3-A27-B27.vrbzyRru",
    "larch3-A28-B28.6yV6R34x",
    "larch3-A29-B29.mhdFDpuN",
    "larch3-A30-B30.H0IyfLus",
    "larch3-A31-B31.hrSfmI5A",
    "larch3-A33-B33.E0k2xWC6",
    "larch3-A34-B34.5CDG4dw9",
)


def run(times, inputs):
    frozen = past(47, "founders")
    prior = set()
    seeds = set()
    pins = {}
    cohorts = []
    for i, name in enumerate(COHORTS):
        root = R / name / "temporal"
        if i >= 5:
            root = root / "founders" / "temporal"
        rows = []
        for f in sorted(root.glob("prefix-*/native.tsv")):
            pins[str(f.relative_to(R))] = sha256(f.read_bytes()).hexdigest()
            rows.extend(read(f))
        keys = {r["key"] for r in rows}
        origin = {r["seed"] for r in rows}
        assert keys and origin and not keys & prior and not origin & seeds
        prior.update(keys)
        seeds.update(origin)
        if i < 3:
            continue
        data = replay(times, inputs, root, bound)
        for key in ("a15_founder", "t18_founder_addresses", "t18_founder_predict"):
            assert data["pins"][key] == frozen["pins"][key]
        pins.update(data["pins"])
        starts = data["result"]["history"]["rows"]
        assert len(starts) == sum(r["step"] == "0" for r in rows) == len(origin)
        charges = []
        for reward, h, k, totals, arr in score(starts, frozen["prices"]):
            raw, first, last, one, two, *_gaps = totals
            choice = raw if reward >= 10 else 0
            reversals = [q[0] for q in arr if q[2] != q[3]]
            assert len(reversals) == first - last
            charges.append(
                [
                    reward,
                    h,
                    k,
                    raw,
                    first,
                    last,
                    one,
                    two,
                    choice,
                    max(0, raw) - choice,
                    reversals,
                ]
            )
        cohorts.append([name, len(rows), len(keys), charges, starts])
    return {
        "pins": pins,
        "cohorts": cohorts,
        "total_distinct_keys": len(prior),
        "seeds": len(seeds),
    }

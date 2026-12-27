"""All arities of the physical-patch problem under the original list contract."""

import json
from collections import Counter
from hashlib import sha256

from ._components import pieces, subset
from ._patchdiagram import diagrams, measure
from ._patchprice import optimal
from ._rdic import Catalogue, Trial, paint


def cost_profile(rows):
    # A full witness and a count at every cardinality are recoverable
    # by optimal(). Store them once through a canonical digest.
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def run(times, inputs):
    p = json.loads((inputs / "thirdpatch.json").read_text())
    paint.cache_clear()
    src = Catalogue(times)
    groups = []
    for (sub, g, _, _), control in zip(pieces(src), p["groups"], strict=True):
        assert g == control["group"]
        palette = {}
        results = []
        examples = {}
        bill = Counter()
        dimensions = Counter()
        for mask, (m, F, Y, _) in zip(subset(g), control["settings"], strict=True):
            assert list(mask) == m
            v = Trial(sub, mask)
            replay = diagrams(v, palette)
            D, Q, P, W = replay
            state = measure(v, replay)
            # Compare reduced diagrams of list failure, including hypothetical
            # assignments that already failed a different contract.
            assert not state["under"] and not state["over"]
            money, hidden, paths = state["bill"]
            assert not state["width"][0]
            assert dict(Y) == {
                0: dict(F).get("pairwise", 0) - dict(F).get("third", 0),
                **{a: n for (k, a), n in money if k == 3},
            } or (not Y and not any(k == 3 for (k, a), n in money))
            assert dict(hidden).get(3, 0) == dict(F).get("hidden", 0)
            for (k, a), n in money:
                bill[k, a] += n
            for key, ids in paths.items():
                if key[0] != 2:
                    examples.setdefault(key, (mask, ids))
            rows, n = optimal(D, Q, P)
            assert rows[0] == (1, 0, 1, ())
            if v.trials:
                assert rows[1][0] == len(v.trials)
            # All minima are checked in the original scheduler.
            best = None
            for j, t in enumerate(rows):
                if not t:
                    continue
                total, b, c, ids = t
                assert len(ids) == j and 0 < c <= total
                z = v.evaluate(ids, require_same=True)
                assert z and z == (v.extra, v.bill + b)
                pick = (b, j, c, ids)
                if best is None or pick < best:
                    best = pick
            assert best
            sizes = [*state["size"], len(W), n]
            dimensions.update({str(i): u for i, u in enumerate(sizes)})
            keep = [list(t[:3]) if t else None for t in rows]
            results.append(
                {
                    "marked": mask,
                    "size": sizes,
                    "denied_pairs": state["pairs"],
                    "hidden": hidden,
                    "sum": sum(t[0] for t in rows if t),
                    "best": best,
                    "digest": cost_profile(rows),
                    "profile": keep,
                }
            )
        groups.append(
            {
                "group": g,
                "spectrum": sorted(bill.items()),
                "examples": list(examples.items()),
                "dimensions": [dimensions[str(i)] for i in range(5)],
                "settings": results,
            }
        )
    return {
        "size": "patches packet_classes nodes raw_width_terms optimization_states",
        "best": "bill_change cardinality multiplicity example",
        "profile": "legal_count best_bill_change multiplicity",
        "groups": groups,
    }

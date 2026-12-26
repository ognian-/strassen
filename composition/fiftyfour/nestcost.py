"""Nested replacement orders work for arbitrary paid labels and submarkets."""

from ..fortyseven.common import get
from ._nest import greedy, nested
from ._reserve import P, mask, replacements


def run(times, inputs):
    result = get("returnflats", inputs)
    rates = get("returnadvice", inputs)
    panels = {(q, f): dict(A) for q, f, _, A in rates["requirements"]}
    U = result["catalogue"]
    caps = {p: mask(i for i, t in enumerate(P) if t <= p) for p in sorted(set(P))}
    count = 0
    dual_count = 0
    ones = dict.fromkeys(range(len(P)), 1)
    weighted = dict(enumerate(P))
    out = []
    for q, R in enumerate(result["front"], 1):
        for B in sorted(set(R[0]["ties"]) | set(R[1]["ties"])):
            A = replacements(B, q, U)
            order, remain = nested(A)
            assert not remain and len(order) == B.bit_count()
            first = []
            for fresh in (0, 1):
                if B not in panels.get((q, fresh), {}):
                    continue
                actual = panels[q, fresh][B]
                for p, cap in caps.items():
                    count += 1
                    Z = {j: m & cap & ~(fresh << j) for j, m in A.items()}
                    proof = greedy(Z, order, ones)
                    if proof is None:
                        assert p < actual[0][0]
                        continue
                    assert p >= actual[0][0]
                    target = next(len(a) for k, a, d in reversed(actual) if k <= p)
                    assert proof[0] == target
                    labels = [x for x, t in proof[-1]]
                    assert all(t == 1 for x, t in proof[-1])
                    assert all(not Z[i] & Z[j] for i in labels for j in labels if i < j)
                    paid = greedy(Z, order, weighted)
                    dual_count += 1
                    if p == actual[0][0]:
                        first.append([fresh, p, labels, paid])
            out.append([q, B, order, first])
    return {"orders": out, "tests": count, "feasible": dual_count}

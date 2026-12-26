"""Worst migration and worst excess for one common target per required split type."""

from ..fortyseven.common import get
from ._armbook import Repairs, indices
from ._armquote import GROUPS, Quote


def run(times, inputs):
    panel = get("armchoices", inputs)
    p = Repairs()
    Q = Quote(p, panel)
    table = {}
    targets = {}
    for key in GROUPS:
        w = 319 if key == "319" else 199
        K = p.splits(243, w)
        rows = []
        for b in range(1010, 1038):
            line = []
            for f in [0, 1]:
                Z = Q.optima(key, f, b)
                if Z is None:
                    line.append(None)
                    continue
                codes = []
                for j, (value, price, k, X) in enumerate(Z):
                    assert p.p.audit(K, p.unpack(X)) == price <= b
                    audit = Q.audit(key, f, b, X)
                    assert audit[int(j == 2)][int(j > 0)] == 2 * value
                    assert all(
                        A == audit[0][0] + r and D == audit[1][1] + r
                        for r, (A, D) in enumerate(audit[1:])
                    )
                    codes.append(
                        [value, price, k, targets.setdefault(X, len(targets)), audit]
                    )
                line.append(codes)
            rows.append(line)
        table[key] = rows
    core = []
    for b in range(1010, 1037):
        line = []
        for key in ["199", "empty", "both"]:
            for adj in [0, 1]:
                R = []
                for f in range(2):
                    A = table["319"][b - 1010][f]
                    E = table[key][b + adj - 1010][f]
                    R.append(
                        None
                        if E is None
                        else [max(x[0], y[0]) for x, y in zip(A, E, strict=True)]
                    )
                line.append([key, adj, R])
        core.append([b, line])
    return {
        "groups": table,
        "combined": core,
        "targets": [list(indices(X)) for X in targets],
        "physical": p.p.audit.cache_info().currsize,
    }

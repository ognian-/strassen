"""Complete antichain of redirect changes for each installed source and state cap."""

from itertools import combinations

from ..thirtyfour.fold import triple
from ._installs import physical, scenarios
from .common import past
from .dispatch import make


def border(job):
    I, b = job
    data = {
        t: row for row in past(32, "fold")["literal"] if (t := row[1]) in [4, 16, 64]
    }
    starts = {t: set(map(tuple, R)) for t, K, R in I}
    result = []

    def audit(s, selected, T, pairs):
        cost = {
            v if (i, j) not in starts[t] else -v: q
            for q, v in T.items()
            for t, i, j in [q]
            if t in starts
        }
        while s.solve():
            X = set(s.get_model())
            F = {h for h in cost if h in X}
            # Seek an inclusion-minimum price support inside this witness.
            for x in sorted(F):
                if x in F and s.solve(
                    assumptions=[-u for u in cost if u == x or u not in F]
                ):
                    X = set(s.get_model())
                    Q = {u for u in cost if u in X}
                    assert Q < F
                    F = Q
            K = sorted(q for q, v in selected.items() if v in X)
            direct = sorted(q for q, v in T.items() if v in X)
            z, _, _ = triple(make(data, K, direct))
            assert z <= b
            s.add_clause(sorted(-u for u in F))
            edits = sorted(cost[u] for u in F)
            assert edits == sorted(
                (t, i, j)
                for t, R in starts.items()
                for i, j in R ^ {(i, j) for h, i, j in direct if h == t}
            )
            result.append((edits, z, K, direct))

    physical(
        {},
        None,
        installs=I,
        deviation=set(),
        seal_prefix=0,
        state_limit=b,
        inspect_solutions=audit,
    )
    assert all(
        not set(A) <= set(B) and not set(B) <= set(A)
        for (A, *_), (B, *_) in combinations(result, 2)
    )
    return sorted(result)


def run(times, inputs):
    import json
    from multiprocessing import Pool

    Z = json.loads((inputs / "installs.json").read_text())
    tasks = []
    for I, (J, prefix, full) in zip(scenarios(), Z, strict=True):
        assert I == J
        for b, H, _ in full:
            if H is not None and not H[1]:
                break
            if H is not None:
                tasks.append((I, b))
    with Pool(6) as p:
        results = p.map(border, tasks, chunksize=1)
    final = []
    for I, prefix, full in Z:
        row = []
        for i, (b, H, _) in enumerate(full):
            if H is None:
                row.append(None)
            elif not H[1]:
                row.append([[[], H[0], None, None]])
            else:
                W = results[tasks.index((I, b))]
                assert min(len(w) for w, *_ in W) == len(H[1])
                assert min(sum(j < 246 for t, j, k in w) for w, *_ in W) == (
                    len(prefix[i][1][1]) if i < len(prefix) else 0
                )
                row.append(W)
        final.append(row)
    return final

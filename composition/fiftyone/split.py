"""A lift after a second free exchange after the residual-targeted first one."""

from itertools import combinations

from ..fortyeight import split as src


def run(times, inputs, observe=None):
    observed = set()
    seen = set()
    wins = []
    repairable = {}

    from .common import past

    tests = next(q[5] for q in past(45, "duals") if q[:2] == [19, 0])
    _, _, v, _, (_, _, T) = next(r for r in past(44, "lift") if r[:2] == [19, 0])
    goal = 0
    for a, b, c in T:
        if a & v:
            goal ^= src.outer(b, c)

    def escape_all(t):
        return all(
            (len(t) < 14 and (goal & h).bit_count() % 2)
            or any((src.outer(y, z) & h).bit_count() % 2 for _, y, z in t)
            for h in tests
        )

    def extend(s, log, escape, merge, repair):
        if s in observed:
            return
        observed.add(s)
        for (i, u), (j, v) in combinations(enumerate(s), 2):
            for d in range(3):
                if u[d] != v[d]:
                    continue
                for a, b in ((1, 2), (2, 1)):
                    x, y = list(u), list(v)
                    x[d - a] ^= y[d - a]
                    y[d - b] ^= x[d - b]
                    if not all(x) or not all(y):
                        continue
                    p = src.freeze(
                        [t for k, t in enumerate(s) if k not in (i, j)]
                        + [tuple(x), tuple(y)]
                    )
                    log["second"] += 1
                    for t in merge(p):
                        log["contracted"] += 1
                        if t not in seen:
                            seen.add(t)
                            assert src.tensor(s) == src.tensor(t)
                            log["retained"] += 1
                            w = repair(t)
                            repairable[t] = bool(w)
                            if w:
                                assert escape(w) == escape_all(t)
                                log["repaired"] += 1
                            if escape_all(t):
                                log["possible"] += 1

    result = src.run(times, inputs, extend)
    if observe is not None:
        observe(sorted(seen), v, goal, T)
    frontier = set()
    from collections import Counter

    stats = Counter(map(len, seen))
    from ..fifty.coupling import exchanges

    for t in seen:
        if repairable.get(t, False):
            continue
        for d in range(3):
            for _, u in exchanges(t, d):
                stats["attempts"] += 1
                if u not in seen and escape_all(u):
                    frontier.add(u)
    for u in sorted(frontier):
        for w in repairs(u, v, goal):
            assert src.tensor(w) == src.tensor(T)
            wins.append([u, w])
            break
    return [result["counts"], len(seen), len(frontier), len(wins), wins[:1], stats]


def repairs(t, v, goal):
    assert len(t) in (13, 14)
    cols = [src.outer(y, z) for _, y, z in t]
    seen = {goal: 0}
    for i, x in enumerate(cols):
        seen.update({a ^ x: b | 1 << i for a, b in seen.items()})
    for a, b in seen.items():
        rows = {a >> (9 * i) & 511 for i in range(9)} - {0}
        if len(rows) > 14 - len(t):
            continue
        w = [(x | (v if b >> i & 1 else 0), y, z) for i, (x, y, z) in enumerate(t)]
        if rows:
            w.append(
                (
                    v,
                    sum(1 << j for j in range(9) if a >> (9 * j) & 511),
                    next(iter(rows)),
                )
            )
        yield w

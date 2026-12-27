"""All optimal fixed binary panels up to relabelling. Include all competing partitions."""

from collections import Counter, defaultdict
from itertools import combinations
from subprocess import check_output

from ._prioritysets import build
from ._section import E, Q, T, board, groups, labelled

REST = tuple(k for k in Q if k not in T)


def obligations(exact, m, d):
    pats, yes = board(exact)
    rows = defaultdict(list)
    # Even promise that the forest is nonempty for the lower bound.
    # The upper check below puts the empty forest back where allowed.
    for i, j in combinations(range(0 if exact else 1, len(pats)), 2):
        hit = frozenset(k for k, y in yes.items() if ((y >> i) ^ (y >> j)) & 1)
        key = tuple(sum(x.bit_count() == k for x in hit) for k in range(2, 7))
        rows[key].append(hit)
    # A row family supplies the sum of its outstanding demands as a lower
    # bound, divided by the maximum contribution of one possible question.
    panels = []
    for fam in rows.values():
        u, v = (max(sum(k in r for r in fam) for k in support) for support in (REST, T))
        panels.append((fam, u, v))
    panels.sort(
        key=lambda t: (max(t[1], t[2]) / len(t[0]), sum(k in t[0][0] for k in REST))
    )
    least = min(
        x
        for x in range(m + 1)
        if all(x * c + (m - x) * b >= len(a) * d for a, b, c in panels)
    )
    text = [
        (m, d, least, sum(len(v) for v in rows.values()), len(panels)),
        [b for _, b, _ in panels],
    ]
    for j, (fam, _, _) in enumerate(panels):
        for hit in fam:
            text.append(
                (
                    sum(1 << k for k, s in enumerate(T) if s in hit),
                    sum(1 << k for k, s in enumerate(REST) if s in hit),
                    j,
                )
            )
    for g in groups:
        text.append([T.index(g[x]) for x in T])
    return "\n".join(" ".join(map(str, row)) for row in text) + "\n", least


def census(exe, exact, m, d):
    data, lo = obligations(exact, m, d)
    answers, counts = check_output([exe], input=data, text=True).split("counts\n")
    pats, Y = board(exact)
    visited = set()
    orbits = []
    for line in answers.splitlines():
        counts_by_question = list(map(int, line))
        assert len(counts_by_question) == 57 and sum(counts_by_question) == m
        P = tuple(
            sorted(k for k, n in zip(T + REST, counts_by_question) for _ in range(n))
        )
        orbit = labelled(P)
        if min(orbit) in visited:
            continue
        visited.add(min(orbit))
        P = min(orbit)
        W = [
            sum((Y[k] >> j & 1) << i for i, k in enumerate(P)) for j in range(len(pats))
        ]
        hist = Counter((x ^ y).bit_count() for x, y in combinations(W, 2))
        assert min(hist) >= d
        rows = [sum(x & e == e for x in P) for e in E]
        orbits.append(
            {
                "panel": P,
                "size": len(orbit),
                "spectrum": sorted(hist.items()),
                "pair_counts": sorted(Counter(rows).items()),
            }
        )
    logs = [list(map(int, row.split())) for row in counts.splitlines()]
    assert len(logs) == m + 2 and orbits
    return {
        "exactly_two": exact,
        "distance": d,
        "length": m,
        "orbits": orbits,
        "labelled": sum(r["size"] for r in orbits),
        "nonempty_lower": True,
        "minimum_triples": lo,
        "triple_prefixes_rest_calls": logs[:-1],
        "prune": logs[-1],
    }


def run(times, inputs):
    with build("forestcover") as exe:
        return {
            "trials": [
                census(exe, *case)
                for case in [(True, 8, 1), (False, 9, 1), (True, 13, 3), (False, 15, 3)]
            ]
        }

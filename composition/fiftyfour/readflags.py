"""Faults in one Boolean answer on one distinct lifted event record."""

from collections import Counter

from ..fiftythree.addresses import events, get, project, verify
from .common import old


def edges(events, key, cuts):
    (l, L), (r, R) = key
    pattern = [
        {a: tuple(int(side == s and a > u) for side, u in cuts) for a in range(32)}
        for s in (0, 1)
    ]
    return Counter(
        (
            (x % 3, int(x // (3 * L) % 3 == l), pattern[0][a]),
            (y % 9, int(y // (9 * R) % 3 == r), pattern[1][b]),
        )
        for (x, y, a, b), _ in events
    )


def test(graphs):
    cc = []
    for ed in graphs:
        out = {}
        for a, b in ed:
            x = (0, a)
            y = (1, b)
            out.setdefault(x, set()).add(y)
            out.setdefault(y, set()).add(x)
        names = {}
        parts = []
        for x in out:
            if x in names:
                continue
            w = [x]
            names[x] = x
            for y in w:
                for z in out[y]:
                    if z not in names:
                        names[z] = x
                        w.append(z)
            if len(w) == 2:
                parts.append(tuple(w))
        cc.append((names, parts))
    return [
        sum(x in a and y in a and a[x] != a[y] for x, y in p)
        for (_, p), (a, _) in (cc, cc[::-1])
    ]


def flip(edge, j, cuts):
    side = j if j < 2 else cuts[j - 2][0]
    x, b, t = edge[side]
    if j < 2:
        b ^= 1
    else:
        k = j - 2
        t = t[:k] + (1 - t[k],) + t[k + 1 :]
    return (edge[0], (x, b, t)) if side else ((x, b, t), edge[1])


def audit(E, key, cuts):
    counts = [edges(es, key, cuts) for es in E]
    groups = [set(row) for row in counts]
    before = test(groups)
    assert all(before)
    hits = [Counter() for _ in range(2)]
    cases = []
    for side in range(2):
        bad = []
        for e, w in sorted(counts[side].items()):
            for j in range(len(cuts) + 2):
                moved = flip(e, j, cuts)
                H = groups.copy()
                H[side] = (groups[side] - ({e} if w == 1 else set())) | {moved}
                after = test(H)
                if not all(after):
                    hits[side][j] += w
                    bad.append([j, e, w, after])
        cases.append(bad)
    score = [[h[j] for j in range(len(cuts) + 2)] for h in hits]
    return {
        "sizes": [len(x) for x in E],
        "hits": score,
        "first": [
            [next((z for z in v if z[0] == j), None) for j in range(2)] for v in cases
        ],
        "bits": sum(map(len, E)) * (2 + len(cuts)),
        "trit_risk": sum(sum(s[:2]) for s in score),
        "all_risk": sum(map(sum, score)),
    }


def run(times, inputs):
    z = old("addresses")
    data = get("rival")["data"]
    rows = []
    for L, R in ((81, 243), (243, 729)):
        E = [events(s, L, R, v[1]) for s, v in zip((-1, 1), data, strict=True)]
        results = []
        for j, ids, _, before in z["winners"]:
            key = z["addresses"][j]
            cuts = [z["cuts"][u] for u in ids]
            assert [
                len(x) for x in verify([project(x, key) for x in E], cuts)
            ] == before
            result = audit(E, key, cuts)
            results.append({"address": key, "id": j, "cuts": ids, **result})
        winners = []
        for shared in (False, True):
            G = [w for w in results if not shared or w["address"][0] == w["address"][1]]
            for score in ("trit_risk", "all_risk"):
                low = min(w[score] for w in G)
                for c in (0, 1, 2):
                    best = min(w["bits"] + c * w[score] for w in G)
                    winners.append(
                        [
                            shared,
                            score,
                            low,
                            c,
                            best,
                            [
                                [w["id"], w["cuts"]]
                                for w in G
                                if w["bits"] + c * w[score] == best
                            ],
                        ]
                    )
        rows.append({"lift": [L, R], "data": results, "winners": winners})
    return rows

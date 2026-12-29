"""Postponing one observed radius across a split on the common physical path."""

from collections import Counter
from itertools import product

from ..fiftyfive.ringhistory import address, bound, cells, classes
from ..fiftysix.publicray import PUBLIC, TARGET, masks
from ..fiftysix.raystrip import profile
from ..fortyseven.common import past
from ..liv_pilot.shells import index, point
from ..lv_pilot.radius import guard, path, radius, word


def projected(w, ordinary, dates):
    # Keep only the old public and marked coordinates and the new endpoint.
    end = max(dates)
    model = w + (0,) * max(0, end - len(w))
    parts = [
        tuple(t for t in group if t[0] in dates)
        for group in classes(model, ordinary)
        if any(t[0] in dates for t in group)
    ]
    parts = [((a[0][0], 1, 1, 0),) if len(a) == 1 else a for a in parts]
    assert all(group[0][1:3] == (1, 1) for group in parts)
    idx = [j for part in parts for j, *_ in part]
    out = set()
    for z in product(
        *(cells(tuple((p, q) for _, p, q, _ in part), 4) for part in parts)
    ):
        row = sum(z, ())
        t = tuple(row[idx.index(i)] for i in dates)
        if t[:2] == PUBLIC:
            out.add(t[2:])
    return out, bound(parts, 2)


def records(w, ordinary=False, early=False):
    end = len(w) + (sum(w) if ordinary else 0)
    if early:
        end = 5
    dates = (0, 1, 2, 3, 4, end)
    expected, cutoff = projected(w, ordinary, dates)
    hits = {}
    u = address(w) or 1 << len(w)
    while u <= cutoff or not expected <= set(hits):
        z = tuple(path(u, end, ordinary))
        if min(z) >= 2:
            v = tuple(radius(z[i], 2) % 4 for i in dates)
            if v[:2] == PUBLIC:
                if u > cutoff:
                    assert v[2:] in expected
                if v[2:] not in hits:
                    assert word(u, len(w)) == w
                    hits[v[2:]] = u
        u += 1 << len(w)
        assert u < 2**45
    return cutoff, sorted(expected), sorted(hits.items())


def send(n, w, ordinary=False, early=False):
    """Polynomial restriction of the actual visited sites, at the same centre."""
    end = 5 if early else len(w) + (sum(w) if ordinary else 0)
    P = []
    for t, z in enumerate(path(n, end, ordinary)):
        x, y = point(z - 1)
        assert index(x, y) + 1 == z
        P.append((t, x, y, z, x * x * y))
    through = next((k for k in range(1, len(P) + 1) if profile(P[:k], True) is None), 0)
    lost = [k for k in range(len(P)) if profile(P[:k] + P[k + 1 :], True) is not None]
    return [through, lost, profile(P)]


def branch(w, ordinary=False, early=False):
    limit, expected, hits = records(w, ordinary, early)
    d = guard(w)
    old = {v[:3] for v, _ in hits}
    moved = []
    for i in range(3):
        table = sorted({v[:i] + (v[3],) + v[i + 1 : 3] for v, _ in hits})
        moved.append(
            [
                len(table),
                list(map(len, masks(table))),
                [n for v, n in hits if v[:i] + (v[3],) + v[i + 1 : 3] == TARGET],
            ]
        )
    sent = [[*r, send(r[1], w, ordinary, early)] for r in hits]
    histogram = Counter((k, len(lost)) for _, _, (k, lost, _) in sent)
    return {
        "guard": d,
        "endpoint": 5 if early else len(w) + (sum(w) if ordinary else 0),
        "cutoff": limit,
        "large": len(expected),
        "joint": len(hits),
        "original": len(old),
        "unchanged": list(map(len, masks(sorted(old)))),
        "delayed": moved,
        "records": sent,
        "quotient": [[*v, k] for v, k in sorted(histogram.items())],
    }


def run(times, inputs):
    p = (0,) * 4
    old = past(56, "publicray")["older"]
    support = [tuple(x) for x in old["rows"]]
    lost = []
    for i in range(3):
        row = [t[:i] + t[i + 1 :] for t in support]
        lost.append(
            [i, len(set(row)), [j for j, r in enumerate(row[:-1]) if r == row[-1]]]
        )
    columns = {"0": (0,), "1": (1,), **{f"lap{i}": (0, 1) * i for i in range(1, 7)}}
    data = {}
    for key, s in columns.items():
        w = p + s
        a = branch(w)
        b = branch(w, True)
        assert a["original"] == b["original"] == len(support) - 1
        assert [x[:2] for x in a["records"]] == [x[:2] for x in b["records"]]
        for x in (a, b):
            assert x["unchanged"] == list(map(len, old["after"]))
        z = list(path(32, len(w)))
        assert min(z) == 1
        data[key] = {
            "shortcut": a,
            "ordinary": b,
            "attached": [32, z, tuple(word(32, len(w))) == w],
        }
    first_odd = branch(p + (1,), True, True)
    return {
        "origin": [send(32, p), old["before"]],
        "lost": lost,
        "early": first_odd,
        "branches": data,
    }

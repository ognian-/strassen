"""Projected separators and private tops. Test full footprints after matching."""

from collections import Counter
from functools import reduce
from itertools import combinations
from operator import xor

from ..fiftyseven.choicesbase import past
from ..sixty.observations_lifts import match, prices, verify
from .observations import emit


def shells():
    labels = range(1, 16)
    stars = {
        t: [flip(t) ^ flip(i) ^ flip(i ^ t) for i in labels if i < (i ^ t)]
        for t in labels
    }
    sh = [[{v ^ s for s in stars[i]} for i in labels] for v in stars[1]]
    assert max(len(x & y) for A, B in combinations(sh, 2) for x in A for y in B) == 2
    assert (
        max(
            sum(any(x & y for y in B) for B in sh if B is not A)
            for A in sh
            for x in A
            if 0 not in x
        )
        == 2
    )
    assert (
        max(
            len((x & y) - {0})
            for A, B in combinations(sh, 2)
            for x in A[:1]
            for y in B[1:]
            if 0 in y
        )
        == 0
    )
    bounds = []
    for b in range(1, 8):
        g = 7 - b
        extra = min(4 * b, 2 * b + g * b)
        bounds.append(43 + b - g * (g - 1) // 2 - extra)
    assert min(bounds) == 25
    assert 49 * 25 > 22 * (7 + 2 * 24)
    return {"nonreturn": bounds, "mixed": 28, "total": 48}


def flip(t):
    return 1 << (t - 1)


def cubes():
    labels = range(1, 16)
    stars = {
        t: [flip(t) ^ flip(i) ^ flip(i ^ t) for i in labels if i < (i ^ t)]
        for t in labels
    }
    boxes = {}

    def enter(A, rule):
        key = tuple(sorted(A))
        assert key not in boxes and len(A) == 128 and 0 in A
        assert all(not reduce(xor, (j for j in labels if c & flip(j)), 0) for c in A)
        B = set()
        members = set()
        for c in key:
            choices = [
                j for j, star in stars.items() if all((c ^ a) in A for a in star)
            ]
            assert len(choices) == 1
            j = choices[0]
            B.add(c ^ flip(j))
            members.add(j)

        def footprint(C):
            return C | {c ^ flip(j) for c in C for j in labels}

        assert len(B) == 128 and footprint(B) <= footprint(A)
        boxes[key] = [*rule, len(members), len(footprint(B))]

    for j in labels:
        A = {0}
        for z in stars[j]:
            A |= {c ^ z for c in A}
        enter(A, (j, 0))
    for ell in labels:
        W = [j for j in labels if (j & ell).bit_count() % 2]
        X = [(0, 0)]
        for j in labels:
            if j not in W:
                X += [(x ^ flip(j), k ^ j) for x, k in X]
        for j in W:
            enter({x ^ flip(j) ^ flip(j ^ k) for x, k in X}, (j, ell))
    counts = Counter((k, v) for j, l, k, v in boxes.values())
    assert counts == {(1, 2048): 15, (8, 1152): 120}
    old = past(60, "observations_paths")
    bills = [
        max(18 * (p - 1) + 12 * (u - 1) + 34 * d for p, u, d, _ in b[2] if p == 1)
        for b in old["audit"]
    ]
    assert bills == [70, 72, 70]
    return {
        "counts": [[*k, v] for k, v in sorted(counts.items())],
        "prefix": sorted(boxes.values()),
        "examples": [
            list(next(k for k, v in boxes.items() if v[2] == m)) for m in (1, 8)
        ],
        "footprints": len(boxes) * 128 * 15,
        "old": bills,
    }


def ledger(centres, cycle=False):
    """High vertices i have labels 3i through 3i+2. One price table for all."""
    counted = centres == 2
    n = 18 if counted else 24
    q = n - 1 if counted else None
    d = 2 * n - 3
    lo = 3 * centres
    left = range(centres)
    A = [
        [2 if j // 3 == i else -4 if j < lo or j == q else -2 for j in range(n)]
        for i in left
    ]
    links = [(i, i + 1) for i in range(centres - 1)]
    if cycle:
        links.append((0, 2))
    for i, j in links:
        A[i][3 * j] = A[j][3 * i] = -2

    def val(i, T):
        return sum(A[i][j] for j in T)

    reserved = {(3 * i, 3 * j) for i, j in links}
    all_pairs = list(combinations(range(n), 2))
    avail = [
        p for p in all_pairs if all(val(i, p) <= 0 for i in left) and p not in reserved
    ]
    edge = {}
    for i in left:
        zeros = [p for p in avail if val(i, p) == 0]
        assert all(val(j, p) < 0 for p in zeros for j in left if j != i)
        cut = len(zeros) - d + sum(i in k for k in links)
        assert cut >= 0
        # Reserve a few spare low chords meeting different ordinary leaves.
        omit = {
            (3 * i + (k % 3), lo + ((i * 3 + k) % (n - lo - int(counted))))
            for k in range(cut)
        }
        assert omit <= set(zeros)
        for p in zeros:
            if p not in omit:
                edge[p] = i

    def assign(pick):
        return match(
            {
                e: [
                    t
                    for t in avail
                    if t not in edge
                    and val(i, t) < 0
                    and set(e) & set(t)
                    and ((q in t) == (e == pick))
                ]
                for e, i in edge.items()
            }
        )

    if counted:
        chosen = next((x for e in edge if (x := assign(e))), None)
    else:
        chosen = assign(None)
    assert chosen
    sites = [(v, 0) for v in A]
    table = []
    for e, i in edge.items():
        t = chosen[e]
        links.append((i, len(sites)))
        sites.append(prices(n, t, [e]))
        table.append([i, e, t])
    data = verify(n, sites, links)
    if counted:
        incident = [p for p in all_pairs if q in p]
        occupied = [p for L in data["cells"] for p in L if q in p]
        assert len(occupied) == 1
        data["reserved"] = [occupied, len(incident) - 1]
    assert data["degrees"][:centres] == [d] * centres and data["extra"] == 2 * centres
    data["matching"] = table
    data["weights"] = A
    ext = []
    for j in range(n, n + 5):
        for v, _ in sites:
            v.append(-2 if len(v) == j and any(h < 0 for h in v) else 0)
        for i in range(centres):
            for h in range(2):
                k = lo + 2 * i + h
                links.append((i, len(sites)))
                sites.append(prices(j + 1, (k, j), [(3 * i + h, j)]))
        check = verify(j + 1, sites, links)
        assert (
            check["degrees"][:centres] == [2 * j - 1] * centres
            and check["extra"] == 2 * centres
        )
        if counted:
            assert len([p for L in check["cells"] for p in L if q in p]) == 1
        ext.append([j + 1, check["empty"]])
    data["weights"] = [row[:n] for row in A]
    data["extensions"] = ext
    return data


def run():
    return {
        "shells": shells(),
        "cubes": cubes(),
        "path": ledger(3),
        "cycle": ledger(3, True),
        "reserved": ledger(2),
    }


if __name__ == "__main__":
    emit(run)

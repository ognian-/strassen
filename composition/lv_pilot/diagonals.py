"""LV assessment. Read primitive parity populations on square spiral diagonals."""

from math import comb, gcd

from sympy import ZZ
from sympy.polys.matrices import DomainMatrix

from .. import planar_pilot as planar
from ..campaign28 import render
from ..liv_pilot import bridge, centers, codes, cycles, shells


def representatives(p):
    """Mask bit j is the parity before shortcut step j."""
    starts = {}
    for n in range(1, 4**p + 1):
        trace = centers.timeline(n, 2 * p)
        if trace["word"].count("1") == p:
            mask = int(trace["word"][::-1], 2)
            assert mask not in starts
            starts[mask] = n
    assert len(starts) == comb(2 * p, p)
    return starts


def basis(p):
    result = []
    for tree in planar.trees(p):
        mates = planar.matching(planar.dyck(tree))
        g = cycles.products(tuple((i, j) for i, j in enumerate(mates) if i < j))
        assert not cycles.lower(g)
        result.append(g)
    assert len(result) == comb(2 * p, p) // (p + 1)
    return result


def line_rows(starts, columns):
    forms = {}
    for mask, n in starts.items():
        x, y = shells.point(n)
        assert (x + y) % 4 in ((n - 1) % 4, (1 - n) % 4)
        assert (x - y) % 2 == (n - 1) % 2
        forms[mask] = (x + y, x - y)
    result = []
    for k in (0, 1):
        offsets = sorted({v[k] for v in forms.values()})
        bins = {i: [0] * len(columns) for i in offsets}
        for j, g in enumerate(columns):
            for m, w in g.items():
                bins[forms[m][k]][j] += w
        result.append(bins)
    return result


def independent(rows):
    """Indices of the first rows increasing rank modulo two."""
    pivots = {}
    keep = []
    for i, r in enumerate(rows):
        bits = sum((v & 1) << j for j, v in enumerate(r))
        while bits:
            p = bits.bit_length() - 1
            if p not in pivots:
                pivots[p] = bits
                keep.append(i)
                break
            bits ^= pivots[p]
    return keep


def rank_certificate(p, bins, plus):
    # The complementary upper bound uses known first and second parity bits.
    classes = {}
    for t, row in bins.items():
        label = t % 2 if p < 3 or not plus else min(t % 4, (-t) % 4)
        classes.setdefault(label, []).append(row)
    if p == 1:
        classes = {0: list(bins.values())}
    assert all(not any(map(sum, zip(*block))) for block in classes.values())
    d = len(next(iter(bins.values())))
    rank = len(independent(bins.values()))
    assert rank == min(d, len(bins) - len(classes))
    return [len(bins), rank]


def determinant(rows):
    return int(DomainMatrix.from_list(rows, ZZ).det())


def certificate(p):
    starts = representatives(p)
    columns = basis(p)
    d = len(columns)
    plus, minus = line_rows(starts, columns)
    info = [rank_certificate(p, b, s) for b, s in ((plus, True), (minus, False))]
    A, B = list(plus.values()), list(minus.values())
    if p <= 5:
        minors = [
            [name, d, 0, determinant(rows)]
            for name, rows in (("first", A[:d]), ("last", A[-d:]))
        ]
        union = d if any(abs(m[-1]) == 1 for m in minors) else min(2 * d, len(A))
    else:
        minors = []
        used = set()
        rows = A + B
        indices = list(range(len(rows)))
        for name, order in (
            ("forward", indices),
            ("exchange", indices[len(A) :] + indices[: len(A)]),
        ):
            selected = [order[i] for i in independent(rows[j] for j in order)]
            assert len(selected) == d
            used.update(selected)
            h = sum(i < len(A) for i in selected)
            minors.append([name, h, d - h, determinant([rows[i] for i in selected])])
        union = len(used)
    assert gcd(*(m[-1] for m in minors)) == 1
    return {
        "pairs": p,
        "starts": len(starts),
        "dimension": d,
        "lines_and_rank": info,
        "integral_reads_in_certificate": union,
        "minors": minors,
    }


def example():
    # Match the column order and smaller-endpoint signs of the LIV prior experiment.
    pairs = ["012345", "012534", "031245", "051234", "051423"]
    cols = []
    for word in pairs:
        edges = tuple((int(a), int(b)) for a, b in zip(word[::2], word[1::2]))
        flip = (-1) ** sum(a for a, b in edges)
        cols.append({m: flip * v for m, v in cycles.products(edges).items()})
    starts = representatives(3)

    def observe(feature, raw=False):
        f = {
            m: int(feature(*shells.point(m + 1 if raw else n)))
            for m, n in starts.items()
        }
        return [sum(f[m] * v for m, v in g.items()) for g in cols]

    east = observe(lambda x, y: x > 0)
    north = observe(lambda x, y: y > 0)
    control = observe(lambda x, y: y > 0, True)
    radius = [observe(lambda x, y, i=i: max(abs(x), abs(y)) == i) for i in range(5)]
    assert all(r[0] + r[1] == 0 for r in radius)
    assert abs(determinant([r[1:] for r in radius[:4]])) == 2
    roots = bridge.orbit(list(range(6)), bridge.physical(3), cols)
    det = determinant(roots[:3] + [east, north])
    assert abs(det) == 1
    assert north == [-1, 0, 0, 0, 0] and control[0] == 0
    decision = bridge.blind()
    events = []
    for raw in (False, True):
        positive = [
            m for m, n in starts.items() if shells.point(1 + m if raw else n)[1] > 0
        ]
        events.append(
            [sum(4 + s * 3 * cols[0].get(m, 0) for m in positive) for s in (1, -1)]
        )
    assert events == [[29, 35], [32, 32]]
    return {
        "basis": pairs,
        "mask_start": sorted(starts.items()),
        "normalized_roots": roots,
        "east": east,
        "north": north,
        "north_on_mask": control,
        "north_counts_over_80": events,
        "rings": radius,
        "hybrid_det": det,
        "schedule": codes.PILOT,
        "decision": decision,
    }


def run():
    assert 2**7 < comb(12, 6) // 7 and 2**10 < comb(16, 8) // 9
    return {"six": example(), "histograms": [certificate(p) for p in range(1, 8)]}


if __name__ == "__main__":
    print(render(run()))

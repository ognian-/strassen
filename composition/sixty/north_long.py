"""One polynomial before the physical cut on the original 25 rings."""

from itertools import combinations, product

from ..fiftynine.ringshift import solve, strip

CUTS = range(5)
ACTIVE = [5, 10, 15, 20]
ALL = (5, 10, 15, 20, 25)
RINGS = {c: strip([c] * 25) for c in CUTS}


def node(r, i, c):
    return RINGS[c][(r - 5) * 5 + i]


def reads(sites):
    """All actual cut assignments on just the requested rings."""
    labels = sorted({r for r, i in sites})
    out = []
    for cuts in product(CUTS, repeat=len(labels)):
        p = dict(zip(labels, cuts, strict=True))
        sample = tuple(node(r, i, p[r]) for r, i in sites)
        if solve(sample, 4) < 0:
            return []
        out.append((p, sample))
    return out


def active():
    records = []
    for r in ACTIVE:
        for i, j in combinations(CUTS, 2):
            select = (0, 1, 2) if i < 3 else (2, 3, 4)
            sites = [(r, k) for k in select]
            modes = reads(sites)
            assert len(modes) == 5
            full = tuple(sorted(set(modes[i][1] + modes[j][1])))
            assert solve(full, 4) < 0
            records.append([r, i, j, select])
    return records


def conflict(r):
    """Two incompatible aliases of the same residue. Try one marker and a zero."""
    i, j = (0, 1) if r % 5 == 2 else (1, 3)
    pair = (node(r, i, 0), node(r, j, 4))
    assert {x % 5 for x, y in pair} == {1}
    for t, h, k in product(ACTIVE, ALL, (4, 0, 1, 3)):
        sites = [(t, 2), (h, k), (r, i), (r, j)]
        modes = reads(sites)
        if modes and all(solve(x[:2] + pair, 4) < 0 for _, x in modes):
            assert all(
                solve(tuple(sorted(set(x + y))), 4) < 0
                for c, x in modes
                if c[r] == 0
                for d, y in modes
                if d[r] == 4
            )
            return [r, i, j, t, h, k, len(modes)]
    raise AssertionError(r)


def inactive():
    ledger = []
    for i in range(4):
        old, new = node(25, i, 0), node(25, i, 4)
        assert old[1] % 625 == new[1] % 625 == 0
        assert (new[0] - old[0]) % 25 == 0 and (new[0] - old[0]) % 125 != 0
        for r in ACTIVE:
            # One marker with x=1 mod 25.
            modes = reads([(r, 2), (25, i)])
            assert len(modes) == 25
            assert all(solve((x[0], old, new), 4) < 0 for c, x in modes if c[r] <= 2)
            ledger.append([r, i, 2])
        if i < 3:
            # Universal control when all four markers have shifted.
            modes = reads([(10, 2), (10, 4), (25, i)])
            assert len(modes) == 25
            assert all(solve(x[:2] + (old, new), 4) < 0 for c, x in modes if c[10] >= 3)
            ledger.append([10, i, 3])
    return ledger


def residue_proof():
    rows = []
    for a in range(1, 5):
        used = {}
        for i, t in enumerate((-3, -1, 0, 1, 3)):
            for b in range(1 + (i < 4)):
                s = t + 8 * b
                used.setdefault((1 + 4 * a * a + a * s) % 5, []).append((i, b))
        bad = []
        for z, V in used.items():
            matching = [c for c in CUTS if all((i < c) == b for i, b in V)]
            if not matching:
                assert all(i != 2 for i, b in V)
                bad.append((z, V))
        rows.append([a, bad])
    assert [a for a, V in rows if any(z == 1 for z, v in V)] == [2, 4]
    # At the candidate merger, any shifted active nonzero has no
    # zero at its own reduced residue in a universally feasible request.
    x3, x4 = [node(25, 3, c)[0] for c in (3, 4)]
    for r in ACTIVE:
        x = node(r, 2, 0)[0]
        assert min((x - x3) % 125, (x - x4) % 125) == 0
        assert (node(r, 2, 4)[0] - 1) // 5 % 5 == 3 * (r // 5) % 5
    return rows


def run():
    units = [r for r in range(5, 30) if r % 5 in (2, 4)]
    letters = (5**5 - 2**4) * 2 ** len(units)
    return {
        "labels": letters,
        "bits": (letters - 1).bit_length(),
        "active": active(),
        "inactive": inactive(),
        "aliases": residue_proof(),
        "unit": [conflict(r) for r in units],
    }

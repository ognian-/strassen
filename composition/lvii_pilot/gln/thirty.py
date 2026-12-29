"""The last hole in the r=11 table: one erasure with inverse error at most 9/2."""

from itertools import combinations

from .jumps import EDGES, NEAR, VERT, N, all_missing, hit, omit, systems

BITS = (1 << N) - 1
NEIGHBORS = tuple(sum(1 << j for _, j in v) for v in NEAR)
MISSING = (0, 1, 2, 6, 10, 11, 12, 17, 19, 24, 26, 27, 28, 29, 31, 37, 42)


def lows(k):
    """Sets of degree-two vertices, one representative per translation."""

    def go(t, n, start, mask, fixed):
        if not n:
            # Rotating an occupied bit to bit zero suffices since the minimum
            # positive cyclic shift is odd (divide an even mask by two).
            if all(((mask >> j) | ((mask << (N - j)) & BITS)) >= mask for j in t):
                yield mask
            return
        for j in range(start, N - n + 1):
            v = 1 << j
            if (fixed & v) or (mask & NEIGHBORS[j]).bit_count() > 2:
                continue
            u = mask | v
            b = fixed
            if (u & NEIGHBORS[j]).bit_count() == 2:
                b |= NEIGHBORS[j]
            s = mask & NEIGHBORS[j]
            while s:
                a = (s & -s).bit_length() - 1
                if (u & NEIGHBORS[a]).bit_count() == 2:
                    b |= NEIGHBORS[a]
                s &= s - 1
            yield from go((*t, j), n - 1, j + 1, u, b)

    yield from go((0,), k - 1, 1, 1, 0)


def high_matching(free, count, holes):
    if count == 0:
        yield holes
        return
    if free.bit_count() < 2 * count:
        return
    i = (free & -free).bit_length() - 1
    rest = free ^ (1 << i)
    yield from high_matching(rest, count, holes)
    for z, j in NEAR[i]:
        if rest >> j & 1:
            yield from high_matching(rest ^ (1 << j), count - 1, (*holes, z))


def plans(low):
    h = BITS ^ low
    holes = tuple(i for i, (u, v) in enumerate(EDGES) if low >> u & 1 and low >> v & 1)
    choose = []
    for i in VERT:
        if low >> i & 1:
            adj = [q for q in NEAR[i] if h >> q[1] & 1]
            choose.append(list(combinations(adj, len(adj) - 2)))
    choose.sort(key=len)

    def go(free, j, removed):
        if j == len(choose):
            yield from high_matching(free, 18 - len(removed), removed)
            return
        for missing in choose[j]:
            s = sum(1 << u for z, u in missing)
            if s & ~free:
                continue
            yield from go(free ^ s, j + 1, removed + tuple(z for z, _ in missing))

    yield from go(h, 0, holes)


def review(k):
    panels = 0
    arch = 0
    s = systems(9)
    for low in lows(k):
        arch += 1
        for omitted in plans(low):
            assert len(omitted) == 18
            panels += 1
            assert any(hit(s[i], omitted, 1) for i in VERT if low >> i & 1) or any(
                hit(s[i], omitted, 1) for i in VERT if not low >> i & 1
            )
    return {"number_of_low_vertices": k, "sets_mod_rotation": arch, "boards": panels}


def run():
    freq = all_missing(omit(MISSING), 1)
    assert max(freq) == 9
    results = [review(k) for k in (12, 13, 14)]
    assert [r["boards"] for r in results] == [21530, 3097, 50]
    return {
        "installed": 31,
        "omitted": MISSING,
        "cover_distances": freq,
        "failures_at_30": results,
    }

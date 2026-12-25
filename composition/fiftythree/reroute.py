"""Minimum obstruction to two exchanges, with and without blocked pairs."""

from collections import Counter
from itertools import permutations, product


def distance(p, q):
    p = list(p)
    swaps = []
    for i, t in enumerate(q):
        if p[i] != t:
            j = p.index(t)
            p[i], p[j] = p[j], p[i]
            swaps.append((i, j))
    assert tuple(p) == tuple(q)
    return swaps


def profile(d, a, b, early):
    def layer(x, y):
        return next((r for r in range(d) if (x - y) % 3 ** (r + 1)), d)

    def fits(w):
        freq = Counter(layer(a[i], b[j]) for i, j in enumerate(w))
        return all(freq[j] == len(w) // d for j in range(d))

    def legal(w):
        return all(layer(a[i], b[j]) != d for i, j in enumerate(w))

    starts = [p for p in permutations(range(early)) if fits(p)]
    targets = [p for p in permutations(range(len(a))) if fits(p)]
    hist = Counter()
    best = None
    valid = 0
    for p in starts:
        for t in permutations(range(early, len(a))):
            v = p + t
            valid += int(legal(v))
            for w in targets:
                s = distance(v, w)
                hist[len(s)] += 1
                best = min(best, (len(s), v, w, s)) if best else (len(s), v, w, s)
    assert len(set(a + b)) == len(a + b)
    return {
        "layers": d,
        "A": a,
        "B": b,
        "early": early,
        "starts": starts,
        "targets": targets,
        "valid": valid,
        "distance": sorted(hist.items()),
        "best": best,
    }


def layers():
    # Assume any early matching and a legal late completion. Normalize them to
    # identity. Place the two early coincidences first, first left colour zero.
    P = list(permutations(range(6)))
    I = tuple(range(6))

    def mask(p):
        return sum(1 << (6 * i + j) for i, j in enumerate(p))

    reach = {
        p: [
            mask(q)
            for q in P
            if min(len(distance(p + t, q)) for t in ((4, 5), (5, 4))) <= 2
        ]
        for p in permutations(range(4))
    }
    one = list(product(range(3), repeat=2))
    match = [p for p in one if p[0] == p[1]]
    different = [p for p in one if p[0] != p[1]]
    seen = Counter()
    unresolved = []
    for tail in (match, different):
        for row in product(match, different, different, tail, tail):
            A, B = zip((0, 0), *row)
            if tuple(A) > tuple(B):
                continue
            seen["patterns"] += 1
            L = sum(
                1 << (6 * i + j) for i, j in product(range(6), repeat=2) if A[i] == B[j]
            )
            target = [mask(p) for p in P if (L & mask(p)).bit_count() == 3]
            direct = {
                p: [q & L for q in V if (q & L).bit_count() == 3]
                for p, V in reach.items()
                if (L & mask(p)).bit_count() == 2
            }
            for z in {q & L for q in target}:
                # The only same-colour pairs we need to allow are the chosen
                # optimum's and the identity's. All other pairs can be banned.
                forced = z | mask(I)
                seen["tests"] += 1
                if any(
                    (mask(p) & L & ~forced) == 0 and any(v & ~forced == 0 for v in obs)
                    for p, obs in direct.items()
                ):
                    seen["two"] += 1
                    continue
                n, m = resolve(A, B, L, forced, direct)
                seen["secondary"] += n
                if m is None:
                    seen["impossible"] += 1
                else:
                    unresolved.append([A, B, z, m])
    return seen, unresolved


def run(times, inputs):
    # Rows with the same residue are distinct physical starts.
    first = profile(3, [25, 3, 23, 19, 10, 1], [12, 22, 16, 17, 5, 7], 3)
    blocked = profile(2, [7, 5, 0, 1, 16, 25], [14, 10, 6, 19, 34, 43], 4)
    ctl = profile(2, [0, 1, 5, 8], [3, 2, 4, 7], 2)
    assert [z["best"][0] for z in (first, blocked, ctl)] == [3, 3, 2]
    regimes, unresolved = layers()
    return {
        "examples": [first, blocked, ctl],
        "test": regimes,
        "count": len(unresolved),
        "misses": unresolved[:5],
    }


def resolve(A, B, L, forced, direct):
    # A same-colour edge survives if the next trits differ. Every possible
    # repair demands all of its listed edges survive. Try all next-trit
    # values, up to renaming independently in each primary residue class.
    def mask(p):
        return sum(1 << (6 * i + j) for i, j in enumerate(p))

    U = [((mask(p) | q) & L) & ~forced for p, obs in direct.items() for q in obs]
    forbidden = []
    for z in sorted(set(U), key=lambda q: (q.bit_count(), q)):
        if not any((old & z) == old for old in forbidden):
            forbidden.append(z)
    assert 0 not in forbidden
    steps = 0

    def patterns(seq):
        if not seq:
            yield 0
            return
        for values in product(range(3), repeat=len(seq) - 1):
            choices = dict(zip(seq, (0, *values)))
            z = sum(
                1 << (6 * i + j - 6)
                for i in seq
                if i < 6
                for j in seq
                if j >= 6 and choices[i] != choices[j]
            )
            yield z

    cases = []
    for t in range(3):
        pool = [i for i, x in enumerate(A + B) if x == t]
        current = sum(
            1 << (6 * i + j - 6) for i in pool if i < 6 for j in pool if j >= 6
        )
        necessary = forced & L & current
        cases.append(sorted({z for z in patterns(pool) if z & necessary == necessary}))
    for u, v, w in product(*cases):
        steps += 1
        z = u | v | w
        if not any(p & z == p for p in forbidden):
            return steps, z
    return steps, None

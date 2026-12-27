"""Boundary products, true disk motions and the LIV nine-step comparison."""

import json
from collections import Counter, defaultdict
from itertools import combinations, pairwise, permutations, product
from math import gcd

from ..fiftyfour.basingaudit import act, cases, conjugate, example, verify
from ..fiftythree._rings import inverse, reduce_word
from ..fiftytwo.marked import half
from ..liv_pilot import punctures as P


def twist(w, t):
    if t > 0:
        return half(w, t)
    j = -t
    out = []
    for a in w:
        k = abs(a)
        v = (j + 1,) if k == j else (-j - 1, j, j + 1) if k == j + 1 else (k,)
        out.extend(v if a > 0 else inverse(v))
    return reduce_word(out)


def motion(w, seq):
    for t in seq:
        w = twist(w, t)
    return w


def canonical(n):
    return tuple((i,) for i in range(1, n + 1))


def reduce_tuple(T):
    """Factor by adjacent Hurwitz moves. Output chronological substitutions."""
    k = len(T)
    if reduce_word(sum(T, ())) != tuple(range(1, k + 1)):
        return None
    centers = sorted(t[len(t) // 2] for t in T if t and len(t) % 2)
    if centers != list(range(1, k + 1)):
        return None
    if any(t[: len(t) // 2] != inverse(t[len(t) // 2 + 1 :]) for t in T):
        return None
    undo = []
    T = list(T)
    while any(len(x) > 1 for x in T):
        for j, (x, y) in enumerate(pairwise(T), 1):
            t = reduce_word(x + y + inverse(x))
            if len(t) < len(y):
                T[j - 1 : j + 1] = [t, x]
                undo.append(-j)
                break
            t = reduce_word(inverse(y) + x + y)
            if len(t) < len(x):
                T[j - 1 : j + 1] = [y, t]
                undo.append(j)
                break
        else:
            raise ValueError("unreduced boundary")
    assert tuple(T) == canonical(k)
    return tuple(undo)


def realize(T):
    """Recognize a tuple of free-group elements, allowing unreduced spellings."""
    T = tuple(reduce_word(w) for w in T)
    if any(not 1 <= abs(a) <= len(T) for w in T for a in w):
        return None
    certificate = reduce_tuple(T)
    if certificate is not None:
        assert tuple(motion(w, certificate) for w in canonical(len(T))) == T
    return certificate


X = (1, 2, 3, 4, -3)
Y = (1, -3, 2, 3, 4)
Z = (1, 2, 4)
POINTS = ((0, 0), (1, 0), (2, 0), (1, -1), (0, -2), (0, -1))
A, B, C, D, E, F = POINTS
TREE = {
    (A, B): (1,),
    (B, C): (),
    (C, D): (2, 3),
    (D, E): (),
    (E, F): (4,),
    (F, A): (),
    (B, F): (),
    (F, D): (),
    (D, B): (-3,),
}


def chart(H):
    for image in permutations(sorted({a for a, b in H})):
        f = dict(zip(POINTS, image))
        if {(f[a], f[b]) for a, b in TREE} != set(H):
            continue
        # The three side midpoints determine a real affine triangle.
        if not all(
            tuple(2 * v for v in f[x]) == tuple(p + q for p, q in zip(f[y], f[z]))
            for x, y, z in [(B, A, C), (D, C, E), (F, E, A)]
        ):
            continue
        return {(f[a], f[b]): v for (a, b), v in TREE.items()}
    raise ValueError("unexpected chart")


def analyze():
    H = defaultdict(list)
    points = sorted(p for p, *_ in P.cells(3))
    read = P.ray_reader(3, points)
    for w in P.balanced(3):
        edges = P.spatial(w)
        word = read(edges)
        s, k = P.ordered(word)
        H[tuple(sorted(edges))].append((w, edges, dict(s), dict(k), P.conjugacy(word)))
    pos = {P.conjugacy(w): i for i, w in enumerate((X, Z, Y))}
    counts = Counter()
    shapes = set()
    lifts = []
    for h, L in H.items():
        for (u, e, s, a, M), (v, f, t, b, N) in combinations(L, 2):
            assert s == t

            def entry(i, j, a=a, b=b):
                z = a.get((i, j), 0) - b.get((i, j), 0)
                assert z % 2 == 0
                return z // 2

            def divisible(k, d):
                return k == 0 or d != 0 and k % d == 0

            keys = set(a) | set(b)
            assert all(
                divisible(entry(i, j), gcd(s.get(i, 0), s.get(j, 0))) for i, j in keys
            )
            based = all(
                divisible(entry(i, j), s.get(i, 0) - s.get(j, 0)) for i, j in keys
            )
            counts["based_total"] += 1
            counts["based_pure_quadratic"] += int(based)
            if M == N:
                continue
            counts["free_distinct"] += 1
            counts["free_distinct_based_pure_quadratic"] += int(based)
            i, j, k = sorted(s)
            assert all(abs(q) == 1 for q in s.values())
            area = s[i] * entry(j, k) - s[j] * entry(i, k) + s[k] * entry(i, j)
            if area:
                assert abs(area) == 1
                counts["pure_separated"] += 1
                continue
            assert len(set(s.values())) == 1
            J = chart(h)
            p, q = (pos[P.conjugacy(sum((J[ab] for ab in E), ()))] for E in (e, f))
            assert p != q
            z = (-3, -3, -2, -2)
            move = z[2 * p : 2 * q] if q > p else inverse(z[2 * q : 2 * p])
            assert motion((X, Z, Y)[p], move) == (X, Z, Y)[q]
            shapes.add(h)
            lifts.append(["".join(map(str, u)), "".join(map(str, v)), p, q, move])
    counts["lifts"] = len(lifts)
    counts["shapes"] = len(shapes)
    return dict(counts), lifts


def replay(inputs):
    z = json.loads((inputs.parent / "campaign54" / "basingmoves.json").read_text())
    out = {}
    U, V = example()
    for name, p, q in cases(z):
        records = []
        for w, t in ((U, p), (V, q)):
            T = tuple(motion(x, t) for x in canonical(6))
            solved = realize(T)
            v, slots = act(w, t)
            assert act(w, solved) == (v, slots)
            records.append([len(t), solved])
        out[name] = records
    # Return to the actual six-name collision and both signs and positions.
    _u, p, g, r = verify(U, ())
    v, q, h, s = verify(V, tuple(z["crossings"]["pure"][2]))
    assert p == q and g[0] - h[0] == 6
    T = canonical(6)
    for i, j, d in z["based"]["steps"]:
        T = tuple(conjugate(a, i, j, d) for a in T)
    assert realize(T) is None
    return {
        "factorizations": out,
        "old_independent_boundary": reduce_word(sum(T, ())),
        "stabilizations": [r, s],
        "colors": [g, h],
    }


def run(times, inputs):
    # Frozen reference, no earlier LV input needed.
    from ..campaign55 import ARCHIVE

    fixed = replay(ARCHIVE)
    T = ((1,), (-3, 2, 3), (3,), (-3, 4, 3))
    assert realize(T) is None
    assert (
        reduce_word(
            sum((v if i > 0 else inverse(v) for i in X for v in [T[abs(i) - 1]]), ())
        )
        == Y
    )
    records = []
    for n in (0, 2, 4):
        hit, free = [], []
        for t in product((1, 2, 3, -1, -2, -3), repeat=n):
            R = tuple(motion(w, t) for w in canonical(4))
            if any(w[len(w) // 2] != i for i, w in enumerate(R, 1)):
                continue
            assert realize(R) is not None
            v = motion(X, t)
            if v == Y:
                hit.append(t)
            if P.conjugacy(v) == P.conjugacy(Y):
                free.append(t)
        records.append([n, hit, free])
    counts, lifts = analyze()
    return {
        "independent_boundary": reduce_word(sum(T, ())),
        "minimal": records,
        "walks": counts,
        "charts": lifts,
        "old": fixed,
    }

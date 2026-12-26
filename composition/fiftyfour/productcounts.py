"""Independent finite enumeration on two pairs. Compare integer images mod four."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product
from math import prod

import numpy as np

from ._paired import canonical, groups, pack
from .palettes import colors, count, label_data, palette
from .splittings import matrices, number, signed


@cache
def gl4(n):
    if n == 1:
        return [(np.array([[a]]), np.array([[a]])) for a in (1, 3)]
    assert n == 2
    out = []
    for a, b, c, d in product(range(4), repeat=4):
        t = a * d - b * c
        if t % 2:
            out.append(
                (np.array([[a, b], [c, d]]), t * np.array([[d, -b], [-c, a]]) % 4)
            )
    return out


def all_bases(c):
    if c[0] == c[1]:
        yield from gl4(2)
    else:
        for i, j in product((1, 3), repeat=2):
            yield np.diag((i, j)), np.diag((i, j))


def family(c):
    """Deduplicate by the actual four signed projection matrices."""
    done = set()
    for Z, V in all_bases(c):
        for p, q in product(product((1, -1), repeat=2), repeat=2):
            projections = tuple(
                tuple(
                    (
                        Z
                        @ np.diag([int((s, t) == (x, y)) for s, t in zip(p, q)])
                        @ V
                        % 4
                    ).flat
                )
                for x, y in product((1, -1), repeat=2)
            )
            if projections in done:
                continue
            done.add(projections)
            u = np.kron(np.eye(4, dtype=int), Z)
            v = np.kron(np.eye(4, dtype=int), V)
            yield [(s, b @ v % 4, u @ w % 4) for s, b, w in signed(c, p, q)]


def options(F, slots):
    """Enumerate all signed group actions. Keep the actual long entries."""
    freq = Counter()
    universe = set()
    bits = defaultdict(list)
    for k in slots:
        bits[tuple(F[k][0])].append(k)
    axes = []
    for short, J in bits.items():
        B = np.vstack([F[k][1] for k in J])
        W = np.column_stack([F[k][2] for k in J])
        axis = []
        for U, V in gl4(len(J)):
            axis.append([(short, b, w) for b, w in zip(V @ B % 4, (W @ U % 4).T)])
        axes.append(axis)
    for choice in product(*axes):
        row = sorted(
            (
                pack(b),
                pack(w),
                bytes(v % 4 for v in s),
                bytes(b.tolist()),
                bytes(w.tolist()),
            )
            for block in choice
            for s, b, w in block
        )
        key = tuple(row)
        if key not in universe:
            freq[tuple((b, w) for b, w, *_ in row)] += 1
            universe.add(key)
    return universe, freq


def check(c):
    ref = groups(canonical(c))
    term = Counter()
    full = set()
    group = defaultdict(set)
    charts = set()
    profiles = 0
    for F in family(c):
        profiles += 1
        M = matrices(F)
        x = tuple((M[s] % 4).astype("b").tobytes() for s in ref)
        choices = []
        for s in ref:
            D, f = options(F, ref[s])
            if s == 15:
                assert not full.intersection(D)
                full.update(D)
            choices.append(list(f.items()))
        for pick in product(*choices):
            key = tuple(k for k, n in pick)
            term[key] += prod(n for k, n in pick)
            group[key].add(x)
        if x not in charts:
            charts.add(x)
    # Now apply each common intact basis with identity binary reduction.
    images = set()
    Xs = []
    for U, V in gl4(2):
        if np.array_equal(U % 2, np.eye(2)):
            Xs.append((U, V))
            a = np.eye(8, dtype=int)
            b = a.copy()
            for j in (2, 6):
                a[j : j + 2, j : j + 2] = U
                b[j : j + 2, j : j + 2] = V
            for x in charts:
                out = tuple(
                    (a @ np.frombuffer(t, dtype="b").reshape((8, 8)) @ b % 4)
                    .astype("b")
                    .tobytes()
                    for t in x
                )
                assert out not in images
                images.add(out)
    assert len(images) == number([c.count(i) for i in range(4)], 2)
    assert len(term) == 3 ** sum(len(k) == 2 for k in ref.values())

    def vec(x, n):
        return np.array([x >> i & 1 for i in range(n)])

    hist = Counter()
    for row in term:
        F = [
            (vec(s, 4), vec(b, 8), vec(w, 8))
            for s, T in zip(ref, row, strict=True)
            for b, w in T
        ]
        data = label_data(c, F)
        P = [palette(c, data, x) for x in colors(2, data[-1])]
        A, B = count(c, P, 2)
        assert A == len(Xs) * len(group[row]) and B == len(Xs) * term[row]
        hist[len(P), A, B] += 1
    return {
        "corners": list(c),
        "lattice_splittings": profiles,
        "matrices": len(images),
        "paper_lists": len(term),
        "distinct_full": len(full),
        "counts": [[*k, hist[k]] for k in sorted(hist)],
    }


def run(times, inputs):
    # One pair is small enough to store all signed factors separately.
    terms = set()
    for p, q, r in product((1, -1), repeat=3):
        F = signed((0,), (p,), (q,))
        for signs in product((1, -1), repeat=6):
            row = []
            for (s, b, w), t in zip(F, signs, strict=True):
                z = np.array([1, r, 1, r]) * t
                row.extend([tuple(s % 4), tuple(b * z % 4), tuple(w * z % 4)])
            terms.add(tuple(row))
    assert len(terms) == 512
    return {"one_pair": len(terms), "two": [check((0, j)) for j in range(4)]}

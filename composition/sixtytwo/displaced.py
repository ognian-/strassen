"""Feedback after one silent gallery failure. Exact closed intervals and residues."""

from functools import cache, cmp_to_key
from itertools import product

from ..sixty.renewgalleries import vectors
from ..sixtyone.displacedmoves import (
    BANK,
    demand,
    design,
    gallery,
    mul,
    norm,
    positive,
    probe,
    reduce,
    roots,
    sub,
)
from ._write import emit


def windows(m, t, p, U, pinned):
    W, reps, _, ix = design(m, t)
    g = gallery(m)
    D = [demand(m, g[i], s * t) for i, s in W]
    n = len(W)

    def cmp(a, b):
        if a == b:
            return 0
        return 1 if positive(m, sub(a, b)) else -1

    root = min(roots(m, p)) if p else 0
    items = {}
    raw = {}
    for i, (l, r) in enumerate(U):
        V = [probe(d, l, r) for d in D]
        if p:
            C = {}
            for j, u in enumerate(V):
                y = reduce(u, root, p)
                C[y] = C.get(y, 0) | (1 << j)
            blocks = tuple(sorted(C.values()))
        else:
            ords = sorted(range(n), key=cmp_to_key(lambda a, b, V=V: cmp(V[a], V[b])))
            h = 400 * norm(l) * norm(r)
            bits = []
            start = z = 0
            for j, w in enumerate(ords):
                while True:
                    diff = sub(V[w], V[ords[start]])
                    if not positive(m, sub(mul(m, diff, diff), (h, 0))):
                        break
                    z ^= 1 << ords[start]
                    start += 1
                z |= 1 << w
                if j == n - 1 or positive(
                    m,
                    sub(
                        mul(
                            m,
                            sub(V[ords[j + 1]], V[ords[start]]),
                            sub(V[ords[j + 1]], V[ords[start]]),
                        ),
                        (h, 0),
                    ),
                ):
                    bits.append(z)
            blocks = tuple(sorted(bits))
        cover = sum(1 << j for j in range(n) if any(b >> j & 1 for b in blocks))
        assert cover == (1 << n) - 1
        items.setdefault(blocks, i)
        raw[i] = blocks

    # A probe whose every possible belief is contained in some possible belief of another dominates it.
    def better(a, b):
        return all(any(z & w == z for w in b) for z in a)

    good = {
        i: z
        for z, i in items.items()
        if not any(w != z and better(w, z) for w in items)
    }
    if pinned:
        return reps, ix, raw
    return reps, ix, good


def solve(m, t, p, U, pinned=False, words=None):
    reps, ix, W = windows(m, t, p, U, pinned)
    size = 2 * m

    @cache
    def advance(H, d):
        A = set()
        for i, k, r in H:
            A.add((i, (k + (-1) ** k * d) % size, r))
            if r and d:
                A.add((i, k, 0))
        return tuple(sorted(A))

    @cache
    def views(H, j):
        seq = []
        for z in W[j]:
            A = tuple((i, k, b) for i, k, b in H if z >> ix(i, k) & 1)
            if A:
                seq.append(A)
        return tuple(sorted(set(seq), key=lambda q: (-len(q), q)))

    if words is not None:
        origin = tuple((i, 0, 1) for i in reps)

        def trial(free, wordlist):
            @cache
            def ready(H, tail):
                if len({i for i, k, b in H}) == 1:
                    return True
                if not tail:
                    return False
                return any(
                    all(ready(A, tail[1:]) for A in views(advance(H, d), tail[0]))
                    for d in ((-1, 1, 0) if free else (-1, 1))
                )

            wins = [
                w for w in wordlist if all(ready(H, w[1:]) for H in views(origin, w[0]))
            ]
            ready.cache_clear()
            return wins

        return [trial(free, L) for free, L in enumerate(words)]

    def task(full, free):
        def terminal(H):
            return len({i if full else i % 2 for i, k, r in H}) == 1

        @cache
        def win(H, h):
            if terminal(H):
                return ()
            if not h:
                return None
            # A common current chamber and sign erase the starting distinction.
            if full and len({(i, ix(i, k)) for i, k, b in H}) != len(
                {ix(i, k) for i, k, b in H}
            ):
                return None
            for d in (-1, 1, 0) if free else (-1, 1):
                K = advance(H, d)
                for j in W:
                    if all(win(A, h - 1) is not None for A in views(K, j)):
                        return d, j

        origin = tuple((i, 0, 1) for i in reps)
        for h in range(1, 10):
            roots = [
                j
                for j in ([1] if pinned else W)
                if all(win(A, h - 1) is not None for A in views(origin, j))
            ]
            if roots:
                break
        if not roots:
            return None
        M = []

        @cache
        def dump(H, h):
            if terminal(H):
                return -1
            d, j = win(H, h)
            ids = [dump(A, h - 1) for A in views(advance(H, d), j)]
            M.append([d, j, ids])
            return len(M) - 1

        start = [dump(A, h - 1) for A in views(origin, roots[0])]
        win.cache_clear()
        return [h, roots, start, M]

    return [len(W), *[task(a, b) for a, b in product((False, True), repeat=2)]]


def run():
    data = []
    words = [list(product((1, 2), repeat=h)) for h in (5, 4)]
    for m, t, p in product((5, 6), (11, 31), (0, 59, 61)):
        words = solve(m, t, p, BANK, True, words)
        data.append([m, t, p, solve(m, t, p, BANK, True), list(map(len, words))])
    hard = solve(5, 11, 0, list(product(vectors(4), repeat=2)))
    return {"clients": data, "full": hard, "words": [W[:4] for W in words]}


if __name__ == "__main__":
    emit(run)

"""Positive edit sets for every historical installation and its one-live-bit neighbourhood."""

from collections import Counter
from functools import cache

from ..fiftythree._installs import scenarios
from ._dispatch import Station


def sources():
    base = list(scenarios())

    def empty(I):
        return [[t, P, [] if t == 16 else R] for t, P, R in I]

    unmarked = [empty(I) for I in base if any(t == 16 and P == [199] for t, P, R in I)]
    assert len(base) == 16 and len(unmarked) == 6
    return base + unmarked + [base[0][:1], empty(base[5])]


def indices(q):
    while q:
        bit = q & -q
        q ^= bit
        yield bit.bit_length() - 1


def spans(values):
    """For each edit mask keep the whole half-open budget interval where minimal."""
    items = sorted((n, k) for k, n in values.items())
    # Sort by price then mask. A subset at equal price comes first.
    users = Counter()
    for i, (_, k) in enumerate(items):
        for j in indices(k):
            users[j] |= 1 << i
    all_masks = (1 << len(items)) - 1
    for i, (n, k) in enumerate(items):
        subset = all_masks ^ (1 << i)
        for j, rows in users.items():
            if not (k >> j & 1):
                subset &= ~rows
            if not subset:
                break
        end = items[(subset & -subset).bit_length() - 1][0] if subset else 1038
        if n < end:
            yield k, n, end


def frontier(values, seen=None):
    if seen is not None:
        V = {}
        for mask, n in values.items():
            key = mask & seen
            V[key] = min(V.get(key, 1038), n)
        values = V
    rows = [[] for _ in range(28)]
    for k, j, h in spans(values):
        for n in range(j, h):
            rows[n - 1010].append(k)
    return tuple(tuple(sorted(row)) for row in rows)


class Repairs:
    def __init__(self):
        p = self.p = Station()
        self.addresses = sorted(p.where)
        self.id = {q: 1 << j for j, q in enumerate(self.addresses)}
        self.prefix = self.pack(q for q in self.addresses if q[1] < 246)
        self.options = [i for t, i in p.parts if t == 4 and i != 319]
        self.layouts = {}
        self.relevant = 0
        for w in [199, 319]:
            for j in self.options:
                K = self.splits(j, w)
                terms = []
                for Q, S, v in p.terms:
                    if Q <= K:
                        assert v == 1
                        terms.append(self.pack(S))
                        self.relevant |= terms[-1]
                self.layouts[j, w] = tuple(terms)
        self.prices = cache(self._prices)
        self.variants = cache(self._variants)

    def pack(self, S):
        return sum(self.id[r] for r in S)

    def unpack(self, Y):
        return frozenset(self.addresses[j] for j in indices(Y))

    @staticmethod
    def splits(j, w):
        return frozenset(((4, 319), (4, j), (16, w), (64, 245)))

    def source(self, I):
        tags = {t for t, V, R in I}
        parts = frozenset((t, j) for t, V, R in I for j in V)
        live = self.pack(self.p.active(parts))
        Y = self.pack((t, i, j) for t, V, R in I for i, j in R)
        assert not Y & ~live
        force = 243 if (4, 243) in parts else 0
        w = 199 if (16, 199) in parts else 319
        # Uninstalled arms are free. All second destinations on these
        # two splits simultaneously dominate every other completion.
        absent = {(t, j) for t, j in [(16, 319), (64, 245)] if t not in tags}
        Y |= self.pack(self.p.active(absent))
        return force, w, Y, live

    def _variants(self, force, w, Y):
        # A minimal change only turns on additional requirements. It is
        # exactly the union needed by some of the resulting monomials.
        choices = {}
        for j in [force] if force else self.options:
            L = self.layouts[j, w]
            extra = sorted({h & ~Y for h in L})
            S = {0}
            for h in extra:
                if h:
                    S.update({q | h for q in S})
            choices[j] = {q: self.p.base - sum(not m & ~(q | Y) for m in L) for q in S}
        return choices

    def _prices(self, force, w, Y):
        V = {}
        for Q in self.variants(force, w, Y).values():
            for z, k in Q.items():
                if z in V:
                    assert V[z] == k
                V[z] = k
        return frontier(V, self.prefix), frontier(V)

    def book(self, force, w, Y):
        return self.prices(force, w, Y & self.relevant)

    def target(self, force, w, Y, z):
        A = self.unpack(Y | z)
        J = {j for t, j in self.p.support(A) if t == 4 and j != 319}
        assert len(J) <= 1
        j = force or next(iter(J), 243)
        K = self.splits(j, w)
        assert self.p.support(A) <= K
        return K, A

    def inactive(self, I, j):
        """Migration only. A stale stored 1 at an uninstalled destination."""
        force, w, Y, live = self.source(I)
        assert not live >> j & 1 and self.addresses[j][0] in {t for t, K, R in I}
        dest = self.p.where[self.addresses[j]]
        V = {}
        for a, L in self.variants(force, w, Y & self.relevant).items():
            present = dest in self.splits(a, w)
            for q, n in L.items():
                z = q & ~(1 << j) if present else q | 1 << j
                V[z] = min(V.get(z, 1038), n)
        return frontier(V, self.prefix), frontier(V)


def domination(p):
    # Check every possible choice of the other arms. Delete a missing arm's
    # positive terms to bound the maximum loss on replacing that arm.
    from itertools import product

    def one(mask, fixed):
        choices = [
            [j for t, j in p.parts if t == v and (v != 4 or j != 319)]
            for v in [4, 16, 64]
        ]
        for k, t in enumerate([4, 16, 64]):
            if t != 4 and t not in mask:
                choices[k] = fixed[t]
        terms = Counter()
        for Q, S, c in p.terms:
            if c > 0 and any(t in mask for t, j in Q):
                terms[Q] += c
        hist = Counter()
        for j, u, v in product(*choices):
            K = {(4, 319), (4, j), (16, u), (64, v)}
            credit = sum(k for h, k in terms.items() if h <= K)
            assert credit <= 6 * len(mask)
            hist[credit] += 1
        return sorted(hist.items())

    for g in [(16, 319), (64, 245)]:
        assert sum(c for Q, S, c in p.terms if Q == {g}) == 6
        assert all(g not in Q or Q == {g} for Q, S, c in p.terms)
    fixed = {16: [199, 319], 64: [245]}
    return [[mask, one(mask, fixed)] for mask in [[16], [64], [16, 64]]]

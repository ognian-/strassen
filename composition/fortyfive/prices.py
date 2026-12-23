"""Reconstruct every one-error H4 triple and compare full delivery bills."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations_with_replacement, permutations, product

from ..fortytwo.crossing import measure, sites


def run(times, inputs, compare=None):
    S = range(4)
    h = tuple((-1) ** ((i & j).bit_count()) for i, j in product(S, repeat=2))
    terms = defaultdict(list)
    factors = {}
    for x, y, s in product(sites(4), sites(4), (-1, 1)):
        z = tuple(s * a * b for a in x for b in y)
        factors[z] = (x, y)
        terms[sum(1 << j for j, v in enumerate(z) if v)].append(z)

    @cache
    def allowed(m, e, b):
        return [
            (t, b - q)
            for t in terms[m]
            if (q := sum(t[j] != h[j] for j in range(16) if e >> j & 1)) <= b
        ]

    triples = set()
    counts = Counter()
    for a, b, c in combinations_with_replacement(sorted(terms), 3):
        if a ^ b ^ c != 65535:
            continue
        counts["odd"] += 1
        for x, _ in allowed(a, a & ~(b | c), 0):
            for y, _ in allowed(b, b & ~(a | c), 0):
                for z, _ in allowed(c, c & ~(a | b), 0):
                    counts["trials"] += 1
                    errors = [
                        (i // 4, i % 4, d)
                        for i, (f, g, k, t) in enumerate(zip(h, x, y, z))
                        if (d := f - g - k - t)
                    ]
                    if len(errors) == 1:
                        assert abs(errors[0][-1]) == 4
                        triples.add((tuple(sorted((x, y, z))), tuple(errors)))
    pairs = []
    for a in sorted(terms):
        b = a ^ 65535
        if b not in terms or b < a:
            continue
        for x, u in allowed(a, a, 3):
            for y, v in allowed(b, b, u):
                assert not v
                pairs.append(
                    (
                        (x, y),
                        tuple(
                            (i // 4, i % 4, f - g - k)
                            for i, (f, g, k) in enumerate(zip(h, x, y))
                            if f != g + k
                        ),
                    )
                )
    assert len(pairs) == 32
    if compare:
        return compare(pairs, sorted(triples), factors)
    hist = Counter()
    examples = {}
    for p, q in product(permutations(S), repeat=2):

        @cache
        def star(t):
            x, y = factors[t]
            return measure([[x[i] for i in p], [y[j] for j in q]])

        def bill(z):
            ts, E = z
            return sum(star(t) for t in ts) + sum(
                abs(d) * (1 + abs(p.index(i) - q.index(j))) for i, j, d in E
            )

        C, D = min(map(bill, pairs)), min(map(bill, triples))
        hist[C, D, p == q] += 1
        examples.setdefault(
            (C, D), [p, q, min(pairs, key=bill), min(sorted(triples), key=bill)]
        )
    return dict(
        counts=dict(counts),
        pairs=len(pairs),
        triples=len(triples),
        hist=sorted(hist.items()),
        examples=sorted(examples.items()),
    )

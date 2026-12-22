"""One-sided query certificates on legal named interiors shared by both modes."""

from random import Random
from collections import defaultdict, Counter
from ..thirtythree.stems import named
from .common import past


def panel(children, fixed, states, f, cut, ban, must, keys):
    rng = Random(34125)
    rows = []

    def comb(seq, additions):
        u = seq[0]
        v = states[u]
        for t in seq[1:]:
            u |= t
            v, _ = f.join(v, states[t])
            additions.append(u)
        return u, v

    for j in range(100000):
        seq = list(children)
        rng.shuffle(seq)
        additions = []
        k = 1 if j < 20000 else rng.randrange(2, len(seq) - 1)
        a, h = comb(seq[:k], additions)
        b, w = comb(seq[k:], additions)
        u = a | b
        v, _ = f.join(h, w)
        additions.append(u)
        if not ban.intersection(additions):
            assert (
                u == cut
                and must <= fixed | set(additions)
                and len(fixed | set(additions)) == 94
            )
            prices = [
                p + f.empty(v & k).bit_count() - f.empty(k).bit_count()
                for p, k in map(keys.get, range(1, 19))
            ]
            winners = tuple(i for i, c in enumerate(prices, 1) if c == min(prices))
            rows.append((winners, prices, additions))
    # Under the shared all-zero reply on variable clades a single probe
    # eliminates at most one member of a disjoint packing.
    packs = []
    for family in sorted({r[0] for r in rows}):
        used = set()
        group = []
        for w, p, q in rows:
            if w == family and not used.intersection(q[:-1]):
                used.update(q[:-1])
                group.append([p, q])
        packs.append([family, group])
    for w, group in packs:
        for prices, q in group:
            assert len(q) == 17
            assert all(
                (u & v) in (0, u, v) for u in set(q) | fixed for v in set(q) | fixed
            )
    packs.sort(key=lambda t: -len(t[1]))
    pairs = [
        [i, j, min(len(a), len(b))]
        for i, (w, a) in enumerate(packs)
        for j, (z, b) in enumerate(packs[:i])
        if not set(w) & set(z)
    ]
    return dict(
        children=children,
        ban=sorted(ban),
        must=sorted(must),
        fixed=sorted(fixed),
        counts=sorted(Counter(t[0] for t in rows).items()),
        packs=packs,
        disjoint=pairs,
    )


def run(times, inputs):
    # Train halfspaces on alternating sites, predict by transitive closure only.
    out = {}
    for mode, cases in past(32, "stems").items():
        x = cases[-1]
        edges = x["halfspaces"]["edges"]
        vertices = sorted({i for a, b, c, d in edges for i in [a, c]})
        searches = []
        for parity in [0, 1]:
            train = set(vertices[parity::2])
            known = {(i, a, j, b) for i, a, j, b in edges if i in train or j in train}
            rest = set(map(tuple, edges)) - known
            facts = known | {(j, b, i, a) for i, a, j, b in known}
            signs = defaultdict(set)
            for i, a, j, b in facts:
                signs[i].add(a)
            predicted = {}
            for i, a, j, b in facts:
                for k, s, other, t in facts:
                    if k == j and b != s and i != other:
                        predicted[i, a, other, t] = (k, b, s)
            assert all(
                e in rest | facts or (e[2], e[3], e[0], e[1]) in rest for e in predicted
            )
            searches.append(
                [
                    sorted(train),
                    len(known),
                    len(rest),
                    sorted((e, predicted[e]) for e in rest if e in predicted),
                ]
            )
        out[mode] = searches
    return dict(readers=named(panel), discovery=out)

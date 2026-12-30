"""What do smaller exemption sets determine in the first separation?"""

from functools import cache
from itertools import combinations, permutations

from .first import bits, designs, labels, subsets

U = 63
PAIRS = subsets(U, 2)
TRIPLES = subsets(U, 3)


def market():
    by_pair = {}
    for pattern, _ in designs(6):
        copies = {
            tuple(
                sorted(sum(perm[j.bit_length() - 1] for j in bits(x)) for x in pattern)
            )
            for perm in permutations(bits(U))
        }
        for geometry in sorted(copies):
            ordinary = tuple(q for q in PAIRS if not any(q & t == q for t in geometry))
            by_pair.setdefault(ordinary, []).append(geometry)
    return by_pair


def savings(g, c):
    if c == U:
        return 3
    for q in PAIRS:
        if q & c == q and all(q & l != q or l & c == l for l in g):
            return 2
    return int(bool(c))


def response(geometries):
    n = len(geometries)
    result = {}
    for c in range(U + 1):
        prices = [savings(g, c) for g in geometries]
        if len(set(prices)) == 1:
            continue
        assert set(prices) == {1, 2}
        result[c] = sum(
            1 << j for j, z in enumerate(prices) if z == (2 if c in PAIRS else 1)
        )
    assert set(result) == set(PAIRS + TRIPLES)
    return result, (1 << n) - 1


def adaptive(queries, u):
    @cache
    def solve(s, h):
        if s.bit_count() == 1:
            return s.bit_length() - 1
        if s.bit_count() > 1 << h:
            return None
        ranked = sorted(
            (max(a.bit_count(), (s ^ a).bit_count()), k, a)
            for k, q in queries.items()
            if (a := s & q) and a != s
        )
        for large, k, a in ranked:
            if large > 1 << (h - 1):
                break
            b = s ^ a
            x = solve(b, h - 1)
            if x is None:
                continue
            y = solve(a, h - 1)
            if y is not None:
                return [labels(k), x, y]
        return None

    for h in range(1, len(queries) + 1):
        tree = solve(u, h)
        if tree is not None:
            return [h, tree, solve.cache_info().currsize]
    raise AssertionError


def fixed(queries, u, control):
    # First distinguish the two geometries on every matching.
    # No pair test can help here. Each triple can help six matchings.
    matching = (1 << 15) - 1
    flags = {
        k: sum(1 << j for j in range(15) if q & (3 << (2 * j)))
        for k, q in queries.items()
        if k in TRIPLES
    }
    assert all(v.bit_count() == 6 for v in flags.values())

    def or_all(maps):
        z = 0
        for x in maps:
            z |= x
        return z

    def refine(blocks, k):
        hit = queries[k]
        return tuple(
            v for b in blocks for v in [b & hit, b & ~hit] if v.bit_count() > 1
        )

    # Work up to relabelling of the six sites. Quotient the split
    # into pair and triple questions first by the smaller family.
    ps = {p: i for i, p in enumerate(PAIRS)}
    ts = {p: i for i, p in enumerate(TRIPLES)}

    def actions(table):
        for perm in permutations(bits(U)):
            yield tuple(
                table[sum(perm[j.bit_length() - 1] for j in bits(p))] for p in table
            )

    sym = tuple(actions(ts))

    @cache
    def representatives(t):
        kept = []
        pending = {
            sum(1 << i for i in ids)
            for ids in combinations(range(20), t)
            if or_all(flags[TRIPLES[i]] for i in ids) == matching
        }
        while pending:
            w = min(pending)
            ix = [j.bit_length() - 1 for j in bits(w)]
            pending.difference_update(sum(1 << perm[j] for j in ix) for perm in sym)
            kept.append(tuple(TRIPLES[i] for i in ix))
        return kept

    def finish(blocks, start, left):
        if not blocks:
            return ()
        if not left or any(b.bit_count() > 1 << left for b in blocks):
            return None
        for k in range(start, len(ps) - left + 1):
            v = refine(blocks, PAIRS[k])
            if v != blocks and (z := finish(v, k + 1, left - 1)) is not None:
                return (PAIRS[k], *z)
        return None

    failed = []
    # Distinct output rows on h tests require >=2N-2-h ones. The
    # uniform control adds one positive per pair measurement.
    for h in range(1, 16):
        for t in range(3, h + 1):
            if (6 + control) * (h - t) + 6 * t < 2 * u.bit_count() - 2 - h:
                continue
            for i, group in enumerate(representatives(t)):
                blocks = (u,)
                for k in group:
                    blocks = refine(blocks, k)
                z = finish(blocks, 0, h - t)
                if z is not None:
                    return [h, list(map(labels, group + z)), failed, i + 1]
            failed.append([h, t, len(representatives(t))])
    raise AssertionError


def run(times, inputs):
    coll = market()
    ambiguous = [(q, v) for q, v in sorted(coll.items()) if len(v) > 1]
    assert all(
        len(q) == 3 and len(v) == 2 and all(len(g) == 4 for g in v)
        for q, v in ambiguous
    )
    cases = [g for _, pair in ambiguous for g in pair]
    answer = {
        "classes": len(coll),
        "population": sum(map(len, coll.values())),
        "ambiguity": [
            [list(map(labels, q)), [list(map(labels, g)) for g in v]]
            for q, v in ambiguous
        ],
    }
    for control in [False, True]:
        g = cases + ([()] if control else [])
        queries, u = response(g)
        tree = adaptive(queries, u)
        installed = fixed(queries, u, int(control))
        answer["control" if control else "quadrilaterals"] = {
            "adaptive": tree,
            "fixed": installed,
        }
    return answer


def indistinguishable(family):
    """Produce adversarial twin plans for a proposed installed list of exemptions."""
    classes = market()
    candidates = [
        g for _, pair in sorted(classes.items()) if len(pair) == 2 for g in pair
    ]
    indexed = {}
    for g in candidates:
        signature = tuple(savings(g, c) for c in family)
        if signature in indexed:
            return [list(map(labels, t)) for t in (indexed[signature], g)], signature
        indexed[signature] = g
    return None

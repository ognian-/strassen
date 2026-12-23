"""Natural joins of finite witness assignments, and a projected associahedron."""

from collections import defaultdict, Counter
from itertools import product


def join(left, right):
    """Sets of labelled assignments as frozensets of (port,value).

    Port equality means the same typed occurrence. Intermediate slots stay present.
    Include distinct witness IDs as private ports when rows can have multiplicity.
    """
    return {a | b for a in left for b in right if len(dict(a | b)) == len(a | b)}


def gate(a, b, c):
    return {
        frozenset(((a, i), (b, j), (c, (i + j) % 7)))
        for i, j in product(range(7), repeat=2)
    }


def compose(r, s):
    return {(a, c) for a, b in r for u, c in s if b == u}


def pentagon(n=7):
    if n < 3 or n % 2 == 0:
        raise ValueError("odd order >=3 required")

    # Five vertices of the associahedron in cyclic order. Each vertex sees
    # only its two intermediate sign orbits, plus a shared outer boundary.
    def q(t):
        return min(t % n, -t % n)

    groups = defaultdict(set)
    for a, b, c, d in product(range(n), repeat=4):
        boundary = tuple(map(q, (a, b, c, d, a + b + c + d)))
        u, v, w, p, r = map(q, (a + b, b + c, c + d, a + b + c, b + c + d))
        groups[boundary].add(((u, p), (v, p), (v, r), (w, r), (u, w)))
    counts = Counter()
    first = {}
    masks = range(1, 8) if n == 7 else ()
    repairs = Counter({str(i): 0 for i in masks})
    for boundary, rows in sorted(groups.items()):

        def edge(i, j):
            return {(t[i], t[j]) for t in rows}

        direct = edge(0, 3)
        long = compose(compose(edge(0, 1), edge(1, 2)), edge(2, 3))
        short = compose(edge(0, 4), edge(4, 3))
        assert direct <= long and direct <= short
        A, B, C, D, Z = boundary
        exceptional = B == C and min(A, B, D) > 0 and Z in {q(A + D), q(A - D)}
        assert len(long - direct) == 2 * int(exceptional)
        # Compare all fixed binary partitions of the four sum orbits at n=7.
        for i in masks:
            joined = set()
            for flag in (False, True):
                part = [t for t in rows if bool(i >> t[0][0] & 1) == flag]

                def step(j):
                    return {(t[j], t[j + 1]) for t in part}

                joined |= compose(compose(step(0), step(1)), step(2))
            assert direct <= joined <= long
            repairs[str(i)] += int(joined != direct)
        forced = set()
        for u in {t[0][0] for t in rows}:
            part = [t for t in rows if t[0][0] == u]

            def typed(j):
                return {(t[j], t[j + 1]) for t in part}

            forced |= compose(compose(typed(0), typed(1)), typed(2))
        counts["with_first"] += int(forced != direct)
        for label, failed in (
            ("long", long != direct),
            ("short", short != direct),
            ("pentagon", long != short),
        ):
            if failed:
                counts[label] += 1
                first.setdefault(
                    label,
                    dict(
                        boundary=boundary,
                        actual=sorted(direct),
                        long=sorted(long),
                        short=sorted(short),
                    ),
                )
    assert counts["long"] == 2 * (n // 2) ** 3
    assert counts["short"] == counts["with_first"] == 0
    return dict(boundaries=len(groups), counts=counts, first=first, fixed_tests=repairs)


def run():
    a, b, c = gate("a", "b", "u"), gate("u", "c", "v"), gate("v", "d", "z")
    histories = join(join(a, b), c)
    assert histories == join(a, join(b, c)) and len(histories) == 7**4
    diag = {frozenset((("u", b), ("v", b))) for b in (0, 1)}
    different = {frozenset((("u", b), ("v", 1 - b))) for b in (0, 1)}
    forget = join(*[{frozenset(((p, b),)) for b in (0, 1)} for p in ("u", "v")])
    return dict(
        histories=len(histories),
        diagonal=len(join(diag, different)),
        marginal=len(join(forget, different)),
        quotient=pentagon(),
        other={str(i): pentagon(i)["counts"] for i in (3, 5, 9, 11)},
    )

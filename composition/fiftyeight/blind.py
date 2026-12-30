"""Two geometries agree on every pair. Can the installer use one policy?"""

from .first import schedule
from .measure import U, bits, labels, market, savings


def actions(g, free):
    r = savings(g, free)
    return [
        t
        for t in range(U + 1)
        if t & free == t
        and t.bit_count() == r
        and (r != 3 or t not in g)
        and (r != 2 or all(t & l != t or l & free == l for l in g))
    ]


def study(a, b):
    common = {}
    later = {}
    for c in range(U + 1):
        x, y = actions(a, c), actions(b, c)
        both = set(x) & set(y)
        common[c] = both
        bothchoices = [
            p
            for p in range(U + 1)
            if p.bit_count() <= 3 and all(any(not p & t for t in z) for z in [x, y])
        ]
        later[c] = bothchoices
        if not both:
            assert len(set(map(int.bit_count, x + y))) == 2
        else:
            assert len(bothchoices) > 0

    # A common initial history followed by individual final completions.
    blind = {
        p: sum(1 << c for c in later if p in later[c])
        for p in range(U + 1)
        if p.bit_count() <= 3
    }
    unequal = [c for c in common if not common[c]]
    assert len(unequal) == 8
    # A single common final omission may spend at most one extra.
    joint = {}
    for c, items in common.items():
        candidates = items or set(bits(c))
        assert candidates
        joint[c] = candidates
    shared = {
        p: sum(1 << c for c in joint if any(not p & t for t in joint[c])) for p in blind
    }
    return {
        "unknown_until_stop": schedule(6, blind, blind[0]),
        "final_common_at_best_worst_premium": schedule(6, shared, shared[0]),
        "differing": list(map(labels, unequal)),
    }


def run(times, inputs):
    coll = market()
    q = next(
        v
        for k, v in coll.items()
        if len(v) == 2 and list(map(labels, k)) == ["ab", "cd", "ef"]
    )
    return {"lines": [list(map(labels, g)) for g in q], **study(*q)}

"""Replay extremal erasures on actual meridians, closures and both stabilizations."""

from collections import Counter

from ..fiftythree._markov import close, move, point, stabilize
from ..fiftythree._rings import (
    diff,
    forget,
    inverse,
    material,
    parts,
    reading,
    reduce_word,
    trace,
)
from ..fiftythree.necklaces import basing
from ..fiftytwo.marked import half
from ..fortyseven.common import get
from .basingmoves import example
from .common import old
from .stemcolors import CENTER, STEM, projected, read, shared


def act(w, t):
    # Apply adjacent substitutions and put the puncture colors back.
    slots = list(range(1, 7))
    for k in t:
        j = abs(k)
        slots[j - 1], slots[j] = slots[j], slots[j - 1]
        if k > 0:
            w = half(w, k)
        else:
            result = []
            for a in w:
                i = abs(a)
                q = (j + 1,) if i == j else (-j - 1, j, j + 1) if i == j + 1 else (i,)
                result.extend(q if a > 0 else inverse(q))
            w = reduce_word(result)
    return tuple(slots[abs(i) - 1] * (1 if i > 0 else -1) for i in w), slots


def conjugate(w, i, j, d):
    assert i != j
    u = ((j + 1) if d >= 0 else -(j + 1),) * abs(d)
    return reduce_word(
        sum((u + (a,) + inverse(u) if abs(a) == i + 1 else (a,) for a in w), ())
    )


def full(i, j, d):
    return (*range(j, i + 1, -1), d * (i + 1), d * (i + 1), *range(-i - 2, -j - 1, -1))


def cases(z):
    h = z["crossings"]
    yield "split", h["two"][0][2][2], h["two"][0][3][2]
    yield "second", [], h["one"][0][2]
    yield "first", h["one"][1][2], []
    yield "pure", [], h["pure"][2]
    # The pair turn increments commute on this reading. Permute the
    # optimal multiset to keep the actual free word short.
    steps = z["turns"]["steps"]
    seq = sum((full(*steps[i]) for i in (0, 1, 4, 3, 2, 5, 6)), ())
    yield "turns", [], reduce_word(seq)


def verify(w, t):
    value, slots = act(w, t)
    assert parts(value)[0] == parts(w)[0]
    v = reading(value, 7)
    signals = [
        shared(v, {4, 5}),
        read(projected(v, 0), CENTER),
        read(projected(v, 4), STEM),
    ]
    rows = []
    for last in (False, True):
        top, word = point(w, 6, last)
        beta = tuple(-i if last else (-i - 1 if i > 0 else -i + 1) for i in t)
        a, b = move(top, word, beta)
        q, r, s = close(a, b)
        assert q == [value] and r == tuple(range(7)) and not s
        for sign in (-1, 1):
            u, perm, steps = close(*stabilize(a, b, sign))
            assert u == [value] * (1 + last) and len(steps) == 1 - last
            rows.append([last, sign, len(b) + 1, perm, len(u), len(steps)])
    return value, slots, signals, rows


def run(times, inputs):
    z = get("basingmoves", inputs)
    X, Y = example()
    dx, dy = parts(X)[0], parts(Y)[0]
    assert dx == dy
    base = diff(X, Y, 7)
    assert len(forget(base)) == 12
    sample = {}
    audit = Counter()
    for name, u, v in cases(z):
        A, p, g, s = verify(X, u)
        B, q, h, t = verify(Y, v)
        gap = diff(A, B, 7)
        assert gap and not forget(gap) and g[0] - h[0] == 6
        pure = p == q == list(range(1, 7))
        if pure:
            assert g[1] - h[1] == 6
            assert g[2] - h[2] == 3 * 6
        for last, sign, n, perm, c, r in s + t:
            audit[last, sign, c, r] += 1
        sample[name] = {
            "lengths": [len(A), len(B)],
            "letters": [u, v],
            "permutations": [p, q],
            "values": [g, h],
            "named": len(gap),
            "checks": [s, t],
        }
    # Partial conjugations are based-meridian changes, not adjacent gates.
    B = Y
    for i, j, d in z["based"]["steps"]:
        B = conjugate(B, i, j, d)
    assert parts(B)[0] == dy and not forget(diff(X, B, 7))
    assert shared(diff(X, B, 7), {4, 5}) == 6
    # The six-turn identity uses different cubics. Replay separately.
    key, words, weights = basing()
    assert [list(key), [[list(w), *t] for w, *t in words], list(weights)] == old(
        "necklaces"
    )["independent"]
    controls = []
    for common in (False, True):
        i = 5 if common else 7
        a, b = material((1, 2, 0), [(i,), (i + 1,), ()], common)
        c = diff(a, b, 7)
        assert c and bool(forget(c)) == common
        controls.append([common, len(c), len(forget(c))])
    return {
        "start": [X, Y, len(trace(dx, dx))],
        "checks": sorted(audit.items()),
        "samples": sample,
        "based": [len(B), len(diff(X, B, 7))],
        "six": [key, weights],
        "disjoint": controls,
    }

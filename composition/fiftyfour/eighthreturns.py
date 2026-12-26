"""Three anonymous eighth-degree readings and two full-array collisions."""

from functools import lru_cache
from itertools import product

from ..fiftythree._markov import close, point, stabilize
from ..fiftythree._rings import (
    forget,
    inverse,
    magnus,
    material,
    reduce_word,
    square,
    template,
    total,
    trace,
)
from ..fiftythree.necklaces import stat
from ..fortyseven.common import get
from ..route_words import commutator
from .basingaudit import act, conjugate
from .basingmoves import example

KEYS = tuple(tuple(map(int, s)) for s in ("00102021", "00120021", "00120201"))


@lru_cache(maxsize=8)
def readings(w):
    g = magnus(w, 5)
    assert all(not u or len(u) >= 3 for u in g)
    d, e, f = ({u: x for u, x in g.items() if len(u) == j} for j in (3, 4, 5))
    return (
        trace(d, d),
        total((2, trace(d, e))),
        total((1, trace(e, e)), (2, trace(d, f))),
    )


def delta(x, y):
    return total((1, x), (-1, y))


def three(w):
    W = forget(readings(w)[2])
    return tuple(W.get(k, 0) for k in KEYS)


def interpolate():
    # A power a and one relative conjugation k. Any term on this triple
    # has two occurrences of every letter before the extra degree.
    ledger = []
    for a in range(-2, 3):
        w = commutator(((1 if a >= 0 else -1),) * abs(a), commutator((2,), (3,)))
        for z, k in product(range(3), (-1, 0, 1)):
            x = next(v for v in range(3) if v != z)
            q = three(conjugate(w, x, z, k))
            assert q == (0, a**4 - a * a, 0)
        ledger.append([a, q])
    B = template(True)[1]
    assert [B[k] for k in KEYS] == [4, -2, 4]
    return ledger


def compare(x, y):
    named = []
    values = []
    for u, v in zip(readings(x), readings(y), strict=True):
        assert forget(u) == forget(v)
        named.append(len(delta(u, v)))
        values.append([len(forget(u)), sum(map(abs, forget(u).values()))])
    assert not named[0]
    return [len(x), len(y), named, values, three(x)]


def twists(summary):
    X, Y = example()
    data = summary["crossings"]
    cases = [
        ((), ()),
        ((), data["pure"][2]),
        ((), data["one"][0][2]),
        (data["one"][1][2], ()),
        (data["two"][0][2][2], data["two"][0][3][2]),
    ]
    result = []
    for u, v in cases:
        a, b = act(X, u)[0], act(Y, v)[0]
        x, y = three(a), three(b)
        assert x == (8, -4, 8) and y == (0, 0, 0)
        result.append([len(u), len(v), x, y])
    return result


def correction(w, c):
    out = []
    for j in w:
        u = c if abs(j) == 2 else inverse(c) if abs(j) in (4, 6, 7) else ()
        out.extend((*u, j, *inverse(u)))
    return reduce_word(out)


def same():
    p = (2, 3, 0, 1)
    X, Y = material(p, [(6, -7), (), (), ()], True)
    H = commutator((1,), (3,))
    u, v = conjugate(X, 5, 0, 2), conjugate(Y, 6, 0, 2)
    y = correction(v, H)
    assert correction(y, inverse(H)) == v
    pair = compare(u, y)
    C = template(True)[2]

    # The two changes have exactly complementary effects.
    def difference(a, b):
        return forget(delta(readings(a)[2], readings(b)[2]))

    change = difference(y, v)
    assert change and difference(X, Y) == total((16, C), (1, change))
    assert difference(u, v) == change
    checks = []
    for word, last, sign in product((u, y), (True, False), (-1, 1)):
        z, _perm, steps = close(*stabilize(*point(word, 7, last), sign))
        assert z == [word] * (1 + last)
        checks.append([len(word), last, sign, len(z), len(steps)])
    return {
        "start": [X, Y],
        "transported": [u, y],
        "matched": pair,
        "residual": len(change),
        "stabilized": checks,
    }


def gap():
    # The first block has a balanced two-letter stem. The other blocks have
    # empty stems and equal inversion counts.
    C = template(True)[2]
    x, y = material((1, 0), [(4, -5), ()], True)
    samples = []
    for t in (0, 1, 2):
        a, b = conjugate(x, 3, 0, t), conjugate(x, 4, 0, t)
        A, B = map(readings, (a, b))
        assert forget(A[0]) == forget(B[0]) and forget(A[1]) == forget(B[1])
        q = forget(delta(A[2], B[2]))
        assert q == total((-8 * t, C))
        samples.append([t, len(q)])
    P = (1, 2, 3, 4, 0, 5)
    Q = (1, 2, 0, 4, 5, 3)
    actual = []
    words = []
    for j, p in enumerate((P, Q)):
        perm = (1, 0) + tuple(2 + k for k in p)
        x, y = material(perm, [(10, -11)] + [()] * 7, True)
        a = conjugate(x, 9 + j, 0, 1)
        vals = stat(perm)
        assert vals[:2] == (5, 22 - 8 * j)
        assert sum(u**2 for i, k, u, v, r in square(p)) == 4
        actual.append([p, stat(p), vals])
        words.append((a, y))
    paired = [compare(a, b) for a, b in zip(*words, strict=True)]
    return {"samples": samples, "cases": actual, "checks": paired}


def run(times, inputs):
    result = {
        "triples": interpolate(),
        "crossings": twists(get("basingmoves", inputs)),
        "same": same(),
        "gap": gap(),
    }
    readings.cache_clear()
    return result

"""Absolute trace on a guarded reduced word and inventory at a gallery."""

from fractions import Fraction
from functools import cache
from itertools import combinations, product

from ..fiftynine.gocstep import I, S, T, basis, mm, purchase
from ..sixtythree.guards import LETTERS, gram, legal
from ._surround import whole
from ._write import emit

D = dict(zip(LETTERS, [(6, 7), (-3, -2), (18, 19), (9, 10)], strict=True))


def triple(a, b, c):
    def m(r, k, l):
        return a[r] * (b[k] * c[l] - b[l] * c[k])

    return tuple(
        (-1) ** i * (m(j, k, l) + m(k, l, j) + m(l, j, k))
        for i in range(4)
        for j, k, l in [sorted(set(range(4)) - {i})]
    )


def panel(a):
    assert a in "gh"
    return ["gggh", "gghh", "ghGh", "ghhh", "gHgh", "gHGh"]


def corners(a, b, cores):
    A, B, C, E = triple(*(gram(w) for w in cores))
    return [
        4 * E * x + B * x * y - 16 * C - 4 * A * y
        for x in D[b]
        for y in D[a.swapcase()]
    ]


def check():
    for w in LETTERS:
        a, b, c, d = gram(w)
        assert a * d - b * c == 1 and (a % 7, b % 7, c % 7, d % 7) == (6, 0, 0, 6)
        u, v = D[w.swapcase()]
        i, j = D[w]
        assert u < Fraction(-4 * d, c) < v
        assert i < Fraction(4 * a, c) < j
        for x in [u, v]:
            assert i < Fraction(4 * a * x + 16 * b, c * x + 4 * d) < j
    out = {}
    for a, b in product("gh", repeat=2):
        vs = [corners(a, b, t) for t in combinations(panel(a), 3)]
        assert all(min(u) > 0 or max(u) < 0 for u in vs)
        extra = ["ggggh", "ggghh", "gghgh", "gghGh", "ggHgh", "ghggh", "ghghh"]
        more = [corners(a, b, t) for t in combinations(extra, 3)]
        assert all(min(u) > 0 or max(u) < 0 for u in more)
        out[a + b] = {
            "panel": panel(a),
            "least": min(abs(x) for t in vs for x in t),
            "extended": extra,
            "long_least": min(abs(x) for t in more for x in t),
        }
    for l, r in product(LETTERS, repeat=2):
        assert any(
            all(legal(r + a + w + b + l) for w in panel(a))
            for a, b in product("gh", repeat=2)
        )
    return out


def gallery():
    names = ["", "s", "t", "st", "ts", "sts"]

    def end(v, w):
        for c in w:
            v = mm(v, S if c == "s" else T)
        return v

    v = [end(I, w) for w in names]
    A = [purchase(i, I) for i in v]

    @cache
    def space(erased, mask):
        if not mask:
            return basis([x for j, x in enumerate(A[0]) if j != erased])[0]
        k = mask.bit_length() - 1
        return basis(A[k], space(erased, mask ^ (1 << k)))[0]

    def walk(state, w):
        e, m, j = state
        t = len(space(e, m))
        for c in w:
            j = v.index(end(v[j], c))
            m |= 1 << j
        return (e, m, j), len(space(e, m)) - t

    def close(e, m, j):
        return len(space(e, m | 1)) - len(space(e, m))

    def explore(init):
        seen = {init: ""}
        todo = [init]
        for x in todo:
            for c in "st":
                y, _ = walk(x, c)
                if y not in seen:
                    todo.append(y)
                    seen[y] = seen[x] + c
        return seen

    def quotient(X, steps, finish, relative):
        cls = dict.fromkeys(X, 0)
        profile = []
        while True:
            pre = {}

            def key(x, cls=cls):
                prices = []
                branches = []
                for w in steps:
                    y, c = walk(x, w)
                    prices.append(c + finish(*y) - finish(*x))
                    branches.append(cls[y])
                return tuple(branches) + (
                    prices[0] - prices[1] if relative else tuple(prices),
                )

            new = {x: pre.setdefault(key(x), len(pre)) for x in X}
            profile.append(len(pre))
            if cls == new:
                return profile[:-1] or [1]
            cls = new

    out = {}
    X = {}
    for e in range(-1, 7):
        states = explore((e, 0, 0))
        X.update(states)
        out[str(e)] = {"raw": len(states), "comparisons": {}}
        for x, w in states.items():
            items = []
            for b in ["sts", "tst"]:
                y, c = walk(x, b)
                items.append([c, c + close(*y)])
            out[str(e)]["comparisons"][w] = items

    @cache
    def code(e, m):
        M = space(e, m)
        return tuple(
            j for j, L in enumerate(A) if len(basis(L, M)[0]) == len(M)
        ), tuple(j for j, t in enumerate(A[0]) if not basis([t], M)[1])

    out["classes"] = {
        "total": len(X),
        "with_location": len({(code(e, m), j) for e, m, j in X}),
        "spans": len({code(e, m) for e, m, _ in X}),
    }
    for mode, F in (
        ("open", lambda *_: 0),
        ("home", close),
        ("all", lambda e, m, j: len(space(e, 63)) - len(space(e, m))),
    ):
        out["whole_" + mode] = whole(X, walk, F, code)
        out["classes"][mode] = [
            quotient(X, steps, F, r)
            for steps, r in (
                ("st", False),
                (["sts", "tst"], True),
                (["sts", "tst"], False),
                ("st", True),
            )
        ]
    return out


def run():
    return {"gallery": gallery(), "panel": check()}


if __name__ == "__main__":
    emit(run)

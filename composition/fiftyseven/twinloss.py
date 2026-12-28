"""Two announced losses. Project the first exit indicators to actual window measurements."""

from math import gcd

from ..fiftysix._signed import setup
from ..fortyseven.common import get
from ._defect import Dual, Repairs

REQUIRES = ("exits", "erased")


def pair(a, i=3, j=11):
    x, y = a.values[i], a.values[j]
    assert x % 2 == y % 2 == a.odd
    return (x - y) // 2, x


def det(u, v):
    return u[0] * v[1] - v[0] * u[1]


def active(v):
    x, y = v
    return x % 2 + 2 * (y % 2)


def extending(path, answer):
    signed = [u for j, u in path]
    return gcd(*(det(u, answer) for u in signed))


def solve(solver, p, h, limit=7, i=3, j=11):
    assert i in solver.dual.free and j in solver.dual.free and i != j
    todo = {(p, h, ()): ()}
    seen = set()
    sizes = []
    first = {}
    near = {}
    private = {}
    for _ in range(limit):
        seen.update(todo)
        sizes.append(len(todo))
        wave = {}
        for (u, t, columns), path in todo.items():
            for a, v, s, q in solver.children(u, t):
                r = pair(q, i, j)
                word = (*path, (a, r))
                m = active(r)
                if m:
                    first.setdefault(m, word)
                    for e in (1, 2, 3):
                        if (m & e).bit_count() == 1:
                            private.setdefault(e, word)
                extra = extending(path, r)
                if extra:
                    near.setdefault("Q", word)
                    if extra % 2:
                        near.setdefault("binary", word)
                    if gcd(extra, *(det(b, c) for b in columns for c in columns)) == 1:
                        near.setdefault("Z", word)
                        if any(abs(det(b, r)) == 1 for b in columns):
                            near.setdefault("two", word)
                if "two" not in near:
                    d = tuple(
                        sorted(
                            set(columns)
                            | ({min(r, tuple(-x for x in r))} if any(r) else set())
                        )
                    )
                    key = (v, s, d)
                    if key not in seen:
                        wave.setdefault(key, word)
        if "two" in near:
            break
        todo = wave
    assert len(private) == 3 and len(near) == 4
    return {
        "states": sizes,
        "public": near,
        "private": [[z, private[z]] for z in (1, 2, 3)],
        "rows": sorted(first.items()),
    }


def disclosure(solver, p, h):
    # Three clients may ask for a single binary evaluation. A fourth
    # requires the integral pair. The individual prices are <=3 here.
    out = solve(solver, p, h)
    prices = [len(w) for _, w in out["private"]] + [len(out["public"]["Z"])]
    assert max(prices) == 3 and min(prices) == 2
    plans = [set() for _ in prices]

    def go(t, u, history, word):
        for a, v, s, z in solver.children(u, t):
            w = (*word, a)
            r = pair(z)
            for i in range(3):
                if len(w) == prices[i] and (active(r) & (i + 1)).bit_count() == 1:
                    plans[i].add(w)
            H = (*history, r)
            if len(w) == 3:
                if gcd(*(det(x, y) for x in H for y in H)) == 1:
                    plans[3].add(w)
            else:
                go(s, v, H, w)

    go(h, p, (), ())
    assert all(plans)
    out["common"] = [
        sorted(set.intersection(*[{a[:k] for a in b} for b in plans])) for k in (1, 2)
    ]
    out["private_count"] = list(map(len, plans))
    return out


def run(times, inputs):
    old = get("erased", inputs)
    triangle = get("exits", inputs)["triangle"]
    dual = Dual(map(tuple, old["B"]))
    solver = Repairs(dual, setup(8)[3])
    return {
        "triangle": triangle,
        "retained": [pair(dual.read(dual.basis[i])) for i in (3, 11)],
        "ends": [
            disclosure(solver, tuple(e["order"]), e["height"]) for e in old["ends"]
        ],
    }

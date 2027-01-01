"""Reverse tests from prescribed cubic parity and the exact six-role cut change."""

from functools import cache, reduce
from itertools import combinations
from operator import xor
from random import Random

from ..sixtyfour.fresh import mask, solve
from ._write import emit
from .fresh import PAIRS, QUADS, TRIPLES, WORDS, assess, data, face, incl

SPECIAL = ["0123", "0145", "2367", "4567"]
SUPPORTS = QUADS + [s for s in SPECIAL for _ in range(2)]
B24 = [incl(p, QUADS) for p in PAIRS]
B34 = [incl(t, QUADS) for t in TRIPLES]
row = cache(mask)


def literal(a, b, s):
    return a + b + "".join(q for q in s if q not in a + b)


def trade(opts, rng):
    F = [(row(a), row(b)) for a, b in opts]
    ans = solve([a ^ b for a, b in F], reduce(xor, [a for a, _ in F]))
    if ans is None:
        return None
    y, null = ans
    z = y ^ reduce(xor, [q for q in null if rng.randrange(2)], 0)
    return [opt[z >> i & 1] for i, opt in enumerate(opts)]


def marks(W):
    p, t = [reduce(xor, z) for z in zip(*(data(w) for w in W), strict=True)]
    return {"p": p, "t": t, "t_weight": t.bit_count()}


def evaluate(W):
    d = assess(W)
    if d is None:
        return None
    assert list(map(face, W)) == SUPPORTS and d["pairs"]
    i, j = d["pairs"][0]
    kept = [row(w) for k, w in enumerate(W) if k not in (i, j)]
    assert len(kept) - len(solve(kept)[1]) == 69
    return dict(
        words=W,
        dimensions=d["dimensions"],
        shortest=d["shortest"],
        distinct=d["distinct"],
        loss=[i, j],
        **marks(W),
    )


def mins(r):
    if r == 1:
        return ["0" + a + b for g in ("123", "4567") for a, b in combinations(g, 2)]
    return [t for t in TRIPLES if set(t) <= set("012") or set(t) <= set("34567")]


def prescribe(triples, rng):
    pool = [s for s in QUADS if s not in SPECIAL]
    target = {}
    for t in triples:
        cand = [s for s in pool if set(t) <= set(s)]
        if not cand:
            return None
        s = rng.choice(cand)
        target[s] = t
        pool.remove(s)
    while pool:
        s = rng.choice(pool)
        pool.remove(s)
        cand = [q for q in pool if len(set(s) & set(q)) == 3]
        if cand:
            q = rng.choice(cand)
            pool.remove(q)
            target[s] = target[q] = "".join(sorted(set(s) & set(q)))
    opts = []
    for s in QUADS:
        if s in target:
            t = target[s]
            b = next(u for u in s if u not in t)
            opts.append([literal(a, b, s) for a in rng.sample(t, 2)])
        else:
            opts.append(["o" + s] * 2)
    for s in SPECIAL:
        a, c, b, _ = rng.sample(s, 4)
        opts.extend([[literal(a, b, s)] * 2, [literal(c, b, s)] * 2])
    return trade(opts, rng)


def singles(W):
    t0 = marks(W)["t"]
    tried = passed = 0
    for w in W:
        if w[0] == "o":
            continue
        for b in w:
            if b == w[1]:
                continue
            t = (
                t0
                ^ data(w)[1]
                ^ (1 << TRIPLES.index("".join(sorted(v for v in w if v != b))))
            )
            target = reduce(xor, [v for i, v in enumerate(B34) if t >> i & 1], 0)
            tried += 1
            if solve(B24, target) is not None:
                passed += 1
    return [tried, passed]


def minimal(r):
    rng = Random(r)
    goal = mins(r)
    for i in range(200):
        W = prescribe(goal, rng)
        if W is None:
            continue
        d = evaluate(W)
        if d:
            assert d["t"] == sum(1 << TRIPLES.index(t) for t in goal)
            return {"trial": i, "forced": goal, "changes": singles(W), "result": d}
    raise AssertionError("exhausted")


def move():
    arcs = ["23", "34", "42", "56", "67", "75"]
    switches = {}
    for u, v in arcs:
        s = "01" + "".join(sorted(u + v))
        switches[s] = (literal(u, "0", s), literal(v, "1", s))
    return switches


def mixed():
    rng = Random(7)
    moved = move()
    groups = {
        s: [w for w in WORDS if face(w) == s and w not in moved.get(s, ())]
        for s in QUADS
    }
    for i in range(200):
        bags = {
            s: rng.sample(g, 2 * (SUPPORTS.count(s) - int(s in moved)))
            for s, g in groups.items()
        }
        opts = [
            [moved[s][0]] * 2
            if j < 70 and s in moved
            else [bags[s].pop(), bags[s].pop()]
            for j, s in enumerate(SUPPORTS)
        ]
        W = trade(opts, rng)
        if not W:
            continue
        before = evaluate(W)
        if not before:
            continue
        W1 = [
            moved[s][1] if j < 70 and s in moved else w
            for j, (s, w) in enumerate(zip(SUPPORTS, W, strict=True))
        ]
        after = evaluate(W1)
        if after:
            assert before["p"] ^ after["p"] == incl("0", PAIRS) ^ incl("1", PAIRS)
            return {"trial": i, "before": before, "after": after}
    raise AssertionError("exhausted")


def run():
    return {"one": minimal(1), "three": minimal(3), "six": mixed()}


if __name__ == "__main__":
    emit(run)

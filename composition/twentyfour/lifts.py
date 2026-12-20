"""Child obstructions as an affine map into the cokernel of a fixed derivative."""

from collections import Counter

from ..twentythree.lifts import ARCHIVE, b, c
from .common import get


def reduce_by(cols):
    pivot = {x.bit_length(): x for x in b.t.basis(cols)}

    def reduce(x):
        r = 0
        while x:
            k = x.bit_length()
            if k not in pivot:
                r |= 1 << (k - 1)
            x ^= pivot.get(k, 1 << (k - 1))
        return r

    return reduce


def syndrome(sol, row, target, level, reduce):
    q = c.replay(c.SHAPE, row)
    mask = 0
    for i, (v, x) in enumerate(zip(q, target, strict=True)):
        assert (v - x) % (1 << level) == 0
        mask |= ((v - x) >> level & 1) << i
    return reduce(mask)


def tower(recipe, target, fixed):
    gen = [c.representatives(c.SHAPE, recipe)]
    steps = []
    counts = [1]
    expected = None
    for k in range(1, 6):
        nxt = []
        hist = Counter()
        passed = 0
        for row in gen:
            s = c.digit(c.SHAPE, row, target, precision=k, fixed=fixed)
            if s.dual is not None:
                hist["failed"] += 1
                continue
            passed += 1
            q, D = c._normalize(s, recipe)
            reduce = reduce_by(sum(1 << j for j in v) for v in s.columns)

            def change(r, m):
                return s.change(r, dict.fromkeys(c.indices(m), 1))

            def next_error(r):
                return syndrome(s, r, target, k + 1, reduce)

            if k >= 2:
                # The mixed terms carry 2^(2k), so they vanish modulo 2^(k+2).
                # XOR carries in a correction lie in the derivative image.
                start = next_error(change(row, q))
                effects = [next_error(change(row, q ^ d)) ^ start for d in D]
                rk = len(b.t.basis(effects))
                predicted = 0 if reduce_by(effects)(start) else 1 << (len(D) - rk)
            hits = 0
            for j in range(1 << len(D)):
                x = q
                guess = start if k >= 2 else None
                for idx in c.indices(j):
                    x ^= D[idx]
                    if k >= 2:
                        guess ^= effects[idx]
                t = change(row, x)
                actual = next_error(t)
                if k >= 2:
                    assert actual == guess
                hits += not actual
                nxt.append(t)
            if k >= 2:
                assert hits == predicted
            hist[f"{len(D)}/{rk if k >= 2 else '-'}/{hits}"] += 1
        if expected is not None:
            assert expected == passed
        expected = sum(n * int(h.split("/")[-1]) for h, n in hist.items() if "/" in h)
        steps.append(hist)
        gen = nxt
        counts.append(len(gen))
    return dict(
        counts=counts,
        steps=steps,
        next_parents=expected,
        witness=gen[0] if gen else None,
    )


def mul(x, y, m):
    return [[sum(a * b for a, b in zip(u, v)) % m for v in zip(*y)] for u in x]


def lift(A):
    n = len(A)
    eye = [[int(i == j) for j in range(n)] for i in range(n)]
    G = eye
    assert mul(A, G, 2) == eye
    changes = []
    for q in (4, 16, 256):
        B = mul(A, G, q)
        h = mul(G, [[2 * x - y for x, y in zip(u, v)] for u, v in zip(eye, B)], q)
        assert mul(h, A, q) == mul(A, h, q) == eye
        assert all((x - y) ** 2 % q == 0 for u, v in zip(h, G) for x, y in zip(u, v))
        changes.append(sum(x != y for u, v in zip(h, G) for x, y in zip(u, v)))
        G = h
    return G, changes


def rank3(A):
    rows = {}
    for v in A:
        for i, k in enumerate(v):
            k = v[i] % 3
            if k:
                if i not in rows:
                    rows[i] = [x * k % 3 for x in v]
                    break
                v = [(a - k * b) % 3 for a, b in zip(v, rows[i])]
    return len(rows)


def cuts(t):
    out = []
    for record in t:
        row = record["best"]
        if not row:
            continue
        answers = []
        for i, frame in enumerate(row["frames"]):
            a = [[(u & v).bit_count() for v in frame] for u in row["projection"]]
            g, steps = lift(a)
            answers.append([i, rank3(a), steps, g if i in record["ids"] else None])
        out.append(dict(ids=record["ids"], cuts=record["cuts"], answers=answers))
    return out


def run(times, inputs):
    panel = get("lifts", ARCHIVE)
    old = get("lifts")
    trials = {}
    for k in ["no_second", "presentation"]:
        t = panel["products"]["cases"][k]
        target = c.bits(c.SHAPE, t["tensor"])
        tag = str(t["trial"])
        trials[tag] = []
        for i, fixed in enumerate([True, False]):
            block = []
            for r, control in zip(t["recipes"], old["digits"][tag][i], strict=True):
                a = tower(tuple(map(tuple, r)), target, fixed)
                assert a["counts"][:-1] == control["counts"]
                block.append(a)
            trials[tag].append(block)
    return dict(products=trials, cuts={k: cuts(v) for k, v in old["cuts"].items()})

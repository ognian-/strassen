"""Minimum adaptive cost of deciding one vertex sum after free sign comparisons."""

from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._ratios import menu, words
from .closing import compile_solver


def check(p, Q, K, tree):
    reader = iter(tree)

    def step(H):
        assert H
        i = next(reader)
        if i < 0:
            assert {z for _, _, z in H} == {-1 - i}
            return 0, 0
        a, b, x, weight = Q[i]
        L = [[], []]
        for W, u, t in H:
            L[int(W[a] * x % p == W[b])].append((W, u, t))
        hi, lo = zip(*(step(J) for J in L), strict=True)
        return weight + max(hi), 1 + max(lo)

    height = step(K)
    assert next(reader, None) is None
    return height


def census(solver, p, d):
    Q = menu(p, d)
    blocks = words(p, d, Q, tuple(range(d)))
    interesting = [(u, K) for u, K in blocks.items() if len({x[-1] for x in K}) > 1]
    text = ""
    for _, K in interesting:
        text += f"{len(K)} {len(Q)}\n"
        text += " ".join(str(x[-1]) for x in Q) + "\n"
        text += "".join(f"{z} {h}\n" for _, h, z in K)
    output = check_output([solver, "7000000", "16"], text=True, input=text)
    raw = iter(output.splitlines())
    records = []
    hist = Counter()
    for u, K in interesting:
        work = []
        for j in range(17):
            t, visits, states, good, *w = map(int, next(raw).split())
            assert t == j
            work.append((visits, states))
            if good:
                break
        assert good and w
        price, actions = check(p, Q, K, w)
        assert price == t
        records.append([u, len(K), sum(r[-1] for r in K), t, actions, work, w])
        hist[t] += len(K)
    assert next(raw, None) is None
    hist[0] = (p - 1) ** (d - 1) - sum(hist.values())
    return {
        "vertex": p,
        "degree": d,
        "classes": len(blocks),
        "prices": sorted(hist.items()),
        "cycles": max(hist),
        "active_blocks": records,
    }


def run(times, inputs):
    with TemporaryDirectory() as h:
        solver = compile_solver(h, "_decide")
        return [census(solver, p, d) for p in (2, 3, 5, 7, 11) for d in (3, 4)]

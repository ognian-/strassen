"""The reserve drops with the depth left to search."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import product
from math import isqrt
from pathlib import Path

from ..fiftysix.roundlimit import batch, patterns


@cache
def limits(m, flexible=False):
    a, d = (3, 2) if flexible else (6, 5)
    b = max(6, 1 + isqrt((a * m - 1) // d) if m else 0)
    k = max(4, 1 + isqrt(b - 1))
    L = 1 + isqrt(isqrt(b**3 - 1))
    assert (L - 1) ** 4 < b**3 <= L**4
    return b, k, L


def run_read(n, answer, flexible=False):
    def clean(w, k):
        m = n - len(w)
        k = max(0, k)
        assert k <= m
        doubles = min(k, m - k) if flexible else 0
        pairs, left = divmod(m - k - doubles, 5)
        for g in [1] * (k - doubles) + [2] * doubles + [2, 3] * pairs + [1] * left:
            a = answer(batch(w, g, False), "truth")
            w += next(x for x, r in patterns(g).items() if r == a)
        return w, True

    w = ""
    d = s = 0
    chain = 2
    while True:
        t = len(w)
        m = n - t
        b, k, L = limits(m, flexible)
        finish = m < L + k
        if d and (finish or d >= b + L):
            g = min(d, L)
            assert m >= g
            i = t - d
            reply = answer(
                tuple(w[:u] + "1" for u in range(i, i + g)),
                "final" if finish else "partial",
            )
            if reply != tuple(map(int, w[i : i + g])):
                return clean(w[:i], 2 * d - s + g)
            s -= g
            d -= g
            chain = 2
            continue
        if finish:
            break
        boot = s < b
        if s < 2:
            g, use = 1, False
        elif boot:
            g, use = 2, d == s
        elif d > s - 4:
            g, use = min(k, chain), True
        else:
            g, use = (2 if s == b else 3), False
        P = batch(w, g, use)
        assert len(P) <= s + 1
        reply = answer(P, "bootstrap" if boot else "chain" if use else "full")
        chain = 2
        if use:
            if -1 in reply or sum(reply) > 1:
                return clean(w, 1)
            if any(reply):
                x = "0" * reply.index(1) + "1"
            else:
                x = "0" * g
                if not boot:
                    chain = min(k, 3 if g == 2 else 2 * g)
        else:
            x = next((x for x, v in patterns(g).items() if reply == v), None)
            if x is None:
                return clean(w, 1)
        w += x
        s += 2 * len(x) - len(P)
        d = len(x) - x.rfind("1") if "1" in x else d + len(x)
        assert d <= s and (boot or s >= b)
    while len(w) < n:
        a, b = answer((w + "1", w + "1"), "pair")
        if a < 0 or a != b:
            return clean(w, n - len(w))
        w += str(a)
    return w, False


def witness(word, stats, flexible=False):
    n = len(word)

    def trial(address=-1, error=0):
        pos = rounds = 0

        def ask(P, mode):
            nonlocal pos, rounds
            reply = [int(word.startswith(x)) for x in P]
            if pos <= address < pos + len(P):
                stats[mode, error] += 1
                j = address - pos
                reply[j] = -1 if error else 1 - reply[j]
            pos += len(P)
            rounds += 1
            return tuple(reply)

        w, spent = run_read(n, ask, flexible)
        assert w == word and pos + (4 if spent else 7) <= 2 * n + 7
        return pos, rounds

    cost, r = trial()
    worst = max((trial(i, j)[1], i, j) for i in range(cost) for j in (0, 1))
    return [cost, r, *worst]


def run(flexible=False):
    data = []
    for n in (7, 44, 81, 163):
        inputs = (
            map("".join, product("01", repeat=n))
            if n == 7
            else [
                "0" * n,
                "1" * n,
                ("001" * n)[:n],
                ("01" * n)[:n],
                "0" * (n - 1) + "1",
            ]
        )
        stats = Counter()
        rows = [witness(s, stats, flexible) for s in inputs]
        data.append(
            [n, limits(n, flexible), rows, [(*u, v) for u, v in sorted(stats.items())]]
        )
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

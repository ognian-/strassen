"""Price class codes on ordered, contiguous binary cuts and on literal input streams."""

from itertools import pairwise
from math import comb

from ._hall import states
from .hallcut import code, count


def width(n):
    return (n - 1).bit_length()


def cost(m, n, detail=False):
    a = comb(m + 1, 2)
    s = [states(m, n, t) + int(t >= 2) for t in range(n + 1)]
    w = list(map(width, s))
    b = width(a)
    for t, N in enumerate(s):
        q = N - int(t >= 2)
        assert count(m + 1, 0, n - t + 1, m - n) == q
        if detail:
            for i in sorted({0, q // 2, q - 1}):
                assert code(m, n, t, word=code(m, n, t, index=i)) == i

    # Read a literal leaf and encode it. Complete each operand before the next.
    # No destructive merge, old inputs remain live until output is complete.
    tree = [0, b + w[1]]
    plan = []
    choices = {}
    for t in range(2, n + 1):
        choices = {}
        for i in range(1, t):
            j = t - i
            choices[i] = max(tree[i], w[i] + tree[j], w[i] + w[j] + w[t])
        tree.append(min(choices.values()))
        plan.append(min(choices, key=choices.get))

    def select(data):
        v = min(data)
        return [v, [i + 1 for i, c in enumerate(data) if c == v]]

    # Contiguous intervals at the root, prices symmetric except for evaluation order.
    pair = [(w[i], w[n - i]) for i in range(1, n)]
    msg = [max(x) for x in pair]
    packet = [sum(x) for x in pair]
    one = [w[i] for i in range(1, n)]
    out = {
        "n": n,
        "m": m,
        "site_address": b,
        "cut_address": width(n - 1),
        "one": select(one),
        "widest": select(msg),
        "sum": select(packet),
        "peak": select(list(choices.values())),
        "half": [msg[n // 2 - 1], packet[n // 2 - 1], choices[n // 2]],
        "stream": max(u + b + v for u, v in pairwise(w)),
        "rows": m * width(m + 1),
    }
    if detail:
        # Distinct table types, rows packed in lex order. No unused bit strings.
        types = {(0, 1)}

        def add(t):
            if t == 1:
                return
            i = plan[t - 2]
            j = t - i
            types.add(tuple(sorted((i, j))))
            add(i)
            add(j)

        add(n)
        assert out["peak"][0] == tree[-1]
        stream = sum(a * s[i] * w[i + 1] for i in range(n))
        tables = [
            [i, j, w[i + j] * (a if not i else s[i] * s[j])] for i, j in sorted(types)
        ]
        out.update(
            states=s,
            widths=w,
            first=plan,
            peak_by_cut=list(choices.values()),
            tables=tables,
            tree_bits=sum(row[2] for row in tables),
            stream_bits=stream,
        )
    return out


def run(times, inputs):
    sample = [
        cost(m, n, True) for n in [5, 6, 9, 12, 16, 24, 32, 64] for m in (n, n + n // 2)
    ]
    cases = []
    for n in range(2, 42):
        for m in range(n, 2 * n + 1):
            c = cost(m, n)
            roots = set(c["peak"][1])
            either = roots | {n - i for i in roots}
            cases.append(
                [
                    m,
                    n,
                    *[c[a][0] for a in ("one", "widest", "sum", "peak")],
                    c["stream"],
                    *[
                        int(bool(either.intersection(c[a][1])))
                        for a in ("one", "widest", "sum")
                    ],
                    *c["half"],
                ]
            )
    return {"sample": sample, "cases": cases}

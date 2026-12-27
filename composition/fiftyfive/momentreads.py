"""Individual register purchases for the two fixed physical schedules."""

from functools import cache
from itertools import combinations
from math import comb

from ..fiftyfour._sender import PAIRS, PROBE, trade
from ..fiftyfour.common import past
from ..liv_pilot.codes import MESSAGES, channel

ORDER = "01022313324"
JOINT = "01133454430"


def tail(g, values, short):
    # A two-colouring after contracting equal probe addresses.
    R = {}
    for m in MESSAGES:
        if m not in short:
            R.setdefault(values[m], set()).update(values[j] for j in g[m] - set(short))
    assert not set(R) & {values[j] for j in short}
    labels = {}
    for u in R:
        if u in labels:
            continue
        labels[u] = 1
        L = [u]
        while L:
            v = L.pop()
            for w in sorted(R[v]):
                if w not in labels:
                    labels[w] = 3 - labels[v]
                    L.append(w)
                assert labels[w] != labels[v]
    return "".join("0" if m in short else str(labels[values[m]]) for m in MESSAGES)


def family(seq):
    w, rows, g = channel(seq)
    assert len(set(w.values())) == 20 and max(map(len, rows.values())) == 2
    if seq == JOINT:
        name, *books = past(54, "shortclasses")["joint"]["20"]["01122343320"]
        assert name == seq
        z = trade(PROBE)
        goals = [60, 58, 58]
    else:
        assert seq == ORDER
        z = trade(PAIRS[0])
        values = {m: x % 81 for m, x in w.items()}
        books = [
            tail(g, values, T)
            for T in (
                (13, 26, 28, 35, 38, 41, 50, 52),
                (13, 21, 26, 28, 35, 38, 41, 50),
                (13, 22, 25, 28, 35, 37, 42, 50),
            )
        ]
        goals = [64, 60, 60]
    priors = [tuple(2 + t * x for x in z) for t in (0, 1, -1)]
    for book, p, goal in zip(books, priors, goals, strict=True):
        assert sum((1 + (a != "0")) * v for a, v in zip(book, p, strict=True)) == goal
        assert all(
            len({book[MESSAGES.index(m)] for m in group}) == len(group)
            for group in rows.values()
        )
    return tuple(w.values()), priors, books


def registers(W):
    displays = {}
    for j in (1, 3, 5, 9, 27, 81, 243, 729):
        displays[f"T{j}"] = [comb(x, j) % 3 for x in W]
    for j in range(1, 6):
        displays[f"K{j}"] = [comb(x, j) for x in W]
    for a in (1, -1):
        for j in range(6):
            displays[f"P{a:+d}/{j}"] = [
                sum(comb(i, j) * a ** (i - j) for i in range(j, 11) if x >> i & 1)
                for x in W
            ]
    return displays


def encode(v):
    a, b = min(v), max(v)
    h = (b - a).bit_length()
    return tuple(
        sum((((x - a) >> k) & 1) << i for i, x in enumerate(v))
        for k in reversed(range(h))
    )


def fixed(A, goal):
    pairs = [(i, j) for i, j in combinations(range(len(goal)), 2) if goal[i] != goal[j]]
    full = (1 << len(pairs)) - 1
    all_masks = {}
    for name, row in enumerate(A):
        m = 0
        for d, col in enumerate(row, 1):
            m |= sum(
                1 << l for l, (i, j) in enumerate(pairs) if (col >> i ^ col >> j) & 1
            )
            if m:
                all_masks[m] = min(all_masks.get(m, (1000,)), (d, name))
    choices = sorted((d, j, m) for m, (d, j) in all_masks.items())
    cut = [tuple(r for r in choices if r[2] >> i & 1) for i in range(len(pairs))]
    order = sorted(range(len(cut)), key=lambda i: len(cut[i]))
    single = all_masks.get(full)

    @cache
    def visit(M, D):
        if not M:
            return ()
        if not D:
            return None
        i = next(i for i in order if M >> i & 1)
        for d, j, x in cut[i]:
            if d > D:
                break
            v = visit(M & ~x, D - d)
            if v is not None:
                return ((d, j), *v)
        return None

    for d in range(sum(map(len, A)) + 1):
        result = visit(full, d)
        if result is not None:
            assert len({j for _, j in result}) == len(result)
            visit.cache_clear()
            return single, d, result
    raise ValueError


def adaptive(A, goal, prior, limit):
    levels = sorted(set(goal))
    masks = [sum(1 << i for i, y in enumerate(goal) if y == x) for x in levels]

    @cache
    def classes(S):
        return tuple(j for j, m in enumerate(masks) if m & S)

    @cache
    def weight(S):
        return sum(x for i, x in enumerate(prior) if S >> i & 1)

    @cache
    def visit(S, used, D):
        keys = classes(S)
        if len(keys) == 1:
            return (0, 0, (keys[0],))
        if len(keys) > 2**D or D == 0:
            return None
        best = None
        for j, row in enumerate(A):
            q = used[j]
            for d in range(q, min(q + D, len(row))):
                R = S & row[d]
                if not R or R == S:
                    continue
                L = S ^ R
                r = d - q + 1
                if max(len(classes(L)), len(classes(R))) <= 1 << (D - r):
                    u = used[:j] + (d + 1,) + used[j + 1 :]
                    a = visit(L, u, D - r)
                    if a is not None:
                        b = visit(R, u, D - r)
                        if b is not None:
                            z = (
                                r * weight(S) + a[0] + b[0],
                                r + a[1] + b[1],
                                (j, r, a[2], b[2]),
                            )
                            if best is None or z < best:
                                best = z
                break
        return best

    for depth in range((len(levels) - 1).bit_length(), limit + 1):
        t = visit((1 << len(goal)) - 1, (0,) * len(A), depth)
        if t:
            w, m, tree = t
            visit.cache_clear()
            return depth, w, m, tree
    raise ValueError


def replay(row, goal, prior, A):
    _single, fix, mix, depth, w, _m, T = row
    levels = sorted(set(goal))
    books = {}
    bills = []
    for i, answer in enumerate(goal):
        v = tuple((col >> i) & 1 for d, j in mix for col in A[j][:d])
        assert len(v) == fix and books.setdefault(v, answer) == answer
        pos = [0] * len(A)
        q = T
        while len(q) > 1:
            j, r, lft, rgt = q
            pos[j] += r
            q = rgt if (A[j][pos[j] - 1] >> i) & 1 else lft
        assert levels[q[0]] == answer
        bills.append(sum(pos))
    assert (
        max(bills) == depth
        and sum(a * b for a, b in zip(bills, prior, strict=True)) == w
    )
    return bills


def study(W, priors, books):
    displays = registers(W)
    out = {}
    joint = tuple(zip(*books, strict=True))
    for name, count in (("T", 8), ("TKP", 19), ("both", 25)):
        A = [encode(v) for v in list(displays.values())[:count]]
        catalog = {}
        for task, target, i in (
            ("rank", W, 0),
            ("neutral", books[0], 0),
            ("plus", books[1], 1),
            ("minus", books[2], 2),
            ("joint", joint, 0),
        ):
            st = fixed(A, target)
            data = (*st, *adaptive(A, target, priors[i], st[1]))
            bills = replay(data, target, priors[i], A)
            t = (len(set(target)) - 1).bit_length()
            storage = (2 + (count - 1).bit_length() + t) * data[5] + 1 + t
            catalog[task] = [len(set(target)), data, bills, storage]
        out[name] = catalog
    return {
        "displays": [(x, min(v), max(v)) for x, v in displays.items()],
        "books": books,
        "costs": out,
    }


def run(times, inputs):
    return {s: study(*family(s)) for s in (JOINT, ORDER)}

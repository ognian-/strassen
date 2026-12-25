"""Date, debt and forced observations on paid exchanges."""

import json
from collections import Counter

from . import _signed as s


def legal(H, q):
    a, b = s.sides(q)
    return H.issuperset(a) and not set(map(s.column, H.difference(a))).intersection(
        map(s.column, b)
    )


def step(H, d, q, T, protect, j):
    k, n, *_ = q
    a, b = s.sides(q[1:])
    x, y, u = s.label(*q[1:])
    if legal(H, T[k]):
        return "automatic"
    if {x, y} & protect:
        return "protected"
    if not H.issuperset(a):
        return "absent"
    if not legal(H, q[1:]):
        return "column"
    next_h = H.difference(a).union(b)
    if len(next_h) > 31:
        return "peak"
    next_d = d.copy()
    if n == 1:
        if not d[u]:
            return "debt"
        next_d[u] -= 1
        if not next_d[u]:
            del next_d[u]
    else:
        want, give = s.sides(T[k])
        if d[x] or d[y]:
            return "borrowed"
        if {x, y}.intersection(want):
            return "fixed"
        if (j == 0) != H.issuperset(want):
            return "input"
        if not j and (
            k != 1 or not set(map(s.column, a)).intersection(map(s.column, give))
        ):
            return "first"
        next_d[u] += 1
    return next_h, next_d


def audit(who, T, W, protected, slots, counters, examples):
    mono, pairs = counters
    last = None
    for j, (q, (k, live, debt)) in enumerate(zip(W, slots, strict=True)):
        H, d = set(live), Counter(debt)
        a, b = s.label(*q[1:])[:2]
        want = set(s.sides(T[k])[0])
        F, f = step(H, d, q, T, protected, j)
        if last and W[j - 1][0] == k:
            assert last == (H, d)
        last = (F, f)
        missing = not want <= H
        assert missing == (j != 0)
        fixed = bool({a, b} & want)
        owed = bool(d[a] or d[b])
        strict = fixed or owed
        assert not strict or q[1] == 1
        key = (
            "start"
            if not missing
            else "both"
            if fixed and owed
            else "fixed"
            if fixed
            else "owed"
            if owed
            else "flat"
        )
        mono[key] += 1
        if missing and not want <= F:
            reverse = s.decode(
                [sorted([a, b]) + [s.label(*q[1:])[2]]], k, 1 if q[1] == 1 else -1
            )
            back = step(F, f, reverse, T, protected, j)
            assert strict == isinstance(back, str)
            if not strict:
                assert back == (H, d)
            mono["reversible" if not strict else "irreversible"] += 1
        if j + 1 == len(W) or W[j + 1][0] != k:
            continue
        r = W[j + 1]
        typ = str(q[1]) + str(r[1])
        A = step(H, d, r, T, protected, j)
        C = A if isinstance(A, str) else step(*A, q, T, protected, j + 1)
        if isinstance(C, str):
            status = C
        else:
            assert C == step(F, f, r, T, protected, j + 1)
            status = "exchanged"
            if typ == "11":
                # A nonempty signed term query already distinguishes.
                assert A[0] != F
                assert not set(q[2:]) & set(r[2:])
        pairs[typ][status] += 1
        ex = examples.setdefault(typ, {})
        if status not in ex:
            w = {"word": who, "slot": j, "moves": [q, r]}
            if status == "exchanged":
                read = min(F - A[0])
                w.update(
                    read=read,
                    old=int(read in H),
                    after=int(read in C[0]),
                    peak=[len(F), len(A[0])],
                )
            ex[status] = w


def run(times, inputs):
    I = json.loads((inputs / "stock.json").read_text())["inputs"]
    V = json.loads(s.FILE.read_text())
    B = s.source()
    table = {}
    for tag in ("base", "full"):
        mono = Counter()
        pairs = {key: Counter() for key in ("11", "12", "21", "22")}
        examples = {}
        for name, c in V["circuits"].items():
            b = B[int(name)]
            Q = s.from_inputs(I, int(name))
            W = b if tag == "base" else s.insert(b, c, V["pairs"])[0]
            slots = s.history(*Q, W)["slots"]
            audit(int(name), Q[2], W, set(Q[1]), slots, (mono, pairs), examples)
        table[tag] = {"directions": mono, "pairs": pairs, "witness": examples}
    return table

"""Balanced returns on signed word 538. Asymmetric charges and deletion prices."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfour import _signed as s
from ..fiftythree import stock as prior
from ..fortyseven.common import past

FILE = Path(__file__).with_name("_returns538.json")


def apply(h, t):
    want, give = s.sides(t)
    if not h.issuperset(want) or set(map(s.column, give)).intersection(
        map(s.column, h)
    ):
        return None
    return (h - set(want)) | set(give)


def advance(T, k, h, d):
    while k < 16:
        t = apply(h, T[k])
        if t is None:
            break
        h = t
        k += 1
    return k, h, d


def take(T, state, q):
    # The instructions are a subsequence of a verified route. All signs,
    # additions and protection tests are therefore already checked.
    k, h, d = state
    _, n, x, y, u = s.normalize(q)
    if n == 2:
        if k >= 16 or x in d or y in d:
            return None
        want, give = s.sides(T[k])
        if {x, y} & set(want):
            return None
        if k == 1:
            if not h.issuperset(want) or not {s.column(x), s.column(y)}.intersection(
                map(s.column, give)
            ):
                return None
        elif h.issuperset(want):
            return None
        d = tuple(sorted((*d, u)))
    else:
        if u not in d:
            return None
        dd = list(d)
        dd.remove(u)
        d = tuple(dd)
    t = apply(h, q[1:])
    return None if t is None else advance(T, k, t, d)


def delete(params, W, strict):
    L, _, T = params
    end = frozenset(s.history(*params, W)["terminal"])
    root = advance(T, 0, frozenset(L), ())
    Q = Counter(s.normalize(v)[1:] for v in W)
    D = {(root, ()): 0}
    total = size = 1
    for q in W:
        j, op, *u = s.normalize(q)
        t = tuple(u)
        Q[op, *t] -= 1
        N = {}
        for (v, c), cost in D.items():
            for use in (False, True):
                if use and strict and j != v[0]:
                    continue
                b = take(T, v, q) if use else v
                if b is None:
                    continue
                if use and v[0] == 1:
                    # The unique first move takes the search beyond date 1.
                    assert cost == 0 and b[0] > 1
                r = dict(c)
                r[t] = r.get(t, 0) + (1 if op == 2 else -1) * use
                if not -Q[2, *t] <= r[t] <= Q[1, *t]:
                    continue
                if r[t] == 0:
                    del r[t]
                key = (b, tuple(sorted(r.items())))
                if key not in N or N[key] > cost + use:
                    N[key] = cost + use
        D = N
        total += len(D)
        size = max(size, len(D))
    result = D[(16, end, ()), ()]
    assert result % 2 == 0
    return [total, size, result // 2]


def labels(W):
    return {s.normalize(q)[2:] for q in W}


def dictionary(W):
    """All legal sums among the given signed terms."""
    terms = {x for t in W for x in t[2:]}
    sums = set()
    for x, y in combinations(sorted(terms), 2):
        axes = [j for j in range(3) if s.factor(x, j) != s.factor(y, j)]
        if len(axes) != 1:
            continue
        j = axes[0]
        a, b = [s.F[s.factor(v, j) + 81 * (v >> 21)] for v in (x, y)]
        w = tuple(c + d for c, d in zip(a, b, strict=True))
        if w not in s.FI:
            continue
        i = s.FI[w]
        u = x & ((s.NEG - 1) ^ (127 << (7 * j))) | (i % 81) << (7 * j) | (i // 81) << 21
        if u in terms:
            assert s.axis(x, y, u) == j
            sums.add((x, y, u))
    return sums


def lower(params, base, S, J):
    live, protected, T = params
    d, n, *loan = base[0]
    assert (d, n) == (1, 2)
    rows = [[len(v), *v] for v in (live, protected)]
    rows.extend(
        [
            [d, *loan],
            *T,
            *s.F,
            [len(S["price"])],
            *S["price"],
            s.history(*params, base)["terminal"],
        ]
    )
    new = sorted(labels(S["new"]) - labels(J))
    for key, budget, allowed in (
        ("limited0", 468, labels(J)),
        ("limited1", 248, dictionary(J)),
        ("x6", 460, labels(J) | {new[1], new[2]}),
        ("x5", 340, labels(J) | {new[0], new[2]}),
        ("x3", 280, labels(J) | {new[0], new[1]}),
    ):
        fee = {(x, y): v for x, y, v in S[key]}
        assert len(fee) == len(S[key]) and fee.keys() <= {(x, y) for x, y, u in allowed}
        rows.append([budget, len(allowed)])
        rows.extend([x, y, fee.get((x, y), 0)] for x, y, u in sorted(allowed))
    msg = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    with TemporaryDirectory() as tmp:
        binary = str(Path(tmp) / "price")
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(FILE.with_name("_pricecut.cpp")),
                "-o",
                binary,
            ]
        )
        lines = check_output([binary], input=msg, text=True).splitlines()
    out = [list(map(int, row.split())) for row in lines]
    assert out[-6] == [2, 43, 0]
    for q in out[-5:]:
        assert q[-1] == -1
    prefix = [(d, h) for b, d, *h in out[:-6] if b == 0]
    suffix = [(d, h) for b, d, *h in out[:-6] if b == 1]
    assert [(d, h[7]) for d, h in prefix + suffix if h[7]] == [(53, 2), (7, 43)]
    return {
        "areas": [sum(sum(h) for d, h in U) for U in (prefix, suffix)],
        "prefix": prefix,
        "suffix": suffix,
        "cut": out[-6],
        "limited": out[-5:],
        "lower": [31, 118, 63, 116, 86, 71],
    }


def certify_all(entry, witnesses):
    """Independent replay through the original inventory and Plan 29 selector."""
    from plan29_input import hydrate_bridge_node

    result = {}
    p = prior.stock.s.prior
    binding, interfaces, t, nodes, initial, _, _, interface = p.old.prior.setup()
    bank = p.prior.Search(nodes, initial, interface)
    near = p.old.graph()[1]

    def selector(steps):
        return p.old.prior.selector(binding, interfaces, t, steps)

    lang = prior.Language(bank.live, bank.sealed | {bank.G, bank.Z}, near)
    assert lang.factors == s.F
    fixed = s.from_inputs(entry, 538)[2]
    T = tuple(
        tuple(tuple(map(lang.decode, side)) for side in s.sides(z)) for z in fixed
    )
    k = 1
    openings = list(lang.openings(T, k))
    assert k == 1 and len(openings) == 1
    _, pair, v, _ = openings[0]
    y = [lang.code(t) for t in pair]
    assert [1, 2, *sorted(y), lang.code(v)] == list(s.normalize(s.source()[538][0]))
    assert sorted(map(lang.code, lang.live)) == entry["live"]
    assert sorted(map(lang.code, lang.protected)) == entry["protected"]
    assert [
        [len(a), *map(lang.code, a), *map(lang.code, b)] for a, b in T
    ] == s.from_inputs(entry, 538)[2]
    for name, W in witnesses.items():
        w, out, peak, perm, stop = lang.replay(T, k, lang.decodeorder(W))
        assert peak == 31 and perm and stop == 16 and prior.target(lang.live, T) == out
        proof = bank.hydrate(list(w))
        assert max(proof["heights"]) == peak and selector(
            [hydrate_bridge_node(v) for v in proof["steps"]]
        )
        assert len(w) == 16 + len(W)
        result[name] = [len(W) // 2, len(w), peak]
    return result


def run(times, inputs):
    S = json.loads(FILE.read_text())
    entry = past(54, "stock")["inputs"]
    P = s.from_inputs(entry, 538)
    X = s.source()[538]
    raw = json.loads(s.FILE.read_text())
    W = s.insert(X, raw["circuits"]["538"], raw["pairs"])[0]
    J = [s.decode(raw["pairs"], *t) for t in raw["subsequences"]["538"]]
    records = {k: S[k] for k in ("reordered", "insert", "new")}
    for v in records.values():
        assert (
            not s.ledger(v)
            and s.history(*P, v)["terminal"] == s.history(*P, X)["terminal"]
        )
    deleted = {
        str(len(v) // 2): [delete(P, v, strict) for strict in (True, False)]
        for v in [J, W]
    }
    assert all(t[-1] == 206 for K in deleted.values() for t in K)

    def counts(v):
        return Counter(s.normalize(q)[1:] for q in v)

    assert counts(S["reordered"]) <= counts(J)
    marks = dict(S["intervals"])
    added = s.history(*P, S["insert"], marks)
    omit = {j for a, b in marks.items() for j in range(a, b)}
    assert [s.normalize(q) for i, q in enumerate(S["insert"]) if i not in omit] == list(
        map(s.normalize, X)
    )
    new = sorted(labels(S["new"]) - labels(J))
    assert labels(J) <= dictionary(J) and all(
        labels(t) <= dictionary(J) for t in records.values()
    )
    assert len(new) == 3
    return {
        "replay": certify_all(entry, records),
        "deletion": deleted,
        "insertions": added["records"],
        "new_pairs": new,
        "lower": lower(P, X, S, J),
    }

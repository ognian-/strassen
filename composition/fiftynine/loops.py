"""The memory left by returning to the same physical stock."""

from collections import Counter, defaultdict
from math import gcd
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven import outwalk as o

HERE = Path(__file__).parent


def ledger(word):
    z = Counter()
    for e in word:
        z[abs(e)] += 1 if e > 0 else -1
    return {i: x for i, x in z.items() if x}


def pivots(rows, use, preference=lambda i: i):
    basis = {}
    idx = []
    for j, row in enumerate(rows):
        v = {i: x for i, x in row.items() if use(i)}
        while v:
            i = min(v, key=preference)
            if i not in basis:
                basis[i] = v
                idx.append(j)
                break
            b = basis[i]
            x, y = b[i], v[i]
            w = {k: x * v.get(k, 0) - y * b.get(k, 0) for k in b.keys() | v.keys()}
            d = gcd(*w.values()) or 1
            v = {k: r // d for k, r in w.items() if r}
    return sorted(basis), idx


def inverse(word):
    return [-t for t in reversed(word)]


def replay(P, pairs, paid, j, word, allow):
    block = [o.decode(pairs, paid[j][0], r) for r in word]
    b = block + [o.decode(pairs, paid[j][0], r) for r in inverse(word)]
    opening = j + len(block)
    end = j + len(b)
    prog = paid[:j] + b + paid[j:]
    state = o.s.history(*P, prog, {j: opening, opening: end})
    assert len(state["records"]) == 2 and not o.s.ledger(prog)
    assert o.s.ledger(block) == {pairs[i]: x for i, x in ledger(word).items()}
    assert state["terminal"] == o.s.history(*P, paid)["terminal"]
    old = {x for p in pairs[1:311] for x in p}
    slots = o.s.history(*P, prog)["slots"]
    peak = max(sum(v not in old for v in D) for _, _, D in slots[j:end])
    assert peak <= allow
    return peak


def parse(raw, allowed, serial, J, check=True):
    P, pairs, words, _board = J
    paid = words[0]
    groups = defaultdict(list)
    edges_scan = defaultdict(list)
    roots = {}
    total = None
    for line in raw.splitlines():
        c, *val = line.split()
        j, *v = map(int, val)
        if c == "cycle":
            groups[j].append(v)
        elif c == "edge":
            edges_scan[j].append(v)
        elif c == "slot":
            roots[v[0]]["slots"].append(j)
        elif c == "total":
            total = j
        else:
            assert c == "root", (c, j, v)
            k, n, edges, cycl, extent, labels, distinct = v
            assert (
                distinct == len(groups[j])
                if serial and not allowed
                else distinct >= len(groups[j])
            ) and k == paid[j][0]
            assert cycl == edges // 2 - n + 1 and edges % 2 == 0
            rows = [ledger(q) for q in groups[j]]
            assert all(rows)
            axes, idx = pivots(rows, lambda i: True)
            ext, _ = pivots(rows, lambda i: i > 310)
            old, _ = pivots(rows, lambda i: i <= 310)
            assert [i for i in axes if i <= 310] == old
            basis = []
            for t in idx:
                word = groups[j][t]
                if check:
                    replay(P, pairs, paid, j, word, allowed)
                basis.append(word)
            roots[j] = {
                "slots": [j],
                "date": k,
                "vertices": n,
                "edges": edges,
                "cycles": cycl,
                "depth": extent,
                "labels": labels,
                "distinct": distinct,
                "ranks": [len(axes), len(old), len(ext)],
                "extra": [i for i in axes if i > 310],
                "generators": basis,
            }
    assert total == sum(r["vertices"] for r in roots.values())
    assert sorted(j for r in roots.values() for j in r["slots"]) == (
        list(range(1, 130)) if serial else [30, 44, 76]
    )
    return (
        groups,
        edges_scan,
        {
            "allowed": allowed,
            "serial": serial,
            "vertices": total,
            "components": list(roots.values()),
        },
    )


def hidden(J):
    P, pairs, words, _board = J
    paid = words[0]
    t = [-368, 366, -311]
    j = 11
    k = paid[j][0]
    block = [o.decode(pairs, k, r) for r in t + inverse(t)]
    prog = paid[:j] + block + paid[j:]
    slots = o.s.history(*P, prog)["slots"]
    h, _L, D = slots[j + 3]
    assert not D and h == k and slots[j] == slots[j + 6] and not o.s.ledger(prog)
    assert len(o.s.ledger(block[:3])) == 3
    return {
        "word": t,
        "slot": j,
        "date": k,
        "loans": D,
        "balances": [list(pairs[abs(e)]) for e in t],
    }


def run(times=None, inputs=None):
    J = o.jobs()
    out = {"control": hidden(J), "graphs": []}
    with TemporaryDirectory() as td:
        prog = Path(td) / "graph"
        check_output(
            ["g++", "-std=c++17", "-O2", str(HERE / "_returns.cpp"), "-o", str(prog)]
        )
        for allow, serial in [(0, 1), (1, 1), (0, 0), (1, 0)]:
            raw = check_output(
                [prog, str(allow), str(serial), "1000000"], text=True, input=J[-1]
            )
            group, scan, data = parse(raw, allow, serial, J)
            out["graphs"].append(data)
            if not allow and serial:
                out["moves"] = [
                    [j, [" ".join(map(str, v)) for v in words]]
                    for j, words in group.items()
                    if words
                ]
                out["fronts"] = [
                    [j, " ".join(str(x) for r in edges for x in r)]
                    for j, edges in scan.items()
                ]
    return out

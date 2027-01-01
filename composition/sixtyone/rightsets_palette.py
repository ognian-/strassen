"""Finite-palette lower certificates on transfers of all 81 physical commitments."""

from collections import Counter
from itertools import chain, combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftynine._coded_witness import TRIPLE, TRIPLE_PINS
from ..fiftyseven.rightsets import read
from ..sixty.rightsets_eml import Graph, inspect, lv
from ..sixty.rightsets_equations import bits, mask, positions
from .rightsets_common import emit


def cuts(P, e):
    """Enumerate every transversal of the required size, including nonminimal sets."""
    X = ((1 << 81) - 1) ^ mask(P["alone"])
    Q = sorted(map(mask, P["cores"]), key=lambda x: (x.bit_count(), x))
    k = len(P["drops"]) - len(P["alone"]) + e
    pool = []

    def visit(F, free, left, L):
        if not F:
            for extra in combinations(bits(free), L):
                pool.append(left ^ sum(extra))
            return
        if not L or not F[0]:
            return
        cover = 0
        charge = 0
        for z in F:
            if not (z & cover):
                charge += 1
                cover |= z
                if charge > L:
                    return
        g = F[0]
        for v in bits(g):
            free ^= v
            visit([r for r in F if not r & v], free, left ^ v, L - 1)
            F = sorted([r & ~v for r in F], key=lambda x: (x.bit_count(), x))

    visit(Q, X, X, k)
    assert len(set(pool)) == len(pool)
    assert all(
        t.bit_count() == 81 - e - len(P["drops"])
        and all(mask(r) & ~t for r in P["cores"])
        for t in pool
    )
    return [positions(y) for y in pool]


def reference(g, W, C):
    old = sorted({W[x] for row in g.dates[:-1] for x in row})
    new = sorted(set(C) - set(old))
    return {w: C[w] for w in old} | dict(zip(new, TRIPLE, strict=True))


def offers(C, good):
    phi = {}
    for w, c in good.items():
        assert phi.setdefault(c, C[w]) == C[w]
    fresh = iter(sorted(set(range(128)) - set(C.values())))
    for j in sorted({k for _, k in TRIPLE_PINS} - set(phi)):
        phi[j] = next(fresh)
    return [[t, phi[j]] for t, j in TRIPLE_PINS]


def calendar(g, W, good, row, p):
    A = Graph(g, W, row["codes"])
    V = offers(row["codes"], good)
    assert V == row["transfer"]["certificate"]["offers"] and len(V) == 81
    ranks = {x: j for j, x in enumerate(A.G)}
    nodes = sorted(g.nodes)
    Q = [[ranks[A.root(nodes[t])], j] for t, j in V]
    family = [cuts(p, e) for e in range(2)]
    pool = list(chain.from_iterable(family))
    kept = sorted(set(range(81)) - set(p["drops"]))
    assert kept in family[0]
    L = [
        [len(V), len(pool)],
        *Q,
        *[[len(v), *v] for v in pool],
        [len(kept)],
        *[[i, *Q[i]] for i in kept],
    ]
    return A.input + [" ".join(map(str, t)) for t in L], family


def summarize(F, it):
    hist = Counter()
    proofs = []
    for s in F:
        t = iter(map(int, next(it).split()))
        fixed = next(t)
        if not fixed:
            hist[0] += 1
            continue
        rare = [next(t) for _ in range(next(t))]
        force = [[next(t), next(t)] for _ in range(next(t))]
        assert not list(t)
        r = fixed + len(rare)
        assert r > 128 or (r == 128 and force[-1][1] == -1)
        hist[r] += 1
        proofs.append([s, fixed, rare, force])
    return {"size": len(F), "floors": sorted(hist.items()), "closed": proofs}


def run():
    old = read("rightsets_eml", 60)["options"]
    p = read("rightsets_equations", 60)
    g = lv.extend()
    W = {x: lv.name(g, x) for x in g.nodes}
    good = reference(g, W, old[0]["codes"])
    check = inspect(g, W, good, TRIPLE_PINS, 14035)
    text = []
    families = []
    for x, r in zip(old[:3], p, strict=True):
        assert r["aliases"] == x["links"]
        lines, F = calendar(g, W, good, x, r)
        text.extend(lines)
        families.append(F)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "policy"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O1",
                "-march=native",
                str(Path(__file__).with_name("rightsets_pressure.cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output([str(exe)], input="\n".join(text) + "\n", text=True)
    records = iter(result.splitlines())
    out = []
    for H, r in zip(families, p, strict=True):
        trials = [summarize(F, records) for F in H]
        t = iter(map(int, next(records).split()))
        n, b = next(t), next(t)
        small = [next(t) for _ in range(n)]
        more = [next(t) for _ in range(next(t))]
        assert not list(t) and b + len(more) > 128 and not set(small) & set(r["drops"])
        out.append(
            {
                "trials": trials,
                "subset": [small, b, more],
                "loss_floor": len(r["drops"]) + 2,
            }
        )
    assert next(records, None) is None
    return {"instances": out, "reference": check}


if __name__ == "__main__":
    emit(run)

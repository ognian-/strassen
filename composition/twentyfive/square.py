"""Support and identity certificates for balanced, exact four-copy CZ."""

import json
import subprocess
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from .common import HERE, get
from ..twentyfour.slack import classify


def transform(g, f, b):
    return tuple(sorted(tuple(sorted((f[u] ^ b, f[v] ^ b))) for u, v in g))


def linear():
    for basis in permutations(range(1, 16), 4):
        f = [0]
        for x in basis:
            if x in f:
                break
            f += [t ^ x for t in f]
        else:
            yield (
                f,
                [
                    sum((((x & b).bit_count() & 1) << i) for i, b in enumerate(basis))
                    for x in range(16)
                ],
            )


def reduce_cases(r, choices, group):
    # A row action Ax+a pairs with A^{-t}y+b on columns. Work
    # backwards from the representative with A^t to avoid inversion.
    def stabilizers():
        for f, t in group:
            u = f[r[0][0]]
            for a in range(16):
                if u ^ a < (f[r[0][1]] ^ a) and (u ^ a, f[r[0][1]] ^ a) not in r:
                    continue
                if transform(r, f, a) == r:
                    yield [i ^ a for i in f], t
                    break

    actions = list(stabilizers())
    missing = set(choices)
    while missing:
        c = min(missing)
        proofs = {}
        for f, t in actions:
            for b in range(16):
                k = transform(c, t, b)
                if k in missing:
                    missing.remove(k)
                    proofs[k] = [f, [i ^ b for i in t]]
        assert c in proofs
        yield [r, c], proofs


def parse(lines):
    strata = {}
    group = list(linear())
    assert len(group) == 20160
    cases = []
    reductions = []
    for line in lines:
        unit, size, j, orb, nodes, *rest = map(int, line.split())
        m = 6 if unit else 8
        r = tuple(divmod(x, 16) for x in rest[:m])
        initial, signed, trans, *raw = rest[m:]
        rows = strata.setdefault(f"{unit}/{size}", [])
        assert len(rows) == j
        rows.append([orb, nodes, initial, signed, trans, *rest[:m]])
        if size != 8:
            assert not raw and initial == 0
        elif trans:
            assert len(raw) == 8 * trans
            cols = [
                tuple(divmod(x, 16) for x in raw[k : k + 8])
                for k in range(0, len(raw), 8)
            ]
            assert len(cols) == len(set(cols))
            proofs = {}
            for pair, actions in reduce_cases(r, cols, group):
                proofs.update({k: [len(cases), *a] for k, a in actions.items()})
                cases.append(pair)
            for c in cols:
                reductions.append([j, [16 * x + y for x, y in c], *proofs[c]])
    totals = {
        k: [len(v), *[sum(t) for t in list(zip(*v))[:5]]] for k, v in strata.items()
    }
    return dict(
        strata=strata, totals=totals, representatives=cases, transport=reductions
    )


def verify(d):
    def h(x, y):
        return (-1) ** (x & y).bit_count()

    for j, c, index, f, g in d["transport"]:
        r, s = d["representatives"][index]
        assert sorted(f) == sorted(g) == list(range(16))
        assert [x * 16 + y for x, y in transform(r, f, 0)] == d["strata"]["0/8"][j][5:]
        assert [x * 16 + y for x, y in transform(s, g, 0)] == c

        # The two pullbacks differ only by a row and a column sign.
        def sign(x, y):
            return h(f[x], y) * h(x, g[y])

        assert all(
            sign(x, y) * sign(0, 0) == sign(x, 0) * sign(0, y)
            for x, y in product(range(16), repeat=2)
        )
    assert len(d["identities"]) == len(d["representatives"])
    for (r, c), (den, terms) in zip(d["representatives"], d["identities"]):
        assert den > 0
        coeff = Counter({(): -den})
        for i, k, *w in terms:
            assert 0 <= i < 64 and sorted(w) == w and all(0 < u < 32 for u in w)
            coeff[tuple(w)] -= k
            for x, y in product(r[i // 8], c[i % 8]):
                coeff[tuple(sorted(w + [16 + y] + ([x] if x else [])))] += k * h(x, y)
        assert not any(coeff.values())


def controls():
    a = get("family")
    assert classify(a["curve"]["coefficients"]) == "conic"
    out = []
    for m in [get("square")["balanced"], *[a[k] for k in ("five", "seven", "eight")]]:
        r, s = m["target"]
        for i, j, k, last in product(range(r), range(r), range(s), range(s)):
            e, f, g, h = [t[u] for t, u in zip(m["maps"], (i, j, k, last))]
            assert (
                sum(
                    e[x] * f[x] * g[y] * h[y] * (-1) ** (3 - (x | y).bit_count())
                    for x, y in product(range(8), repeat=2)
                )
                == (i == j and k == last) * m["multiplier"]
            )
        out.append([r, s, m["multiplier"]])
    return out


def run(times, inputs):
    with TemporaryDirectory() as path:
        exe = Path(path) / "match"
        a, b = Path(path) / "cases", Path(path) / "identities"
        start = perf_counter()
        subprocess.run(
            ["g++", "-std=c++17", "-O3", HERE / "match.cpp", "-o", exe], check=True
        )
        lines = subprocess.check_output([exe], text=True).splitlines()
        times["match"] = perf_counter() - start
        d = parse(lines)
        a.write_text(json.dumps(d["representatives"]))
        start = perf_counter()
        subprocess.run(["sage", HERE / "lift_ideal.py", a, b], check=True)
        times["lift"] = perf_counter() - start
        d["identities"] = json.loads(b.read_text())
        verify(d)
        d["controls"] = controls()
        return d

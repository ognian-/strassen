"""Projective reduction of every unmarked scalar grid left by the two path tests."""

import json
from collections import Counter
from itertools import combinations, product
from os import environ
from pathlib import Path
from shutil import which
from subprocess import check_output
from tempfile import TemporaryDirectory

REQUIRES = ("cellpath",)
LETTERS = "abcdefgh"


def panels(source, path):
    exe = path / "frames"
    cpp = Path(__file__).with_name("_cellpath.cpp")
    check_output(
        ["g++", "-std=c++20", "-O2", "-DSHOW_COMPONENTS", str(cpp), "-o", str(exe)]
    )
    data = []
    rows = 5
    for n, k, *w in source:
        if n != rows:
            assert n == 4 and rows == 5
            rows = 4
            data.append("profile")
        data.append("trace " + " ".join(map(str, [k, *w])))
    raw = check_output([exe], input="\n".join(data) + "\n", text=True)
    for i, (orig, line) in enumerate(zip(source, raw.splitlines(), strict=True)):
        v = list(map(int, line.split()))
        assert len(v) == 67 and v[-3:] == orig[:2] + [15]
        T = [v[j : j + 8] for j in range(0, 64, 8)]
        assert all(
            sorted(divmod(p[0], 16)) == list(divmod(q, 16))
            for p, q in zip(T, orig[2:], strict=True)
        )
        yield i, orig[0], orig[1], T


def project(T):
    tags = sorted({row[2] for row in T})
    pairs = [divmod(row[0], 16) for row in T]
    # Signed monomials (sign, variable). Variable zero denotes 1.
    unit = []
    for _, _, tag, _, a, b, c, d in T:
        r = 1 + tags.index(tag)
        assert abs(a * d - b * c) == 1 and a * a + b * b == c * c + d * d == 1
        unit.append(((a, 0) if a else (b, r), (c, 0) if c else (d, r)))
    return pairs, unit, len(tags)


def polynomial(n, T):
    pairs, V, d = project(T)
    rows = range(n)
    cols = range(n, 8)

    def form(i, j, turn):
        def vector(i):
            x, (s, y) = V[i]
            return [(s, y), (-x[0], x[1])] if turn else V[i]

        t = {}
        for (u, (a, p)), (v, (b, q)) in product(
            zip(pairs[i], vector(i), strict=True), zip(pairs[j], vector(j), strict=True)
        ):
            m = tuple(sorted(k for k in (p, q) if k))
            t[m] = t.get(m, 0) + a * b * (1 - 2 * ((u & v).bit_count() % 2))
        return {k: v for k, v in t.items() if v}

    def key(t):
        R = sorted((m, v) for m, v in t.items() if v)
        if not R:
            return "0"
        s = -1 if R[0][1] < 0 else 1
        return "".join(
            ("+" if s * v > 0 else "-")
            + str(abs(v))
            + "".join("*" + LETTERS[q - 1] for q in m)
            for m, v in R
        )[1:]

    def minor(A, B, C, D):
        out = {}
        for h, x, y in [(1, A, B), (-1, C, D)]:
            for (p, u), (q, v) in product(x.items(), y.items()):
                m = tuple(sorted(p + q))
                out[m] = out.get(m, 0) + h * u * v
        return key(out)

    eq = set()
    avoid = set(LETTERS[:d])
    F, G = ({(i, j): form(i, j, s) for i in rows for j in cols} for s in (False, True))
    for (i, j), r in F.items():
        if T[i][1] == T[j][1]:
            assert r == G[i, j]
        avoid.add(key(r))
    for M in (F, G):
        for i, k in combinations(rows, 2):
            for j, h in combinations(cols, 2):
                eq.add(minor(M[i, j], M[k, h], M[i, h], M[k, j]))
    eq.discard("0")
    return d, tuple(sorted(eq)), tuple(sorted(avoid))


def script(i, d, eq, avoid):
    return f"""
ring S=0,(z,{",".join(LETTERS[:d])}),(dp(1),dp);
short=0;
ideal I={",".join(eq) if eq else "0"};
ideal G=std(I);
ideal B={",".join(avoid)};
int u;
if (dim(G)>=0){{
    for(u=1;u<=size(B);u++){{
        if(reduce(B[u],G)==0){{G=ideal(1);attrib(G,"isSB",1);break;}}
        ideal W=std(G,z*B[u]-1);
        G=std(eliminate(W,z));
        kill W;
        if(dim(G)<0){{break;}}
    }}
}}
print("{i} "+string(dim(G))+" "+string(u)+" "+string(G));
kill u;kill S;
"""


def singular():
    if "COMPOSITION_SINGULAR" in environ:
        return [environ["COMPOSITION_SINGULAR"], "-q"]
    if which("Singular"):
        return ["Singular", "-q"]
    # Also support a local Sage bundle on the musl replay host.
    launcher = which("glibc-local-run")
    local = sorted((Path.home() / ".local").glob("sage-*/bin/Singular"))
    if local and launcher:
        return [launcher, str(local[-1]), "-q"]
    raise RuntimeError("supply Singular on PATH or set COMPOSITION_SINGULAR")


def run(times=None, inputs=None):
    R = json.loads((inputs / "cellpath.json").read_text())["remaining"]
    with TemporaryDirectory() as td:
        path = Path(td)
        groups = {}
        for i, n, k, T in panels(R, path):
            groups.setdefault(polynomial(n, T), []).append([i, n, k])
        name = path / "grid.sing"
        name.write_text(
            "option(redSB);\n"
            + "".join(script(i, *desc) for i, desc in enumerate(groups))
            + "quit;\n"
        )
        output = check_output([*singular(), str(name)], text=True)
    finals = []
    counts = Counter()
    for i, (line, (desc, ids)) in enumerate(
        zip(output.splitlines(), groups.items(), strict=True)
    ):
        number, dim, stage, basis = line.split(maxsplit=3)
        assert number == str(i)
        dim = int(dim) - 1
        if dim < 0:
            assert basis == "1"
            dim = -1
        else:
            assert "z" not in basis
        counts[dim] += 1
        finals.append([i, desc[0], dim, int(stage), basis, ids])
    return {"by_dimension": sorted(counts.items()), "records": finals}

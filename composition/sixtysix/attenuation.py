"""Census of rank specializations left by the two generic bounds in LXV."""

import subprocess
from collections import Counter
from functools import cache
from itertools import combinations
from math import gcd, lcm
from pathlib import Path
from tempfile import TemporaryDirectory

import sympy as sp

from ..sixtyfour.dimensions import family
from ._write import emit

X = sp.Symbol("x")
HERE = Path(__file__).parent


def reports(cap):
    return [
        (
            w,
            a,
            b,
            *[(c // (16**j)) % 16 for j in range(cap - 3, -1, -1)],
            *([0] * (15 - cap)),
        )
        for w, (a, b, c) in sorted(family(cap, 16))
    ]


def poly(w):
    return sp.Poly.from_list(list(w)[::-1], X, domain=sp.QQ)


@cache
def factors(c):
    return tuple(
        tuple(int(a) for a in f.all_coeffs()[::-1])
        for f, k in sp.Poly.from_list(list(c)[::-1], X, domain=sp.ZZ).factor_list()[1]
        if f.eval(0) and f.eval(1) and f.count_roots(0, 1)
    )


def exceptions(v):
    D = [tuple(a - b for a, b in zip(u, t, strict=True)) for u, t in combinations(v, 2)]
    roots = set()

    def add(c):
        if min(c) < 0 < max(c):
            z = gcd(*c) * (1 if next(u for u in c if u) > 0 else -1)
            roots.update(factors(tuple(u // z for u in c)))

    for a in D:
        if not a[0]:
            add(a[1:])
    for a, b in combinations(D, 2):
        add([x * b[0] - y * a[0] for x, y in zip(a, b, strict=True)][1:])
    return sorted(roots)


@cache
def reduce_poly(z, f):
    w = poly(z).rem(poly(f))
    return tuple(w.nth(k) for k in range(len(f) - 1))


@cache
def second(z, w, f):
    return reduce_poly(tuple((poly(z) * poly(w)).all_coeffs()[::-1]), f)


def digits(z):
    den = lcm(*(int(v.q) for row in z for v in row))
    values = [int(den * v) for row in z for v in row]
    assert max(map(abs, values)) <= 10**12
    return values


def entry(v, r, labels):
    A = [reduce_poly(a[1:], r) for a in v]
    if len({(a[0], z) for a, z in zip(v, A, strict=True)}) != len(set(v)):
        return None
    b = [second(x[1:], y[1:], r) for x in v for y in v]
    return [
        len(r) - 1,
        *[labels.index(i) for i in labels],
        *[x[0] for x in v],
        *digits(A),
        *digits(b),
    ]


def lines(rows):
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def run():
    out = []
    with TemporaryDirectory() as name:
        tmp = Path(name)
        for key in ("attenuation", "horizontal", "vertical"):
            src = HERE / (key + ".cpp")
            if key == "horizontal":
                head = (
                    (HERE.parent / "sixtythree" / "markcost.cpp")
                    .read_text()
                    .split("void rec")[0]
                )
                (tmp / src.name).write_text(head + src.read_text())
                src = tmp / src.name
            subprocess.run(
                ["g++", "-std=c++17", "-O2", str(src), "-o", str(tmp / key)], check=True
            )

        def launch(key, stdin):
            a = subprocess.run(
                [tmp / key], input=stdin, check=False, text=True, capture_output=True
            )
            assert a.returncode == 0, (key, a.stderr)
            return a.stdout, [int(i) for i in a.stderr.split()]

        for cap, total in ((5, 35), (15, 26)):
            p = reports(cap)
            raw, counts = launch("attenuation", str(total) + "\n" + lines(p))
            success, hor = launch("horizontal", raw)
            assert hor[-1] == 0 and not success
            jobs = []
            possible = 0
            freq = Counter()
            for row in raw.splitlines():
                if row[0] != "V":
                    continue
                labels = list(map(int, row.split()[1:]))
                w = [p[i] for i in labels]
                if (
                    max(Counter(v[1:3] for v in w).values()) >= 5
                    or len(set(labels)) < 4
                ):
                    continue
                possible += 1
                i = 1 if len({v[1] for v in w}) > 1 else 2
                vs = [(u[i], *u[3:]) for u in w]
                for r in exceptions(sorted(set(vs))):
                    freq[r] += 1
                    job = entry(vs, r, labels)
                    if job:
                        jobs.append(job)
            val, err = launch("vertical", lines(jobs))
            assert not err
            out.append(
                {
                    "cap": cap,
                    "total": total,
                    "generated": counts,
                    "horizontal": hor,
                    "vertical": possible,
                    "factors": [[r, freq[r]] for r in sorted(freq)],
                    "distinct_jobs": len(jobs),
                    "legal_vertical_and_orders": list(map(int, val.split())),
                }
            )
    return out


if __name__ == "__main__":
    emit(run)

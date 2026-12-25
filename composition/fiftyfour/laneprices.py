"""Installation and minimax recourse for one permanent loss anywhere in service."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory

from ..fiftythree.relays import live, physical, series
from .common import old


def entries(w, h):
    if h == 1:
        yield (0, 0, 0)
        return
    H = live(series(w, h))
    A, B = map(max, zip(*H))
    for r in range(h, 14):
        for f in range(r + 1):
            if 2 * r + f > 3 * h:
                continue
            for a in range(r - f + 1):
                b = r - f - a
                if max(1, a + f) >= A and max(1, b + f) >= B:
                    yield (a, b, f)


def addresses(w):
    # A and B label the flip. The common intermediate on each lane
    # can disable either one or both arms. One free wait is protected.
    assert w == old("relays")["word"]
    q = 16319
    return [
        [t, j, q ^ (1 << j), q ^ (1 << j) ^ (1 << t)]
        for t in (4, 7)
        for j in range(14)
        if t != j
    ]


def price(a, b, f):
    r = a + b + f
    return [2 * r + f, r + int(r > 12 and a + b == 0)]


def decode(n, S):
    return "".join("PFW"[(S >> (2 * i)) & 3] for i in reversed(range(n)))


def execute(data):
    with TemporaryDirectory() as d:
        exe = Path(d) / "price"
        compile_cpp(
            ["g++", "-std=c++20", "-O3", Path(__file__).with_suffix(".cpp"), "-o", exe],
            check=True,
        )
        raw = "".join(" ".join(map(str, (h, w, *mix))) + "\n" for h, w, mix in data)
        q = check_output([exe], input=raw, text=True).splitlines()
    out = []
    for (h, w, mix), l in zip(data, q, strict=True):
        a, b, c, d = map(int, l.split())
        out.append(
            [
                h,
                mix,
                price(*mix),
                [a, decode(len(w), b) if a >= 0 else None],
                [c, decode(len(w), d) if c >= 0 else None],
            ]
        )
        assert a < 0 or 0 <= c <= a
    return out


def front(rows, mode):
    feasible = [
        [(*z, r[mode][0]), mix, r[mode][1]] for _, mix, z, *r in rows if r[mode][0] >= 0
    ]
    return [
        v
        for v in feasible
        if not any(
            w[0] != v[0] and all(x <= y for x, y in zip(w[0], v[0])) for w in feasible
        )
    ]


def run(times, inputs):
    w = physical()
    cases = [(h, w, mix) for h in range(1, 15) for mix in entries(w, h)]
    rows = execute(cases)
    Z = []
    for h in range(1, 15):
        R = [r for r in rows if r[0] == h]
        Z.append(
            [
                h,
                sorted(Counter((a[0], b[0]) for *_, a, b in R).items()),
                front(R, 0),
                front(R, 1),
            ]
        )
    return {"word": w, "axes": addresses(w), "front": Z, "all": rows}

"""Independent verification of balanced cuts on one or two banks."""

from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from .shellcorner import turn
from .shellstep import index, place, point, shell


def key(r, x, y):
    def f(j):
        a = 2 * r - 1
        return j if j < a else a + (j - a) % (2 * r + 1)

    u, v = abs(x), abs(y)
    a = f(min(u, v))
    b = a + f(abs(u - v))
    p, q = (a, b) if u < v else (b, a)
    return (-p if x < 0 else p, -q if y < 0 else q)


@cache
def universe(r):
    t = 11 * r - 2
    pts = shell(r)
    board = {}
    rows = []
    for j in range(1, (2 * t + 1) ** 2 + 1):
        a, b = point(j)
        row = []
        for i, k in pts:
            x, y = a + i, b + k
            if index(x, y) <= j:
                continue
            p = key(r, x, y)
            board[p] = index(*p)
            row.append(p)
        assert len(row) == len(set(row))
        rows.append(row)
    sites = sorted(board, key=board.get)
    rev = {v: i for i, v in enumerate(sites)}
    freq = Counter(tuple(sorted(rev[z] for z in row)) for row in rows)
    return sites, freq


def text(r, banks, mode=0, steps=1, start=0):
    sites, rows = universe(r)
    A = {key(r, *place(r, *v)): c for v, c in turn(r).items()}
    if mode & 4:
        from ..fiftyfour._ringplans import initial

        width = 6 if r in (3, 4) else r + 2
        A = {
            v: initial(r, index(*v)) for v in sites if index(*v) <= (2 * width + 1) ** 2
        }
    q = [
        [len(sites), len(rows), banks, 8 * r // banks],
        [A.get(v, -1) for v in sites],
        *[[len(row), *row] for row in rows],
        [start, steps, mode],
    ]
    return "\n".join(" ".join(map(str, row)) for row in q) + "\n"


def labels(k, banks):
    return [
        (b, t, t + d)
        for d in range(1, k, 2)
        for b in range(banks)
        for t in range(k + 1 - d)
    ]


def install(executable, r, banks, t, mode=5):
    raw = check_output([executable], input=text(r, banks, mode, 1, t), text=True)
    stats, row = raw.splitlines()
    assert stats.startswith("s ") and row.startswith("w ")
    slots = tuple(map(int, row.split()[1:]))
    assert len(slots) == len(universe(r)[0])
    return slots


def checkout(k, edges, token):
    # Grow connected sets after suppressing the queried edge.
    comp = [1 << i for i in range(k + 1)]
    for j, (a, b) in enumerate(edges):
        if j == token:
            continue
        x, y = comp[a], comp[b]
        assert x != y
        both = x | y
        u = both
        while u:
            m = u & -u
            comp[m.bit_length() - 1] = both
            u -= m
    s, t = edges[token]
    U, V, P, Q = comp[s], comp[t], comp[0], comp[-1]
    assert U != V and P != Q
    odd = sum(1 << j for j in range(1, k, 2))
    freestanding = sorted(set(comp) - {U, V, P, Q})

    def imbalance(x):
        return x.bit_count() - 2 * (x & odd).bit_count()

    for x, y in ((U, V), (V, U)):
        if x == Q or y == P:
            continue
        head = x | P
        states = {imbalance(head): head}
        for z in freestanding:
            if 0 in states or 1 in states:
                break
            c = imbalance(z)
            if c:
                for v, m in list(states.items()):
                    states.setdefault(v + c, m | z)
        if 0 not in states and 1 not in states:
            continue
        h = states.get(0, states.get(1)) ^ odd
        # Complement if needed. The untouched-bank loss uses the short
        # version, and any actual erasure simply subtracts its value.
        if h.bit_count() > k // 2:
            h ^= (1 << (k + 1)) - 1
        assert h.bit_count() == k // 2
        off = (h & 1) + (h >> k)
        for j, (a, b) in enumerate(edges):
            value = ((h >> a) & 1) + ((h >> b) & 1) - off
            assert abs(value) == int(j == token)
        return h
    raise AssertionError((k, edges, token))


def certify(k, banks, rows, slots):
    label = labels(k, banks)
    assert max(slots) < len(label)
    maps = [label[q] for q in slots]
    requests = 0
    verified = 0
    small = set()
    sizes = Counter()
    for packed in rows:
        requests += len(packed)
        cases = [[] for _ in range(banks)]
        for t in packed:
            b, p, q = maps[t]
            cases[b].append((p, q))
        for choices in cases:
            edges = tuple(sorted(choices))
            if edges in small:
                continue
            small.add(edges)
            assert len(edges) == len(set(edges)) <= k
            sizes[len(edges)] += 1
            for i in range(len(edges)):
                checkout(k, edges, i)
                verified += 1
    assert max(sizes) == k
    buy = Counter(q - p for b, p, q in maps)
    writes = Counter(2 + 2 * (p > 0 and q < k) for b, p, q in maps)
    return {
        "lists": len(rows),
        "sides": len(small),
        "certified": verified,
        "sizes": dict(sorted(sizes.items())),
        "requests": requests,
        "peak": k // 2 + 1,
        "rows": banks * (k + 1),
        "worst_cases": requests * (k // 2),
        "all_losses": requests * banks * (k + 1),
        "widths": dict(sorted(buy.items())),
        "writes": dict(sorted(writes.items())),
    }


def build(folder):
    exe = Path(folder) / "construction"
    check_call(
        [
            "g++",
            "-std=c++20",
            "-O3",
            Path(__file__).with_name("_shelltwo.cpp"),
            "-o",
            exe,
        ]
    )
    return exe


def report(exe, r, b, t):
    slots = install(exe, r, b, t)
    sites, rows = universe(r)
    rec = certify(8 * r // b, b, rows, slots)
    rec.update({"r": r, "banks": b, "seed": t, "sites": len(sites), "slots": slots})
    return rec


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = build(d)
        return [report(exe, r, b, t) for r, b, t in ((4, 1, 0), (3, 2, 5), (4, 2, 0))]

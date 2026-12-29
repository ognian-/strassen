"""Travel once, then buy any number of independent date replicas."""

from itertools import combinations
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from .closing import compile_solver
from .turncost import arrange, replay

REQUIRES = ("turnjoint",)


def length(d):
    return (5 * d + 2 * (d % 2) + 2) // 3


def graphs():
    E = list(combinations(range(5), 2))
    yield []
    yield [(0, 1), (1, 2), (2, 3)]
    yield [(0, 1), (1, 2), (2, 3), (0, 3)]
    yield [(i, j) for i in range(2) for j in range(2, 5)]
    yield [(i, j) for i, j in E if i < 2]
    yield E[:-1]
    yield E


def controls():
    out = []
    for d, w in enumerate(graphs()):
        V = [31 ^ (1 << i) ^ (1 << j) for i, j in w]
        T = [
            sum(((a >> x) ^ (a >> y)) & 1 for a in V)
            for x, y in combinations(range(5), 2)
        ]
        assert len(w) == length(d) and min(T) == d
        out.append([d, V, T])
    return out


def bounds(visits, d):
    L = length(d)
    top = []
    for j, (a, b) in enumerate(visits):
        t = 0
        # If j triples are visited, each absent complement pair needs
        # this many two-slot readings. The non-fourth fee covers them.
        while True:
            num = 7 * d - 4 * (L + t)
            if (10 - j) * max(0, (num + 1) // 2) <= 3 * (L + t) - 5 * d:
                break
            t += 1
        top.append([a + t, b + t])
    return [min(x) for x in zip(*top, strict=True)]


def run(times, inputs):
    z = get("turnjoint", inputs)
    assert all(r["classes"][3] == (20 if r["orient"] else 10) for r in z)
    triples = [i for i in range(32) if i.bit_count() == 3]
    task = []
    for j in range(1, 11):
        task.append(" ".join(map(str, [5, j, 1, sum(1 << i for i in triples)])))
    with TemporaryDirectory() as h:
        f = compile_solver(h, "_turncost")
        raw = iter(check_output([f], input="\n".join(task), text=True).splitlines())
    visits = [[0, 0]]
    out = []
    for j in range(1, 11):
        v = []
        row = next(raw)
        assert row.startswith("census ")
        P = []
        for i in range(3):
            _, cost, *w = next(raw).split()
            assert len(w) == j
            if i:
                R, G = arrange(5, list(map(int, w)), i == 2)
                end, K = replay(5, G)
                assert K == R and len(G) == int(cost)
                assert len(set(K)) == j and set(K) <= set(triples)
                if i == 2:
                    assert end == list(range(5))
                v.append(int(cost) - j)
                P.append([R, G])
        out.append([row, P])
        visits.append(v)
    assert not list(raw)
    checks = controls()
    thresholds = []
    for r in range(6):
        a = []
        for k in range(200):
            d = r + 6 * k
            if d < 1:
                continue
            u = bounds(visits, d)
            if u != visits[-1]:
                a.append([k, u])
        assert a[-1][0] < 199
        thresholds.append([r, a[-1][0] + 1, a[-1][1]])
    return {
        "visits": visits,
        "witness": out,
        "static": checks,
        "thresholds": thresholds,
    }

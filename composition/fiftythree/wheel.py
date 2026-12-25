"""Sharp fixed and permuted wheel bounds with explicit separation."""

from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ._bounds import D, I, band
from ._hessian import Jet

REFS = [
    [
        ".26866247611073399094518887559598696823546069657527242426738",
        ".65363436674879638745799869176765618375136543129635434549818",
        ".26866247611073399094518887559598696823546069657527242426738",
        ".24282453318788050323286538778029334836072405099283382036084",
    ],
    [
        ".24784888648051247192438998978164835251262788481149861894137",
        "1",
        ".27424919109824946848410529711672891465329461224594622183140",
        ".23370885098432434385190033300881222088970333858226547991918",
    ],
]
S = 2**36


def score(params, j):
    u = [Jet.var(x, k, 4) for k, x in enumerate(params)]
    s = [0] * 4
    total = 0
    for i in range(4):
        k = (i + 1) % 4
        a, b = u[i], u[k]
        w = (a * b / (1 - a * b)).sqrt()
        s[i] += w * (1 - a)
        s[k] += w * (1 - b)
        if i >= 2:
            total += (1 + j * (i == 3)) * w * (1 - a) * (1 - b) / (a + b - 2 * a * b)
    return total + s[3] * (s[0] * (1 + j) + s[1] + s[2]) / sum(s)


def limits(j):
    u = list(map(Q, REFS[j]))
    box = [(int((a - Q(1, 10**5)) * S), int(min(a + Q(1, 10**5), 1) * S)) for a in u]
    low = int(Q(["1.0781113290", "1.6094370740"][j]) * S)
    return u, box, low


def local(j):
    q, b, low = limits(j)
    assert all(l < t * S <= h for t, (l, h) in zip(q, b, strict=True))
    G = score([band(Q(l, S), Q(h, S)) for l, h in b], j)
    J = score(q, j)
    assert J.a.l * S > low * D
    free = [0, 2, 3] if j else [0, 1, 2, 3]
    if j:
        assert G.b[1].l > 0
    weights = [10, 0, 13, 9] if j else [10, 5, 10, 8]
    gaps = []
    for i in free:
        v = weights[i]
        diff = -G.c[i][i].h * v - sum(
            G.c[i][k].absmax() * weights[k] for k in free if k != i
        )
        assert 1000 * diff > v * D, (i, diff)
        gaps.append(1000 * diff // (v * D))
    # Negative Hessian bounded above by -I/1000 at every point.
    error = 1000 * sum(J.b[k].absmax() for k in free)
    assert error * 10**54 < D
    U = [
        band(t - Q(error, D), t + Q(error, D)) if i in free else I.from_number(t)
        for i, t in enumerate(q)
    ]
    ans = score(U, j).a.report(46)
    assert ans[1] - ans[0] == 1
    return {
        "bound": ans,
        "parameters": [r.report(48) for r in U],
        "lower": low,
        "box": b,
        "diagonal": gaps,
        "derivative": G.b[1].report(10) if j else None,
        "rootError": error,
        "slope": [J.b[k].report(67) for k in free],
    }


def prune(rows):
    requests = "".join(
        " ".join(map(str, [j, line["lower"], *(v for q in line["box"] for v in q)]))
        + "\n"
        for j, line in enumerate(rows)
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "wheel"
        check_call(
            [
                "g++",
                "-Wall",
                "-Wextra",
                "-std=c++20",
                "-O3",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ]
        )
        trace = iter(
            check_output([path], input=requests.encode()).decode().splitlines()
        )
    for i, row in enumerate(rows):
        j, s, k, v = map(int, next(trace).split())
        assert (i, S, row["lower"]) == (j, s, k) and v < k
        hist = []
        for line in trace:
            if line == "-1":
                break
            hist.append(list(map(int, line.split())))
        assert sum(Q(n, 1 << d) for d, h, n in hist) == 1
        row.update(peak=v, leaves=sum(z[-1] for z in hist), hist=hist)
    assert not list(trace)


def target():
    r = [I.from_number(Q(t)) for t in ["1", "1.4", ".8", "1.3", ".51", ".73"]]
    r[4] = band(Q("0.5095"), Q("0.5105"))
    g = [[0] * 6 for _ in r]
    for f in [(0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4)]:
        a, b, c = f
        rho = (r[a] * r[b] * r[c] / (r[a] + r[b] + r[c])).sqrt()
        for i, k in combinations(f, 2):
            z = rho / (r[i] + r[k])
            g[i][k] += z
            g[k][i] += z
    for k in (5, 4):
        t = sum(g[k][:k])
        for a, b in combinations(range(k), 2):
            z = g[a][k] * g[b][k] / t
            g[a][b] += z
            g[b][a] += z
    e = sum(g[3][:3])
    f = e + g[3][1]
    assert e.inside(Q(114, 100), Q(115, 100))
    assert f.inside(Q(142, 100), Q(144, 100))
    return {
        "entries": [g[a][b].report() for a, b in combinations(range(4), 2)],
        "degree": e.report(),
        "opposite": f.report(),
    }


def run(times, inputs):
    z = (1 + I.from_number(5).sqrt()) / 2
    opposite = 4 * (z * (2 - z)).sqrt() / (1 + z)
    assert opposite.inside(Q("1.2011"), Q("1.2012"))
    rows = [local(j) for j in range(2)]
    prune(rows)
    return {
        "scale": S,
        "maxima": rows,
        "opposite": opposite.report(46),
        "target": target(),
    }

"""Generate minimal failing sets via the complete simplicial boundary."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fortyfive.harmonics import get, signals


def analyze(g, *_):
    atoms = sorted({x for x, i, j in g})
    edges = sorted({(i, j) for x, i, j in g})
    Q = sorted({i for x, i, j in g} | {j for x, i, j in g})
    assert len(Q) == 24
    terms = {}
    for i in range(64):
        v = sum(((x >> i) & 1) << j for j, x in enumerate(atoms))
        full = (1 << len(atoms)) - 1
        if v not in (0, full) and full ^ v not in terms:
            terms.setdefault(v, i)
    assert len(terms) == 36
    mask = sum(1 << j for j in terms.values())
    text = [len(edges)]
    for i, j in edges:
        group = sorted(x for x, u, v in g if (u, v) == (i, j))
        text.extend([Q.index(i), Q.index(j), len(group), *group])
    rows = get("harmonics")["roots"]
    for a, b, r, *_ in rows:
        text.extend([a, b, r, mask & ~(a | b | r)])
    with TemporaryDirectory() as d:
        path = Path(d) / "color"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ]
        )
        out = check_output([path], text=True, input=" ".join(map(str, text)))
    results = []
    for (a, b, r, *_), line in zip(rows, out.splitlines(), strict=True):
        it = iter(map(int, line.split()))
        layers = []
        while n := next(it):
            failed = next(it)
            examples = [next(it) for _ in range(min(4, failed))]
            layers.append([n, failed, examples])
        results.append([a, b, r, layers])
    return results


def run(times, inputs):
    return signals(analyze)

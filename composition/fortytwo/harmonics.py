"""All widths of quadratic disclosures. Fingerprints reject, exact masks accept."""

from ..thirtynine.common import get
from ..thirtythree.disclosure import signals
from ..thirtytwo.disclosure import coloring

from collections import Counter, defaultdict
from itertools import combinations
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from random import Random


def screen(vectors, edges, cuts, A):
    masks = sorted({tuple(e) for cut in cuts for e in cut})
    membership = [
        sum(1 << j for j, t in enumerate(cuts) if list(e) in t) for e in masks
    ]
    rng = Random(3907)
    samples = []
    for e in masks:
        m = edges[e]
        row = []
        for _ in range(24):
            w = rng.getrandbits(m.bit_length()) & m
            if w.bit_count() % 2 == 0:
                w ^= m & -m
            row.append(w)
        samples.append(row)
    terms = {1 << j: x for j, x in vectors.items()}
    for a, b in combinations(vectors, 2):
        terms[(1 << a) | (1 << b)] = vectors[a] & vectors[b]
    raw = [str(len(masks)), str(len(terms)), str(len(cuts)), *map(str, membership)]
    for k, v in terms.items():
        raw.append(str(k))
        raw.extend(
            str(sum(((w & v).bit_count() % 2) << j for j, w in enumerate(row)))
            for row in samples
        )

    order = sorted(edges)
    raw.extend([str(len(order))])
    for e in order:
        raw.extend([str(i) for i in range(len(A)) if edges[e] >> i & 1] + ["-1"])
    raw.extend(str(x) for x in A)
    with TemporaryDirectory() as d:
        exe = Path(d) / "screen"
        code = Path(__file__).with_name("index.cpp")
        check_output(["g++", "-O3", "-std=c++20", "-march=native", code, "-o", exe])
        from subprocess import Popen, PIPE

        with Popen([exe, "0"], stdin=PIPE, stdout=PIPE, text=True) as worker:
            worker.stdin.write(" ".join(raw) + "\n")
            worker.stdin.flush()
            count = int(worker.stdout.readline())
            graphs = [
                tuple(map(int, worker.stdout.readline().split())) for _ in range(count)
            ]

            @cache
            def score(v):
                return coloring(tuple(e for i, e in enumerate(order) if v >> i & 1))[0]

            accepted = [
                all(
                    score(sum(w << (64 * i) for i, w in enumerate(g[j : j + 3]))) <= 13
                    for j in (0, 3)
                )
                for g in graphs
            ]
            worker.stdin.write(" ".join(str(int(v)) for v in accepted) + "\n")
            worker.stdin.flush()
            rows = [list(map(int, line.split())) for line in worker.stdout]
            assert worker.wait() == 0
    return dict(
        graphs=count,
        successful=sum(accepted),
        widths=rows[:37],
        gaps=rows[37:38],
        largest=rows[38:],
    )


def optimize(g, *_, wide=False):
    W = Counter(x for x, a, b in g)
    A = sorted(W)
    idx = {v: i for i, v in enumerate(A)}
    edges = defaultdict(int)
    for x, a, b in g:
        edges[a, b] |= 1 << idx[x]
    full = (1 << len(A)) - 1
    cols = {}
    for j in range(64):
        v = sum(((x >> j) & 1) << i for i, x in enumerate(A))
        if v not in (0, full) and full ^ v not in cols:
            cols.setdefault(v, j)
    vectors = {v: k for k, v in cols.items()}
    cuts = get("harmonics")["cuts"]
    for row in cuts:
        nodes = sorted({v for e in row for v in e})
        assert len(nodes) == 14 and list(combinations(nodes, 2)) == list(
            map(tuple, row)
        )

    result = screen(vectors, edges, cuts, A)
    from .common import get as control

    old = control("bands")
    for r, passed, graphs, winners in old["bands"]:
        assert result["widths"][r][1] == len(winners)
    assert [r[0] for r in result["widths"]] == old["hist"]
    assert result["widths"][9][1] == len(control("harmonics")["answers"])
    return result


def run(times, inputs):
    return signals(optimize)

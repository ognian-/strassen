"""Post hoc. How many of the old basis directions could coexist?"""

from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..nine.matrix import build
from .matrix import forced
from .outer import bases
from .common import get, HERE


def graphs(inputs):
    dirs = {(k, m): [(i, x) for x in vals] for k, (m, i, u, n, *vals) in forced()}
    for k, data in get("matrix", inputs).items():
        for m, i, u, a, n, t, b, *v in data:
            pairs = [((i, x), (i, y)) for x, y, *_ in zip(*[iter(v[4 + t + b :])] * 6)]
            yield k, m, dirs[k, m], pairs
    saved = bases()
    for k, data in get("outer", inputs).items():
        for m, n, s, p, c, *v in data:
            vs = [(i, x) for i in range(3) for x in saved[k, m, i][1:]]
            pairs = [((i, x), (j, y)) for i, x, j, y, *_ in zip(*[iter(v)] * 6)]
            assert c == len(pairs)
            yield k, m, vs, pairs


def run(times, inputs):
    requests = []
    order = []
    for k, m, vs, pairs in graphs(inputs):
        n = len(vs)
        parts = [sum(1 << j for j, (a, x) in enumerate(vs) if a == i) for i in range(3)]
        edges = [0] * n
        for a, b in pairs:
            i, j = vs.index(a), vs.index(b)
            edges[i] |= 1 << j
            edges[j] |= 1 << i
        order.append((k, m))
        requests.extend((n, *parts, *edges))
    with TemporaryDirectory() as d:
        exe = build(d, "retained", HERE)
        raw = check_output([exe], input=" ".join(map(str, requests)), text=True)
    bysize = Counter()
    records = []
    for key, line in zip(order, raw.splitlines(), strict=True):
        n, best, count, example, common, possible, *hist = map(int, line.split())
        assert (
            len(hist) == best + 1 and hist[-1] == count and example.bit_count() == best
        )
        assert common & example == common and possible & example == example
        bysize[n, best] += 1
        records.append([*key, n, best, count, example, common, possible, hist])
    return dict(records=records, counts=sorted(bysize.items()))

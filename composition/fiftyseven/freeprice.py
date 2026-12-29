"""Price the cyclic reader on constraints that really survive forgetting the origin."""

import json
from fractions import Fraction
from pathlib import Path

from ..fortyseven.common import get
from . import _threeprices as t
from . import coreprice as c

REQUIRES = ("coregraph", "coreprice", "sevenplus")


def geometry(graph, images):
    assert len(graph) == t.TOTAL
    for i, d in enumerate(graph):
        assert d.bit_length() <= t.TOTAL
        assert all(graph[q] >> i & 1 for q in t.bits(d))
        assert d >> i & 1
        for r in images:
            assert sum(1 << r[j] for j in t.bits(d)) == graph[r[i]]
        if i % 36 < 25:
            assert d >> (36 * (i // 36)) & t.ZONE == t.ZONE
        if i % 36 < 16:
            assert d & t.HUBS == t.HUBS


def patterns(z, images):
    group = list(t.stabilizer(z, images))
    for k in range(8):
        if any(j + 1 not in z for j in t.bits(k)):
            continue
        targets = [sum(1 << p[j] for j in t.bits(k)) for _, p in group]
        if min(targets) == k:
            yield k, [g for g, v in zip(group, targets, strict=True) if v == k]


def tree(z, graph, triples, group, thin, prelude, root):
    no = set()
    out = []
    for v, w in prelude:
        assert 0 <= v < t.OFFSET
        pair = divmod(v, 3)
        rows = t.system(z, graph, 109, yes=[pair], no=no, thin=thin)
        if isinstance(rows, str):
            assert rows == w
            out.append([v, 0, 0, w])
        else:
            f, g = t.bound(rows, w)
            assert f > 109 * g
            out.append([v, 0, len(w), str(Fraction(f, g))])
        no.update(t.orbit(pair, group))

    def visit(node, branch):
        if len(node) == 3:
            v, a, b = node
            assert type(v) is int and 0 <= v < t.OFFSET
            visit(a, [*branch, ([v], [], 0)])
            visit(b, [*branch, ([], [v], -1)])
            return
        req, w = node
        for x in req:
            assert len(x) == 3 and all(y % 3 == j for j, y in enumerate(x))
            assert tuple(sorted(y // 3 for y in x)) in triples
        extra = [*branch, *[([], p, -1) for p in req]]
        rows = t.system(z, graph, 109, no=no, thin=thin, extra=extra)
        if isinstance(rows, str):
            assert rows == w
            out.append([-1, 0, 0, w])
        else:
            f, g = t.bound(rows, w)
            assert f > 109 * g
            out.append([-1, len(req), len(w), str(Fraction(f, g))])

    visit(root, [])
    return out


def run(times, inputs):
    images = c.transport()[1]
    core = get("coregraph", inputs)[1]
    D = core["graph"]
    geometry(D, images)
    H = c.demands(core["details"], images)
    assert len(H) == 10446
    names = dict(c.cases())
    saved = json.loads(Path(__file__).with_name("_cyclicprices.json").read_text())
    price = {}
    for z in t.words():
        label = "".join(map(str, z))
        for mask, group in patterns(z, images):
            key = label + "." + str(mask)
            thin = tuple(t.bits(mask))
            if key not in saved:
                assert mask == 0
                price[key] = c.certify(z, D, H, group, names[label])
            else:
                price[key] = tree(z, D, H, group, thin, *saved.pop(key))
    assert not saved and len(price) == 468
    upper = get("sevenplus", inputs)
    assert upper["free"]["tables"][-1] == 0 and max(map(len, upper["panels"])) == 110
    return {"minimum": 110, "patterns": len(price), "profiles": price}

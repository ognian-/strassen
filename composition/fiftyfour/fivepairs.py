"""The exact release radius for 15 products, and every closest repair."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree.lift import charge, span, src
from ..fortyseven.common import get
from ._releasefive import census
from .common import old, past
from .release import circuit, transpose


def key(column):
    return tuple(sorted({x for x in column if x.bit_count() > 1}))


def price(words):
    forms = sorted({key(u) for w in words for u in zip(*w, strict=True)})
    lines = "".join(" ".join(map(str, [len(t), *t])) + "\n" for t in forms)
    with TemporaryDirectory() as d:
        path = Path(d) / "forms"
        src = Path(__file__).with_name("xforms.cpp")
        check_output(["g++", "-std=c++20", "-O3", str(src), "-o", str(path)])
        text = check_output([str(path)], input=lines, text=True)
    table = {}
    for F, line in zip(forms, text.splitlines(), strict=True):
        p, q, *Q = map(int, line.split())
        n = len(F)
        assert p >= q and len(Q) == 2 * n + p + q
        table[F] = (circuit(F, Q[: n + p], True), circuit(F, Q[n + p :], False))
    num = {F: i for i, F in enumerate(forms)}
    results = []
    for w in words:
        keys = list(map(key, zip(*w, strict=True)))
        for script in table[keys[2]]:
            transpose([z for x, y, z in w], script)
        prices = [sum(charge(w))] + [
            sum(len(table[k][i]) for k in keys) for i in range(2)
        ]
        results.append([prices, list(map(num.get, keys))])
    return [[F, *table[F]] for F in forms], results


def run(times, inputs):
    # The lower bound excludes all charts at distance at most four.
    assert get("flats", inputs)["size"][:2] == [877632] * 2
    assert {q[0] for q in get("basiswalk", inputs)["distance"]} == {5}
    target = old("lift")["target"]
    retained = past(52, "split")["types"]
    out, words = census(retained, target)
    _, _, T = next(t for t in past(44, "lift") if t[:2] == [19, 0])[-1]
    assert len(words) == 48
    for W in [T, *words]:
        assert len(W) == 15 and src.tensor(W) == target
        assert len(span(src.outer(y, z) for _, y, z in W)) == 15
    tables, payment = price([T, *words])
    hist = Counter()
    receipts = []
    distance = Counter()
    for w, p in zip([T, *words], payment, strict=True):
        A = {(y, z) for x, y, z in w}
        records = []
        for i, (_, _, t, _) in enumerate(retained):
            released = [j for j, (_, y, z) in enumerate(t) if (y, z) not in A]
            records.append((len(released), i, released))
        n = min(records)[0]
        closest = [(j, k) for l, j, k in records if l == n]
        if w is T:
            assert n > 5
            out["control"] = [T, p, n, closest]
        else:
            assert n == 5
            for i, j in closest:
                assert len(span(retained[i][2][k][0] for k in j)) == 3
            distance[tuple(i for i, j in closest)] += 1
            receipts.append([w, p, closest])
            hist[tuple(p[0])] += 1
    out.update(
        {
            "costs": sorted(hist.items()),
            "closest": sorted(distance.items()),
            "tables": tables,
            "repairs": receipts,
        }
    )
    return out

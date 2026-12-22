"""A separate held cohort. Rank a fixed dictionary on fresh direct menus."""

from ..thirtytwo.larch import R, read
from random import Random
from collections import defaultdict, Counter
from hashlib import sha256


def run(times, inputs):
    folder = R / "larch3-A18-B18.gDtsiCTc/founder"
    digests = {}

    def table(name):
        p = folder / f"{name}.tsv"
        digests[name] = sha256(p.read_bytes()).hexdigest()
        return list(read(p))

    def address(r):
        return tuple(r[k] for k in ("m", "d", "x"))

    ids = {address(r): int(r["id"]) for r in table("dictionary")}
    training = defaultdict(list)
    for r in table("training"):
        training[r["lineage"]].append((int(r["step"]), ids[address(r)], int(r["gain"])))
    scores = [Counter() for _ in range(4)]
    for name, g in sorted(training.items()):
        g.sort()
        perm = list(range(len(g)))
        Random(name).shuffle(perm)
        for t, i, v in g:
            assert 0 <= t < len(g)
            for s, k in zip(scores, [None, t, len(g) - 1 - t, perm[t]]):
                s[i] += v * (1 if k is None else 1 + min(2, 3 * k // len(g)))
    menus = defaultdict(dict)
    for r in table("prices"):
        if r["family"] == "memory" and r["lineage"].endswith("-de-novo"):
            menus[r["lineage"]][ids[address(r)]] = r
    assert not set(training) & set(menus) and len(menus) == 30
    # Use prices only for retrospective scoring of the frozen ranking.
    orders = {
        name: [sorted(g, key=lambda i: (-s[i], i)) for s in scores]
        for name, g in menus.items()
    }
    truth = defaultdict(list)
    for r in table("events"):
        if int(r["step"]) < 5:
            truth[r["lineage"]].append(int(r["id"]))
    out = []
    for name, seq in sorted(orders.items()):
        Y = truth[name]
        assert len(Y) == 5
        trials = []
        for ranking in seq:
            row = []
            for n in [1, 5]:
                ids0 = ranking[:n]
                docs = [menus[name][i] for i in ids0]
                row.append(
                    [
                        ids0,
                        int(Y[0] in ids0),
                        sum(v in ids0 for v in Y),
                        max(int(r["origin"]) - int(r["price"]) for r in docs),
                        sum(int(r["joins"]) for r in docs),
                    ]
                )
            trials.append(row)
        out.append([name, Y, trials])
    return dict(
        pins=digests,
        histories=len(training),
        training=sum(map(len, training.values())),
        menus=sum(map(len, menus.values())),
        rows=out,
    )

from ..thirtytwo.larch import load, B
from ..thirtytwo.temporal import decorate
from .contact import metric, measure
from random import Random


def run(times, inputs):
    load()
    import a15_temporal as t
    import a15_temporal_actions as a

    data = a.dataset(B / "founder", "pair")
    rng = Random(330)
    collisions = {}
    proof = []
    paid = duplicates = actual = 0
    for name, (group, radius, menu, labels, floor, probes) in data.items():
        decorate(menu)
        cutoff = sorted({v["quote"] for v in menu.values()})[:3][-1]
        edges = {tuple(sorted(k)) for k, v in menu.items() if v["quote"] <= cutoff}
        dist = metric(24, edges)
        assert dist == metric(24, list(edges) * 2)
        actual += 276
        extra = {}
        slots = []
        for (u, v), entry in menu.items():
            e = tuple(sorted([u, v]))
            if e not in extra:
                extra[e] = measure(24, edges, e, dist)
                paid += 276
                actual += 276
            gaps = extra[e]
            # Relative score changes on each adjacent action, including exact dwell.
            x, y = entry["direct"][:2]
            obs = (u, v, x, y, int(x == y), *entry["degree"], *gaps)
            entry.update(gaps=gaps, window=[x, y, int(x == y), *gaps], twice=gaps * 2)
            duplicates += int((v, u) in menu)
            slots.append((obs, labels[u, v] == min(labels.values())))
        target = {key for key, price in labels.items() if price == min(labels.values())}
        for obs, ok in slots:
            for old, wins, tag in collisions.get(obs, []):
                if not target & wins and ok != tag and len(proof) < 8:
                    proof.append([obs, old, name, sorted(wins), sorted(target)])
            collisions.setdefault(obs, []).append((name, target, ok))
        seq = [v["gaps"] for v in menu.values()]
        rng.shuffle(seq)
        for v, z in zip(menu.values(), seq):
            v["permuted"] = z
    saved = a.MODES, t.MODES
    try:
        a.MODES = t.MODES = ["gaps", "window", "permuted", "twice"]
        rows = list(a.decisions(data, "pair"))
    finally:
        a.MODES, t.MODES = saved
    return dict(
        rows=rows,
        proof=proof,
        labels=len(collisions),
        distances=actual,
        deletions=paid,
        reverse=duplicates,
    )

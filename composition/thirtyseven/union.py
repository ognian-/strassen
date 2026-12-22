from ..thirtythree import union
from ..thirtysix.common import get


def run(times, inputs):
    z = get("union")["tables"]
    out = union.run(
        times,
        inputs,
        [dict({tuple(r[0]): r for r in t["records"]}, additional=inspect) for t in z],
    )
    return [
        [
            t["control"],
            t["trials"],
            [[j, v[-1]] for j, v in enumerate(t["records"]) if len(v) == 9],
        ]
        for t in out
    ]


def inspect(trials, arrivals, groups, graph, trial, domain, allowed, cover):
    assert all(not answer for g, answer in trials)
    base = set.intersection(*(set(g) for g, _ in trials))
    region = tuple(v for v in trials[0][0] if v in base)
    skip = tuple(
        (v, 1, i, z)
        for v in region
        for i, (z, _) in enumerate(arrivals[v])
        if z not in base
    )
    forward = tuple(
        (v, 0, i, z)
        for v in region
        for i, (z, _) in enumerate(domain(v)[4])
        if z not in base
    )
    empty = not trial(region, skip + forward)
    single = None
    if not empty:
        for h in forward:
            if not trial(region, skip + tuple(t for t in forward if t != h)):
                single = h
                break
    relaxed = empty or single is not None or not trial(region, skip)
    answers = []
    for g, _ in trials:
        (src,) = set(g) - base
        incoming = sorted({z for v in g for z, _ in arrivals[v] if z not in g})
        left = []
        for z in incoming:
            pair = tuple(sorted([src, z]))
            available = (
                empty
                or (single and single[-1] not in pair)
                or (relaxed and all(q[-1] not in pair for q in forward))
            )
            if available and all(
                len(groups[v]) == 1
                or len(cover(*allowed(v, region + pair))) >= len(groups[v])
                for v in pair
            ):
                continue
            left.append(z)
        answers.append([src, len(incoming), left])
    return [region, empty, single, relaxed, answers]

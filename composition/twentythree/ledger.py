"""Join exclusions by host and slot mask, recording the transfer source and direction."""

import json
from collections import Counter

from ..thirteen.matrix import encode, variants
from ..twentytwo.steering import completion
from .representatives import groups


def run(times, inputs):
    def get(name):
        return json.loads((inputs / (name + ".json")).read_text())

    old, todo = groups()
    reps = get("representatives")
    pop = {(k, m): "auto" if a else "sensitive" for a, _, m, k in todo}
    assert len(pop) == 2526
    matrix = {(k, m) for k, v in get("matrix").items() for m, *_ in v}
    assert matrix == set(pop) | set(old)
    paired = {(k, m) for k, rows in get("forced").items() for m, bad, *_ in rows if bad}
    lower = {
        (k, m)
        for p in ["lower", "backfill"]
        for k, rows in get(p).items()
        for m, bad, *_ in rows
        if bad
    }
    assert lower.isdisjoint(paired)
    assert paired | lower == {(k, x[0]) for k, v in get("replay").items() for x in v}
    stages = {
        "forced": paired & matrix,
        "uncapped": {(reps[i]["host"], x[0]) for i, x, y in get("uncapped") if x[1]},
        "same": {
            (k, x[0])
            for k, r in get("continue_span")["rows"].items()
            for x in r
            if x[1]
        },
    }
    assert not any(a[1] for v in get("matrix").values() for a in v)
    total = set.union(*stages.values())
    assert total <= pop.keys()
    transfers = []
    for i, r in enumerate(reps):
        cases = [(r["host"], r["mask"])] + [(k, m) for k, m, *_ in r["copies"]]
        source = next((x for x in cases if x in total), None)
        if not source:
            continue
        for key in cases:
            if key not in total:
                total.add(key)
                transfers.append([i, source, key])
    stages["transfer"] = {tuple(r[-1]) for r in transfers}

    # Host names in these sets have salted hashes. Keep category order stable.
    def categories(keys):
        return dict(sorted(Counter(pop[key] for key in keys).items()))

    count = {stage: categories(keys) for stage, keys in stages.items()}
    active = set(pop) - total
    assert len(active) + len(total) == 2526 and not any(
        k == "laderman" for k, m in active
    )
    # Keep one address per still-open equivalence class. A representative
    # without a forced first projection needs a different outer search.
    tried = {
        (k, row[0]) for k, rows in get("continue_span")["rows"].items() for row in rows
    }
    ready = {(k, row[0]) for k, rows in get("matrix").items() for row in rows if row[5]}
    queue = {"another_direction": [], "no_forced_direction": []}
    seen = set()
    for i, r in enumerate(reps):
        key = (r["host"], r["mask"])
        group = {key, *((k, m) for k, m, *_ in r["copies"])}
        if not group & active:
            continue
        assert group <= active and seen.isdisjoint(group)
        seen.update(group)
        assert (key in ready) == (key in tried)
        queue["another_direction" if key in tried else "no_forced_direction"].append(i)
    assert seen == active
    fresh = get("nine")
    population = {(k, x[0]) for k, r in fresh.items() for x in r}
    earlier = {(k, x[0]) for k, r in get("backfill").items() for x in r}
    assert len(earlier) == 7425 and not earlier & population
    pairs = {(k, a[0]) for k, r in fresh.items() for a in r if a[2]}
    assert not pairs & (paired | lower)
    result9 = Counter()
    for stage, keys in [
        ("primary", pairs),
        ("lower", lower),
        ("forced", paired - matrix),
    ]:
        assert keys <= population | earlier
        result9[stage] = [len(keys & population), len(keys & earlier)]
    sampled = (population | earlier) - pairs - lower - paired
    assert len(sampled) + sum(map(sum, result9.values())) == len(population | earlier)
    hosts = {
        k: [list(map(int, l.split())) for l in encode(h).splitlines()]
        for k, h in variants()
    }
    examples = {}
    sizes = Counter()
    for k, v in fresh.items():
        for m, _, why, n, i, u, j, w, _ in v:
            if not n:
                continue
            base = [t for h, t in enumerate(hosts[k]) if m >> h & 1]
            path = [(i, u), (j, w)]
            rows = completion(base, path)
            assert not why or len(rows) > 12
            sizes[len(rows), bool(why)] += 1
            if len(rows) <= 12:
                examples.setdefault(k, [m, path, rows])
    return dict(
        previous=old,
        eight=count,
        total=len(total),
        open8=categories(active),
        representatives8=queue,
        overlaps=sum(map(len, stages.values())) - len(total),
        transfers=transfers,
        nine=result9,
        open9=5934833 - sum(sum(a) for a in result9.values()),
        sampled_open9={k: sorted(m for h, m in sampled if h == k) for k in fresh},
        direct=sorted(sizes.items()),
        examples=examples,
    )

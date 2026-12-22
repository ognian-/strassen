"""Go one more exchange from the 2400 shortened products of XXXII."""

import json
from collections import Counter

from ..twentyeight import double as d
from .common import get as p31


def run(times, inputs, depth_limit=6):
    def get(name, index=None):
        data = json.loads((inputs / (name + ".json")).read_text())
        return {
            (k, r[0]) for k, v in data.items() for r in v if index is None or r[index]
        }

    pop = get("nine")
    win = [get("nine", 2), get("lower", 1), get("forced", 1)]
    assert (
        len(set.union(*win)) == sum(map(len, win)) and get("replay") == win[1] | win[2]
    )
    if depth_limit == 14:
        from ..fortyone.common import get as p40

        base = p40("eleventh")
        sample, starts0, unvisited = 16355, 5, 5872994
    elif depth_limit == 13:
        from ..forty.common import get as p39

        base = p39("eleventh")
        sample, starts0, unvisited = 15311, 92, 5876942
    elif depth_limit == 12:
        from ..thirtynine.common import get as p38

        base = p38("eleventh")
        sample, starts0, unvisited = 14323, 619, 5880946
    elif depth_limit == 11:
        from ..thirtyeight.common import get as p37

        base = p37("tenth")
        sample, starts0, unvisited = 13301, 1631, 5884916
    elif depth_limit == 10:
        from ..thirtyseven.common import get as p36

        base = p36("ninth")
        sample, starts0, unvisited = 12247, 2559, 5888878
    elif depth_limit == 9:
        from ..thirtysix.common import get as p35

        base = p35("eighth")
        sample, starts0, unvisited = 11186, 3055, 5892937
    elif depth_limit == 8:
        from ..thirtyfive.common import get as previous

        base = previous("seventh")
        sample, starts0, unvisited = 10154, 3034, 5897170
    elif depth_limit == 7:
        from ..thirtyfour.common import get as p33

        base = p33("sixth")
        sample, starts0, unvisited = 9025, 2868, 5901611
    else:
        base = p31("fourth")
        sample, starts0, unvisited = 8411, 2400, 5903814
    prev = base["coverage"]
    assert (
        prev["sample"] == sample
        and not base["hits"]
        and sum(base["sizes"].values()) == starts0
    )
    assert prev["open"] == unvisited
    fresh = sorted(pop - set.union(*win))
    coverage = dict(
        new=len(pop),
        rejected=list(map(len, win)),
        survivors=fresh,
        open=prev["open"] - len(pop) + len(fresh),
        sample=prev["sample"] + len(fresh),
    )
    hosts = {
        k: [list(map(int, left.split())) for left in d.encode(v).splitlines()]
        for k, v in d.variants()
    }
    starts = 0
    sizes = Counter()
    small = []
    jobs = []
    queue = {}
    from ..twentynine.common import old as earlier28

    for year, k, key, n, earlier in earlier28("resplit")["records"]:
        if n != 12:
            continue
        m, i, u, j, w = key
        t = [a for pos, a in enumerate(hosts[k]) if m >> pos & 1]
        q = d.completion(t, [(i, u), (j, w)])
        goal = d.tensor(q)
        seen = {d.freeze(q)}
        layer = {d.freeze(q): ([], q)}
        for stage in range(3):
            after = {}
            for path, r in layer.values():
                for a, s in d.exchange(r):
                    if stage < 2:
                        after.setdefault(d.freeze(s), (path + [a], s))
                    for mode, z in enumerate([s, d.completion(s, [])]):
                        tag = d.freeze(z)
                        if tag in seen:
                            continue
                        seen.add(tag)
                        if stage == 2 and len(z) == 11:
                            after[tag] = (path + [a, mode], z)
            layer = after
        for depth in range(4, depth_limit):
            after = {}
            for path, r in layer.values():
                for a, s in d.exchange(r):
                    for mode, z in enumerate([s, d.completion(s, [])]):
                        tag = d.freeze(z)
                        if tag not in seen:
                            seen.add(tag)
                            assert len(z) == 11 and d.tensor(z) == goal
                            after[tag] = (path + [a, mode], z)
            layer = after
        starts += len(layer)
        tests = []
        data = []
        for path, r in layer.values():
            for a, s in d.exchange(r):
                for mode, z in enumerate([s, d.completion(s, [])]):
                    tag = d.freeze(z)
                    if tag in seen:
                        continue
                    seen.add(tag)
                    assert d.tensor(z) == goal
                    sizes[len(z)] += 1
                    if len(z) < 11:
                        small.append([k, key, path, a, mode, z])
                    else:
                        tests.append([path, a, mode])
                        data.extend([*key, len(z), *sum(map(list, tag), [])])
        if tests:
            jobs.append((k, data))
            queue.setdefault(k, []).append((key, tests))
    assert starts == starts0
    hits = []
    records = []
    raw = d.batch("resplit", jobs, times, 3)
    for k, rows in queue.items():
        it = iter(raw[k])
        for key, tests in rows:
            hist = Counter()
            for desc in tests:
                m, x, y, n, *v = next(it)
                assert m == key[0]
                hist[x, y, n] += 1
                if v:
                    expr = list(zip(*[iter(v)] * 3, strict=True))
                    assert len(expr) <= 14 and d.tensor(
                        [a for i, a in enumerate(hosts[k]) if m >> i & 1]
                    ) == d.tensor(expr)
                    hits.append([k, key, desc, expr])
            records.append([k, key, len(tests), sorted(hist.items())])
        assert not list(it)
    return dict(
        coverage=coverage,
        starts=starts,
        records=records,
        hits=hits,
        small=small,
        sizes=sizes,
    )

"""Third binary basis changes and exact spaces of individual tensor summands."""

import json
from collections import Counter

from ..twentyeight import double as d
from .common import old


def space(z):
    piv = {}
    for x, y, w in z:
        v = sum(
            w << (9 * (9 * i + j))
            for i in range(9)
            if x >> i & 1
            for j in range(9)
            if y >> j & 1
        )
        for p in sorted(piv, reverse=True):
            if v >> p & 1:
                v ^= piv[p]
        if v:
            h = v.bit_length() - 1
            for p in piv:
                if piv[p] >> h & 1:
                    piv[p] ^= v
            piv[h] = v
    return tuple(sorted(piv.values()))


def extend(times, inputs, last=None):
    target = 11 if last is None else 12

    def keys(name, index):
        tab = json.loads((inputs / (name + ".json")).read_text())
        return {
            (k, r[0])
            for k, rows in tab.items()
            for r in rows
            if index is None or r[index]
        }

    pop = keys("nine", None)
    wins = [keys("nine", 2), keys("lower", 1), keys("forced", 1)]
    assert (
        len(set.union(*wins)) == sum(map(len, wins))
        and keys("replay", None) == wins[1] | wins[2]
    )
    base = old("ledger")
    left = pop - set.union(*wins)
    prev = {(k, m) for k, v in base["sampled_open9"].items() for m in v}
    assert len(prev) == 5772
    remaining = base["open9"]
    if last:
        prev.update(map(tuple, last["survivors"]))
        remaining = last["open"]
        assert len(prev) == 6457
    assert not pop & prev
    coverage = dict(
        new=len(pop),
        rejected=list(map(len, wins)),
        open=remaining - len(pop) + len(left),
        sample=len(prev | left),
        survivors=sorted(left),
    )
    hosts = {
        k: [list(map(int, line.split())) for line in d.encode(v).splitlines()]
        for k, v in d.variants()
    }
    sizes = Counter()
    hits = []
    small = []
    records = []
    jobs = []
    queue = {}
    spaces = Counter()
    double = old("double")
    assert sum(t for _, t in double["sizes"]) == 144345 and not double["hits"]
    for year, k, key, n, earlier in old("resplit")["records"]:
        m, i, u, j, w = key
        t = [a for pos, a in enumerate(hosts[k]) if m >> pos & 1]
        q = d.completion(t, [(i, u), (j, w)])
        goal = d.tensor(q)
        first = list(d.exchange(q))
        done = {d.freeze(q)}
        for _, r in first:
            done.update([d.freeze(r), d.freeze(d.completion(r, []))])
        second = {}
        for a, r in first:
            for b, s in d.exchange(r):
                for z in [s, d.completion(s, [])]:
                    tag = d.freeze(z)
                    if tag not in done:
                        done.add(tag)
                        h = space(z)
                        spaces[n, len(z), h] += 1
                if n == target:
                    second.setdefault(d.freeze(s), (a, b, s))
        if n != target:
            continue
        tests = []
        data = []
        for a, b, s in second.values():
            for c, y in d.exchange(s):
                for mode, z in enumerate([y, d.completion(y, [])]):
                    tag = d.freeze(z)
                    if tag in done:
                        continue
                    done.add(tag)
                    assert d.tensor(z) == goal
                    if len(z) < 11:
                        small.append([k, key, z])
                        continue
                    tests.append([a, b, c, mode, len(z)])
                    sizes[len(z)] += 1
                    data.extend([*key, len(z), *sum(map(list, tag), [])])
        if tests:
            jobs.append((k, data))
            queue.setdefault(k, []).append((key, tests))
    raw = d.batch("resplit", jobs, times, 3)
    for k, runs in queue.items():
        seq = iter(raw[k])
        for key, tests in runs:
            result = Counter()
            for desc in tests:
                m, x, y, count, *win = next(seq)
                assert m == key[0]
                result[desc[-1], x, y, count] += 1
                if win:
                    expr = list(zip(*[iter(win)] * 3, strict=True))
                    t = [a for pos, a in enumerate(hosts[k]) if m >> pos & 1]
                    assert len(expr) <= 14 and d.tensor(t) == d.tensor(expr)
                    hits.append([k, key, desc, expr])
            records.append([k, key, len(tests), sorted(result.items())])
        assert not list(seq)
    assert sum(spaces.values()) == 144345
    hist = Counter((n, m, len(h), v) for (n, m, h), v in spaces.items())
    return dict(
        coverage=coverage,
        spaces=sorted(hist.items()),
        sizes=sizes,
        hits=hits,
        small=small,
        records=records,
    )


def run(times, inputs):
    return extend(times, inputs)

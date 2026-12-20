"""Join the two populations by mask. Transfers require all three row codes."""

from collections import Counter

from ..twentythree.representatives import codes, encode, variants
from ..twentytwo.steering import completion
from .common import get, XXIII
from .revisit import jobs
from .check import failures


def run(times, inputs):
    hosts = {
        k: [list(map(int, idx.split())) for idx in encode(h).splitlines()]
        for k, h in variants()
    }

    def base(k, m):
        return [r for i, r in enumerate(hosts[k]) if m >> i & 1]

    def data(name):
        return get(name, inputs)

    def keys(table, flag=lambda r: True):
        result = {(k, r[0]) for k, v in table.items() for r in v if flag(r)}
        assert len(result) == sum(flag(r) for v in table.values() for r in v)
        return result

    prior = get("ledger")
    reps = get("representatives", XXIII)
    q = prior["representatives8"]

    def yes(r):
        return bool(r[1])

    old = {(k, m) for k, v in prior["sampled_open9"].items() for m in v}
    check = data("check")
    check["revisit"] = data("outside")
    for panel in ["revisit"]:
        expected = Counter(
            (k, m, bool(t[2]))
            for k, v in data(panel).items()
            for m, bad, n, plants, steps in v
            for t in steps
        )
        assert expected == Counter(
            (k, r[0], bool(r[2])) for k, v in check[panel].items() for r in v
        )
        for k, v in check[panel].items():
            for m, size, hit, branches, trials in v:
                assert not hit or hit * 2 == size + 1

    counts = Counter()
    for k, jobs_ in check["pairs"].items():
        for m, i, j, u in jobs_:
            counts[k, m, i, j] += 1
    assert counts == Counter((k, r[0], r[1], r[4]) for k, r in failures(inputs))
    conflicts = []
    for k, v in data("outer").items():
        for m, n, s, p, c, *pairs_ in v:
            # Failed pairs inside a proposed joint basis would have to
            # belong to the same term. Take the equivalence closure.
            components = []
            for i, x, j, y, *_ in zip(*[iter(pairs_)] * 6):
                a = {(i, x), (j, y)}
                for t in components[:]:
                    if a & t:
                        a.update(t)
                        components.remove(t)
                components.append(a)
            if any(len({i for i, x in t}) < len(t) for t in components):
                conflicts.append([k, m, list(map(sorted, components))])
    forced_bad = []
    for k, v in data("matrix").items():
        for m, i, u, a, n, t, b, *tail in v:
            if tail[3 + b + t]:
                forced_bad.append([k, m])
    active = set()
    count = Counter()
    transfer = []
    queue = {}
    for panel, label in [
        ("matrix", "another_direction"),
        ("outer", "no_forced_direction"),
    ]:
        queue[label] = []
        rows = {(k, r[0]): r for k, v in data(panel).items() for r in v}
        assert len(rows) == len(q[label])
        for i in q[label]:
            r = reps[i]
            key = r["host"], r["mask"]
            assert key in rows
            # A basis obstruction is local to that basis, not to the window.
            queue[label].append(i)
            original = codes(base(*key))
            pairs = [(*key, r["automatic"])]
            for k, m, flag, perm, addr in r["copies"]:
                target = codes(base(k, m))
                assert sorted(addr) == list(range(15)) and sorted(perm) == [0, 1, 2]
                for h, tab in enumerate(original):
                    assert {
                        sum(1 << j for idx, j in enumerate(addr) if x >> idx & 1)
                        for x in tab
                    } == target[perm[h]]
                pairs.append((k, m, flag))
            for k, m, flag in pairs:
                assert (k, m) not in active and k != "laderman"
                active.add((k, m))
                kind = "automatic" if flag else "sensitive"
                count["open/" + kind] += 1
    assert len(active) == 1043
    new8 = len(transfer)
    assert count["open/automatic"] + count["open/sensitive"] == 1043 - new8
    fresh = data("nine")
    population = keys(fresh)
    assert old.isdisjoint(population)
    pairs = keys(fresh, lambda r: bool(r[2]))
    lower = keys(data("lower"), yes)
    forced = keys(data("forced"), yes)
    assert keys(data("lower")) == population - pairs
    assert keys(data("forced")) == keys(
        data("lower"), lambda r: not r[1] and r[3] > r[4]
    )
    assert not lower & forced and lower | forced == keys(data("replay"))
    revisit = keys(data("revisit"), yes)
    assert (
        keys(data("revisit")) == {(k, r[0]) for k, r in jobs(inputs)}
        and not (pairs | lower | forced) & revisit
    )
    assert keys(data("revisit")) <= population | old
    total = pairs | lower | forced | revisit
    sampled = (old | population) - total
    assert len(total) == len(pairs) + len(lower) + len(forced) + len(revisit)
    sizes = Counter()
    examples = {}
    for k, records in fresh.items():
        for m, _, why, n, i, u, j, w, _ in records:
            if not n:
                continue
            path = [(i, u), (j, w)]
            rows = completion(base(k, m), path)
            assert not why or len(rows) > 12
            sizes[len(rows), bool(why)] += 1
            if len(rows) <= 12:
                examples.setdefault(k, [m, path, rows])
    return dict(
        conflicts=conflicts,
        forced_bad=forced_bad,
        eight=count,
        new8=new8,
        open8=1043 - new8,
        total8=1514 + new8,
        transfers=transfer,
        representatives8=queue,
        nine=dict(
            fresh=len(population),
            primary=len(pairs),
            lower=len(lower),
            forced=len(forced),
            same_new=len(revisit & population),
            same_old=len(revisit & old),
        ),
        new9=len(total),
        open9=prior["open9"] - len(total),
        direct=sorted(sizes.items()),
        examples=examples,
        sampled_open9={k: sorted(m for h, m in sampled if h == k) for k in hosts},
    )

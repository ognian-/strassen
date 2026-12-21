"""Two successive changes in a binary product pair, including overlapping changes."""

from .resplit import (
    Counter,
    batch,
    combinations,
    completion,
    encode,
    get,
    tensor,
    variants,
)


def exchange(q):
    for a, b in combinations(range(len(q)), 2):
        same = [i for i in range(3) if q[a][i] == q[b][i]]
        if len(same) != 1:
            continue
        (leg,) = same
        p, r = (leg + 1) % 3, (leg + 2) % 3
        for i, j in [(a, b), (b, a)]:
            z = [list(v) for v in q]
            z[i][p] ^= q[j][p]
            z[j][r] ^= q[i][r]
            yield (i, j, leg), z


def freeze(q):
    return tuple(sorted(map(tuple, q)))


def run(times, inputs):
    panel = get("resplit", inputs)
    shorter = get("shorter", inputs)
    assert not panel["hits"] and not shorter["hits"]
    old = get("shorter")
    assert set((k, m, *a) for k, m, a, *_ in old["records"]) <= set(
        (k, m, *a) for k, m, a, *_ in shorter["records"]
    )
    hosts = {
        k: [list(map(int, line.split())) for line in encode(v).splitlines()]
        for k, v in variants()
    }
    sizes = Counter()
    hits = []
    small = []
    records = []
    for size in range(11, 15):
        jobs = []
        queue = {}
        for year, k, key, n, earlier in panel["records"]:
            if n != size:
                continue
            m, i, u, j, w = key
            t = [a for pos, a in enumerate(hosts[k]) if m >> pos & 1]
            q = completion(t, [(i, u), (j, w)])
            assert len(q) == size
            goal = tensor(q)
            first = list(exchange(q))
            assert len(first) == len(earlier) - 1
            done = {freeze(q)}
            for _, r in first:
                done.update([freeze(r), freeze(completion(r, []))])
            tests = []
            data = []
            for a, r in first:
                for b, s in exchange(r):
                    for mode, z in enumerate([s, completion(s, [])]):
                        tag = freeze(z)
                        if tag in done:
                            continue
                        done.add(tag)
                        assert goal == tensor(z)
                        desc = [a, b, mode, len(z)]
                        if len(z) < 11:
                            small.append([k, key, desc, z])
                            continue
                        tests.append(desc)
                        sizes[size, len(z), int(bool(set(a[:2]) & set(b[:2])))] += 1
                        data.extend([*key, len(z), *sum((list(x) for x in tag), [])])
            if tests:
                jobs.append((k, data))
                queue.setdefault(k, []).append((key, tests))
        raw = batch("resplit", jobs, times.setdefault(str(size), {}), 2)
        for k, runs in queue.items():
            seq = iter(raw[k])
            for key, tests in runs:
                rows = []
                for (i, j, h), (a, b, d), mode, n in tests:
                    m, x, y, count, *win = next(seq)
                    assert m == key[0]
                    if win:
                        expr = list(zip(*[iter(win)] * 3, strict=True))
                        t = [v for pos, v in enumerate(hosts[k]) if m >> pos & 1]
                        assert len(expr) <= 14 and tensor(t) == tensor(expr)
                        hits.append([k, key, expr])
                    rows.append([i, j, h, a, b, d, mode, n, x, y, count])
                records.append([k, key, size, rows])
            assert not list(seq)
    return dict(
        control=[sum(n for _, n in panel["sizes"]), len(shorter["records"])],
        sizes=sorted(sizes.items()),
        hits=hits,
        small=small,
        records=records,
    )

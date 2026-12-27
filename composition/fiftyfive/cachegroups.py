"""One resident group of terminal continuations, with paid discovery."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftyfour import _larch as u
from ..fiftyfour import _project as p
from ..fiftyfour import _trees as tr
from ..fiftyfour import filtering, refunds
from ..fortyseven.common import get, past

REQUIRES = ("boundarydraws",)
HORIZONS = (1, 2, 4, 8)
EXPIRE = (0, 1, 4, 16, None)


def trace(r, case):
    import u33_walk as w
    from u34_walk import attempt

    paid, bill, winner, _, _ = attempt(r, "PR-cover", None)
    base = [bill, paid[winner], tr.name(winner)]
    panels = []

    class Observe(p.rule(False, Counter())):
        previous = None

        def evaluate(self, left, right, ones, memo, key, enable):
            if self.previous is not memo:
                panels.append([])
                self.previous = memo
            keys = tuple(z for z, _ in right)
            values = []
            for y, z in right:
                self.pay("exact", 1)
                d = self.r.f.join(left, y)[1]
                values.append(d)
                yield d, z
            mask, change = p.masks(ones, right)
            delta, x = p.project(left, ones, mask, change)
            assert all(
                (x & (3 * ones ^ y)).bit_count() + delta == v
                for y, v in zip(keys, values, strict=True)
            )
            lo = min(values)
            ties = tuple(
                (y, z.count) for (y, z), v in zip(right, values, strict=True) if v == lo
            )
            panels[-1].append((key, len(right), left, x, lo - delta, ties))

    old = w.Screened
    try:
        w.Screened = Observe
        data, stages, _, lines, _ = p.attempt(r, "BLOCKS", 4096)
    finally:
        w.Screened = old
    assert data["status"] == "complete" and data["visits"] == filtering.verify(
        r, case, lines
    )
    assert [stages[-2][k] for k in ("work", "score", "champion")] == base
    assert data["signature"] == case["support"]["signature"]
    assert sum(ev[1] for q in panels for ev in q) == data["exact"]
    return panels, data, base


def charge(lines, g, project, ttl, r=1):
    # A clock tick is a surviving terminal query on any group.
    paid = test = hits = setup = read = write = expired = freed = live = peak = 0
    table = {}
    last = None
    for t, (key, n, a, b, d, answers) in enumerate(lines * r):
        if key != g:
            continue
        if last is not None and ttl is not None and t - last > ttl:
            expired += 1
            freed += live
            table.clear()
            live = 0
        last = t
        if not table and project:
            setup += n
        x = b if project else a
        read += 1 + project
        if x not in table:
            test += n
            table[x] = d, answers
            write += 1 + len(answers)
            live += 1 + len(answers)
            peak = max(peak, live)
        else:
            assert table[x] == (d, answers)
            hits += 1
        paid += n
    direct = sum(ev[1] for ev in lines) * r
    discovery = sum(ev[1] > 1 for ev in lines) * r
    total = direct - paid + test + setup + read + write + discovery
    assert write == live + freed
    return [total, discovery, setup, read, write, hits, paid - test, expired, peak]


def evaluate(panels, h, ttl):
    scores = [[0] * 9 for _ in range(4)]
    support = Counter()
    for lines in panels:
        active = list(dict.fromkeys(q for q, n, *_ in lines if n > 1))
        if not active:
            for a in scores:
                a[0] += h * sum(v[1] for v in lines)
            continue
        choices = [[charge(lines, g, j, ttl, h) for g in active] for j in (0, 1)]
        for row, values in zip(
            scores,
            [choices[0][0], choices[1][0], min(choices[0]), min(choices[1])],
            strict=True,
        ):
            for i, value in enumerate(values):
                if i == 8:
                    row[i] = max(row[i], value)
                else:
                    row[i] += value
        m = min(a[0] for c in choices for a in c)
        winners = [
            (j, g)
            for j, c in enumerate(choices)
            for g, v in zip(active, c, strict=True)
            if v[0] == m
        ]
        support[len(winners), sum(a for a, b in winners), len(active)] += 1
    return [h, ttl, scores, sorted(support.items())]


def blind(binary, r, case, budget):
    n = r.size
    fields = [n, r.width, tr.rank(r.start), 0, budget // n, 0, *case["words"]]
    result = check_output(
        [binary], text=True, input=" ".join(map(str, fields)) + "\n"
    ).splitlines()
    assert result[0] == f"initial {r.score}" and result[-1].startswith("answer ")
    changes = []
    for a in result[1:-1]:
        t, cost, z = map(int, a.split()[1:])
        assert cost == sum(tr.score(tr.unrank(n, z), case["words"]))
        changes.append([t, cost, z])
    paid, w, best, *ties = map(int, result[-1].split()[1:])
    assert paid == min(budget // n, tr.volume(n) - 1)
    assert w in ties and len(set(ties)) == len(ties)
    assert best >= case["stats"]["price"]
    assert all(r.price(tr.unrank(n, q)) == best for q in ties)
    if best == case["stats"]["price"]:
        assert set(ties) <= set(case["support"]["ranks"])
    return [budget, paid, best, len(ties), changes]


def trial(case, binary, previous):
    local = dict(case, key=case["key"].replace("-", ""))
    r = u.local(local)
    if case["key"].startswith("new"):
        from u31_windows import shuffle

        _, w, i = case["key"].split("-")
        assert r.start == shuffle(10, f"LIV/{5500000 + 100 * int(w) + int(i)}")
    panels, d, base = trace(r, case)
    if previous:
        assert previous["prefix"] == base
        assert all(d[k] == v for k, v in previous["methods"]["BLOCKS"]["bill"].items())
    slots = sum(len(L) for L in panels)
    n = sum(ev[1] > 1 for L in panels for ev in L)
    support = Counter(
        (q[1], len(q[-1]), sum(t for y, t in q[-1])) for L in panels for q in L
    )
    bills = [evaluate(panels, h, e) for h in HORIZONS for e in EXPIRE]
    direct = d["total"]
    fixed = direct - d["exact"]
    actual = [direct] + [fixed + q[0] for q in bills[len(EXPIRE) - 1][2]]
    caps = [r.quota * k for k in filtering.LIMITS]
    tests = [blind(binary, r, case, b) for b in sorted(set(actual + caps))]
    return {
        "case": case["key"],
        "initial": base,
        "visits": d["visits"],
        "expiry": bills,
        "profile": [
            len(panels),
            slots,
            n,
            d["exact"],
            len(support),
            sum(count for (size, l, t), count in support.items() if l > 1),
        ],
        "digest": sha256(repr(panels).encode()).hexdigest(),
        "budgets": actual,
        "caps": caps,
        "blind": tests,
    }


def run(times, inputs):
    data = past(54, "centroid") + get("boundarydraws", inputs)
    prev = {r["key"]: r for r in past(54, "filtering")["cases"]}
    rows = []
    with u.imports(), TemporaryDirectory() as tmp:
        binary = Path(tmp) / "blind"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(refunds.__file__).with_suffix(".cpp"),
                "-o",
                binary,
            ]
        )
        for case in data:
            t = perf_counter()
            rows.append(trial(case, binary, prev.get(case["key"])))
            times[case["key"]] = perf_counter() - t
    return rows

"""Fresh release, one possible loss, recourse. Two losses on different dates."""

from collections import Counter
from itertools import product
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfour import repairs
from ..fiftyfour.laneprices import addresses, price
from ..fiftyfour.pressure import split
from ..fiftythree.relays import live, oracle, physical, series
from ._namedlane import prices

BAD = (5, 9, 12)
MIX = (1, 1, 2)


def run_batch(path, rows):
    s = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    data = check_output([path], text=True, input=s).splitlines()
    out = []
    for args, line in zip(rows, data, strict=True):
        w, h, a, b, c = args
        row = list(map(int, line.split()))
        assert len(row) == 12
        if w.isupper():
            for n in (1, 2):
                failing = False
                # A nonempty set of k failures may take effect at date k-1.
                for t, (x, y) in enumerate(live(series(w, h))):
                    k = min(t + 1, n)
                    failing |= (
                        x > max(0, a + c - k) + 1
                        or y > max(0, b + c - k) + 1
                        or x + y > max(0, a + b + c - k) + 1
                    )
                if failing:
                    assert row[6 + 3 * (n - 1)] < 0
        out.append([tuple(row[j : j + 3]) for j in range(0, 12, 3)])
    return out


def replay(w, h, mix, paths, values, axes):
    labels, H, sites = repairs.support(mix, axes)
    count = 0
    for k, options in enumerate(paths):
        for path, goal in zip(options, values, strict=True):
            prev = ()
            total = peak = 0
            moved = set()
            alive = set(range(len(labels)))
            removed = set()
            for t, (before, loss, after) in enumerate(path):
                if w[t].islower():
                    prev = ()
                elif len(prev) == h:
                    prev = prev[1:]
                assert len(before) == len(prev) + 1 and len(after) == len(before)
                for target, fail in [(before, None), (after, loss)]:
                    if fail is not None:
                        assert fail < len(labels) - 1
                        alive.remove(fail)
                        removed.update(sites[fail])
                    diff = [
                        t + 1 - len(target) + j
                        for j, x in enumerate(prev)
                        if x != target[j]
                    ]
                    if fail is None and len(alive) == len(labels):
                        assert not diff
                    moved.update(diff)
                    total += len(diff)
                    peak = max(peak, len(diff))
                    bound = [
                        x if j < len(prev) and x == prev[j] else -1
                        for j, x in enumerate(target)
                    ]
                    repairs.probe(w.upper(), t, labels, alive, bound[::-1])
                    repairs.probe(w.upper(), t, labels, alive, target[::-1])
                    repairs.physical(w.upper(), t, labels, target[::-1], H, removed)
                    count += 1
                    prev = target
            assert (
                len(alive) >= len(labels) - 2
                and (total, len(moved), peak)[k] == goal[k]
            )
    return count


def certify(w, h, mix, axes, repeated=False):
    online, reveal, known, rows, paths = prices(w, h, mix)
    costs = [online, reveal, known]
    bill = Counter()
    for ((a, i), (b, j)), x, y in rows:
        assert x == (0, 0, 0)
        if repeated:
            num = int((1 << i) + (1 << j) in BAD) * (
                len(w) // 5 - 1 - b // 5 + (b % 5 < 3)
            )
        else:
            num = int(b <= h)
        assert y == (num, num, min(1, num))
        bill[num] += 1
    return {
        "word": w,
        "h": h,
        "mix": mix,
        "prices": costs,
        "pairs": sorted(bill.items()),
        "paths": paths,
        "physical": replay(w, h, mix, paths, costs, axes),
    }


def boundary():
    w = "ABABA"
    _, assign = oracle(series(w, 3))
    rows = []
    for d in range(16):
        if d.bit_count() > 2:
            continue
        a, b, f = 1 - (d & 1), 1 - (d >> 1 & 1), 2 - (d >> 2).bit_count()
        answer = assign(a, b, f)
        z, n = split(series(w, 3), a, b, f + 1)
        assert (z is False) == (answer is None) == (d in BAD) and z is not None
        rows.append([d, z, n, answer])
    one = prices(w, 3, MIX, boundary={})
    two = prices(w, 3, MIX, boundary=one)
    force = prices(
        w, 3, MIX, boundary={d: (-100, -100, 0) for d in one if d not in BAD}
    )
    for d in one:
        if d != 16:
            assert all(
                x <= y + u for x, y, u in zip(two[d], one[d], (1, 1, 0), strict=True)
            )
    assert force[0] == one[0] == (3, 2, 1) and force[16] == one[16] == (2, 2, 1)
    return {
        "circulation": rows,
        "continuations": [[d, one[d], two[d], force[d]] for d in one],
    }


def sweep(path, word):
    early = []
    for h in range(1, 5):
        for n in range(1, h + 3):
            L = [
                ("A" + "".join(c), h, a, b, h + 1 - a - b)
                for c in product("AB", repeat=n - 1)
                for a in range(h + 2)
                for b in range(h + 2 - a)
            ]
            K = run_batch(path, L)
            gap = [k for k, r in zip(L, K, strict=True) if r[3][0] > 2]
            early.append(
                [h, n, len(K), sorted(Counter(tuple(r) for r in K).items()), gap]
            )
    native = []
    L = [
        (word, h, a, b, h + 1 - a - b)
        for h in range(1, 7)
        for a in range(1 + max(0, h - 4))
        for b in range(1 + max(0, h - 4))
    ]
    for (_, h, a, b, c), r in zip(L, run_batch(path, L), strict=True):
        assert r[3][0] >= 0
        native.append([h, a, b, c, price(a, b, c), r])
    return {"small": early, "native": native}


def run(times, inputs):
    w = physical()
    assert w == "BBBBAAAA" * 4
    axes = addresses(w)
    rows = [certify("ABABA" + "aBABA" * i, 3, MIX, axes, True) for i in range(2)]
    rows.extend(certify("A" + "B" * h + "A", h, (0, h + 1, 0), axes) for h in (2, 3))
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        check_call(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).with_name("_outages.cpp"),
                "-o",
                path,
            ]
        )
        out = sweep(path, w)
        L = [(r["word"], r["h"], *r["mix"]) for r in rows] + [
            ("A" + "B" * h + "A", h, 0, h + 1, 0) for h in range(4, 8)
        ]
        L += [("ABABA" + "aBABA" * i, 3, *MIX) for i in range(2, 10)]
        orders = run_batch(path, L)
        assert [x[3] for x in orders[:4]] == [r["prices"][0] for r in rows]
        assert all(x[3] == (3, 2, 1) for x in orders[4:8])
        assert all(x[3] == (i + 2, i + 1, 1) for i, x in enumerate(orders[8:], 3))
        out["rollouts"] = list(zip(L, orders, strict=True))
    out.update(boundary())
    out.update(word=w, named=rows)
    return out

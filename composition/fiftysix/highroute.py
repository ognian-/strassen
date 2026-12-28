"""The integral surcharge along the cap frontier in sixteen slots."""

from collections import deque
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from sympy import Matrix

from . import itinerary as it

FIRST = [
    0,
    1,
    3,
    2,
    10,
    11,
    10,
    9,
    10,
    12,
    11,
    3,
    10,
    2,
    1,
    10,
    2,
    3,
    10,
    11,
    4,
    12,
    9,
    10,
    3,
    11,
    2,
    12,
    10,
    2,
    11,
    3,
]
UNIT = {
    10: [
        10,
        11,
        13,
        12,
        4,
        5,
        4,
        3,
        11,
        4,
        3,
        12,
        2,
        3,
        11,
        4,
        12,
        11,
        13,
        12,
        4,
        11,
        3,
        2,
        13,
        12,
        13,
        14,
        4,
        13,
        5,
        4,
        3,
        12,
        12,
        4,
        5,
        4,
        4,
        6,
        13,
        5,
        14,
        4,
    ],
    11: [
        9,
        10,
        12,
        11,
        3,
        4,
        3,
        2,
        10,
        3,
        2,
        1,
        2,
        11,
        3,
        2,
        11,
        10,
        12,
        11,
        2,
        3,
        10,
        2,
        11,
        3,
        5,
        11,
        4,
        10,
        3,
        1,
        11,
        12,
        13,
        3,
        12,
        4,
    ],
    12: [
        0,
        1,
        0,
        2,
        1,
        4,
        3,
        2,
        3,
        10,
        11,
        10,
        9,
        1,
        11,
        10,
        2,
        9,
        8,
        9,
        1,
        11,
        3,
        10,
        2,
        1,
        9,
        2,
        10,
        1,
        2,
        8,
        9,
        10,
    ],
    13: [
        0,
        1,
        0,
        2,
        4,
        3,
        9,
        10,
        2,
        1,
        2,
        9,
        1,
        10,
        11,
        3,
        10,
        9,
        8,
        10,
        9,
        11,
        1,
        9,
        10,
        2,
        9,
        8,
        11,
        3,
        10,
        9,
        2,
    ],
    14: [
        0,
        1,
        2,
        9,
        10,
        12,
        11,
        10,
        9,
        1,
        2,
        3,
        2,
        4,
        3,
        2,
        3,
        11,
        3,
        10,
        2,
        11,
        12,
        11,
        3,
        10,
        9,
        11,
        10,
        3,
        11,
        10,
    ],
}


def mod_kernel(H):
    n = len(H[0])
    rows = {}
    for v in H:
        w = sum((a % 2) << i for i, a in enumerate(v))
        while w:
            j = w.bit_length() - 1
            if j in rows:
                w ^= rows[j]
            else:
                rows[j] = w
                break
    assert len(rows) == n - 1
    x = 0
    for i in range(n):
        if i not in rows or (x & rows[i]).bit_count() % 2:
            x |= 1 << i
    return tuple((x >> i) & 1 for i in range(n))


def hit(a, x):
    return sum(s * t for s, t in zip(a, x, strict=True)) % 2


def next_step(p, i, level):
    a = p[i] < p[i + 1]
    return p[:i] + (p[i + 1], p[i]) + p[i + 2 :], level + (1 if a else -1)


def observe(p, i, rows):
    return rows[sum(1 << j for j in (p + p)[i + 1 : i + 9])]


def repair(p, start, cap, rows, x):
    q = deque([(p, start, ())])
    seen = {p}
    levels = []
    while q:
        p, h, path = q.popleft()
        if len(path) == len(levels):
            levels.append(0)
        levels[-1] += 1
        for i in range(15):
            b, c = next_step(p, i, h)
            if c > cap:
                continue
            if hit(observe(b, i, rows), x):
                return {"extra": path + (i,), "height": c, "layers": levels}
            if b not in seen:
                seen.add(b)
                q.append((b, c, path + (i,)))
    raise AssertionError("all levels exhausted")


def trail(word, rows, cap):
    p = tuple(range(16))
    h = 0
    heights = []
    H = []
    for i in word:
        p, h = next_step(p, i, h)
        if h > cap:
            return None
        H.append(observe(p, i, rows))
        heights.append(h)
    return H, p, heights


def test_repair(rows):
    H, p, heights = trail(FIRST, rows, 13)
    x = mod_kernel(H)
    assert not any(hit(v, x) for v in H)
    edit = []
    for k in range(len(FIRST) + 1):
        for i in range(15):
            t = trail(FIRST[:k] + [i] + FIRST[k:], rows, 13)
            if t is None:
                continue
            R, _end, levels = t
            if R[:k] + R[k + 1 :] != H or not hit(R[k], x):
                continue
            edit.append([k, i, levels[-1]])
    return {
        "residue": x,
        "height": heights,
        "terminal": repair(p, heights[-1], 13, rows, x),
        "edits": edit,
    }


def prefix(rows, word=FIRST, minimum=0):
    def extend(basis, a):
        v = sum((s % 2) << i for i, s in enumerate(a))
        while v:
            t = v.bit_length() - 1
            if basis[t]:
                v ^= basis[t]
            else:
                return basis[:t] + (v,) + basis[t + 1 :]
        return basis

    def go(p, level, basis, remaining):
        nonlocal nodes
        nodes += 1
        if basis.count(0) > remaining:
            return None
        if all(basis):
            return ()
        for i in range(15):
            b, c = next_step(p, i, level)
            if c > 13:
                continue
            u = extend(basis, observe(b, i, rows))
            if u == basis and basis.count(0) == remaining:
                continue
            v = go(b, c, u, remaining - 1)
            if v is not None:
                return (i,) + v
        return None

    history = []
    for k in range(len(word), minimum - 1, -1):
        nodes = 0
        H, p, heights = trail(word[:k], rows, 13)
        basis = (0,) * 30
        for a in H:
            basis = extend(basis, a)
        result = go(p, heights[-1] if heights else 0, basis, 33 - k)
        history.append([k, basis.count(0), nodes, result])
        if result is not None:
            return history
    if minimum:
        return history
    raise AssertionError("no one-step redesign")


def replay():
    s = it.setup(8)
    rows = s[3]
    records = {}
    for radius, word in UNIT.items():
        H, _p, levels = trail(word, rows, radius)
        assert max(levels) == radius and H == [x[1] for x in it.walk(8, rows, word)]
        A = Matrix(H)
        pivots = list(A.T.rref()[1])
        assert len(pivots) == 30 and abs(A[pivots, :].det()) == 1
        records[str(radius)] = {"word": word, "pivots": pivots, "finish": levels[-1]}
    H, _p, levels = trail(FIRST, rows, 13)
    assert max(levels) == 13 and H == [x[1] for x in it.walk(8, rows, FIRST)]
    assert [i + 1 for i, a in enumerate(H) if not any(a)] == [1, 3]
    assert abs(Matrix([v for v in H if any(v)]).det()) == 2
    repair_data = test_repair(rows)
    history = prefix(rows)
    k, _, _, suffix = history[-1]
    rewrite = FIRST[:k] + list(suffix)
    repaired = trial_record(rewrite, rows)
    assert repaired[0] == 1
    x = repair_data["residue"]
    cost, t = min((price, t) for price, t, row in s[4] if hit(row, x))
    delivery = it.om.arrange(t)[2]
    assert len(delivery) == cost and any(
        hit(v, x) for v in trail(delivery, rows, cost)[0]
    )
    repair_data["origin"] = [cost, t, delivery]
    return {
        "integral": records,
        "rational": FIRST,
        "repair": repair_data,
        "prefix": history,
        "redesign": repaired,
    }


def trial_record(word, rows):
    H = Matrix(trail(word, rows, 13)[0])
    idx = list(H.T.rref()[1])
    return [abs(int(H[idx, :].det(method="domain-ge"))), idx]


def rotations(gates):
    for cut in sorted(set(range(16)) - set(gates)):
        yield tuple((u - 1 - cut) % 16 for u in gates)


def price(x, rows):
    return min((v, t) for v, t, a in rows if hit(a, x))


def complete_orders(roots, rows):
    seen = set()
    todo = deque()
    for word in roots:
        first = next(rotations(word))
        heights = trail(first, rows, 13)[2]
        todo.append((tuple(word), [0] + heights))
    while todo:
        w, d = todo.popleft()
        if w in seen:
            continue
        seen.add(w)
        # Keep the first swap at zero. The other swaps can exchange when
        # disjoint with distinct gates and a legal alternate middle height.
        for j in range(1, len(w) - 1):
            if (w[j] - w[j + 1]) % 16 in (0, 1, 8, 15):
                continue
            v = d[j] + d[j + 2] - d[j + 1]
            if v <= 13:
                todo.append(
                    (
                        w[:j] + (w[j + 1], w[j]) + w[j + 2 :],
                        d[: j + 1] + [v] + d[j + 2 :],
                    )
                )
    return sorted(seen)


def disclosure(words, rows):
    findings = []
    for k in range(31, 27, -1):
        labels = {}
        for word in words:
            for w in rotations(word):
                H, p, _ = trail(w[:k], rows, 13)
                labels.setdefault((p, frozenset(H)), w[:k])
        hits = []
        for u in labels.values():
            path = prefix(rows, u, k)[0][-1]
            if path is not None:
                assert trial_record(u + path, rows)[0] == 1
                hits.append(u + path)
        findings.append([k, len(labels), len(hits), hits[:1]])
        if hits:
            return findings
    raise AssertionError("the first record has a common prefix of 28")


def statistics(roots):
    from collections import Counter
    from functools import cache

    _, _, _, rows, menu, _ = it.setup(8)
    words = complete_orders(roots, rows)

    @cache
    def profile(H):
        return trial_index(H), mod_kernel(H)

    @cache
    def shortest(p, c, x):
        return len(repair(p, c, 13, rows, x)["extra"])

    hist = Counter()
    records = []
    hidden = Counter()
    for word in words:
        line = list(rotations(word))
        if not line:
            continue
        gaps = []
        for w in line:
            G, end, L = trail(w, rows, 13)
            idx, x = profile(
                tuple(sorted({min(v, tuple(-u for u in v)) for v in G if any(v)}))
            )
            assert all(not hit(y, x) for y in G)
            gap = shortest(end, L[-1], x)
            hist[idx, gap] += 1
            gaps.append(gap)
            hidden[x] += 1
        records.append((idx, min(gaps), max(gaps), len(gaps)))

    def table(counter):
        return [[*k, v] for k, v in sorted(counter.items())]

    readings = [(v, t, row) for v, t, row in menu if all(hit(row, x) for x in hidden)]
    return {
        "roots": roots,
        "disclosure": disclosure(words, rows),
        "normalized": len(words),
        "directions": len(hidden),
        "signatures": profile.cache_info().currsize,
        "line": table(hist),
        "across_cuts": table(Counter(records)),
        "missing": [[k, v, price(k, menu)] for k, v in sorted(hidden.items())],
        "common": readings[:1],
        "common_count": len(readings),
    }


def trial_index(H):
    A = Matrix(H)
    idx = list(A.T.rref()[1])
    assert len(idx) == 30
    value = abs(int(A[idx, :].det(method="domain-ge")))
    # If two divides all minors and a single one is two this is exact.
    assert value == 2
    return value


def proof(exe):
    jobs = [(31, 0, 31, 3000000), (13, 2, 32, 10000000), (12, 0, 33, 60000000)]
    outcomes = []
    for req, line in zip(jobs, it.inquiry(8, exe, jobs), strict=True):
        a, b, c, count, what = line.split()
        assert tuple(map(int, (a, b, c))) == req[:3] and what == "excluded"
        outcomes.append([*req[:3], int(count)])
    return outcomes


def run(times, inputs):
    result = replay()
    with TemporaryDirectory() as d:
        exe = Path(d) / "bound"
        check_call(
            [
                "g++",
                "-march=native",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_name("_highroute.cpp")),
                "-o",
                str(exe),
            ]
        )
        result["excluded"] = proof(exe)
        lines = it.inquiry(8, exe, [(13, 12, 32, 5000000)])
        r, mode, length, nodes, status = lines[-1].split()
        assert (r, mode, length, status) == ("13", "12", "32", "complete")
        roots = []
        for line in lines[:-1]:
            kind, count, final, *word = line.split()
            assert (kind, count, final) == ("found", "32", "12") and len(word) == 32
            roots.append(tuple(map(int, word)))
        result["visited"] = int(nodes)
        result["census"] = statistics(roots)
    return result

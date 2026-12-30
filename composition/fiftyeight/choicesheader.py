"""Charging deadlines on all customers who cannot choose the exempted actions."""

from collections import Counter
from functools import cache
from itertools import combinations, islice, pairwise
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ..fiftyseven.choicesbase import normalized, past
from ..fiftysix._datescope import books, instance, replay


def solver(exe, shape, A, V, T):
    rows, n = instance(V, A)
    assert n in (14, 6)
    costs = 7 if n == 14 else 6
    truthful = 16 - costs
    tasks = [
        (-1, truthful - 1, 2 if n == 14 else 1, 2500000),
        (-1, truthful, 0, 3500000),
        (3, truthful, 0, 4000000),
        (3, truthful + 1, 0, 800000),
    ]
    fields = [f"{len(rows)} {n}"]
    fields.extend(f"{x} {b}" for b, x in rows)
    fields.extend(" ".join(map(str, task)) for task in tasks)
    stream = iter(
        check_output([str(exe)], input="\n".join(fields) + "\n", text=True).splitlines()
    )
    audits = []
    for d, t, w, limit in tasks:
        brief = list(map(int, next(stream).split()))
        assert brief[:3] == [t, d, w]
        tree = [list(map(int, next(stream).split())) for _ in range(brief[-1])]
        check = []
        if tree:
            panel = books([costs] * n, [costs - d] * n, 2)
            receipt = replay(V, A, tree, panel, 2)
            assert receipt[0] <= t + costs
            check = [panel, receipt]
        audits.append([brief, tree, check])
    assert not list(stream)
    installed = past(57, "choicesprices")["panels"]
    current = next(
        [item[0] for item in chart] for sh, _, _, chart in installed if sh == shape
    )
    return [shape, A, current, audits]


def calendars():
    price = {tuple(c): a for c, a in past(56, "firstfour")["prices"]}
    # A and B have multiplicity four. C occurs thrice, D and E twice.

    @cache
    def score(F, p, q, b):
        x = [[0] * s for s in F]
        for (c, i), k in zip((p, q), (b, 3 - b), strict=True):
            x[c][i] = k
        s = sum(price.get(tuple(t), 0) for t in x)
        best = 0
        for t in x:
            old = price.get(tuple(t), 0)
            for i in range(len(t) - 1):
                if not t[i]:
                    t[i] = 1
                    best = max(best, price[tuple(t)] - old)
                    t[i] = 0
        return s, s + best

    def days(w):
        F = (4, 4, 3) + (2,) * (max(w) - 2)
        stages = [0] * len(F)
        row = []
        for i in w:
            row.append((i, stages[i]) if stages[i] < F[i] - 1 else None)
            stages[i] += 1
        assert tuple(stages) == F
        out = [(0, []), (0, [])]
        for t, (p, q) in enumerate(pairwise(row), 1):
            if p is None or q is None:
                continue
            for b in (1, 2):
                for a, c in enumerate(score(F, p, q, b)):
                    if c > out[a][0]:
                        out[a] = (c, [])
                    if c == out[a][0] and t not in out[a][1]:
                        out[a][1].append(t)
        key = tuple(None if not z else (z if z[0] < 2 else True) for z in row)
        return key, tuple((a, tuple(b)) for a, b in out)

    # First active 3+2+2 letters shuffled with fixed projected pair matchings.
    def words():
        for C in combinations(range(7), 3):
            for d in ((3, 4, 3, 4), (3, 4, 4, 3), (3, 3, 4, 4)):
                D = iter(d)
                yield tuple(2 if i in C else next(D) for i in range(7))

    seq = list(words())
    anchors = [
        "01010101.......",
        "0.1.0.1.0.1.0.1",
        ".0.1.0.1.0.1.01",
        "01.......010101",
        "0.1..0..1.0.101",
        "01..01..01..0.1",
        "0..1..0..1.0101",
        "..01.01.01.0.1.",
        ".....0.1.010101",
        "0.....1.0101.01",
    ]
    c = Counter()
    examples = {}
    sizes = []
    edges = []
    for s in anchors:
        summaries = {}
        results = {}
        for d in seq:
            q = iter(d)
            w = tuple(int(i) if i != "." else next(q) for i in s)
            key, answers = days(w)
            results[d] = (w, key, answers)
            j = w.index(2)
            tag = (key, j, w[j + 1] == 2)
            assert summaries.setdefault(tag, answers) == answers
        sizes.append(len(summaries))
        free = {i for i, t in enumerate(s) if t == "."}
        catalog = {}
        for (h, m, a), reply in summaries.items():
            opens = tuple(i for i in sorted(free - {m}) if h[i])
            catalog[m, a, opens] = reply
        edge = [0, 0, 0]
        census = set()
        for m in sorted(free):
            residue = sorted(free - {m})
            for a in (False, True):
                body = {}
                fixed = {m + 1} if a else set()
                for opens in combinations(residue, 3):
                    if any(
                        2 * sum(i in opens for i in residue[:j]) < j
                        for j in range(1, 7)
                    ):
                        continue
                    if a and m + 1 not in opens:
                        continue
                    if not a and max(opens) < m + 2:
                        continue
                    key = (m, a, opens)
                    census.add(key)
                    pos = tuple(i for i in opens if i not in fixed)
                    body[pos] = catalog[key]
                if not body:
                    continue
                floor = min(body)
                for pos, r in body.items():
                    assert (
                        tuple(min(i, j) for i, j in zip(floor, pos, strict=True))
                        == floor
                    )
                    early = 0
                    active = sorted(free - {m} - fixed)
                    for i, j in pairwise(active):
                        if i in pos or j not in pos:
                            continue
                        nxt = tuple(sorted((set(pos) - {j}) | {i}))
                        if nxt not in body:
                            continue
                        early += 1
                        edge[0] += 1
                        for z in range(2):
                            edge[z + 1] += int(body[nxt][z] != r[z])
                    assert early or pos == floor
        assert census == catalog.keys()
        edges.append(edge)

        for d, (w, key, answers) in results.items():
            for i in range(6):
                a, b = d[i : i + 2]
                if a >= b:
                    continue
                dd = d[:i] + (b, a) + d[i + 2 :]
                if dd not in results:
                    continue
                v, k2, other = results[dd]
                kind = "close/open" if a == 3 else "triple"
                for j in range(2):
                    tag = (
                        kind,
                        j,
                        key == k2,
                        answers[j] != other[j],
                        answers[j][0] != other[j][0],
                    )
                    c[tag] += 1
                    examples.setdefault(tag, [[w, answers], [v, other]])
    controls = []
    for a, b in (
        ("223420314010101", "232420314010101"),
        ("023422130101401", "032422130101401"),
        ("2234562031405160101", "2324562031405160101"),
    ):
        x, y = tuple(map(int, a)), tuple(map(int, b))
        key, one = days(x)
        alt, two = days(y)
        assert key == alt and any(u != v for u, v in zip(one, two, strict=True))
        controls.append([a, b, one, two])
    return {
        "edges": edges,
        "sizes": sizes,
        "controls": controls,
        "anchors": anchors,
        "orders": len(seq),
        "stats": [[t, n, examples[t]] for t, n in sorted(c.items())],
    }


def run(times=None, inputs=None):
    with TemporaryDirectory() as d:
        path = Path(d) / "protect"
        cpp = Path(__file__).with_name("_choicesheader.cpp")
        check_output(
            ["g++", "-std=c++20", "-march=native", "-O2", str(cpp), "-o", str(path)]
        )
        results = [solver(path, *z) for z in islice(games(), 2)]
    return normalized({"controls": results, "paths": calendars()})

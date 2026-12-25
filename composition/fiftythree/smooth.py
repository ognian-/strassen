"""Fixed opening decisions on reassociations at distances three and five."""

import json
from collections import Counter, defaultdict
from functools import reduce
from operator import and_
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ._programs import programs, unsigned
from ._ties import replay


def summary(IDs, panels, paths):
    cases = [panels[i] for i in IDs]
    feasible = [r for r in cases if r[4] < 999]
    histogram = Counter(r[5] for r in feasible)
    profiles = []
    for j in range(3):
        counts = [sum(r[6 + j] >> k & 1 for r in feasible) for k in range(48)]
        reversals = [
            r[0]
            for r in feasible
            if r[6 + j] & (r[6 + j] >> 1 ^ ((1 << 47) - 1)) & ((1 << 47) - 1)
        ]
        profiles.append([counts, reversals])
    groups = []
    for f in (
        lambda r: 0,
        lambda r: r[9][0][4],
        lambda r: int((r[9][0][3] >> 43) & 1),
        lambda r: r[9][0][3],
    ):
        piles = defaultdict(list)
        for r in feasible:
            piles[f(r)].append(r)
        scale = 0
        possible = 0
        examples = []
        for k, H in piles.items():
            W = reduce(and_, (r[5] for r in H))
            if W:
                possible += len(H)
            votes = Counter(i for r in H for i in range(19, 67) if r[5] >> (i - 19) & 1)
            scale += max(votes.values())
            if not W:
                pair = next(
                    ([u[0], v[0]] for u in H for v in H if u[5] & v[5] == 0), None
                )
                examples.append([k, len(H), pair])
        groups.append([len(piles), len(examples), possible, scale, examples[:4]])
    policies = []
    for j in range(7):

        def data(H, j=j):
            counts = Counter()
            for r in H:
                w, p, t, _read, _ok, k, m, _path = r[9][j]
                base = r[9][0]
                counts["work"] += w
                counts["probes"] += p
                counts["ties"] += t
                counts["fires"] += base[3] >> 43 & 1
                if m >= 0:
                    counts["success"] += 1
                    counts["regret"] += m - r[4]
                if k == 0:
                    counts["opening"] += 1
                if k > 0:
                    counts["later"] += 1
                if base[6] < 0 <= m:
                    counts["gain"] += 1
                if m < 0 <= base[6]:
                    counts["loss"] += 1
            return dict(counts)

        policies.append([data(cases), data(feasible)])
    return {
        "n": len(cases),
        "possible": len(feasible),
        "viable": sorted(histogram.items()),
        "profiles": profiles,
        "oracle": [sum(r[i] for r in cases) for i in (1, 2)],
        "piles": groups,
        "policies": policies,
    }


def run(times, inputs):
    z, t, five, sources, sizes, count = programs()
    a0 = set(map(unsigned, t))
    a1 = set(map(unsigned, five[:512]))
    a2 = set(map(unsigned, five[512:]))
    assert (
        len(a0 & a1) == 107 and len(a1) == 511 and not (a0 | a1) & a2 and len(a2) == 512
    )
    allcases = t + five
    words = []
    for j, v in enumerate(allcases):
        words.extend((j, len(v["outputs"])))
        for _, a, b in v["ops"]:
            words.extend((abs(a), abs(b)))
        words.extend(map(abs, v["outputs"]))
    with TemporaryDirectory() as d:
        exe = Path(d) / "horizon"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("horizon.cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output([str(exe)], input=" ".join(map(str, words)), text=True)
    training = {
        r[0]: r for r in json.loads((inputs / "lookahead.json").read_text())["rows"]
    }
    panels = []
    paths = {}
    for j, line in enumerate(result.splitlines()):
        it = iter(map(int, line.split()))
        row = [next(it) for _ in range(9)]
        idx, n, m, h, opt, H, D, A, F = row
        assert j == idx and (h == 48) == bool(H) == bool(D >> 47)
        if j < len(t):
            states, edges, bills = z["records"][str(j)]
            assert (states, edges, bills[-1][-1] if bills else 999) == (n, m, opt)
        score = []
        paid = set()
        for k in range(7):
            w, q, e, read, ok, f, c, N = (next(it) for _ in range(8))
            path = tuple(next(it) for _ in range(N))
            p = paths.setdefault(path, len(paths))
            assert (c >= 0) == (N == 48)
            if c >= 0 and p not in paid:
                assert replay(allcases[j], path) == c
                paid.add(p)
            if k in (0, 1, 2, 3, 6):
                b, d = {0: (D, 6), 1: (D, 11), 2: (F, 11), 3: (F, 11), 6: (A, 11)}[k]
                assert (c >= 0) == bool(b >> d & 1)
            if k in (4, 5):
                assert (read, ok) == tuple(score[0][3:5])
            if j in training and k in (0, 1, 2, 6):
                a, r = {0: (6, 0), 1: (11, 0), 2: (11, 2), 6: (11, 1)}[k]
                check = training[j][3][a][r]
                assert [w, c >= 0, list(path), None if c < 0 else c, q, e] == check
            score.append([w, q, e, read, ok, f, c, p])
        assert next(it, None) is None
        if score[2][6] >= 0:
            assert score[2][-2:] == score[3][-2:]
        panels.append(row + [score])
    assert len(panels) == len(allcases)
    groups = [
        list(training),
        [j for j in range(len(t)) if j not in training],
        range(len(t), len(t) + 512),
        range(len(t) + 512, len(allcases)),
    ]
    return {
        "groups": [summary(G, panels, paths) for G in groups],
        "rows": panels,
        "paths": list(paths),
        "sources": sources,
        "sizes": sizes,
        "reject": count,
        "overlap": [len(a0), len(a1), len(a2), len(a0 & a1)],
    }

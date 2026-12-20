"""Common first restorations under disclosed or withheld fourth losses."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import compress

from ..campaign24 import ARCHIVE
from ..nine.matrix import build
from ..twentythree.rdic import Pricing, packed

N = 47
PAIRS = list(combinations(range(N), 2))
TASKS = ("first", "first63", "recourse", "recourse63")
EVENTS = ("minimax", "ties", "perfect", "loss", "disclosed", "recourse")


def choose(v):
    return sum(1 << j for j, t in enumerate(v) if t == min(v))


def certify(full, local):
    R = [[0] * N for _ in range(N)]
    S = [[0] * N for _ in range(N)]
    for (x, y), a, b in zip(PAIRS, full, local, strict=True):
        R[x][y] = R[y][x] = a
        S[x][y] = S[y][x] = b
    stats = [Counter() for _ in range(4)]
    steps = [bytearray() for _ in range(4)]
    policies = [bytearray() for _ in range(4)]
    blind = []
    examples = {}
    counts = Counter()
    max_blind = max_late = 0
    for t, (x, y, z) in enumerate(combinations(range(N), 3)):
        u = [0] * 3
        v = [0] * 3
        for h in range(N):
            if h in (x, y, z):
                continue

            def pairs(m):
                return [m[x][y], m[x][z], m[x][h], m[y][z], m[y][h], m[z][h]]

            a, b = pairs(R), pairs(S)
            s = min(a)
            right_minimum = min(b)
            w = [max(i - s, j - right_minimum) for i, j in zip(a, b)]

            def first(c, t):
                return [
                    min(c[3], c[4], c[5]) - t,
                    min(c[1], c[2], c[5]) - t,
                    min(c[0], c[2], c[4]) - t,
                ]

            A = first(a, s)
            B = first(b, right_minimum)
            for i in range(3):
                u[i] = max(u[i], A[i])
                v[i] = max(v[i], B[i])
            F = [max(i, j) for i, j in zip(A, B)]
            G = first(w, 0)
            max_late = max(max_late, min(F))
            for j, vs in enumerate((F, G)):
                if min(vs):
                    goal = EVENTS[4 + j]
                    counts[goal] += 1
                    examples.setdefault(goal, [[x, y, z], h, a, b, A, B, vs])
                steps[2 * j].append((vs[0] == 0) + 2 * (vs[1] == 0) + 4 * (vs[2] == 0))
                steps[2 * j + 1].append(
                    (vs[0] <= 63) + 2 * (vs[1] <= 63) + 4 * (vs[2] <= 63)
                )
        best_full, best_local = choose(u), choose(v)
        du, dv = min(u), min(v)
        markers = [
            not (best_full & best_local),
            best_full != best_local,
            (0 if du else best_full) != (0 if dv else best_local),
            du != dv,
        ]
        for i, q in enumerate(markers):
            if q:
                counts[EVENTS[i]] += 1
                examples.setdefault(EVENTS[i], [[x, y, z], u, v, best_full, best_local])
        blind.append(best_full + 8 * best_local)
        max_blind = max(max_blind, min(max(a - du, b - dv) for a, b in zip(u, v)))
        for i, state in enumerate(steps):
            choices = set(state[-44:])
            # A decision leaf can carry a single action. Find the smallest
            # set of actions meeting all 44 admissible answer sets.
            code = next(
                (k for k in (1, 2, 4, 3, 5, 6, 7) if all(k & m for m in choices)), 0
            )
            depth = 3 if not code else (code.bit_count() - 1).bit_length()
            stats[i][depth] += 1
            policies[i].append(code)
            if depth in (1, 2):
                if TASKS[i] + str(depth) not in examples:
                    available = [j for j in range(N) if j not in (x, y, z)]
                    examples[TASKS[i] + str(depth)] = [
                        [x, y, z],
                        code,
                        [
                            [j, m, (m & code) & -(m & code)]
                            for j, m in zip(available, state[-44:])
                        ],
                    ]
    if max_blind != 0 and not examples.get("minimax"):
        raise ArithmeticError("worst")
    return dict(
        worst=[max_blind, max_late],
        fail=[counts[k] for k in EVENTS],
        depth=[[v[j] for j in range(4)] for v in stats],
        minimax=compress(bytes(blind), 9).hex(),
        allowed=[compress(v, 9).hex() for v in steps],
        masks=[compress(v, 9).hex() for v in policies],
        examples=examples,
    )


def run(times, inputs):
    t = perf_counter()
    old = json.loads((ARCHIVE / "rdic.json").read_text())
    history = json.loads((ARCHIVE / "packing.json").read_text())
    pr = Pricing()
    if old["forced"].bit_count() != 28 or list(map(list, pr.keys)) != history["keys"]:
        raise ArithmeticError("addresses")
    with TemporaryDirectory(prefix="xxv-digits-") as tmp:
        out = check_output(
            [build(tmp, "rdic", Path(__file__).parent)],
            input=packed(pr) + str(old["forced"]) + "\n",
            text=True,
        )
    tables = []
    supports = []
    claims = []
    counts = Counter()
    for row in out.splitlines():
        cmd, *fields = row.split()
        x, *v = map(int, fields)
        if cmd == "work":
            progress = [x, *v]
        elif cmd == "costs":
            assert len(v) == len(PAIRS) and x == len(tables)
            tables.append(v)
        elif cmd == "keep":
            kind, i = v
            if x & old["forced"] != old["forced"]:
                raise ArithmeticError("force")
            if (kind == 2) != (i == 0) or (x >> 15 & 1) != (i == 0):
                raise ArithmeticError("profile")
            supports.append([x, i])
            counts[x.bit_count(), kind] += 1
        elif cmd == "result":
            assert x == len(claims)
            claims.append(v)
        else:
            raise ArithmeticError("label")
    for size, f, j, r, y, a, b in old["rows"]:
        if (counts[size, 1], counts[size, 2]) != (r, a):
            raise ArithmeticError("coverage")
    if len(tables) != 2 or (counts[40, 1] + counts[40, 2]) != 245:
        raise ArithmeticError("controls")
    exact = next(m for m, t, f, d in old["spanning"]["cases"] if t == 2 and f == 0)
    if [(1 << 47) - 1 - exact, 0] not in supports:
        raise ArithmeticError("joint")
    times["retain"] = perf_counter() - t
    t = perf_counter()
    if [v[0] - min(v) for v in history["rows"][0]["costs"]] != tables[0]:
        raise ArithmeticError("full")
    targets = []
    for i, panel in enumerate(tables):
        # Recompute one restricted minimum in each class using ordinary
        # integer elimination, testing all child losses and all pair prices.
        mask = min((m for m, k in supports if k == i), key=lambda x: (x.bit_count(), x))
        omitted = [j for j in range(47) if not mask >> j & 1]
        for pair, w in zip(PAIRS, panel):
            actual = pr.costs([pr.keys[i] for i in set((*omitted, *pair))])
            if actual[0] - min(actual) != w:
                raise ArithmeticError("postloss")
        targets.append(mask)
    times["prices"] = perf_counter() - t
    t = perf_counter()
    results = []
    for panel, row in zip(tables, claims, strict=True):
        control = certify(tables[0], panel)
        if (
            control["worst"] != row[:2]
            or control["fail"] != row[2:14:2]
            or [x for v in control["depth"] for x in v] != row[14::2]
        ):
            raise ArithmeticError("independent controller")
        results.append(control)
    times["controllers"] = perf_counter() - t
    return dict(
        work=progress,
        keys=pr.keys,
        forced=old["forced"],
        supports=supports,
        tables=tables,
        events=EVENTS,
        tasks=TASKS,
        verified=targets,
        results=results,
        changes=[[p, a, b] for p, a, b in zip(PAIRS, *tables) if a != b],
    )

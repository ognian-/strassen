"""Exact acquisition and disclosure profiles on the small physical graphs."""

from collections import Counter
from itertools import combinations
from math import gcd
from subprocess import check_output
from tempfile import TemporaryDirectory

from sympy import Matrix

from ..fiftysix import itinerary as it
from ..fiftysix.highroute import next_step
from ..fortyseven.common import past
from .allreturns import text
from .closing import compile_solver
from .redate import sign


def graph(m, r):
    rows = it.setup(m)[3]
    coords = [i for i, (h, _) in enumerate(it.om.geometric(m)) if h <= r]
    d = len(coords)
    orders = [tuple(range(2 * m))]
    indices = {orders[0]: 0}
    heights = [0]
    types = {}
    letters = []
    radius = []
    graph = []
    for k, p in enumerate(orders):
        local = {}
        graph.append(local)
        for i in range(len(p) - 1):
            q, g = next_step(p, i, heights[k])
            if g > r:
                continue
            j = indices.setdefault(q, len(indices))
            if j == len(orders):
                orders.append(q)
                heights.append(g)
            assert heights[j] == g
            val = rows[sum(1 << j for j in (q + q)[i + 1 : i + 1 + m])]
            a = sign(tuple(val[c] for c in coords))
            t = -1
            if any(a):
                t = types.setdefault(a, len(types))
                if t == len(letters):
                    letters.append(a)
                    radius.append(heights[k] + 1)
            local[i] = (j, t)
    for k, out in enumerate(graph):
        for i, (q, _) in out.items():
            assert graph[q][i][0] == k
    return d, letters, radius, heights, graph


def supports(d, a):
    minors = []
    for subset in combinations(range(len(a)), d):
        det = abs(int(Matrix([a[i] for i in subset]).det()))
        if det:
            minors.append((sum(1 << i for i in subset), det))
    index = [gcd(*(v for x, v in minors if x & z == x)) for z in range(1 << len(a))]
    masks = {}
    for s, k in enumerate(index):
        if not k:
            continue
        masks[s, 0] = 1 if k != 1 else 3
        if k == 1:
            repeat = sum(
                1 << i
                for i in range(len(a))
                if (s >> i) & 1 and index[s ^ (1 << i)] != 1
            )
            masks[s, repeat] = masks.get((s, repeat), 0) | 4
    return [
        [s, t, k, s.bit_count() + t.bit_count()] for (s, t), k in sorted(masks.items())
    ]


def replay(G, word, mode):
    p = 0
    used = Counter()
    stack = []
    dates = []
    for x in word:
        if x >= 0:
            p, t = G[p][x]
            dates.append(t)
            if t >= 0:
                used[t] += 1
        elif x == -1:
            assert mode == 2
            p = 0
        elif x == -2:
            assert mode == 3
            stack.append(p)
        else:
            assert x == -3 and mode == 3
            p = stack.pop()
    assert not stack and (mode != 1 or p == 0)
    a = sum(1 << j for j in used)
    b = sum(1 << j for j in used if used[j] > 1)
    return p, a, b, dates


def generate(bills, i, a, b):
    return any(s & a == s and t & b == t and k >> i & 1 for s, t, k, _ in bills)


def front(options):
    top = 1000
    value = []
    for moves, pay, j in sorted(options):
        if pay < top:
            value.append([moves, pay, j])
            top = pay
    return value


def solve(m, r, reference, native):
    d, a, radii, h, G = graph(m, r)
    tasks = supports(d, a)
    seed = reference["open"]
    raw = replay(G, seed["moves"], 0)[-1]
    fixed = sum(1 << raw[i] for i in seed["record"])
    assert fixed.bit_count() == d and generate(tasks, 1, fixed, 0)
    inputs = [[len(G), len(a), len(tasks), r]]
    for height, out in zip(h, G, strict=True):
        inputs.append(
            [height, len(out), *[x for j, (q, k) in out.items() for x in (q, k, j)]]
        )
    inputs.extend(tasks)
    output = check_output([native], input=text(inputs), text=True)
    tables = []
    for line in output.splitlines():
        cmd, *v = line.split()
        z = list(map(int, v))
        if cmd == "mode":
            mode, count = z
            assert mode == len(tables)
            table = {
                "demands": count,
                "strategies": [],
                "disclosure": [],
                "collision": [],
            }
            tables.append(table)
        elif cmd == "demand":
            j, moves, *word = z
            assert len(table["strategies"]) == j
            _, p, q, dates = replay(G, word, mode)
            s, t, _, _ = tasks[j]
            assert len(dates) == moves and s & p == s and t & q == t
            table["strategies"].append([moves, word])
        elif cmd == "common":
            name, k, size, regret, *u = z
            assert mode == name and k == len(u)
            case = [k, size, regret, u, []]
            table["disclosure"].append(case)
        elif cmd == "suffix":
            problem, opt, *w = z
            _, p, q, dates = replay(G, u + w, mode)
            assert generate(tasks, problem, p, q) and opt <= len(dates) <= opt + regret
            case[-1].append([opt, w])
            if problem == 2:
                assert max(len(y) + k - x for x, y in case[-1]) == regret
        elif cmd in ("collision", "other"):
            if cmd == "collision":
                k, p, left, right, code, *w = z
                table["collision"] = [p, k, left, right, w]
                assert left != right
            else:
                code, *w = z
                table["collision"].append(w)
            end, x, y, date = replay(G, w, 0)
            assert p == end and len(date) == k and generate(tasks, 1, x, y)
            assert code == sum(
                3**t * ((x >> t & 1) + (y >> t & 1)) for t in range(len(a))
            )
        else:
            raise ValueError(cmd)
    static = [
        sum(rad * ((s >> i & 1) + (t >> i & 1)) for i, rad in enumerate(radii))
        for s, t, _, _ in tasks
    ]
    for table in [*tables, {"strategies": [[p, []] for p in static]}]:
        strategies = table["strategies"]
        prices = []
        for reserve in (False, True):
            for duplicate in (False, True):
                pool = []
                for j, (s, t, k, paid) in enumerate(tasks):
                    if not k & 4 or reserve and fixed & s != fixed:
                        continue
                    idx = (
                        tasks.index([s, 0, 3, s.bit_count()]) if duplicate and t else j
                    )
                    pool.append([strategies[idx][0], paid, j])
                prices.append(front(pool))
        table["prices"] = prices
        table["initial"] = [
            min(strategies[j][0] for j, t in enumerate(tasks) if t[2] >> i & 1)
            for i in range(3)
        ]
    pure = [t for t in tasks if t[2] & 4]
    inv = {}
    for s, t, k, pay in pure:
        M = Matrix([v for j, v in enumerate(a) if s >> j & 1])
        if M.is_square:
            inv[s] = max(map(abs, map(int, M.inv())))
    assert tables[0]["initial"][1] == len(seed["moves"])
    assert tables[1]["initial"][1] == len(reference["closed"]["moves"])
    return {
        "m": m,
        "cap": r,
        "rank": d,
        "orders": len(G),
        "letters": a,
        "radii": radii,
        "original": fixed,
        "inverse": sorted(inv.items()),
        "targets": tasks,
        "static": table["prices"],
        "separate": table["initial"],
        "modes": tables,
    }


def run(times, inputs):
    history = {
        (x["m"], y["cap"]): y
        for x in past(56, "itinerary")["frontier"]
        for y in x["runs"]
    }
    with TemporaryDirectory() as d:
        native = compile_solver(d, "_permits")
        return {
            "boards": [
                solve(m, r, history[m, r], native)
                for m, r in ((5, 4), (5, 5), (7, 3), (8, 3))
            ]
        }

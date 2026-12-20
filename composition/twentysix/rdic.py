"""Price the first and shared-recourse policies on all adequate supports."""

from collections import Counter
from functools import reduce
from itertools import combinations
from operator import and_, or_
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import decompress

from ..nine.matrix import build
from ..twentyfive import rdic as old
from .common import get


def masks(keys):
    return [
        sum(1 << j for j, (b, i) in enumerate(keys) if b == t) for t in (2, 4, 8, 10, 12, 16)
    ] + [sum(1 << j for j, (b, i) in enumerate(keys) if i >> bit & 1) for bit in range(5)]


def check(raw, v, preds):
    it = iter(map(int, raw.split()))

    def replay(s, r):
        x = next(it)
        if not x:
            common = reduce(and_, [a for j, a in enumerate(v) if s >> j & 1])
            if not common:
                raise ArithmeticError("leaf")
            return 0, 0, -(common & -common)
        if not (r >= 0 and x != s and any(x == s & m or x == s & ~m for m in preds)):
            raise ArithmeticError("split")
        c = 1 + x.bit_count() + 3 * sum(bool(x & p) for p in preds[:6])
        a, b, left = replay(x, r - 1)
        u, w, right = replay(s ^ x, r)
        return c + max(a, u), 1 + max(b, w), [x, left, right]

    answers = []
    for r in (0, 1, 11):
        cost, d = next(it), next(it)
        if cost == 100000:
            assert next(it) == 0
            answers.append(None)
            continue
        a, b, tree = replay((1 << 44) - 1, r)
        if [a, b] != [cost, d]:
            raise ArithmeticError("price")
        answers.append([cost, d, tree])
    work = next(it)
    assert next(it, None) is None
    return answers, work


def fixed(table, local, triple):
    x, y, z = triple
    cfg = []
    for j in range(47):
        if j in triple:
            continue

        def vs(a):
            return [a[y][z], a[x][z], a[x][y], a[z][j], a[y][j], a[x][j]]

        a, b = vs(table), vs(local)
        cfg.append(sum(1 << k for k, (u, v) in enumerate(zip(a, b)) if u == min(a) and v == min(b)))
    return cfg


def solve(exe, panel):
    out = []
    tables = []
    for t in panel["tables"]:
        x = [[None] * 47 for _ in range(47)]
        for (i, j), v in zip(old.PAIRS, t):
            x[i][j] = x[j][i] = v
        tables.append(x)
    for profile, result in enumerate(panel["results"]):
        tasks = []
        for tag, z in enumerate([*result["allowed"], None]):
            v = decompress(bytes.fromhex(z)) if z else None
            if tag in (2, 3) and profile == 0:
                if result["allowed"][tag - 2] != z:
                    raise ArithmeticError("recourse")
                tasks.append(tasks[tag - 2])
                continue
            jobs = []
            data = []
            impossible = []
            for i, t in enumerate(combinations(range(47), 3)):
                block = v[i * 44 : i * 44 + 44] if v else fixed(tables[0], tables[profile], t)
                if reduce(and_, block):
                    continue
                if 0 in block:
                    impossible.append([i, [j for j, b in enumerate(block) if not b]])
                    continue
                seq = masks([b for j, b in enumerate(panel["keys"]) if j not in t])
                goals = [
                    sum(1 << i for i, b in enumerate(block) if b >> j & 1)
                    for j in range(reduce(or_, block).bit_length())
                ]
                jobs.append(" ".join(map(str, [*seq, len(goals), *goals])))
                data.append((i, block, seq))
            raw = check_output(
                [exe], input=str(len(jobs)) + "\n" + "\n".join(jobs) + "\n", text=True
            )
            rows = []
            tests = 0
            for line, (i, block, seq) in zip(raw.splitlines(), data, strict=True):
                answers, work = check(line, block, seq)
                rows.append([i, *answers])
                tests += work
            costs = []
            for k in range(1, 4):
                valid = [r[k] for r in rows if r[k]]
                costs.append(
                    [
                        len(rows) - len(valid),
                        max(t[0] for t in valid),
                        sum(t[0] for t in valid),
                        max(t[1] for t in valid),
                    ]
                )
            tasks.append(dict(impossible=impossible, rows=rows, costs=costs, states=tests))
        out.append(tasks)
    return out


def robust(results):
    # Fresh physical re-tests with the same prior at a node. Stop when a
    # majority has been obtained or an erased reading has been re-issued.
    def price(X, preds):
        return X.bit_count() + 1 + 3 * sum(bool(X & m) for m in preds[:6])

    def bound(node, s, preds):
        if isinstance(node, int):
            return 0, 0, 0
        x, left, right = node
        p = price(x, preds)
        a, b, c = map(max, zip(bound(left, x, preds), bound(right, s ^ x, preds)))
        # Honest cost, worst one erasure, worst one incorrect answer.
        return p + a, max(2 * p + a, p + b), max(3 * p + 2 * a, 2 * p + c)

    examples = []
    for k, j in ((0, 0), (0, 1), (1, 0), (1, 2)):
        rows = results[k][j]["rows"]
        subset = sorted(rows, key=lambda t: -t[-1][0])[:10]
        triples = list(combinations(range(47), 3))
        for i, *_, (cost, _, tree) in subset:
            p = masks([b for x, b in enumerate(get("rdic")["keys"]) if x not in triples[i]])
            a, b, c = bound(tree, (1 << 44) - 1, p)
            assert a == cost and a <= b <= 2 * a and 2 * a <= c <= 3 * a
            examples.append([k, j, i, a, b, c])
    return examples


def run(times, inputs):
    started = perf_counter()
    panel = get("rdic")
    for result, t in zip(panel["results"], panel["tables"]):
        test = old.certify(panel["tables"][0], t)
        if test["allowed"] != result["allowed"] or test["depth"] != result["depth"]:
            raise ArithmeticError("profile")
    times["all_prices"] = perf_counter() - started
    started = perf_counter()
    with TemporaryDirectory() as d:
        result = solve(build(d, "rdic", Path(__file__).parent), panel)
    counts = Counter((k, m.bit_count()) for m, k in panel["supports"])
    adequate = dict(panel["supports"])
    exact = [m for m, k in panel["supports"] if not k and m.bit_count() == 40]
    changed = [m for m, k in panel["supports"] if k and m.bit_count() == 40]
    repairs = []
    for m in changed:
        single = [i for i in range(47) if not (m >> i & 1) and adequate.get(m | 1 << i) == 0]
        if single != [15]:
            raise ArithmeticError("additional row")
        repairs.append([m, [v for v in exact if (m ^ v).bit_count() == 2]])
    if len(exact) != 113 or len(repairs) != 132:
        raise ArithmeticError("supports")
    times["trees"] = perf_counter() - started
    return dict(
        counts=[[*k, v] for k, v in sorted(counts.items())],
        exact=exact,
        repairs=repairs,
        tasks=[*panel["tasks"], "fixed_pair"],
        policies=result,
        repetition=robust(result),
    )

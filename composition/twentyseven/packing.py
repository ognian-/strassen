"""Fresh physical probes with one adversarial wrong answer or erasure."""

from functools import reduce
from itertools import combinations
from operator import and_
from time import perf_counter

from ..twentysix import packing as old
from .common import XXIV, XXV, get


def prepare():
    before = get("packing")
    panel = get("rdic")
    profile = get("rdic", XXV)
    exact = [m for m, k in profile["supports"] if m.bit_count() == 40 and not k]
    assert len(exact) == 113 and exact == panel["exact"]
    source = get("packing", XXIV)
    work = []
    traces = []
    rows = {}
    extra = []

    def add(tests, answers):
        key = tuple(tests), tuple(answers)
        if key not in rows:
            rows[key] = len(work)
            work.append(key)
        return rows[key]

    for rec in source["rows"]:
        joint = rec["joint"]
        jobs = [w for w in before["rows"] if w["joint"] == joint]
        assert len(jobs) == (261 if joint else 224)
        matrix = [[None] * 47 for _ in range(47)]
        for (i, j), v in zip(combinations(range(47), 2), rec["costs"], strict=True):
            matrix[i][j] = matrix[j][i] = v[rec["winner"]] - min(v)
        by_ids = {}
        for trip in jobs:
            t = trip["triple"]
            tests = old.physical([v for i, v in enumerate(source["keys"]) if i not in t])
            out = []
            for r in trip["tasks"]:
                paired = old.states(t, matrix, r["budget"])
                values = old.replies(paired if r["both"] else old.first(paired), r["full"])
                if reduce(and_, values):
                    idx = -1
                else:
                    assert all(k <= 3 for k, m in r["shape"])
                    idx = add(tests, values)
                out.append(idx)
            traces.append([joint, t, out])
            by_ids[tuple(t)] = out
        if joint:
            full = {z[0]: z[-1][0] for z in panel["policies"][0][-1]["rows"]}
            for i, t in enumerate(combinations(range(47), 3)):
                v = old.states(t, matrix, 0)
                if reduce(and_, v):
                    assert i not in full
                    continue
                assert i in full
                if t in by_ids:
                    idx = by_ids[t][2]
                else:
                    tests = old.physical([v for i, v in enumerate(source["keys"]) if i not in t])
                    assert all(len(b) <= 3 for b in old.bad_classes(v))
                    idx = add(tests, v)
                extra.append([i, idx, full[i]])
            assert len(extra) == 1890
    return work, traces, extra, exact


def encode(work, adaptive):
    return (
        f"{len(work)} {int(adaptive)}\n"
        + "\n".join(" ".join(map(str, (*a, *b))) for a, b in work)
        + "\n"
    )


def fixed(tests, answers, word, mode):
    cols = []
    amount = 0
    for i, t in enumerate(tests):
        n = ((word >> i) & 1) + 2 * ((word >> (i + 11)) & 1)
        assert n <= mode + 1
        cols.extend([t] * n)
        amount += n * min(old.fee(t, tests), old.fee(old.FULL ^ t, tests))
    possible = {}
    for i, v in enumerate(answers):
        q = sum(((t >> i) & 1) << j for j, t in enumerate(cols))
        # Every error ball and every erased-coordinate fibre is audited.
        possible[q] = possible.get(q, 511) & v
        for j in range(len(cols)) if mode else ():
            u = (j, q & ~(1 << j)) if mode == 1 else q ^ (1 << j)
            possible[u] = possible.get(u, 511) & v
    assert min(possible.values()) > 0
    return amount, len(cols), len(possible)


def audit(tests, answers, tree, mode):
    it = iter(int(x, 16) for x in tree)

    def visit(s, c, f):
        ask = next(it)
        if not ask:
            common = reduce(and_, [u for i, u in enumerate(answers) if s >> i & 1])
            assert common
            return 0, 0, 1
        a = s & tests[ask - 1]
        b = s ^ a
        assert a and b
        price = min(old.fee(a, tests), old.fee(b, tests))
        if f == 2:
            kids = [visit(z | c, z & c, f) for z in (a, b)]
        else:
            kids = [visit(z, 0, f) for z in (a, b)]
            if f == 1:
                kids.append(visit(s, 0, 0))
        return (
            price + max(x for x, y, z in kids),
            1 + max(y for x, y, z in kids),
            sum(z for x, y, z in kids),
        )

    result = visit(old.FULL, old.FULL, mode)
    assert next(it, None) is None
    return result


def decode(tests, answers, line):
    it = iter(map(int, line.split()))
    F = []
    for mode in range(3):
        score, key, states = next(it), next(it), next(it)
        check = fixed(tests, answers, key, mode)
        assert score == check[0]
        F.append([score, key, states, *check[1:]])
    A = []
    for mode in range(3):
        score = next(it)
        word = "".join(format(next(it), "x") for i in range(next(it)))
        fee, depth, leaves = audit(tests, answers, word, mode)
        assert score == fee <= F[mode][0]
        A.append([fee, word, depth, leaves])
    work = [next(it) for _ in range(3)]
    assert next(it, None) is None
    assert A[0][0] <= A[1][0] <= 2 * A[0][0] and A[1][0] <= A[2][0] <= 3 * A[0][0]
    return dict(fixed=F, adaptive=A, states=work)


def describe(reports, ids):
    out = {}
    for name in ("fixed", "adaptive"):
        rows = [[reports[i][name][j][0] if i >= 0 else 0 for i in ids] for j in range(3)]
        out[name] = [[sum(v), max(v), sum(x > 0 for x in v)] for v in rows]
    return out


def run(times, inputs):
    from pathlib import Path
    from subprocess import check_output, run
    from tempfile import TemporaryDirectory

    t = perf_counter()
    work, traces, extra, exact = prepare()
    times["prepare"] = perf_counter() - t
    start = perf_counter()
    with TemporaryDirectory() as d:
        exe = Path(d) / "price"
        run(
            [
                "g++",
                "-O3",
                "-march=native",
                "-std=c++20",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        times["compiler"] = perf_counter() - start
        start = perf_counter()
        result = check_output([exe], text=True, input=encode(work, True))
        times["search"] = perf_counter() - start
    t = perf_counter()
    reports = [decode(*job, line) for job, line in zip(work, result.splitlines(), strict=True)]
    before = get("packing")
    count = 0
    for oldrow, (joint, key, out) in zip(before["rows"], traces, strict=True):
        assert oldrow["triple"] == key and oldrow["joint"] == joint
        if joint:
            count += dict(oldrow["tasks"][0]["shape"]).get(3, 0)
        for i, rec in zip(out, oldrow["tasks"], strict=True):
            assert (reports[i]["adaptive"][0][0] if i >= 0 else 0) == rec["answers"][2][0][0]
    assert count == 195
    for i, j, cost in extra:
        assert reports[j]["adaptive"][0][0] == cost
    summary = [
        [j, k, describe(reports, [v[k] for m, t, v in traces if m == j])]
        for j in (True, False)
        for k in range(8)
    ]
    more = describe(reports, [j for i, j, v in extra])
    times["audit"] = perf_counter() - t
    return dict(
        reports=reports, controls=traces, extra=extra, exact=exact, summary=summary, all_pairs=more
    )

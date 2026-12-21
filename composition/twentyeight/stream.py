"""Price input rereads, retaining outputs only through their last local use."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyseven import phase as last
from ..twentythree.walsh import circuits
from . import walsh
from .common import get


def bank0():
    programs = circuits()
    programs.update(last.walsh.prior.circuits())
    programs.update(
        zip(["opposite_chain", "opposite_fork", "isolated"], last.walsh.last.examples())
    )
    programs.update(zip(["same_chain", "same_fork"], list(last.walsh.examples())[:2]))
    return programs


def lifetimes(program, order):
    seq = [sorted({abs(x) for x in program["ops"][j - 17][:2] if x}) for j in order]
    last = {}
    holds = []
    for i, parents in enumerate(seq):
        for j in parents:
            if j <= 16 and j in last:
                holds.append((j, 2 * last[j] + 1, 2 * i))
            last[j] = i
    live = 0
    base = []
    for i, parents in enumerate(seq):
        base.append(live + sum(j <= 16 for j in parents))
        live -= sum(j > 16 and last[j] == i for j in parents)
        base.append(live + 1)
        live += int(order[i] in last)
    assert live == 0
    return base, holds


def dfs(q, order, swap=False):
    p = []

    def visit(j):
        j = abs(j)
        if j > 16 and j not in p:
            a, b, _ = q["ops"][j - 17]
            if swap:
                a, b = b, a
            visit(a)
            visit(b)
            p.append(j)

    for k in order:
        visit(q["outputs"][k])
    return p


def prepare(target, clocks, extra):
    progs = bank0()
    bank = last.augmented()
    if extra:
        progs.update(("third" + str(i), r) for i, r in enumerate(walsh.examples()))
    else:
        assert len(progs) == 15
    pairs = bank["pairs"]
    weights = [
        last.old.prev.weight(a, b, *sig) for a, b in pairs for sig in last.old.SIGNS
    ]
    plans = []
    fixed = {
        s["name"]: s["order"] for s in get("phase")["schedules"] if not s["barrier"]
    }
    assert len(weights) == 224
    with target.open("w") as out:
        moments = []
        for a, b in clocks["K"][6][1:3]:
            left = a * 10**22 // clocks["scale"]
            assert left == b * 10**22 // clocks["scale"]
            moments.append(left)
        print(*moments, len(progs), len(weights), file=out)
        for w in weights:
            assert min(w) > 0 and max(w) <= 9
            print(*w, file=out)
        for name, q in progs.items():
            ords = dfs(q, range(16)) if extra else fixed[name]
            assert sorted(ords) == list(range(17, len(q["ops"]) + 17))
            work = last.old.prev.program(q, 0, False)
            assert [work[i ^ 8] for i in range(16)] == last.old.prev.program(
                q, 8, False
            )
            if name in fixed:
                assert [name, 0, work] in bank["bank"]
            base, holds = lifetimes(q, ords)
            print(len(base), len(holds), file=out)
            print(*work, file=out)
            assert sum(work) + len(holds) < 5000
            print(*base, file=out)
            for h in holds:
                print(*h, file=out)
            plans.append(
                dict(
                    name=name, order=ords, columns=work, timeline=base, intervals=holds
                )
            )
    return list(progs.values()), plans, weights


def replay(program, plan, mask):
    # Independent simulation. A cold read loads from the physical input
    # address and a write needs its own slot after the dead operands retire.
    live = set()
    used = set()
    charges = list(plan["columns"])
    intervals = plan["intervals"]
    operations = program["ops"]
    reads = {j: {abs(k) for k in operations[j - 17][:2] if k} for j in plan["order"]}
    profile = []
    for i, j in enumerate(plan["order"]):
        here = reads.pop(j)
        for k in here - live:
            assert k <= 16
            if k in used:
                charges[k - 1] += 1
            live.add(k)
            used.add(k)
        profile.append(len(live))
        future = set().union(*reads.values())
        for k in here:
            if k not in future or (
                k <= 16
                and not any(
                    mask >> w & 1 and key == k and start == 2 * i + 1
                    for w, (key, start, _) in enumerate(intervals)
                )
            ):
                live.remove(k)
        profile.append(len(live) + 1)
        if j in future:
            live.add(j)
    assert not live
    assert profile == [
        b + sum((mask >> w & 1) and a <= i < z for w, (_, a, z) in enumerate(intervals))
        for i, b in enumerate(plan["timeline"])
    ]
    return max(profile), charges


def checked(lines, progs, plans, weights, clocks, extra):
    answers = []
    for line in lines:
        tag, *data = line.split()
        row = list(map(int, data))
        if tag == "graph":
            i, m, k, *counts = row
            q = plans[i]
            p, costs = replay(progs[i], q, 0)
            assert m == p and sum(costs) == sum(q["columns"]) + len(q["intervals"])
            p, costs = replay(progs[i], q, (1 << len(q["intervals"])) - 1)
            assert k == p and costs == q["columns"]
            q.update(minimum=m, peak=k, counts=counts)
            continue
        assert tag == "cap"
        k, h, n, total, a, b, c, count, *r = row
        forms = [tuple(r[i : i + 3]) for i in range(3 * count + 1, len(r), 3)]
        assert len(forms) == r[3 * count]
        assert n == 2 * sum(
            q["counts"][min(k, q["peak"]) - q["minimum"]]
            for q in plans
            if q["minimum"] <= k
        )
        win = []
        for j in range(count):
            label, t, mask = r[3 * j : 3 * j + 3]
            i = label // 2
            q = plans[i]
            peak, work = replay(progs[i], q, mask)
            assert peak <= k
            assert all(
                max(
                    v
                    + sum(
                        ((mask | 1 << w) >> ell) & 1
                        for ell, (_, x, y) in enumerate(q["intervals"])
                        if x <= s < y
                    )
                    for s, v in enumerate(q["timeline"])
                )
                > k
                for w in range(len(q["intervals"]))
                if not (mask >> w & 1)
            )
            if label % 2:
                work = [work[i ^ 8] for i in range(16)]
            win.append([label, t, mask, work])
        exact = [a, b, c]
        if not extra and k == 20 and h < 2:
            assert forms == [(27, 7, -9)] and [z[0] for z in win] == [14, 15]
            pool = [q["columns"] for q in plans if q["minimum"] <= 20]
            bank = [v for q in pool for v in (q, [q[i ^ 8] for i in range(16)])]
            costs = [[sum(x * y for x, y in zip(w, v)) for v in bank] for w in weights]
            bounds = [max(q[i] - min(q) for q in costs) for i in range(len(bank))]
            assert bounds == [36, 36, 25, 25, 52, 52]
            exact = "interior"
        else:
            cert = last.p.certify(forms, clocks, *last.p.SEGMENTS[h])
            assert cert["peak"][1:] == (a, b, c)
        answers.append(
            dict(
                cap=k,
                segment=h,
                plans=n,
                supports=total,
                endpoint=[a, b, c],
                exact=exact,
                winners=win,
                forms=forms,
            )
        )
    return dict(graphs=plans, results=answers)


def run(times, clocks):
    from .interior import critical

    started = perf_counter()
    result = {"interior": critical()}
    with TemporaryDirectory(prefix="xxviii-math-") as tmp:
        exe = Path(tmp) / "stream"
        check_output(
            [
                "g++",
                "-march=native",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ]
        )
        for label in ["fixed", "priority"]:
            extra = label == "priority"
            target = Path(tmp) / "inputs"
            args = prepare(target, clocks, extra)
            with target.open() as f:
                lines = check_output([exe], stdin=f, text=True).splitlines()
            result[label] = checked(lines, *args, clocks, extra)
            times[label] = perf_counter() - started
            started = perf_counter()
    assert (
        [r["exact"] for r in result["fixed"]["results"][-3:]]
        == [r["exact"] for r in result["priority"]["results"][-3:]]
        == [[18, 0, -95], [18, 0, 0], [-1, 23, 76]]
    )
    return result

"""All single reassociations through an unshared sum and minimum bans."""

from ..fortytwo.compiler import c
from copy import deepcopy
from collections import Counter
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import check_call, Popen, PIPE


def alternatives(plan):
    yield [], plan
    users = Counter(abs(i) for _, x, y in plan["ops"] for i in [x, y])
    users.update(map(abs, plan["outputs"]))
    for j, (op, x, y) in enumerate(plan["ops"], 19):
        if op != "+":
            continue
        for parent, z in [(x, y), (y, x)]:
            i = abs(parent)
            if i < 19 or users[i] != 1:
                continue
            add, a, b = plan["ops"][i - 19]
            if add != "+":
                continue
            sign = 1 if parent > 0 else -1
            for u, v in [(a, b), (b, a)]:
                t = deepcopy(plan)
                t["ops"][i - 19] = ["+", sign * u, z]
                t["ops"][j - 19] = ["+", i, sign * v]
                assert abs(u) != abs(z)
                yield [i, j, abs(u)], t


def audit(plan, exe, probe=None):
    raw = [len(plan["ops"]), len(plan["outputs"])]
    for _, x, y in plan["ops"]:
        raw.extend((abs(x), abs(y)))
    raw.extend(map(abs, plan["outputs"]))
    with Popen([exe], stdin=PIPE, stdout=PIPE, text=True) as p:
        print(*raw, file=p.stdin)

        def trial(cap, n, ban):
            print(cap, n, ban % 2**64, ban >> 64, file=p.stdin, flush=True)
            floor, states, seen, ok, *tail = map(int, p.stdout.readline().split())
            witness = []
            if ok:
                start, *t = tail
                steps = [
                    [i, a | (b << 64)] for i, a, b in zip(t[::3], t[1::3], t[2::3])
                ]
                c.replay(plan, [i for i, m in steps])
                mask = start
                for _, v in steps:
                    mask |= v
                assert not mask & ban
                witness = [mask, start, steps]
            return [n, ban, floor, states, seen, witness]

        if probe is not None:
            return probe(trial)
        out = []
        for cap in (14, 15):
            log = []
            for n in range(17 - cap, 22):
                q = trial(cap, n, 0)
                log.append(q)
                if q[2] >= 999 or q[-1]:
                    break
            assert q[2] >= 999 or q[-1]
            bans = []
            if q[-1]:
                masks = [q[-1][0]]
                from pysat.solvers import Solver
                from pysat.card import CardEnc

                for size in range(1, 17):

                    def literals(m):
                        return [i for i in range(1, 67) if m >> i & 1]

                    with Solver(
                        name="cadical195",
                        bootstrap_with=CardEnc.atmost(list(range(1, 67)), size).clauses,
                    ) as h:
                        for m in masks:
                            h.add_clause(literals(m))
                        while h.solve():
                            b = sum(1 << i for i in h.get_model() if 1 <= i <= 66)
                            q = trial(cap, n, b)
                            bans.append(q)
                            if not q[-1]:
                                break
                            masks.append(q[-1][0])
                            h.add_clause(literals(masks[-1]))
                    if not q[-1]:
                        break
                assert not q[-1]
            # For each successful ban retain its support and an executable
            # path as operation ids with three hex digits of local absence bits.
            compact = []
            for n, b, f, ns, seen, proof in bans:
                if proof:
                    mask, start, steps = proof
                    ids = [j for j in range(1, 67) if mask >> j & 1]
                    assert len(ids) <= 9
                    body = "".join(
                        f"{i:02x}{sum(1 << j for j, k in enumerate(ids) if v >> k & 1):03x}"
                        for i, v in steps
                    )
                    compact.append([b, seen, mask, start, body])
                else:
                    compact.append([b, seen])
            out.append([cap, log, compact])
        p.stdin.close()
        assert p.wait() == 0
        return out


def run(times, inputs):
    base = next(iter(c.schedules()))[2]
    cases = list(alternatives(base))
    result = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "cut"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_name("cut.cpp"),
                "-o",
                exe,
            ]
        )
        for edit, plan in cases:
            order = []
            while len(order) < 48:
                order.append(
                    next(
                        i
                        for i, (_, a, b) in enumerate(plan["ops"], 19)
                        if i not in order
                        and all(abs(x) < 19 or abs(x) in order for x in (a, b))
                    )
                )
            c.replay(plan, order)
            results = audit(plan, exe)
            times[str(edit)] = [len(t[-1]) for t in results]
            result.append([edit, results])
    return result

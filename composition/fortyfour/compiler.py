"""Ordered pairs of reassociations, with a reversible change of intermediate."""

from ..fortythree.compiler import (
    Path,
    TemporaryDirectory,
    alternatives,
    audit,
    c,
    check_call,
)
from .common import get


def pairs(base):
    def key(t):
        return tuple(tuple(x) for x in t["ops"])

    singles = list(alternatives(base))
    seen = {key(p) for _, p in singles}
    for a, t in sorted(singles[1:], key=lambda q: q[0] != [60, 61, 40]):
        for b, p in alternatives(t):
            if key(p) not in seen:
                seen.add(key(p))
                yield a, b, p


def check_shear(base, a, b):
    # A reversible conversion between retained pre- and post-edit sums.
    # Record the signed unit additions needed on the old slot in each direction.
    changes = []
    for edit in [a, b]:
        t = next(t for e, t in alternatives(base) if e == edit)
        i, j, _ = edit
        delta = [-q for q in base["ops"][i - 19][1:]] + t["ops"][i - 19][1:]
        for x in delta[:]:
            if x in delta and -x in delta:
                delta.remove(x)
                delta.remove(-x)
        assert len(delta) == 2 and i not in map(abs, delta)

        def vector(terms):
            return [terms.count(k) - terms.count(-k) for k in range(1, 67)]

        assert vector(base["ops"][i - 19][1:] + delta) == vector(t["ops"][i - 19][1:])
        changes.append([i, delta])
        base = t
    return changes


def order(plan):
    done = []
    while len(done) < 48:
        done.append(
            next(
                i
                for i, (_, a, b) in enumerate(plan["ops"], 19)
                if i not in done and all(abs(x) < 19 or abs(x) in done for x in (a, b))
            )
        )
    return done


def run(times, inputs):
    base = next(iter(c.schedules()))[2]
    control = {
        tuple(e): [
            (log[-1][0], bans[-1][0]) if bans else None for cap, log, bans in rows
        ]
        for e, rows in get("compiler")
    }
    records = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "cut"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).parents[1] / "fortythree/cut.cpp",
                "-o",
                exe,
            ]
        )
        for a, b, t in pairs(base):
            c.replay(t, order(t))

            def probes(trial):
                bills = []
                for cap, old in zip((14, 15), control[tuple(a)]):
                    # An inherited ban is a separate restricted problem.
                    test = None
                    if old:
                        q = trial(cap, *old)
                        test = q[:-1] + [bool(q[-1])]
                    attempts = []
                    for n in range(17 - cap, 49):
                        q = trial(cap, n, 0)
                        attempts.append(q)
                        if q[2] >= 999 or q[-1]:
                            break
                    assert q[2] >= 999 or q[-1]
                    bills.append([test, attempts])
                return bills

            records.append([a, b, check_shear(base, a, b), audit(t, exe, probes)])
    return records

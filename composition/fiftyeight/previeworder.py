"""Common first permutation for free and based traffic at one replacement fee."""

from fractions import Fraction as Q
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven import jointorders as old


def tables():
    R, inner, W = old.data()
    U = old.past(55, "motionsummary")["based"]["menus"]
    groups = [[[] for _ in U] for _ in range(2)]
    sets = [old.demands(R, W, False, bool(k)) for k in range(2)]
    first = {}
    for a, b in zip(*sets, strict=True):
        L = a[2]
        assert a[:3] == b[:3]
        rows = (a[3], b[3])
        j = next(
            i
            for i, menu in enumerate(U)
            if all(old.mask(menu) & v for q in rows for v in q)
        )
        first[j] = first.get(j, 0) + len(L)
        rays = [W[i] for i in L]
        for k, q in enumerate(rows):
            if q:
                late = min(
                    (*old.bill(rays, z, bool(k)), z)
                    for z in old.blockers(tuple(a & inner for a in q))
                    if z.bit_count() <= 12
                )
                groups[k][j].append((rays, q, late))
    assert sum(first.values()) == 1680
    return U, groups, first


def feed(U, groups):
    return (
        str(len(U))
        + "\n"
        + "\n".join(
            "\n".join(old.feed([u], [groups[k][j]], bool(k)).splitlines()[1:-1])
            for j, u in enumerate(U)
            for k in range(2)
        )
        + "\n"
    )


def optimize(data):
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "solver"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O2",
                "-Wno-return-type",
                Path(__file__).with_name("_previeworder.cpp"),
                "-o",
                exe,
            ]
        )
        return check_output([exe], input=data, text=True)


def audit(U, groups, raw):
    lines = iter(raw.splitlines())
    fronts = [[], [], []]
    evidence = []
    for j, u in enumerate(U):
        entries = []
        for k in range(3):
            orders = []
            expected = []
            for _ in range(int(next(lines))):
                a, b, *ids = map(int, next(lines).split())
                assert sorted(ids) == list(range(len(u)))
                orders.append([u[i] for i in ids])
                expected.append((a, b, len(orders) - 1))
            H = old.hull(expected)
            for x, a, b, i in H:
                T = [
                    v
                    for z in ([k] if k < 2 else [0, 1])
                    for v in old.evaluate(orders[i], groups[z][j], bool(z))
                ]
                assert old.line(T, x)[:2] == (a, b)
            fronts[k].append(H)
            entries.append([[str(x), a, b, orders[i]] for x, a, b, i in H])
        evidence.append(entries)
    assert next(lines, None) is None
    fees = sorted(
        {x for row in fronts for H in row for x, *_ in H}
        | set(map(Q, [0, 32, 58, 90, 1024]))
    )
    answers = []
    for x in fees:
        a, b, c = [
            sum(old.value(H, x) for H in row) + 18 * 1680 * (1 + (k == 2))
            for k, row in enumerate(fronts)
        ]
        assert c >= a + b
        answers.append(list(map(str, (x, a, b, c, c - a - b))))
    return evidence, answers


def run(times, inputs):
    U, groups, first = tables()
    raw = optimize(feed(U, groups))
    evidence, answers = audit(U, groups, raw)
    return {"assignment": first, "fees": answers, "menus": evidence}

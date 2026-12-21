"""A common marked test before sign-dependent orders, and literal Walsh carries."""

from itertools import combinations_with_replacement, product
from math import comb

from ..twentyeight import phase as p
from ..twentyeight import walsh as w
from .common import old


def marked():
    panel = old("phase")
    clocks, cases, windows = p.source()
    tables = p.last.records(windows)

    def score(i):
        bits = [i >> j & 1 for j in range(8)]
        return -sum(
            comb(bits[j + 1 :].count(0) + 6, 7) for j, b in enumerate(bits) if b
        )

    after = [
        [
            sum(score(j) for r, j in enumerate(table) if i < 0 or not t[0][i] >> r & 1)
            for t, table in zip(windows, tables)
        ]
        for i in range(-1, 14)
    ]
    tests = old("chiral")["thresholds"]
    assert after[0] == tests[1]["windows"] and tests[0]["windows"] == [4, 4]
    candidates = []
    for name, fee, a, b in [
        ("marked9", 9, tests[1]["values"], after[0]),
        ("cyclic8", 8, tests[0]["values"], [4, 4]),
    ] + [(i, f, a, b) for i, (_, f, a, b) in enumerate(old("chiral")["rows"])]:
        if len(set(map(abs, a))) == 12 and len(set(map(abs, b))) == 2:
            candidates.append((fee, str(name)))

    def extreme(z, sgn=1):
        m = p.old.maximum(z, clocks, sgn)
        return m["polynomial"], m["ties"]

    results = []
    for segment in p.p.SEGMENTS:
        lookup = {
            (r["stage"], r["signs"], r["first"]): tuple(r["price"])
            for r in panel["orders"]
            if tuple(r["segment"]) == tuple(segment)
        }
        rows = []
        for masks in [[15], [7, 8]]:
            cols = []
            for j, reply in enumerate(after, -1):
                if abs(reply[0]) == abs(reply[1]):
                    continue
                data = []
                for m in masks:
                    for s in (0, 1):
                        v = []
                        for i in range(14):
                            t, a, b, c = lookup[s, m, i]
                            v.append(
                                (
                                    t,
                                    a
                                    + 9 * panel["observed"]["records"][j + 1][s]
                                    + int(len(masks) > 1),
                                    b,
                                    c,
                                )
                            )
                        # First test has to agree if it has already run.
                        data.append(extreme(v if j < 0 else [v[j]], -1)[0])
                cols.append([j, 0, extreme(data)[0]])
            # Install a common first test before the sign and stage are
            # read. Rebuild only before executing any test.
            rebuild = []
            for charge in [0, 1, 16, 128, 4096]:
                offers = []
                for preset in range(14):
                    points = []
                    for m in masks:
                        for stage in (0, 1):
                            v = []
                            for i in range(14):
                                t, a, b, c = lookup[stage, m, i]
                                v.append(
                                    (
                                        t,
                                        a
                                        + 9 * panel["observed"]["records"][0][stage]
                                        + int(len(masks) > 1)
                                        + charge * (preset != i),
                                        b,
                                        c,
                                    )
                                )
                            points.append(extreme(v, -1)[0])
                    offers.append(extreme(points)[0])
                rebuild.append([charge, *extreme(offers, -1)])
            choices = [(j, z) for j, f, z in cols if not f]
            win, ids = extreme([z for j, z in choices], -1)
            rows.append([masks, win, [choices[i][0] for i in ids], choices, rebuild])
        results.append([segment, rows])
    return dict(responses=after, separators=sorted(candidates), prices=results)


def partial():
    results = []
    for idx, record in enumerate(w.examples()):
        s, t, u, v = record["mixed"][-4:]
        q = w.x.Program(16)
        q.ops = record["ops"][: v - 16]
        q.outputs = list(range(1, v + 1))
        cols = list(
            zip(*(q.execute([int(i == j) for i in range(16)]) for j in range(16)))
        )

        def value(a):
            return tuple(x if a > 0 else -x for x in cols[abs(a) - 1])

        def pairs(k):
            for a, b in combinations_with_replacement(range(1, k), 2):
                for i, j in product([a, -a], [b, -b]):
                    yield (i, j, 0), tuple(x + y for x, y in zip(value(i), value(j)))

        lookup = {}
        for i in range(1, s):
            for a in (i, -i):
                lookup.setdefault(value(a), []).append(a)
        seen = set()
        records = []
        for gate, h in pairs(s):

            def children(k):
                for g, z in pairs(k):
                    if s not in map(abs, g[:2]) and z == value(k):
                        yield g
                for sign in (-1, 1):
                    delta = tuple(x - sign * y for x, y in zip(value(k), h))
                    for i in lookup.get(delta, []):
                        yield sign * s, i, 0

            lists = [list(children(k)) for k in (t, u, v)]
            for a, b, c in product(*lists):
                if sum(s in map(abs, z[:2]) for z in [a, b, c]) < 2:
                    continue
                key = gate, a, b, c
                if key in seen:
                    continue
                seen.add(key)
                z = w.x.Program(16)
                z.ops = record["ops"][: s - 17] + list(key) + record["ops"][v - 16 :]
                z.outputs = record["outputs"]
                z.check()
                try:
                    ledger = z.ledger()
                except ArithmeticError as err:
                    if str(err) != "dead operation":
                        raise
                    continue
                data = dict(record, ops=z.ops, ledger=ledger)
                columns = [w.charge.old.prev.program(data, k, False) for k in (0, 8)]
                records.append(
                    [max(map(max, columns)), sum(map(sum, columns)), key, columns]
                )
        assert records
        a = min(records)
        data = dict(
            record, ops=record["ops"][: s - 17] + list(a[2]) + record["ops"][v - 16 :]
        )
        results.append([idx, len(records), a, w.charge.schedule("shared", data, True)])
    return results


def run(times, inputs):
    return dict(marked=marked(), walsh=partial())

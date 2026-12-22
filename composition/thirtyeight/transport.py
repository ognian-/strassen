from ..thirtythree import transport as t
from ..thirtyfour.transport import library
from ..thirtysix.common import get
from itertools import combinations


def run(times, inputs):
    def audit(groups):
        layer = []
        logs = []
        for key, front in get("transport")["menus"]:
            choices = []
            for n, c, h, code in front:
                choices.append([n, c, h, code])
                if key[1] != 170892:
                    continue
                g = groups[tuple(key)]
                V = sorted(
                    {x for _, (x, _, _) in g}
                    | {x for _, (_, q, _) in g for a, b in q for x in (a, b)}
                )
                raw = t.reduce(t.or_, (a | b for _, a, b in code))
                bits = [1 << i for i in range(raw.bit_length()) if raw >> i & 1]

                def sig(x):
                    return sum(((v & x).bit_count() % 2) << j for j, v in enumerate(V))

                columns = [
                    1 << i
                    for i in range(max(v.bit_length() for v in V))
                    if not raw >> i & 1
                ]
                tested = parity = passed = 0
                changes = []
                conflicts = []
                for left, r in combinations(bits, 2):
                    for j, k in combinations(columns, 2):
                        if {sig(left), sig(r)} & {sig(j), sig(k)}:
                            continue
                        tested += 1
                        if sig(left ^ r) != sig(j ^ k):
                            continue
                        parity += 1
                        for q, p in [(j, k), (k, j)]:

                            def sub(a):
                                return (
                                    (a & ~(left | r))
                                    | (q if left & a else 0)
                                    | (p if r & a else 0)
                                )

                            fresh = [[u, sub(a), sub(b)] for u, a, b in code]

                            def decode(mask, a, b):
                                from ..twentyfive.transport import solve

                                checks = [
                                    row for i, (_, row) in enumerate(g) if mask >> i & 1
                                ]
                                if any(
                                    (v & x).bit_count() % 2
                                    for v, ds, _ in checks
                                    for x in (a, b)
                                ):
                                    return ["anchor"]
                                for v, ds, check in checks:
                                    try:
                                        check([a, b])
                                    except (AssertionError, ArithmeticError):
                                        break
                                else:
                                    return ["ok", 0, a, b]
                                # A common projection from three final rows to two
                                # always retains a direction in the old two-plane.
                                choices = []
                                for keep in [a, b, a ^ b]:
                                    constraints = [(v, 0) for v, ds, _ in checks]
                                    for v, ds, _ in checks:
                                        for x, y in ds:
                                            constraints.extend(
                                                (z, 1)
                                                for z in (x, y, x ^ y)
                                                if (keep & z).bit_count() % 2 == 0
                                            )
                                    extra = solve(constraints)
                                    if extra is None:
                                        continue
                                    extra = extra[0]
                                    for _, _, check in checks:
                                        check([keep, extra])
                                    choices.append([extra.bit_count(), extra, keep])
                                if not choices:
                                    return ["inconsistent"]
                                _, extra, keep = min(choices)
                                return ["ok", extra, keep, extra]

                            verdict = [decode(*t) for t in fresh]
                            conflicts.append([left, r, q, p, verdict])
                            if any(t[0] != "ok" for t in verdict):
                                continue
                            ext = [v[1] for v in verdict]
                            union = t.reduce(
                                t.or_, [z | a | b for z, (_, a, b) in zip(ext, fresh)]
                            )
                            changes.append([left, r, q, p, fresh, ext, union])
                            choices.append(
                                [
                                    union.bit_count(),
                                    c,
                                    h,
                                    [[m, a, b, v] for (m, a, b), v in zip(fresh, ext)],
                                ]
                            )
                            passed += 1
                logs.append([key, bits, tested, parity, passed, changes, conflicts])
            layer.append([key, dict(front=choices)])
        # Only surviving repairs could add another physical library.
        return dict(proofs=logs, **library([layer]))

    return t.run(times, inputs, audit)

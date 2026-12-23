from ..thirtythree import transport as t
from ..thirtysix.common import get
from itertools import combinations


def systems(groups):
    logs = []
    menus = []
    for key, front in get("transport")["menus"]:
        choices = []
        from ..forty.common import get as control

        if key[1] == 170892:
            seeds = control("transport")["variants"][len(menus)]
            assert seeds[0] == front[0][-1]
        else:
            seeds = []
        for code in seeds:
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
                                return [0]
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
                                if solve(constraints) is not None:
                                    choices.append((keep, constraints))
                            return choices

                        verdict = [decode(*t) for t in fresh]
                        if any(not x or x[0] == "anchor" for x in verdict):
                            continue
                        if fresh == seeds[0] or any(fresh == c for c, _ in choices):
                            continue
                        changes.append([left, r, q, p])
                        choices.append((fresh, verdict))
                        passed += 1
            logs.append([key, bits, tested, parity, passed, changes])
        if key[1] == 170892:
            menus.append(choices)

    return menus, logs


def run(times, inputs):
    def audit(groups):
        menus, logs = systems(groups)
        ids = [(k, i) for k, row in enumerate(menus) for i in range(len(row))]
        triples = [z for z in combinations(ids, 4) if z[1][0] != z[2][0]]
        pairs = [[menus[k][i] for k, i in z] for z in triples]

        from functools import cache
        from collections import Counter

        @cache
        def cheapest(k, i, mask):
            code, checks = menus[k][i]
            witness = []
            for opts in checks:
                if opts == [0]:
                    witness.append([(0, 0, 0)])
                    continue
                choices = []
                for keep, eq in opts:
                    z = mask
                    while True:
                        if all((z & a).bit_count() % 2 == b for a, b in eq):
                            choices.append((z.bit_count(), keep, z))
                        if not z:
                            break
                        z = (z - 1) & mask
                if not choices:
                    return
                witness.append(sorted(choices))
            return witness

        out = {}
        hist = Counter()
        raw = []
        for addr, pair in enumerate(pairs):
            mask = t.reduce(t.or_, [a | b for code, _ in pair for _, a, b in code])
            hist[mask.bit_count()] += 1
            raw.append(mask)
        universe = 0
        for row in menus:
            for _, checks in row:
                for opts in checks:
                    if opts == [0]:
                        continue
                    for _, eq in opts:
                        for a, b in eq:
                            universe |= a
        expanded = 0
        for addr, base in enumerate(raw):
            if base.bit_count() > 10:
                continue
            bits = [
                1 << j
                for j in range(universe.bit_length())
                if universe & ~base & (1 << j)
            ]
            for extras in combinations(bits, 10 - base.bit_count()):
                expanded += 1
                mask = base | sum(extras)
                seq = [cheapest(k, i, mask) for k, i in triples[addr]]
                if not all(seq):
                    continue

                prices = []
                for rows in (seq[:2], seq[2:]):
                    U = [opts for q in rows for opts in q]
                    cost = sum(o[0][0] for o in U)
                    by = {}
                    for j, opts in enumerate(U):
                        for w, keep, z in opts:
                            if not z:
                                continue
                            value = [
                                cost + w - opts[0][0],
                                [
                                    ([keep, z] if j == h else list(row[0][1:]))
                                    for h, row in enumerate(U)
                                ],
                            ]
                            if z not in by or value < by[z]:
                                by[z] = value
                    prices.append(by)
                L, R = prices
                if not L.keys() & R.keys():
                    continue
                best = min(
                    [L[z][0] + R[z][0], z, L[z][1], R[z][1]]
                    for z in L.keys() & R.keys()
                )
                row = [best[0], triples[addr], best[1:]]
                if mask not in out or row < out[mask]:
                    out[mask] = row
        return dict(
            total=len(pairs),
            hist=sorted(hist.items()),
            expanded=expanded,
            supports=[[k, *v] for k, v in sorted(out.items())],
            variants=[[code for code, _ in row] for row in menus],
            proofs=logs,
        )

    return t.run(times, inputs, audit)

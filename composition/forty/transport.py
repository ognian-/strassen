from ..thirtythree import transport as t
from ..thirtyfour.transport import library
from ..thirtysix.common import get
from itertools import combinations


def run(times, inputs):
    def audit(groups):
        layer = []
        logs = []
        menus = []
        for key, front in get("transport")["menus"]:
            choices = []
            from .common import get as control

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
            else:
                layer.append([key, dict(front=front)])
        base = t.reduce(
            t.or_,
            [
                bit
                for key, bits, *_ in logs
                if bits in (logs[0][1], logs[5][1])
                for bit in bits
            ],
        )

        ids = [(k, i) for k, row in enumerate(menus) for i in range(len(row))]
        triples = [z for z in combinations(ids, 3) if z[0][0] != z[2][0]]
        pairs = [[menus[k][i] for k, i in z] for z in triples]

        def offer(pair, forbid, bound):
            from ..twentyfive.transport import solve

            mask = t.reduce(t.or_, [a | b for code, _ in pair for _, a, b in code])
            if mask & forbid:
                return None
            checks = [v for _, vs in pair for v in vs]
            searched = set()
            best = None

            def scan(active):
                nonlocal best
                if active in searched or active.bit_count() >= min(
                    bound, best[0] if best else bound
                ):
                    return
                searched.add(active)
                witness = []
                failed = []
                for opts in checks:
                    if opts == [0]:
                        witness.append([0, 0])
                        continue
                    forced = 0
                    for keep, equations in opts:
                        # Keep full rows through elimination. A contradiction
                        # on available bits requires buying at least one of
                        # the nonzero omitted coordinates of this XOR.
                        piv = {}
                        for x, y in equations:
                            while x & active:
                                k = (x & active).bit_length()
                                if k not in piv:
                                    piv[k] = x, y
                                    break
                                u, v = piv[k]
                                x ^= u
                                y ^= v
                            if not x & active and y:
                                forced |= x & ~forbid
                                break
                        else:
                            z = solve([(a & active, b) for a, b in equations])[0]
                            assert all(
                                (z & a).bit_count() % 2 == b for a, b in equations
                            )
                            witness.append([keep, z])
                            break
                    else:
                        failed.append(forced)
                if not failed:
                    best = [active.bit_count(), active, witness]
                    return
                cut = min(failed, key=int.bit_count)
                while cut:
                    bit = cut & -cut
                    scan(active | bit)
                    cut -= bit

            scan(mask)
            return best

        out = []
        for forbid in [0, *[1 << i for i in range(base.bit_length()) if base >> i & 1]]:
            best = None
            for i, pair in enumerate(pairs):
                candidate = offer(pair, forbid, best[0] if best else 100)
                if candidate:
                    best = candidate + [i]
            if best:
                size, mask, seq, addr = best
                it = iter(seq)
                total = 0
                for (k, _), (code, _) in zip(triples[addr], pairs[addr], strict=True):
                    key = logs[5 * k][0]
                    for m, a, b in code:
                        keep, z = next(it)
                        assert keep in (0, a, b, a ^ b)
                        total |= a | b | z
                        for i, (_, (_, _, check)) in enumerate(groups[tuple(key)]):
                            if m >> i & 1:
                                check([keep, z] if keep else [a, b])
                assert total == mask and not mask & forbid and mask.bit_count() == size
            out.append([forbid, best])
        return dict(
            triples=len(triples),
            chosen=[triples[x[-1]] if x else None for _, x in out],
            proofs=logs,
            variants=[[code for code, _ in row] for row in menus],
            omissions=out,
            others=library([layer])["joint"],
        )

    return t.run(times, inputs, audit)

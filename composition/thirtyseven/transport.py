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
                            legal = True
                            for u, a, b in fresh:
                                opts = []
                                fails = []
                                from itertools import permutations

                                for pair in permutations((a, b, a ^ b), 2):
                                    try:
                                        for i, (_, (_, _, check)) in enumerate(g):
                                            if u >> i & 1:
                                                check(list(pair))
                                    except (AssertionError, ArithmeticError):
                                        fails.append([i, pair])
                                    else:
                                        opts.append(pair)
                                if not opts:
                                    conflicts.append([left, r, q, p, u, fails])
                                    legal = False
                                    break
                            if not legal:
                                continue
                            choices.append([n, c, h, fresh])
                            passed += 1
                            changes.append([left, r, q, p])
                logs.append([key, bits, tested, parity, passed, changes, conflicts])
            layer.append([key, dict(front=choices)])
        return dict(proofs=logs, **library([layer]))

    return t.run(times, inputs, audit)

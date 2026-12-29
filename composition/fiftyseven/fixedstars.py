"""Exact signed comparison panels for a whole support or one installed in advance."""

from functools import cache
from itertools import product
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._ratios import bits, demands, menu, words
from .closing import compile_solver


def three(Q, sets):
    n = len(sets)
    useful = [
        sum(1 << i for i, t in enumerate(sets) if t >> j & 1) for j in range(len(Q))
    ]

    @cache
    def cover(mask):
        if not mask:
            return 0, ()
        i = (mask & -mask).bit_length() - 1
        return min(
            (v + Q[j][3], (j, *rest))
            for j in bits(sets[i])
            for v, rest in (cover(mask & ~useful[j]),)
        )

    z = cover((1 << n) - 1)
    return z, cover.cache_info().currsize


def format_board(p, Q, D):
    # The six local sets occupy the low bits of consecutive bytes.
    width = p - 3
    rows = [f"{width} {len(D)}"]
    for i in range(width):
        rows.append(f"{Q[i][-1]} {pow(i + 2, -1, p) - 2}")
    for x in D:
        rows.append(
            str(
                sum(
                    (x >> (j * width) & ((1 << width) - 1)) << (8 * j) for j in range(6)
                )
            )
        )
    return "\n".join(rows) + "\n"


def valid(p, d, Q, J, installed, may_skip=None):
    from itertools import combinations

    fee = sum(Q[j][3] for j in J)
    counts = []
    # Reconstruct the grouped answers on each port set, from raw ratios.
    for k in range(2 if installed else d, d + 1):
        for S in combinations(range(d), k):
            if k == d - 1 and may_skip is not None and may_skip not in S:
                continue
            answers = {}
            n = yes = 0
            pairs = list(combinations(S, 2))
            for tail in product(range(1, p), repeat=k - 1):
                V = dict(zip(S, (1, *tail), strict=True))
                equal = tuple((V[a] == V[b], V[a] + V[b] == p) for a, b in pairs)
                code = tuple(
                    V[b] == V[a] * x % p
                    for j in J
                    for a, b, x, _ in (Q[j],)
                    if a in S and b in S
                )
                goal = not sum(V.values()) % p
                assert answers.setdefault((equal, code), goal) == goal
                n += 1
                yes += goal
            counts.append([S, n, yes, len(answers)])
    return fee, counts


def solve(p, d, installed, binary):
    Q, _, D, n = demands(p, d, installed)
    if d == 3:
        (price, answer), work = three(Q, D)
        checks = [work]
        trace = []
    else:
        raw = check_output([binary, "39"], text=True, input=format_board(p, Q, D))
        final = raw.splitlines()[-1].split()
        assert final[0] == "end"
        price, mask, *checks = map(int, final[1:])
        assert mask
        answer = [(p - 3) * (i // 8) + (i % 8) for i in bits(mask)]
        trace = [
            list(map(int, l.split()[1:]))
            for l in raw.splitlines()
            if l.startswith(("upper", "star"))
        ]
    fee, coverage = valid(p, d, Q, answer, installed)
    assert price == fee
    return {
        "vertex": p,
        "degree": d,
        "installed": installed,
        "constraints": [n, len(D)],
        "cycles": price,
        "probes": [Q[i] for i in sorted(answer)],
        "coverage": coverage,
        "work": checks,
        "progress": trace,
    }


def run(times, inputs):
    results = []
    with TemporaryDirectory() as h:
        solver = compile_solver(h, "_stars")
        for p in (5, 7, 11):
            for d, earlier in ((3, False), (4, False), (4, True)):
                results.append(solve(p, d, earlier, solver))
    for p in (2, 3):
        for d in (3, 4):
            assert all(
                len({x[-1] for x in K}) == 1
                for K in words(p, d, menu(p, d), range(d)).values()
            )
    return results

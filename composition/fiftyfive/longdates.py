"""Complete the peak bill calculation for swaps and longer replacements."""

from collections import Counter
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfour._borrow import Routes
from ..fiftyfour._dates import read
from ..fiftyfour.loan import rescue
from ..fiftythree.owners import sources
from ..fortyseven.common import get, past
from .peakdates import replay

REQUIRES = ("peakdates",)


def instances(B, z, g):
    digits = sorted(B.unused)
    for i, j, D, path, p, c in past(54, "swaptime")[g]["swaps"]:
        if len(path) <= 4:
            continue
        Q = B.P[:]
        Q[i], Q[j] = B.P[j], B.P[i]
        b, free, _ = read(Q, B.H, B.initial)
        assert replay(B, path)[0] == p
        orders = [[0, -1, 0]]
        if c:
            assert D < len(path) and c[0] >= len(path)
            orders = [[len(path), -1, 0]]
            for cost, holes in c[1]:
                for H in holes:
                    orders.append([0, (len(path) - cost) // 2, len(H), *H])
        yield [i, j, j, i, len(path), b, p], 1, free, orders, path, (-2, -1)
    for i, j, u, v, m, b, free, h, p in z["long"]:
        pair = (u if u < 0 else digits[u], v if v < 0 else digits[v])
        yield (
            [i, j, j if u == -2 else u + 83, i if v == -1 else v + 83, h, b, p],
            m,
            free,
            [[0, -1, 0]],
            None,
            pair,
        )


def inspect(B, pair, params, moves):
    i, j, _a, _b, D, _lo, _hi = params
    x, y = B.final(i, j, pair)
    spare = [t for t in (x, y) if t not in B.P]
    keys = sorted(B.unused)
    P = B.P[:]
    path = []
    for h, v in zip(moves[::2], moves[1::2], strict=True):
        if v < 83:
            q = B.P[v]
        elif v >= 83 + len(keys):
            q = spare[v - 83 - len(keys)]
        else:
            q = next(t for t in B.unused[keys[v - 83]] if t not in P and t not in spare)
        path.append([h, q])
        P[h] = q
    assert (P[i], P[j]) == (x, y) and len(path) == D
    P[i], P[j] = B.P[i], B.P[j]
    assert P == B.P
    return path


def payload(B, rows):
    data = [str(83 + len(B.unused))]
    for n, y in [(1, B.H[x]) for x in B.P] + [
        (len(B.unused[q]), q) for q in sorted(B.unused)
    ]:
        data.append(
            " ".join(
                map(str, [n, y.bit_count(), *[j for j in range(224) if y >> j & 1]])
            )
        )
    data.append(str(sum(len(v[3]) for v in rows)))
    for t, (r, _, _, orders, *_) in enumerate(rows):
        for req in orders:
            data.append(" ".join(map(str, [t, *r, *req])))
    return "\n".join(data) + "\n"


def summarize(B, z, g, rows, answers):
    fees, short, owner, delta = Counter(), Counter(), Counter(), Counter()
    for (k, d, b, p, v), m in z["price"]:
        fees[k, d, b, p] += m
        if v and v < p:
            short[k, d, p, v] += m
    for (k, d, b, p, v), m in z["free"]:
        owner[k, d, b, p] += m
    samples = {}
    costs = []
    visits = 0
    for t, (r, m, free, orders, old, e) in enumerate(rows):
        i, j, a, b, d, lo, hi = r
        kind = (a < 83) + (b < 83)
        best = hi
        path = None
        for req in orders:
            q, h, p, n, *moves = next(answers)
            assert (q, h) == (g, t) and lo <= p <= hi
            visits += n
            if p < hi:
                w = inspect(B, e, r, moves)
                assert replay(B, w)[0] == p
                if p < best:
                    best, path = p, w
            else:
                assert not moves
        costs.append(chr(65 + best - 95))
        fees[kind, d, lo, best] += m
        delta[kind, d, hi - best] += m
        if free:
            owner[kind, d, lo, best] += m
        key = (kind, d, lo, best)
        if key not in samples:
            if path is None:
                path = old or rescue(B, i, j, e, Counter())
            peak, trace = replay(B, path)
            assert peak == best and len(trace) == d
            samples[key] = [i, j, trace]
    counts = Counter()
    for (k, d, b, p), m in fees.items():
        counts[k, d] += m
    assert sorted([[list(key), v] for key, v in counts.items()]) == z["all"]
    return {
        "visits": visits,
        "fees": sorted(fees.items()),
        "saved": sorted(delta.items()),
        "owner": sorted(owner.items()),
        "examples": sorted(samples.items()),
        "extra": sorted(short.items()),
        "codes": "".join(costs),
    }


def native(blocks):
    with TemporaryDirectory() as d:
        path = Path(d) / "owners"
        check_call(
            [
                "g++",
                "-O2",
                "-march=native",
                "-std=c++20",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ]
        )
        out = check_output(
            [path], text=True, input=str(len(blocks)) + "\n" + "".join(blocks)
        )
    return iter([list(map(int, t.split())) for t in out.splitlines()])


def run(times, inputs):
    z = get("peakdates", inputs)
    P, L = sources()
    B = [Routes(P, F) for F in L]
    data = [list(instances(b, z[g], g)) for g, b in enumerate(B)]
    answers = native([payload(b, v) for b, v in zip(B, data, strict=True)])
    result = [summarize(b, z[g], g, data[g], answers) for g, b in enumerate(B)]
    assert next(answers, None) is None
    return result

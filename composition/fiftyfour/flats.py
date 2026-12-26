"""Classify every 16-product decomposition adding only three column dimensions."""

from collections import Counter
from io import StringIO
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree.lift import normal, span, src
from ._rankblocks import blocks, flats
from .common import old, past


def make():
    L = old("lift")
    target = L["target"]
    v = L["deleted"]
    goal = target[v.bit_length() - 1]
    pool = {}
    for tag, _, t, _ in past(52, "split")["types"]:
        pool.setdefault(tag, t)
    log = StringIO()
    num = 0
    sizes = Counter()
    for tag, t in sorted(pool.items()):
        for C, X in flats(t, goal, v):
            Q = list(blocks(C, X))
            print(tag, len(C), len(Q), *X, *sorted(C), file=log)
            num += 1
            shape = []
            for options in Q:
                size = len(options[0])
                print(size, len(options), file=log)
                assert all(len(q) == size for q in options)
                for q in options:
                    print(*(x for term in q for x in term), file=log)
                if size > 1:
                    shape.append((size, len(options)))
            sizes[tuple(sorted(shape))] += 1
    text = " ".join(
        map(str, [num, *(u >> (9 * j) & 511 for u in target for j in range(9))])
    )
    return text + "\n" + log.getvalue(), sorted(sizes.items())


def run(times, inputs):
    log, sizes = make()
    with TemporaryDirectory() as d:
        src = Path(__file__).with_suffix(".cpp")
        cmd = Path(d) / "flats"
        check_output(["g++", "-std=c++20", "-O3", str(src), "-o", str(cmd)])
        text = check_output([str(cmd)], input=log, text=True)
    return decode(text, sizes)


def decode(text, sizes):
    from collections import defaultdict

    from .release import decode_witnesses

    D = defaultdict(list)
    for line in text.splitlines():
        D[line[0]].append(list(map(int, line[1:].split())))
    [(count, distinct, _forms)] = D["D"]
    assert distinct == count == 877632
    assert sum(r[2] for r in D["L"]) == sum(r[1] for r in D["B"]) == count
    assert D["B"][:2] == [[0, 242172], [1, 282888]]
    assert all(mask.bit_count() == 1 for _, mask, _ in D["M"])
    hist = [Counter() for _ in range(7)]
    missed = [[0] * 9 for _ in hist]
    for tag, n, *m in D["H"]:
        assert len(m) == 9 and sum(m) == 255
        hist[tag][n] += 1
        for j, k in enumerate(m):
            missed[tag][j] += k
    assert len(D["H"]) == 4557
    words = decode_witnesses(D, 34, 27, 27)
    original = {
        g: span(src.outer(y, z) for _, y, z in t)
        for g, _, t, _ in past(52, "split")["types"]
    }
    prices = {}
    for tag, d, n, *summary in D["L"]:
        for k, w in enumerate(summary[6:]):
            t, price, exact = words[w]
            assert price[k] == summary[k] and (k != 2 or exact)
            outside = [normal(original[tag], src.outer(y, z)) for _, y, z in t]
            assert len(span(outside)) == 3 and sum(bool(x) for x in outside) == d + 3
        U = prices.setdefault(d, [999] * 3)
        for k, x in enumerate(summary[:3]):
            U[k] = min(U[k], x)
    # The original 15-product witness really does pass outside these
    # three-dimensional extensions, despite its rank-three common image.
    _, _, T = next(t for t in past(44, "lift") if t[:2] == [19, 0])[-1]
    assert src.tensor(T) == old("lift")["target"]
    M = [src.outer(y, z) for _, y, z in T]
    costs = [len(span(normal(A, m) for m in M)) for A in original.values()]
    L, R, *_ = old("lift")["quotient"]
    rank = len(span(src.outer(normal(span(L), y), normal(span(R), z)) for _, y, z in T))
    assert rank == 3 and min(costs) >= 4
    return {
        "size": D["D"][0],
        "groups": D["L"],
        "counts": D["B"],
        "multiplicity": D["M"],
        "prices": sorted(prices.items()),
        "control": [rank, costs],
        "shapes": sizes,
        "flat_sizes": [sorted(h.items()) for h in hist],
        "missed": missed,
        "supports": D["W"],
        "programs": D["A"],
    }

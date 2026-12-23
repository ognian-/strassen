"""Separate deletion witnesses and replay their bound with one more row."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyfive.variations import run as search
from .common import old as get


def prove(ids, cuts, cost, valid, witness):
    old = get("variations")
    n = len(old["ids"])
    assert ids[:n] == old["ids"]
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                Path(__file__).parents[1] / "fortysix/price.cpp",
                "-o",
                path,
            ]
        )

        def test(size, ban):
            assert all(not valid(tuple(b)) for b in ban)
            a = [
                size,
                len(cuts),
                len(ban),
                *[cost[i] for i in ids[:size]],
                *[x & ((1 << size) - 1) for x in cuts],
                *[sum(1 << ids.index(i) for i in b) for b in ban],
            ]
            p, nodes, m = map(
                int,
                check_output([path], text=True, input=" ".join(map(str, a))).split(),
            )
            bank = [i for j, i in enumerate(ids) if m >> j & 1]
            return [p, nodes, bank]

        B = old["kept"][:]
        trials = []
        for size in range(n + 1, len(ids) + 1):
            while True:
                price, nodes, bank = test(size, B)
                if price < 0:
                    trials.append([size, price, nodes, [], None])
                    break
                fail = witness(bank)
                if fail is None:
                    trials.append([size, price, nodes, bank, None])
                    return dict(ids=ids[:size], cuts=B, trials=trials, found=True)
                b = sorted(set(bank) - set(fail))
                for i in b[:]:
                    if not valid(tuple(j for j in b if j != i)):
                        b.remove(i)
                assert b not in B
                B.append(b)
                trials.append([size, price, nodes, bank, b])
        return dict(ids=ids, cuts=B, trials=trials, found=False)


def run(times, inputs):
    return search(times, inputs, level=-1, audit=prove, first_rows=46)

"""Separate deletion witnesses and replay their bound with one more row."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyfive.variations import run as search
from .common import get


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

        B = old["banned"][:]
        log = []
        assert test(n, B)[0] == -1
        for b in B[:]:
            q = [x for x in B if x != b]
            result = test(n, q)
            log.append(
                [
                    b,
                    result,
                    [
                        i
                        for i, h in enumerate(old["banned"])
                        if set(h) <= set(result[2])
                    ],
                ]
            )
            if result[0] == -1:
                B = q
        mandatory = []
        for b in B:
            result = test(n, [x for x in old["banned"] if x != b])
            mandatory.append([b, result])
        trials = []
        C = B[:]
        for _ in range(60):
            a = test(n + 1, C)
            failed = witness(a[2])
            trials.append([*a, failed])
            if not failed:
                break
            b = sorted(set(a[2]) - set(failed))
            for i in b[:]:
                if not valid(tuple(j for j in b if j != i)):
                    b.remove(i)
            C.append(b)
        return dict(
            ids=ids[: n + 1],
            log=log,
            mandatory=mandatory,
            kept=B,
            extra=C[len(B) :],
            trials=trials,
        )


def run(times, inputs):
    return search(times, inputs, level=3, audit=prove)

"""Reprice all deadlines on newly optimized trees."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentynine.signed import Counter, m
from .common import earlier as old


def replay(game, depth, fee, seq, slots):
    it = iter(seq)
    states, bit, _ = game[0]

    def visit(s, p, d, r, used, warm):
        a = next(it)
        if a == -2:
            assert p == 2 and any(s & ~g == 0 for g in game[3][2] + game[2][2])
            return max(visit(s, h, d, r, used, warm) for h in range(2))
        if a == 0:
            assert p < 2 and any(s & ~g == 0 for g in game[p][2])
            return 0
        x, next_warm = divmod(a, 3)
        need = int(bool(x & bit)) + 2 * int(slots == 2 and bool(x & (bit >> 1)))
        assert (not next_warm or next_warm & (need | warm)) and (not need or next_warm)
        reset = bool(used & x)
        assert r >= reset and d
        bill = x.bit_count() + bool(next_warm) + fee * (need & ~warm).bit_count()
        groups = Counter()
        for i, t in enumerate(states):
            if s >> i & 1:
                groups[(x & t).bit_count()] |= 1 << i
        assert len(groups) >= 2
        return bill + max(
            visit(groups[y], p, d - 1, r - reset, x if reset else x | used, next_warm)
            for y in sorted(groups)
        )

    cost = visit((1 << len(states)) - 1, 2, depth, 2, 0, 1)
    assert next(it, None) is None
    return cost


def run(times, inputs):
    refs, games = m.prepare()
    data = old("signed")["reports"]
    tasks = [
        (i, game, slots, r)
        for i, (game, v) in enumerate(zip(games, data, strict=True))
        for r in v["best"]
        for slots in (1, 2)
    ]
    txt = [str(len(tasks))]
    for i, game, slots, r in tasks:
        d, *prices = r
        txt.extend(m.encode([game]).splitlines()[1:])
        txt.append(" ".join(map(str, [d, slots, *[r[0] for r in prices]])))
    with TemporaryDirectory() as d:
        path = Path(d)
        header = (
            Path(m.prior.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("int main()")[0]
        )
        (path / "base_marks.hpp").write_text(header)
        exe = path / "marks"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-I",
                d,
                Path(__file__).with_name("retention.cpp"),
                "-o",
                exe,
            ]
        )
        rows = iter(check_output([exe], text=True, input="\n".join(txt)).splitlines())
    out = []
    for i, game, slots, r in tasks:
        d, *prices = r
        records = []
        for fee, p in enumerate(prices):
            z, n, *words = map(int, next(rows).split())
            assert (
                n == len(words)
                and replay(game, d, fee, words, slots) == z
                and (slots == 2 or z <= p[0])
            )
            records.append([p[0], z, words])
        out.append([i, d, slots, records])
    return out

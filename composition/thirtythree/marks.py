"""Reprice all deadlines on newly optimized trees."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentynine.signed import Counter, m


def replay(game, depth, fee, seq, slots, rent=None, paid=False, resets=2):
    it = iter(seq)
    states, bit, _ = game[0]

    prefetch = 0

    def visit(s, p, d, r, used, warm, cert=0):
        nonlocal prefetch
        a = next(it)
        if a == -2:
            assert p == 2 and any(s & ~g == 0 for g in game[3][2] + game[2][2])
            return max(visit(s, h, d, r, used, warm, cert) for h in range(2))
        if a == 0:
            assert p < 2 and any(s & ~g == 0 for g in game[p][2])
            return 0
        x, next_warm = divmod(a, 3 if rent is None else 4)
        need = int(bool(x & bit)) + 2 * int(slots == 2 and bool(x & (bit >> 1)))
        assert (not next_warm & ~(need | warm)) and (not need or next_warm)
        reset = bool(used & x)
        assert r >= reset and d
        assert next_warm != 3 or rent >= 0
        bill = (
            x.bit_count()
            + bool(next_warm)
            + fee * ((need & ~warm).bit_count() if rent is None else bool(need & ~warm))
            + (rent if next_warm == 3 else 0)
        )
        if rent is not None:
            if paid and reset:
                bill += ((need | next_warm) & warm & ~cert).bit_count()
            bill += ((fee + 1) // 2) * ((need & ~warm) == 3)
            if (
                x & (bit >> 1)
                and len({t & (bit >> 1) for i, t in enumerate(states) if s >> i & 1})
                == 1
            ):
                prefetch += 1
        groups = Counter()
        for i, t in enumerate(states):
            if s >> i & 1:
                groups[(x & t).bit_count()] |= 1 << i
        assert len(groups) >= 2
        return bill + max(
            visit(
                groups[y],
                p,
                d - 1,
                r - reset,
                x if reset else x | used,
                next_warm,
                renew(cert, warm, next_warm, reset, paid),
            )
            for y in sorted(groups)
        )

    cost = visit((1 << len(states)) - 1, 2, depth, resets, 0, 1)
    assert next(it, None) is None
    return cost if rent is None else (cost, prefetch)


def run(times, inputs, paid=False):
    refs, games = m.prepare()
    from ..thirtytwo.common import prev

    table = prev("marks")
    work = []
    for a, b in zip(table[::2], table[1::2], strict=True):
        i, d, _, pp = a
        assert b[:3] == [i, d, 2]
        for fee, ((_, u, w), (_, v, z)) in enumerate(zip(pp, b[-1], strict=True)):
            assert (
                replay(games[i], d, fee, w, 1)
                == u
                <= v
                == replay(games[i], d, fee, z, 2)
            )
            if u != v:
                work.append((i, d, fee, u, v))
    assert len(work) == 92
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
                *(["-DPAID_TAGS"] if paid else []),
                *(["-DEXTEND_TAGS"] if paid == 2 else []),
                Path(__file__).with_name("retention.cpp"),
                "-o",
                exe,
            ]
        )
        from concurrent.futures import ThreadPoolExecutor

        if paid == 2:
            from ..thirtysix.common import get as control

            refs = {
                (i, d, f): [t[0] - 1 for t in S]
                for i, d, f, _, _, S in control("marks")
            }

        def solve(task):
            i, d, f, u, v = task
            txt = ["1", *m.encode([games[i]]).splitlines()[1:], f"{d} {f} {v}"]
            if paid == 2:
                txt.extend(map(str, refs[i, d, f]))
            steps = []
            for rent, line in enumerate(
                check_output([exe], text=True, input="\n".join(txt)).splitlines(), -1
            ):
                z, n, *words = map(int, line.split())
                if paid == 2 and z == -1:
                    steps.append([refs[i, d, f][rent + 1] + 1, None, None])
                    continue
                val, nc = replay(games[i], d, f, words, 2, rent, paid)
                assert val == z and len(words) == n
                steps.append([val, nc, words])
            return [*task, steps]

        with ThreadPoolExecutor(6 if paid == 2 else 2) as pool:
            return list(pool.map(solve, work))


def renew(cert, warm, keep, reset, paid):
    if paid == 3:
        if not reset:
            return cert & (keep | (keep << 2))
        fresh = warm & ~cert & keep
        return fresh | (fresh << 2) | ((cert >> 2) & keep)
    return ((warm & ~cert if reset else cert) & keep) if paid == 2 else 0

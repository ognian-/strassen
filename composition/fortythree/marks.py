"""Minimize total renewals under the two lifetime and path limits."""

from ..thirtythree import marks as m
from ..thirtyseven.common import get
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output


from ..fortyone.common import get as control
from concurrent.futures import ThreadPoolExecutor


def solve(job, extra=1):
    skip, lifetime, games, known, *timing = job
    h, r = 4, 3
    rows = []
    with TemporaryDirectory() as d:
        path = Path(d)
        (path / "base_marks.hpp").write_text(
            Path(m.m.prior.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("int main()")[0]
        )
        txt = (
            Path(m.__file__)
            .with_name("retention.cpp")
            .read_text()
            .replace("constexpr int residual = 2;", "constexpr int residual = 1;")
        )
        txt = (
            txt.replace("int cert = 0)", f"int cert=0, int due={skip})")
            .replace("cap, trace, cert)", "cap, trace, cert,due)")
            .replace("(cert << 24)", "(due << 28) | (cert << 24)")
            .replace(
                "if (!(a.mask & (p.digit >> 1)))",
                "if (due==d && !(a.mask & (p.digit >> 1)))",
            )
            .replace("if (cap < a.n + 1)", "if (cap < a.n)")
            .replace(
                "                       )\n                      .price;",
                ", max(0,due-int(bool(mask & (p.digit>>1)))) )\n                      .price;",
            )
        )
        assert "max(0,due" in txt
        # For a fixed path budget minimize the sum of charged renewals
        # over all reachable answer nodes. Cap enters the cache key.
        for a, b in [
            ("Plan, Hash> memo;", "Plan, Hash> memo[64];"),
            ("memo.find(key)", "memo[cap].find(key)"),
            ("memo.end()", "memo[cap].end()"),
            ("memo.emplace(", "memo[cap].emplace("),
            ("t.memo.clear();", "for(auto &h:t.memo)h.clear();"),
            ("return {max(a, b), -2}", "return {min(999,a+b), -2}"),
            (
                "int cost = price;",
                "int cost = bool(mask & used) ? __builtin_popcount((need | next) & warm & ~cert) : 0;",
            ),
            ("cost >= best.price || cost > cap", "cost >= best.price || price > cap"),
            ("min(cap, best.price - 1)", "cap"),
            ("cost = max(cost, v + price);", "cost += v;"),
            ("assert(best.price <= cap);", "assert(best.price < 999);"),
            ("a.n > cap || a.n >= best.price", "a.n > cap"),
            ("if (best.price <= cap)", "if (best.price < 999)"),
            ("if (r.price > bound)", "if (r.price >= 999)"),
            ("true, r.price, &w", "true, bound, &w"),
        ]:
            assert a in txt, a
            txt = txt.replace(a, b)
        if timing:
            (delay,) = timing
            rule = (
                "(d>=3 && (a.mask & used))" if delay else "(d==3 && !(a.mask & used))"
            )
            txt = txt.replace(
                "if ((a.mask & ~live", "if (" + rule + " || (a.mask & ~live"
            )
        (path / "run.cpp").write_text(txt)
        exe = path / "marks"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-I",
                d,
                "-DPAID_TAGS",
                "-DEXTEND_TAGS",
                "-DLONG_GAME",
                *(["-DTWO_RESETS"] if lifetime == 2 else []),
                "-DRESIDUAL_BOUND",
                *(["-DREQUIRE_PREFETCH"] if h == 4 else []),
                path / "run.cpp",
                "-o",
                exe,
            ]
        )
        for i, _, f, _, v, _ in get("marks"):
            if i != 14 or f not in range(1, 5) or (timing and f != 1):
                continue

            bounds = [
                min(
                    z
                    for t, span, h_, r_, f_, b, z, w in known
                    if (15 - t).bit_count() == skip
                    and span == lifetime
                    and b == rent
                    and f_ == f
                )
                for rent in [-1, 0]
            ]
            text = [
                "1",
                *m.m.encode([games[i]]).splitlines()[1:],
                f"{r} {h} {f} {v} {bounds[0]} {bounds[1]}",
            ]
            # Allow one more unit on the path and compare renewals.
            text[-1] = f"{r} {h} {f} {v} {bounds[0] + extra} {bounds[1] + extra}"
            bounds = [x + extra for x in bounds]
            for rent, line in enumerate(
                check_output([exe], text=True, input="\n".join(text)).splitlines(),
                -1,
            ):
                z, n, *w = map(int, line.split())
                if timing:
                    peak = (
                        m.replay(games[i], h, f, w, 2, rent, lifetime + 1, r)[0]
                        if z >= 0
                        else None
                    )
                    assert peak is None or peak <= bounds[rent + 1]
                    rows.append(
                        [
                            skip,
                            delay,
                            rent,
                            bounds[rent + 1],
                            [z, peak, w] if z >= 0 else None,
                        ]
                    )
                    continue
                assert z >= 0
                if z != -1:
                    assert (
                        len(w) == n
                        and m.replay(games[i], h, f, w, 2, rent, lifetime + 1, r)[0]
                        <= bounds[rent + 1]
                    )
                rows.append([skip, lifetime, h, r, f, rent, bounds[rent + 1], z, w])
    return rows


def run(times, inputs):
    _, games = m.m.prepare()
    base = control("marks")
    jobs = [(k, span, games, base["rows"]) for k in (1, 2, 3) for span in (1, 2)]
    with ThreadPoolExecutor(2) as pool:
        return [row for part in pool.map(solve, jobs) for row in part]

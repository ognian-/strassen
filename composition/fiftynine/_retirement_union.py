"""Lift the exact grouped release DP to all subsets of the eleven terminal classes."""

import shutil
import subprocess
import tempfile
from pathlib import Path

from ..fortyseven.common import past


def source():
    previous = Path(__file__).parents[1] / "fiftysix/_partial.cpp"
    src = previous.read_text()
    helper = Path(__file__).with_name("_retirement.cpp").read_text()
    src = src.replace("V inf{", helper + "\nV inf{")
    for x in "MN":
        for op, how in (("&", "true"), ("|", "false")):
            term = f"(a.{x} {op} b.{x})"
            assert src.count(term) == 1
            src = src.replace(term, f"combine(a.{x},b.{x},{how})")
    assert src.count("1 << g.end()") == 4
    src = src.replace("1 << g.end()", "terminal(g.end())")
    src = src.replace(
        "best = low(best, pay(cont, hit, mark));",
        """if(t==0 && !repair) dump(pay(cont,hit,mark), l.id(h));
      best = low(best, pay(cont, hit, mark));""",
    )
    i = src.index("    for (guard = 1;")
    j = src.index("  }\n};", i)
    return (
        src[:i]
        + """    guard=0;
    for(int k: {2,3}){
      V v = choose(0, {k}, {}, 0, false,0);
      dump(v,-k);
      cout<<flush;
    }
"""
        + src[j:]
    )


def decode(z):
    seat, m, n, *w = map(int, z.split())
    assert len(w) == 64
    a, b = [sum(x << (64 * j) for j, x in enumerate(r)) for r in (w[:32], w[32:])]
    return seat, [(m, a), (n, b)]


def assess(rows, base, law):
    costs = (144, 640)
    out = []
    for i, (v, y) in enumerate(base):
        assert v == law[i]
        single = [h for h in range(11) if (y >> (1 << h)) & 1]
        assert single == law[3 + i]
        H = []
        for j in range(2048):
            if y >> j & 1 and not any(u & j == u for u in H):
                H.append(j)
        wins = [(seat, z[i][1]) for seat, z in rows if z[i][0] == v]
        assert wins
        all_hit = (1 << 2048) - 1
        for _, u in wins:
            all_hit &= u
        assert all_hit == y
        free = sum(1 << t for t in range(11) if t not in single)
        hidden = 0
        for h in costs:
            if not (y >> h & 1):
                hidden |= h
        whole = [s for s, u in wins if u == y]
        pair = [s for s, u in wins if all((u ^ y) >> h & 1 == 0 for h in costs)]
        # A dearer seat can tie on two costly sets only. Then every
        # minimizing seat is already suitable for this simultaneous test.
        out.append(
            {
                "price": v,
                "minimal": H,
                "count": y.bit_count(),
                "public": [y >> h & 1 for h in costs],
                "seat_pair": pair,
                "seat_full": whole,
                "blind_pair": y >> hidden & 1,
                "blind_full": y >> free & 1,
                "seats": [
                    [s, u.bit_count(), [u >> h & 1 for h in costs]] for s, u in wins
                ],
            }
        )
    return out


def run():
    data = past(56, "armrepair")["cases"]
    tasks = "".join(" ".join(map(str, r["case"])) + "\n" for r in data)
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "game"
        subprocess.run(
            [
                shutil.which("clang++") or "g++",
                "-std=c++20",
                "-O2",
                "-x",
                "c++",
                "-",
                "-o",
                path,
            ],
            input=source(),
            text=True,
            check=True,
        )
        lines = iter(
            subprocess.check_output([path], input=tasks, text=True).splitlines()
        )
    out = []
    for r in data:
        row = {"case": r["case"]}
        for k, kind in enumerate(("hidden", "told"), 2):
            seats = []
            while True:
                seat, z = decode(next(lines))
                if seat < 0:
                    assert seat == -k
                    break
                seats.append((seat, z))
            row[kind] = assess(seats, z, r[kind])
        out.append(row)
    assert next(lines, None) is None
    return out

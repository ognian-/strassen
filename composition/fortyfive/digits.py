"""Reserved and binary markers subject to two arbitrary deletions."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def run(times, inputs):
    from ..fortyfour.common import get

    words = get("digits")[0][0]
    assert set(words) == {z for z in range(64) if z.bit_count() == 3}
    out = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "digits"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                Path(__file__).with_name("marker.cpp"),
                "-o",
                exe,
            ]
        )
        for flags in [[], ["binary"]]:
            log = [
                list(map(int, t.split()))
                for t in check_output([exe, *flags], text=True).splitlines()
            ]
            if len(log[-1]) == 2:
                out.append([log, None])
                continue
            n, _, s, *schedule = log[-1]
            seen = set()
            for word in words:
                seq = [word >> j & 1 for j in schedule]
                seq[s:s] = [0, 1] if flags else [2]
                subs = {
                    tuple(x for i, x in enumerate(seq) if i not in p)
                    for p in combinations([i for i, x in enumerate(seq)], 2)
                }
                assert not seen & subs
                seen.update(subs)
            out.append([log, len(seen)])
    return out

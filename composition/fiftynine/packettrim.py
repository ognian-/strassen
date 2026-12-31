"""Can client withdrawals break the price even before changing the addresses?"""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftysix.inside import instance
from ..fortyseven.common import past


def run(times, inputs):
    src = Path(__file__).with_name("_packetfront.cpp")
    with TemporaryDirectory() as folder:
        prog = Path(folder) / "list"
        check_output(["g++", "-std=c++20", "-O3", "-DPACKET_TRIM", "-o", prog, src])
        axes, W = instance()
        C = Counter(
            {
                tuple(s): v
                for s, v in past(54, "maskreplay")["coefficients"]
                if len(s) == 3
            }
        )
        data = []
        for m, v, x, w in W:
            u = v - sum(C[q] for q in combinations(w, 3))
            data.append(f"{m} {x} {v} {u}\n")
        raw = check_output([prog], input="".join(data), text=True)
    names = sorted(x for A in axes for x in A)
    bins = defaultdict(list)
    for line in raw.splitlines():
        p, m, a, c, x, *e = map(int, line.split())
        bins[p, m, a, c].append([x, e])
    trials = []
    for key, R in sorted(bins.items()):
        triangle = []
        for i, j, k in combinations(range(len(R)), 3):
            x, y, z = (set(R[r][1]) for r in (i, j, k))
            if x & y and x & z and y & z and not x & y & z:
                triangle = [i, j, k]
                break
        trials.append([*key, triangle, R])
    return {"names": names, "residual": trials}

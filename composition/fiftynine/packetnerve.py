"""Hereditary certificates for optimal commitments before address disclosure."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftysix.inside import instance
from ..fortyseven.common import past


def families():
    src = Path(__file__).with_name("_packetfront.cpp")
    with TemporaryDirectory() as folder:
        prog = Path(folder) / "list"
        check_output(["g++", "-std=c++20", "-O3", "-DPACKET_NERVE", "-o", prog, src])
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
        p, a, m, c, *e = map(int, line.split())
        bins[p, a].append([m, c, e])
    assert len(bins) == 792
    return names, bins


def peel(R):
    words = [set(row[2]) for row in R]
    active = set(range(len(R)))
    # Eliminate a client together with a witness prefix shared by
    # every client that can agree with it.
    order = []
    while active:
        changed = False
        for i in sorted(active):
            common = words[i].copy()
            for j in active:
                if not words[i].isdisjoint(words[j]):
                    common &= words[j]
            if common:
                order.append((i, min(common)))
                active.remove(i)
                changed = True
        if not changed:
            break
    return order, sorted(active)


def run(times, inputs):
    names, bins = families()
    tables = []
    cores = []
    for (p, a), R in sorted(bins.items()):
        order, core = peel(R)
        assert len(order) + len(core) == len(R)
        # A core spoils this particular sufficient test, not necessarily
        # the equality of packing and covering numbers.
        tables.append([p, a, len(R), len(core), sum(len(e) for m, c, e in R)])
        if core:
            cores.append([p, a, [R[i] for i in core]])
    return {"names": names, "peeling": tables, "cores": cores}

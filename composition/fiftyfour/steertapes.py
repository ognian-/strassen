"""Physical steering address streams with all 144 schedules at every stride."""

import itertools
from collections import Counter

from ..fiftythree.reentry import Bursts
from ..fortyfive.steering import generate, past, replay, schedules
from ._steer import N, Reader
from .common import old


class Capture:
    def __init__(self):
        self.rows = []
        self.arms = 0

    def start(self, p, h):
        self.obs = Reader()
        self.rows.append([])
        self.writes = []
        self.prev = None

    def swap(self, i, a):
        self.writes.append(i + 1)

    def check(self, ref):
        addr = bytes(self.writes)
        V = bytes(v for v, _ in ref)
        if self.prev is not None:
            assert all(
                i in addr or old == v
                for i, (old, v) in enumerate(zip(self.prev, V, strict=True))
            )
        self.prev = V
        self.obs.serve(addr, V)
        self.rows[-1].append((addr, V))
        self.writes = []

    def __index__(self):
        # Only public purchases and history at the last completed check.
        self.arms += self.obs.built
        return 43 if self.obs.built else 1


def profile(plan, h):
    obj, _ = replay(plan, h)
    pending = Counter(map(abs, obj["outputs"]))
    R = []
    for g, (_, x, y) in reversed(list(enumerate(obj["ops"], 19))):
        pending.pop(g, None)
        pending.update([abs(x), abs(y)])
        R.append(len(pending))
    return bytes(reversed(R))


def sharp():
    result = []
    for (_, cut, p), src in zip(schedules(), past(32, "peak"), strict=True):
        h = src[-1][:]
        S = Reader()
        v = profile(p, h)
        for _ in range(2):
            warm = S.serve(b"", v)
        assert S.built and S.reserve == 41 and S.score == 7
        # The adversary sees a paid block. Choose a repeatable physical pair.
        j = next(
            i
            for i, (a, b) in enumerate(itertools.pairwise(h))
            if (a <= cut) == (b <= cut)
            and a not in map(abs, p["ops"][b - 19][1:])
            and b not in map(abs, p["ops"][a - 19][1:])
        )
        w = S.reserve
        for _ in range(w):
            a, b = h[j : j + 2]
            assert a not in map(abs, p["ops"][b - 19][1:])
            h[j], h[j + 1] = b, a
        z = profile(p, h)
        assert all(i == j + 1 or v[i] == z[i] for i in range(N))
        burst = S.serve([j + 1] * w, z)
        assert S.score == 48 and not S.live and S.reserve == 0
        assert S.serve([], z)[9] == 48
        result.append([j + 1, w, list(warm), list(burst), v[j + 1], z[j + 1]])
    return result


def pack(capture, program):
    index = {}
    events = []
    order = []
    for row in capture.rows:
        assert len(row) == 121
        seq = []
        for a, b in row:
            if (a, b) not in index:
                index[a, b] = len(index)
                events.append([list(a), b.hex()])
            seq.append(index[a, b])
        order.append(tuple(seq))
    assert len(order) == 144
    R = list(dict.fromkeys(order))
    return [
        program,
        capture.arms,
        events,
        [list(t) for t in R],
        [R.index(t) for t in order],
    ]


def run(times, inputs):
    result = []
    for f in [*(r[0] for r in old("reentry")), "burst"]:
        m = Capture()
        generate(47, m if f == "burst" else Bursts(f), m)
        result.append(pack(m, f))
    return {"series": result, "tight": sharp()}

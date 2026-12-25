"""Fresh steering schedules. Compare retaining a public and a paid private pair."""

from collections import Counter
from itertools import product

from ..fiftythree.reentry import Bursts
from ..fortyfive.steering import generate
from ._steer import N, Reader
from .common import old
from .steertapes import Capture


class Carry(Reader):
    def __init__(self, style, limit=48, initial=48):
        super().__init__(reserve=initial, limit=limit)
        self.style = style
        self.last = None
        self.empty = False
        self.renewed = False
        self.report = Counter()

    def move(self, w, V):
        cost = 0
        if not w and self.last is not None:
            self.reserve += N - 1
            self.score -= N - 1
            self.credit = 7
            self.built = False
            self.report["retrieved"] += 1
            if self.empty:
                self.renewed = True
                self.report["recharged"] += 1
            result = self.last
        else:
            if self.style.startswith("only"):
                self.built = False
                result = sorted(((v, -j) for j, v in enumerate(V)), reverse=True)[:2]
                self.report["scan"] += N
            else:
                log = self.serve(w, V)
                self.report["tracked"] += log[0]
                self.report["scan"] += log[1]
                self.report["work"] += log[2] + log[3] + log[4] * 15
                self.report["installed"] += log[4]
                if self.built and self.renewed:
                    self.report["resumed"] += 1
                    self.renewed = False
                result = self.response
            self.last = None
            if self.style.endswith("public"):
                self.last = result
            elif self.style.endswith("private") and self.reserve:
                self.last = result
                cost = 1
                self.reserve -= 1
                self.score += 1
        self.report["copied"] += cost
        self.report["visits"] += 1
        if self.last:
            self.report["retained"] += 1
        self.empty = not self.reserve and not self.live
        self.report["cold_empty"] += self.empty
        if self.empty:
            self.renewed = False
        self.peak = max(getattr(self, "peak", 0), self.score)
        assert self.score + self.reserve == self.start and self.reserve >= 0
        assert result == sorted(((v, -i) for i, v in enumerate(V)), reverse=True)[:2]

    def finish(self):
        cost = sum(
            self.report[k] for k in ("tracked", "scan", "work", "copied", "retrieved")
        )
        assert cost == self.score + N * self.report["visits"]
        return {**self.report, "bill": cost, "peak": self.peak, "balance": self.reserve}


class Challenge(Capture):
    def start(self, p, h):
        super().start(p, h)
        self.watch = Carry("public", 7)

    def check(self, ref):
        super().check(ref)
        self.watch.move(*self.rows[-1][-1])

    def __index__(self):
        self.arms += self.watch.built
        return 43 if self.watch.built else 1


def summarize(rows, mode, limit):
    T = Counter()
    values = []
    for row, n in rows.items():
        obs = Carry(mode, limit)
        for w, V in row:
            obs.move(w, V)
        H = obs.finish()
        values.append(
            [
                n,
                H["bill"],
                H["peak"],
                H.get("recharged", 0),
                H.get("resumed", 0),
            ]
        )
        for k, r in H.items():
            if k == "peak":
                T[k] = max(T[k], r)
            else:
                T[k] += n * r
    return [mode, limit, dict(T), values]


def run(times, inputs):
    result = []
    for seed in (54061, 54062):
        jobs = []
        for f in [*(r[0] for r in old("reentry")), "burst", "public"]:
            m = Challenge() if f == "public" else Capture()
            generate(seed, m if isinstance(f, str) else Bursts(f), m)
            rows = Counter(tuple(row) for row in m.rows)
            assert sum(rows.values()) == 144
            choices = [
                ("only-public", 48),
                ("only-private", 48),
                *product(("absent", "private", "public"), (1, 7, 48)),
            ]
            values = [summarize(rows, mode, limit) for mode, limit in choices]
            jobs.append([f, m.arms, len(rows), values])
        result.append([seed, jobs])
    return result

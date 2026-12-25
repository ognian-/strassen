from itertools import product
from unittest import TestCase

from composition.fiftyfour import _chronos as ch
from composition.fiftyfour import capping, cutwords, delay, resume
from composition.fiftyfour.common import past


class FixedTrace(TestCase):
    def test_scatter(self):
        for off, report in zip((0, 4096), past(54, "capping")):
            x, r, w, a = ch.block(off)
            series = ch.observations(w, a)
            for name, v in report["objectives"].items():
                d, i, j = v["last"]
                self.assertEqual(ch.word_split(series[name], i, j), d)
            self.assertEqual(report["clock"][0], sum(w))
            self.assertEqual(report["peak_bits"], max(x).bit_length())
            self.assertEqual(len(set(r[: ch.N])), ch.N)
        self.assertEqual(ch.word_split(b"abcdabc", 0, 4), None)

    def test_delays(self):
        for d in delay.run({}, None):
            t = d["overlap"]["frontier"]
            for w in d["overlap"]["linear_prices"]:
                a, b, z, count, *_ = w
                self.assertEqual(
                    count,
                    sum(t[k][0] for k, c in zip((1, 2, 1020), (a, b, 8)) if c == z),
                )
        r = ch.tape()[1]
        self.assertEqual(
            [r[i][1:4] for i in [120, 396, 913, 1609, 2826, 4504, 6291]],
            [(k, 1, 1) for k in range(1, 8)],
        )

    def test_fields(self):
        # Exhaust the ten on/off coordinates independently at one step.
        _x, r, w, _a = ch.block(ch.D)
        candidates = []
        for cap in product((0, 1), repeat=10):
            if (
                ch.pilot.first_conflict(
                    (tuple(map(min, s, cap)) for s in r[: ch.N]), [(q,) for q in w]
                )
                is None
            ):
                candidates.append(cap)
        self.assertEqual(candidates, [(1,) * 10])
        self.assertEqual(capping.caps(35, (2, 3, 2)), [2, 3, 2])

    def test_prefix(self):
        for P in (
            [0, 1, 2, 5, 7, 8, 11],
            [0, 2, 3, 6, 7, 9, 10, 14],
            [0, 8, 10, 11, 25],
        ):
            for b in range(P[-1] + 1):
                options = []
                for flags in product((0, 1), repeat=len(P) - 1):
                    J = [i for i, v in enumerate((1, *flags)) if v]
                    delays = [
                        t - max(P[j] for j in J if j <= i) for i, t in enumerate(P)
                    ]
                    if max(delays) <= b:
                        options.append((len(J), sum(delays)))
                m = resume.plan(P, b)
                self.assertEqual((m["size"], m["least_total"]), min(options))
                self.assertEqual(m["ties"], options.count(min(options)))
                self.assertEqual(
                    m["minimal_lists"], sum(t == m["size"] for t, c in options)
                )

    def test_single_hit(self):
        z = bytes([0] * 4005 + [17] + [0] * 90)
        total, rows = cutwords.halves(z, 128)
        self.assertEqual(total, 92)
        for k, (a, b, extra) in enumerate(rows, 1):
            t = max(k - 37, 0)
            self.assertEqual((a, b), (1 + t, 92 - t))
            self.assertEqual(extra, t * (91 - t))

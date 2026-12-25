"""Replay both physical price ledgers. Wall times are allowed to change."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import installs, lifetimes
from composition.fortyseven.common import get


class TestMachines(TestCase):
    def test_bill(self):
        for d in (ARCHIVE, ARCHIVE.with_name("campaign54_repeat")):
            with TemporaryDirectory() as working:
                p = Path(working)
                for k in ("restarts", "direct", "arrivals", "obligations"):
                    (p / (k + ".json")).symlink_to(
                        (ARCHIVE if k == "obligations" else d) / (k + ".json")
                    )
                for mod, name in [(installs, "installs"), (lifetimes, "lifetimes")]:
                    self.assertEqual(mod.run({}, p), get(name, d))

    def test_prices(self):
        for d in (ARCHIVE, ARCHIVE.with_name("campaign54_repeat")):
            T = get("direct", d)
            self.assertEqual(len(T["graphs"]), 28)
            for _, _, V in T["graphs"]:
                for n, sample, Q, H, G in V:
                    self.assertFalse(any(H))
                    self.assertEqual(len(Q), 40)
                    for cap, U in G:
                        for name, K, log, bills in U:
                            p = used = hits = 0
                            self.assertLessEqual(K[1], cap)
                            if name != "sorted":
                                for r, (_, x, f, c, a, b) in enumerate(log):
                                    self.assertEqual(
                                        x + used,
                                        min(K[0], p // 4) if name == "wait" else K[0],
                                    )
                                    used += x
                                    self.assertLessEqual(f + c, x)
                                    self.assertEqual(a, 0)
                                    hits += b
                                    p += n * 8 - b
                                    if name == "wait":
                                        self.assertLessEqual(
                                            4 * (used + p), 5 * 8 * n * (r + 1)
                                        )
                                self.assertEqual(p + hits, n * 8 * 40)
                                self.assertEqual(used, K[0])
                                times = [z[0] for z in log]
                            else:
                                times = log
                            for h, a, b, f, full, u, tiny in bills:
                                self.assertEqual(a, sum(Q[:h]))
                                self.assertEqual(b, K[-1] + sum(times[:h]))
                                self.assertEqual(
                                    full,
                                    b + sum(Q[:2]) if f else a + K[-1] + sum(times[:2]),
                                )
                                self.assertEqual(
                                    tiny, sample[0] + sum(sample[-2:]) + (b if u else a)
                                )
            L = get("installs", d)
            self.assertEqual(sum(r[2][13] for r in L["late"]), 415532)
            self.assertEqual(sum(r[2][11] for r in L["late"]), 2524183)
            self.assertEqual(sum(r[2][-2] for r in L["late"]), 3744518)
            for c, fee, V in L["bills"]:
                self.assertEqual(len(V), 2)
                self.assertGreater(fee, 0)
            for c, b, R, V in get("arrivals", d)["graphs"]:
                self.assertEqual(R[2:], [28] * 8)
                for n, D, E, calendar, packed in V:
                    self.assertEqual(len(D), b)
                    self.assertEqual(len(E), 22)
                    self.assertEqual(calendar[0], 5 * n)
                    for _, alloc, log in packed:
                        self.assertEqual(len(log), b - 22)
                        self.assertGreater(alloc, 0)
                    self.assertTrue(all(not r[-1] for r in calendar[2][2:]))

    def test_restarts(self):
        for d in (ARCHIVE, ARCHIVE.with_name("campaign54_repeat")):
            T = get("restarts", d)
            W = T["workers"]
            self.assertEqual([len(T["build"]), len(W)], [16, 36])
            self.assertEqual(
                Counter(r[3] for r in W), dict.fromkeys(("cold", "reuse", "ready"), 12)
            )
            for j in range(12):
                z = W[3 * j : 3 * j + 3]
                self.assertEqual(
                    [r[3] for r in z], ["cold", "reuse", "ready"][:: 1 - 2 * (j % 2)]
                )
                self.assertEqual(len({(r[0], r[1], r[2]) for r in z}), 1)
                self.assertEqual(len({tuple(t[-1] for t in r[-1][5]) for r in z}), 1)
            for n, start, j, kind, k, fee, b, e, w, V in W:
                self.assertEqual(len(V[5]), n)
                self.assertEqual(
                    fee,
                    T["build"][k][2]
                    if kind == "cold" or (kind == "reuse" and not start)
                    else 0,
                )
                self.assertEqual(
                    V[3], sum(r[0] - r[1] for r in V[5][:12]) * (n // 12) - V[1] - fee
                )
            for (n, k), Z, t, cnt in get("lifetimes", d)["series"]:
                self.assertEqual(len(Z) * n, 288)
                self.assertEqual(sum(r[7] + r[8] for r in Z), t[2])
                self.assertEqual(t[0] - t[1], sum(r[5] for r in Z))
                self.assertTrue(all(r[6] is not None for r in Z[1:]))
                self.assertGreater(t[5], min(t[:2]))
                self.assertEqual(cnt[-1], len(Z) - 1)

    def test_repeat(self):
        def outcomes(d):
            A = get("installs", d)
            return [r[2][9:] for r in A["early"]], [
                [*r[2][10:14], *r[2][15:]] for r in A["late"]
            ]

        self.assertEqual(
            outcomes(ARCHIVE), outcomes(ARCHIVE.with_name("campaign54_repeat"))
        )

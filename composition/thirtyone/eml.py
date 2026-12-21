"""Recompute the discarded intersection, share the log gap on the close pair."""

from ..thirty.eml import Held, e
from .common import earlier, old


class Close(Held):
    def close(self, pair):
        a, b, s = pair
        C = self.out[a]
        D = self.total(set(range(16)) - self.open.pop(a), a)
        y, x = (C, D) if s == 1 else (D, C)
        h = self.loggap(x)
        self.out[a] = self.add(y, x, 1, h)
        self.out[b] = self.add(y, x, -1, h)
        self.note("close")


def run(times, inputs):
    X, *_ = e.prior.prior.prior.old.prior.walsh_data()
    results = []
    for (edits, n, (win, before, i, j, a, b, c)), proof in zip(
        earlier("ownership")["eml"], old("eml"), strict=True
    ):
        assert win == proof["upper"] and before == proof["fresh"]
        for drop in (False, True):
            g = Close(X, edits, True)
            g.begin(a)
            g.update(a, i)
            g.exchange(a, b, "shared")
            g.update(b, j - i)
            g.exchange(b, c, "shared")
            assert g.prior[1] == proof["held"]
            g.update(c, len(edits) - j - 1)
            if drop:
                g.prior = None
            g.update(c, 1)
            g.close(c)
            assert g.source[-1][3] == g.source[-2][3]
            q = g.finish(True)
            expected = before if drop else win
            assert q["source"] == expected[0] and q["gates"] == expected[1] - 5
            assert q["peak"] == expected[2]
            results.append(
                [
                    edits,
                    drop,
                    q["gates"],
                    q["peak"],
                    q["arithmetic"][-2:],
                    q["events"][-2:],
                ]
            )
    return results

"""Owner-keyed gap caching and simultaneous output commitments."""

from ..thirtytwo.eml import Tiles, e, earlier


class Cache(Tiles):
    def loggap(self, x):
        if not hasattr(self, "memo"):
            self.memo = {}
        idx = self.fresh
        if x in self.memo:
            t, value = self.memo[x]
            if t and idx - t <= self.life:
                self.saved.append((x, t, idx, value))
                return value
        h = super().loggap(x)
        self.memo[x] = idx, h
        return h


def run(times, inputs, partial=False):
    X, *_ = e.prior.prior.prior.old.prior.walsh_data()
    out = []
    for edits, n, (win, bef, i, j, a, b, c) in earlier("ownership")["eml"]:
        rows = []
        for life in (-1, 0, 1, 2):
            for size in (1, 4):
                Cache.tile = 16
                g = Cache(X, edits, True)
                g.life = life
                g.saved = []
                g.begin(a)
                g.update(a, i)
                g.exchange(a, b, "shared")
                g.update(b, j - i)
                g.exchange(b, c, "shared")
                group, top, owners = g.prior
                for z in range(4, size, -1):
                    top = next(v[0] for v in g.source if v[-1] == top)
                g.prior = set(sorted(group)[:size]), top, owners[:size]
                for _ in range(len(edits) - j):
                    g.update(c, 1)
                g.close(c)
                data = g.finish(True)
                if life < 0:
                    assert data["gates"] == bef[1] - 1130 - 9 * (size - 1)
                # Retain all old output versions throughout each update.
                peaks = []
                for (event, start, _, old), (_, end, _, new) in zip(
                    g.events, g.events[1:]
                ):
                    if sum(x != y for x, y in zip(old, new)) != 15:
                        continue
                    latest = {x: start for x in old if x is not None}
                    for t, (x, y) in enumerate(g.code[start:end], start + 1):
                        if x >= 0:
                            for q in (x, y):
                                if q in latest:
                                    latest[q] = t
                    peaks.append(
                        max(
                            data["trace"][t] + sum(v < t for v in latest.values())
                            for t in range(start + 1, end + 1)
                        )
                    )
                if callable(partial):
                    rows.append([life, size, partial(g, data)])
                    continue
                if partial:
                    versions = [
                        z for _, _, _, z in g.events if all(v is not None for v in z)
                    ]
                    stable = [
                        (t, j, x)
                        for t, (one, two, three) in enumerate(
                            zip(versions, versions[1:], versions[2:])
                        )
                        for j, x in enumerate(one)
                        if x == two[j] == three[j]
                    ]
                    curve = []
                    for count in (1, 4, 8, 12, 15):
                        top = data["peak"]
                        for (_, start, _, old), (_, end, _, new) in zip(
                            g.events, g.events[1:]
                        ):
                            if sum(x != y for x, y in zip(old, new)) != 15:
                                continue
                            last = {x: start for x in old if x is not None}
                            for tick, (x, y) in enumerate(g.code[start:end], start + 1):
                                if x >= 0:
                                    for q in (x, y):
                                        if q in last:
                                            last[q] = tick
                            keep = sorted(last.values(), reverse=True)[:count]
                            top = max(
                                top,
                                max(
                                    data["trace"][j] + sum(h < j for h in keep)
                                    for j in range(start + 1, end + 1)
                                ),
                            )
                        curve.append(top)
                    assert curve[-1] == max(data["peak"], *peaks)
                    rows.append([life, size, curve, stable])
                    continue
                rows.append(
                    [
                        life,
                        size,
                        data["gates"],
                        data["peak"],
                        max(data["peak"], *peaks),
                        g.saved,
                    ]
                )
        out.append([edits, rows])
    return out

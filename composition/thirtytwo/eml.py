"""Cold column tiling, partial carry and previous delta gap reuse."""

from ..thirtyone.eml import Close, e, earlier


class Tiles(Close):
    def total(self, locations, q):
        if not self.fresh and not self.source:
            self.ready = []
            for j in range(0, 16, self.tile):
                accum = [self.inputs[0]] * self.tile
                for i in range(1, 16):
                    x = self.inputs[i]
                    h = self.loggap(x)
                    accum = [
                        self.add(y, x, self.X[i][j + k], h) for k, y in enumerate(accum)
                    ]
                self.ready.extend(accum)
        if not self.fresh and len(self.ready) > q:
            return self.ready[q]
        return super().total(locations, q)


def run(times, inputs):
    X, *_ = e.prior.prior.prior.old.prior.walsh_data()
    assert all(x == 1 for x in X[0])
    out = []
    for edits, n, (win, bef, i, j, a, b, c) in earlier("ownership")["eml"]:
        rows = []
        for tile in (1, 2, 4, 8, 16):
            for size in (1, 2, 3, 4):
                Tiles.tile = tile
                g = Tiles(X, edits, True)
                g.begin(a)
                g.update(a, i)
                g.exchange(a, b, "shared")
                g.update(b, j - i)
                g.exchange(b, c, "shared")
                group, J, owners = g.prior
                assert len(group) == 4
                top = J
                for z in range(4, size, -1):
                    y, x, sign, H, t = next(v for v in g.source if v[-1] == top)
                    assert sign == 1 and x == owners[z - 1]
                    top = y
                g.prior = set(sorted(group)[:size]), top, owners[:size]
                for _ in range(len(edits) - j):
                    g.update(c, 1)
                    assert len({v[3] for v in g.source[-15:]}) == 1
                g.close(c)
                data = g.finish(True)
                assert data["gates"] == bef[1] - 5 - 9 * (size - 1) - 5 * 15 * (
                    16 - 16 // tile
                )
                rows.append(
                    [tile, size, data["gates"], data["peak"], data["events"][-2:]]
                )
        out.append([edits, rows])
    return out

"""A sharp simultaneous reserve on the nine old zero-spare columns."""

from itertools import combinations, product

from ._write import emit
from .pivotodd import inputs, np, past


def run():
    out = []
    for n, H, rows, cols, C, I, y, avail in inputs():
        edges = {tuple(sorted(J[4:])) for J, a, b in rows}
        points = sorted({i for e in edges for i in e})
        assert all(len(e) == 2 for e in edges)
        assert not any(
            all(e in edges for e in combinations(t, 2)) for t in combinations(points, 3)
        )
        m, (s, F, G) = past(64, "pivotfunds")[n]
        assert n == m
        report = [n, sorted(edges)]
        if len(cols[0][0]) == 4:
            assert s == 1
            keep = [I[0], I[2], I[3]]
            assert np.array_equal(C[:, keep].sum(axis=1), y)
            assert np.array_equal(C[:, I[1]], -y)
            D = C[:, keep + avail] % 101
            for j in range(3):
                i = next(i for i in range(j, len(y)) if D[i, j])
                D[[i, j]] = D[[j, i]]
                D[j] = D[j] * pow(int(D[j, j]), -1, 101) % 101
                v = D[:, j].copy()
                v[j] = 0
                D = (D - v[:, None] * D[j]) % 101
            assert np.all(np.any(D[3:, 3:] != 0, axis=0))
            extra = next(w for w in G if not (set(I) & dict(w).keys()))
            V = [[(i, 1) for i in keep], [(I[1], -1)], extra]
            assert len(extra) == 3

            def price(f, g, H=H):
                return sum(int(a * b * H[i, j]) for i, a in f for j, b in g)

            assert len({price(f, g) for f, g in product(F, V + G)}) == 1
            for w in V:
                assert np.array_equal(C[:, list(dict(w))] @ list(dict(w).values()), y)
            report.extend([len(avail), V])
        out.append(report)
    print([x[0] for x in out if len(x) > 2])
    return out


if __name__ == "__main__":
    emit(run)

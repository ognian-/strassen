"""LX. Split octonion incidence, diagram action, prime-shell markings and costs."""

import itertools as it
from collections import Counter, deque
from math import comb

import numpy as np

from .lieorders import Order, echelon, emit, hist, normalize


def bits(row):
    return int.from_bytes(np.packbits(row, bitorder="little").tobytes(), "little")


def members(bitset):
    while bitset:
        low = bitset & -bitset
        yield low.bit_length() - 1
        bitset ^= low


def indexes(mask, table):
    return (table[i] for i in members(mask))


def permute(mask, perm):
    return sum(1 << int(perm[i]) for i in members(mask))


def fixed_geometry(points, lines, p):
    adj = {i: [] for i in points}
    for j, S in enumerate(lines, 1):
        adj[-j] = []
        for i in members(S):
            adj[-j].append(i)
            adj[i].append(-j)
    assert len(points) == len(lines) == sum(p**i for i in range(6))
    assert all(len(js) == p + 1 for js in adj.values())
    girth = len(adj) + 1
    signature = [1] + [(p + 1) * p**i for i in range(5)] + [p**5]
    for base in adj:
        dist = {base: 0}
        parent = {base: None}
        todo = deque([base])
        while todo:
            u = todo.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    todo.append(v)
                    parent[v] = u
                elif v != parent[u] and u != parent[v]:
                    girth = min(girth, dist[u] + dist[v] + 1)
        assert [*Counter(dist.values()).values()] == signature
    assert girth == 12
    return {
        "girth": girth,
        "distance_spheres": signature,
        "point_plane_flags": len(points) * (p + 1),
    }


class Building:
    """Outer labels A_x=[x], B_x=ker L_x, C_x=ker R_x, in that order."""

    def __init__(self, O, p):
        self.O = O
        self.p = p
        assert O.n == 8
        X = np.array(list(it.product(range(p), repeat=8)))[1:]
        X = np.unique(normalize(X[O.N(X) % p == 0], p), axis=0)
        self.X = X
        self.n = n = len(X)
        assert n == (p + 1) * (p * p + 1) * (p**3 + 1)
        self.index = {tuple(v): i for i, v in enumerate(X)}
        # zero[x,y] means xy=0. Columns versus rows are deliberate.
        self.zero = zero = np.all((O.L(X) @ X.T) % p == 0, axis=1)
        self.B = B = list(map(bits, zero))
        self.C = C = list(map(bits, zero.T))
        self.orth = orth = (X @ O.G @ X.T) % p == 0
        assert np.all(zero.sum(axis=0) == sum(p**i for i in range(4)))
        assert np.all(zero.sum(axis=1) == sum(p**i for i in range(4)))
        assert np.array_equal(np.diag(zero), X @ O.G @ O.e % p == 0)
        middle = set()
        sizes = Counter()
        for i, (l, r) in enumerate(zip(B, C, strict=True)):
            for j in range(i):
                d = l & B[j]
                assert (
                    d.bit_count()
                    == (r & C[j]).bit_count()
                    == (p + 1 if orth[i, j] else 0)
                )
                if d:
                    middle.add(d)
            for j, s in enumerate(C):
                v = (l & s).bit_count()
                assert v == (1 + p + p * p if zero[j, i] else 1)
                sizes[v] += 1
        self.middle = M = sorted(middle)
        assert len(M) == n * (p * p + 1) * (p**3 - 1) // (p * p - 1)
        self.opposite = sizes
        self.mid = {m: i for i, m in enumerate(M)}
        self.T = T = []
        self.U = U = []
        for S in M:
            i, j, *tail = members(S)
            assert all(orth[i, t] and orth[j, t] for t in (j, *tail))
            t = B[i] & B[j]
            u = C[i] & C[j]
            for k in tail:
                assert t & B[k] == t and u & C[k] == u
            for b in members(u):
                assert S & B[b] == S and t & C[b] == t
            for c in members(t):
                assert S & C[c] == S and u & B[c] == u
            T.append(self.mid[t])
            U.append(self.mid[u])
        assert all(T[T[i]] == U[i] and T[U[i]] == i for i in range(len(M)))
        # Every S is a plane, checked independently by spanning two points.
        pairs = [tuple(it.islice(members(m), 2)) for m in M]
        Y = X[np.array(pairs)]
        for t in range(1, p):
            idx = self.labels(Y[:, 0] + t * Y[:, 1])
            assert all(m >> int(i) & 1 for m, i in zip(M, idx, strict=True))
        self.fixed_points = [i for i in range(n) if zero[i, i]]
        self.fixed_planes = [s for j, s in enumerate(M) if j == T[j]]
        assert all(
            (i == T[i]) == all(B[v] & S == S for v in members(S))
            for i, S in enumerate(M)
        )
        assert set.union(*(set(members(S)) for S in self.fixed_planes)) == set(
            self.fixed_points
        )
        self.shells = {}
        for name in ("graves", "double", "octaves") if p == 3 else ("octaves",):
            O1 = Order(name)
            x = O1.shell(p)
            if O1.name != O.name:
                x = x @ O1.U.T * pow(2, -1, p)
            self.shells[name] = bits(np.isin(np.arange(n), np.unique(self.labels(x))))

    def labels(self, X):
        return np.array([self.index[tuple(v)] for v in normalize(X, self.p)])

    def marks(self):
        ans = {}
        for name, mask in self.shells.items():
            size = [(S & mask).bit_count() for S in self.middle]
            f = [(s & mask).bit_count() for s in self.fixed_planes]
            a, b, c = (
                np.array(size)[s] for s in (np.arange(len(size)), self.U, self.T)
            )
            volumes = a * b * c
            ans[name] = {
                "points": mask.bit_count(),
                "fixed_points": sum((mask >> i) & 1 for i in self.fixed_points),
                "plane_weights": hist(size),
                "fixed_plane_weights": hist(f),
                "represented_fixed_flags": sum(f),
                "represented_chambers": int(volumes.sum()),
                "incidences_by_chambers": hist(volumes),
            }
        return ans

    def diagram(self):
        n = self.n
        conj = self.labels(self.X @ self.O.C.T)
        assert np.array_equal(conj[conj], np.arange(n))
        assert np.array_equal(self.zero[np.ix_(conj, conj)], self.zero.T)
        assert all(
            permute(self.middle[self.T[i]], conj)
            == self.middle[self.U[self.mid[permute(S, conj)]]]
            for i, S in enumerate(self.middle)
        )
        x = next(i for i in range(n) if conj[i] != i)
        vertices = [(k, [x, conj[x]][e]) for k in range(3) for e in range(2)]
        # Incidence subgraph, columns numbered A=0, C=1, B=2.
        neighbours = [[] for _ in vertices]
        for i, (k, y) in enumerate(vertices):
            for j, (l, z) in enumerate(vertices):
                if (l - k) % 3 == 1 and self.zero[z, y]:
                    neighbours[i].append(j)
                    neighbours[j].append(i)
        assert all(len(v) == 2 for v in neighbours)
        columns = [(k - e) % 3 for k in range(3) for e in range(2)]
        for i, j in it.combinations(range(6), 2):
            assert (j in neighbours[i]) == (i // 2 != j // 2 and i % 2 != j % 2)
            if columns[i] == columns[j]:
                assert j in neighbours[i]
        assert all(conj[i] == i for i in self.fixed_points)
        return {
            "free_orbits": (n - len(self.fixed_points)) // 2,
            "short_orbits": len(self.fixed_points),
            "example": [self.X[x], self.X[conj[x]]],
            "incidence": neighbours,
            "column_indices": columns,
        }

    def triple(self, u):
        # If P(xy)=L(x)R(y), incidence has types R,L,conj P conj.
        O = self.O
        L, R = O.L(u), O.R(u)
        return [R, L, O.C @ L @ R @ O.C]

    def action(self, name, g):
        p = self.p
        O = self.O
        # Independently check all 64 bilinear coefficients, including zeros.
        P = O.C @ g[2] @ O.C
        assert np.array_equal(
            np.einsum("abk,rk->abr", O.T, P) % p,
            np.einsum("ia,jb,ijk->abk", g[1], g[0], O.T) % p,
        )
        a, b, c = [self.labels(self.X @ G.T) for G in g]
        for i, j in ((b, a), (c, b), (a, c)):
            assert np.array_equal(self.zero[np.ix_(i, j)], self.zero)
        ma, mb, mc = [[self.mid[permute(S, h)] for S in self.middle] for h in (a, b, c)]
        assert all(
            self.U[k] == mb[self.U[i]] and self.T[k] == mc[self.T[i]]
            for i, k in enumerate(ma)
        )
        return {
            "name": name,
            "same_map_bad_pairs": int((self.zero[np.ix_(a, a)] != self.zero).sum()),
            "fixed_vertices": [
                sum(int(i == j) for i, j in enumerate(H)) for H in (a, b, c, ma)
            ],
            "leaks": {
                name: [(permute(mask, h) & ~mask).bit_count() for h in (a, b, c)]
                for name, mask in self.shells.items()
            },
        }

    def related(self):
        p, O = self.p, self.O
        units = O.units
        if p == 3:
            H = Order("double")
            units = H.units @ H.U.T * pow(2, -1, p) % p
        v0 = next(u for u in units if np.any((u - O.e) % p) and np.any((u + O.e) % p))
        f = self.triple(v0)
        a = self.labels(self.X @ f[0].T)
        for v1 in units:
            h = self.triple(v1)
            b = self.labels(self.X @ h[0].T)
            wrong = a[b] != b[a]
            if wrong.any():
                break
        assert wrong.any()

        def compose(m, n):
            return [A @ B % p for A, B in zip(m, n, strict=True)]

        cases = {"f": f, "h": h, "fh": compose(f, h), "hf": compose(h, f)}
        if p == 3:
            # z=(I-u u^t/2)s in the first quaternion, extended by I.
            r = np.array([1, -1, -1, -1, 0, 0, 0, 0])
            d = np.eye(8, dtype=int)[3]
            u = r * pow(2, -1, p) % p
            t = compose(self.triple(O.C @ u), self.triple(d))
            z = [t[2], t[0], t[1]]
            Z = (np.eye(8, dtype=int) - np.outer(r, r) * pow(2, -1, p)) @ (
                np.eye(8, dtype=int) - 2 * np.outer(d, d)
            )
            assert np.array_equal(z[0], Z % p)
            for m in z:
                assert np.array_equal((m @ m @ m) % p, np.eye(8, dtype=int))
            cases["z"] = z
        return {
            "units": [v0, v1],
            "noncommuting_on": int(wrong.sum()),
            "actions": [self.action(k, v) for k, v in cases.items()],
        }

    def results(self):
        return {
            "outer": self.n,
            "middle": len(self.middle),
            "fixed_points": len(self.fixed_points),
            "fixed_planes": len(self.fixed_planes),
            "geometry": fixed_geometry(self.fixed_points, self.fixed_planes, self.p),
            "opposite": {str(k): v for k, v in self.opposite.items()},
            "chambers": len(self.middle) * (self.p + 1) ** 3,
            "marked": self.marks(),
            "six": self.diagram(),
            "related": self.related(),
        }


def exponent_counts(r, n, mode):
    q = 4 if mode == "independent" else r
    coeffs = [comb(n, k) * (8 - q) ** (n - k) * q**k for k in range(n + 1)]
    if mode == "common":
        odd = (8 - 2 * r) ** n // 2
        coeffs[0] -= odd
        coeffs[1] += odd
    return coeffs


def wire(r, n, mode):
    N = exponent_counts(r, n, mode)
    return [(8**n + sum(N[: k + 1]) - 1) // sum(N[: k + 1]) for k in range(n + 1)]


def smith_exponents(X, p, n):
    """Integer matrix mod p^(n+1), pivot on units then divide the remainder."""
    q = p ** (n + 1)
    A = X % q
    sizes = []
    for _ in range(n + 1):
        m = A.shape[0]
        while A.shape[0] and np.any(A % p):
            i, j = np.argwhere(A % p)[0]
            A[[i, 0]] = A[[0, i]]
            A[:, [j, 0]] = A[:, [0, j]]
            row = A[0, 1:] * pow(int(A[0, 0]), -1, q) % q
            A = (A[1:, 1:] - A[1:, :1] * row) % q
        sizes.append(m - A.shape[0])
        assert not np.any(A % p)
        A = A // p
        q //= p
    assert not A.shape[0]
    return sizes


def witness_prices(O, p):
    x = O.shell(p)
    A = O.L(x[0])
    ans = {}
    for side, op in [("left", O.L), ("right", O.R)]:
        M = op(x)
        D = np.concatenate((np.broadcast_to(A, M.shape), M), axis=2)
        r = 8 - echelon(D, p)[1]
        for j in np.unique(r):
            k = int(np.flatnonzero(r == j)[0])
            B = M[k]
            assert np.array_equal(A.T @ O.G @ A + B.T @ O.G @ B, 2 * p * O.G)
            if O.name == "graves":
                assert np.array_equal(D[k] @ D[k].T, 2 * p * np.eye(8))
            matrices = [np.kron(H, K) for H, K in it.product([A, B], repeat=2)]
            selected = {"public": [0, 1, 2, 3], "common": [0, 3], "independent": [0]}
            smith = {
                mode: smith_exponents(np.hstack([matrices[i] for i in sub]), p, 2)
                for mode, sub in selected.items()
            }
            assert all(exponent_counts(int(j), 2, key) == v for key, v in smith.items())
            ans[str(j)] = {"a": x[0], "b": x[k], "second": side, "smith_two": smith}
    assert sorted(ans) == list("01234")
    return ans


def run():
    data = {}
    for p, name in ((2, "octaves"), (3, "graves")):
        O = Order(name)
        entry = data[str(p)] = Building(O, p).results()
        entry["cost_examples"] = witness_prices(O, p)
    data["wire"] = {
        mode: {str(n): [wire(r, n, mode) for r in range(5)] for n in (1, 2, 3, 6)}
        for mode in ("public", "common", "independent")
    }
    return data


if __name__ == "__main__":
    emit(run)

"""Common settings with an optional paid restoration before switching targets."""

from collections import defaultdict

from ._armbook import indices

# Sources are grouped only by the necessary 16 split. In the first group
# also include sources with arm 16 absent. Compare original and empty at 199.
GROUPS = {
    "319": ([0, 1, 2, 3, 4, 6, 8, 10, 12, 14], [8, 12]),
    "199": ([5, 7, 9, 11, 13, 15], [9, 13]),
    "empty": (list(range(16, 22)), [18, 20]),
    "both": ([5, 7, 9, 11, 13, 15] + list(range(16, 22)), [9, 13, 18, 20]),
}


class Quote:
    def __init__(self, B, Q):
        self.p = B
        self.S = Q["sources"]
        lengths = list(map(len, Q["masks"]))
        F = [min((lengths[j] for j in X), default=None) for X in Q["families"]]
        self.L = [[F[j] for j in r] for r in Q["ladders"]]
        self.current = [B.source(I) for I, R in self.S]
        self.live = [
            B.pack(a for a in B.addresses if a[0] in {t for t, P, L in I})
            for I, R in self.S
        ]
        self.termset = {
            a: B.pack(r for r in B.p.incoming[a] if B.id[r] & B.relevant)
            for a in [(4, 319), (4, 243), (16, 199), (16, 319), (64, 245)]
        }
        assert [h.bit_count() for h in self.termset.values()] == [10, 10, 9, 10, 10]
        # Verify the Cartesian installation structure used for the reduction.
        self.flip64 = self.current[8][2] ^ self.current[10][2]
        assert (
            self.flip64.bit_count() == 1
            and self.flip64 & B.prefix
            and not self.flip64 & B.relevant
        )
        self.frontier = {}
        for f in [0, 1]:
            for i in [8, 9, 18, 12, 13, 20]:
                assert (
                    self.current[i][2] ^ self.current[i + (1 if i >= 18 else 2)][2]
                    == self.flip64
                )
            for key, (ids, examples) in GROUPS.items():
                for i in ids:
                    _a, w, Y, live = self.current[i]
                    assert w == (319 if key == "319" else 199)
                    assert any(
                        ((Y ^ self.current[j][2]) & self.live[i]) == 0
                        and live & ~self.current[j][3] == 0
                        and self.dominates(i, j, f)
                        for k in examples
                        for j in (k, k + (1 if k >= 18 else 2))
                    )
            self.frontier[f] = self.options4(f)
        common = self.current[8][2] & self.current[9][2]
        self.base = common
        assert common == self.termset[4, 319] | self.termset[64, 245]
        self.code319 = self.current[8][2] & ~common
        assert self.current[9][2] & ~common == self.termset[16, 199]
        assert self.current[18][2] == common

    def dominates(self, i, j, f):
        other = {z[0]: self.L[z[1 + f]] for z in self.S[j][1]}
        return all(self.L[z[1 + f]] == other[z[0]] for z in self.S[i][1])

    @staticmethod
    def subsets(mask):
        s = mask
        while True:
            yield s
            if s == 0:
                return
            s = (s - 1) & mask

    def options4(self, f):
        q = self.p
        # The two arm-4 addresses of the historical type differ on 20
        # literal decisions. Only ten of those enter the state polynomial.
        changing = self.current[12][2] ^ self.current[8][2]
        if not f:
            changing &= q.prefix
        active = changing & q.relevant
        assert active == self.termset[4, 243]
        free = list(indices(changing ^ active))
        assert len(free) == (10 if f else 6)
        P = {}
        terms = [q.pack(S) for Q, S, v in q.p.terms if Q <= {(4, 319), (4, 243)}]
        assert len(terms) == 15
        for z in self.subsets(active):
            base = z | self.termset[4, 319]
            value = sum(not H & ~base for H in terms)
            for i in range(len(free) + 1):
                u = z | sum(1 << j for j in free[:i])
                cost = u.bit_count()
                P[cost] = max(P.get(cost, (-1, -1)), (value, u))
        assert len(P) == changing.bit_count() + 1
        return [P[j] for j in range(len(P))]

    def rates(self, i, f, b):
        _I, R = self.S[i]
        value = self.L[R[0][f + 1]][b - 1010]
        if value is None:
            return None, 0
        dear = 0
        for row in R[1:]:
            v = self.L[row[f + 1]][b - 1010]
            if v < value:
                assert v == value - 1
                dear |= 1 << row[0]
        assert not dear or i >= 16 and not dear & ~self.termset[16, 199]
        return value, dear

    def optima(self, key, f, b):
        # Objectives in order are clean absolute, clean excess and
        # excess with free optional restoration of the disclosed fault.
        _, sample = GROUPS[key]
        Q = self.p
        rates = [self.rates(i, f, b) for i in sample]
        if rates[0][0] is None:
            return None
        P = self.frontier[f]
        d = len(P) - 1
        masks = self.termset[16, 199]
        terms = [Q.pack(S) for R, S, v in Q.p.terms if R == {(16, 199)}]
        ops = (
            [(6, self.code319)]
            if key == "319"
            else [(sum(not h & ~Y for h in terms), Y) for Y in self.subsets(masks)]
        )
        best = [None, None, None]
        for g, U in ops:
            n = U.bit_count()
            for k, (g4, V) in enumerate(P):
                price = 1037 - g4 - g - 6
                if price > b:
                    continue
                A = []
                D = []
                E = []
                for i, (v, dear) in zip(sample, rates, strict=True):
                    a = (k if self.current[i][0] == 0 else d - k) + 1
                    if key != "319":
                        a += n if i >= 16 else 9 - n
                    A.append(a)
                    D.append(a - v)
                    E.append(a - v + bool(dear & ~U))
                for j, L in enumerate((A, D, E)):
                    line = (max(L), price, k, U | V | self.base)
                    if best[j] is None or line < best[j]:
                        best[j] = line
        return best

    def audit(self, key, f, b, X):
        """Reprice every source and every live fault before the common choice."""
        scores = defaultdict(list)
        for i in GROUPS[key][0]:
            _I, R = self.S[i]
            _, _, Y, _ = self.current[i]
            mismatch = (Y ^ X) & self.live[i]
            if not f:
                mismatch &= self.p.prefix
            nominal = mismatch.bit_count()
            prior = self.L[R[0][f + 1]][b - 1010]
            for row in R:
                e = row[0]
                z = (
                    (mismatch ^ (1 << e)).bit_count()
                    if e >= 0 and (f or self.p.prefix >> e & 1)
                    else nominal
                )
                v = self.L[row[f + 1]][b - 1010]
                for r in [0, 1, 2]:
                    cost = min(2 * z, 2 * nominal + r)
                    floor = min(2 * v, 2 * prior + r)
                    scores[r].append((cost, cost - floor))
                if e < 0:
                    scores[-1].append((2 * z, 2 * (z - v)))
        return [list(map(max, zip(*scores[r], strict=True))) for r in [-1, 0, 1, 2]]

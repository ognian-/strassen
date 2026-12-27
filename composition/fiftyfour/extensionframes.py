"""Two-pair census over three small non-prime fields, in polynomial coordinates."""

from collections import Counter
from itertools import product

from ._prioritysets import build
from .framepairs import table
from .involutions import total


class Field:
    def __init__(self, q):
        self.q = q
        p, polynomial = {4: (2, (1, 1)), 8: (2, (1, 1, 0)), 9: (3, (1, 0))}[q]
        self.base = p
        self.polynomial = polynomial
        n = len(polynomial)
        self.add = {}
        self.mul = {}
        self.neg = {}
        self.inv = {}
        for i, j in product(range(q), repeat=2):
            a, b = [[k // (p**h) % p for h in range(n)] for k in (i, j)]
            c = [0] * (2 * n - 1)
            for x, y in product(range(n), repeat=2):
                c[x + y] += a[x] * b[y]
            for l in reversed(range(n, 2 * n - 1)):
                for h, v in enumerate(polynomial):
                    c[l - n + h] -= c[l] * v
            self.add[i, j] = sum((a[h] + b[h]) % p * p**h for h in range(n))
            self.mul[i, j] = sum(c[h] % p * p**h for h in range(n))
            if self.mul[i, j] == 1:
                self.inv[i] = j
            if self.add[i, j] == 0:
                self.neg[i] = j
        assert len(self.inv) == q - 1 and len(self.neg) == q

    def data(self):
        return "".join(
            f"{self.add[i, j]} {self.mul[i, j]}\n"
            for i, j in product(range(self.q), repeat=2)
        )

    def normalize(self, A):
        k = self.inv[next(a for a in A if a)]
        return tuple(self.mul[a, k] for a in A)

    def matmul(self, A, B):
        return self.normalize(
            [
                self.add[self.mul[A[i], B[j]], self.mul[A[i + 1], B[j + 2]]]
                for i, j in product((0, 2), (0, 1))
            ]
        )

    def conjugacy(self):
        group = set()
        for a, b, c, d in product(range(self.q), repeat=4):
            if self.mul[a, d] != self.mul[b, c]:
                group.add(self.normalize((a, b, c, d)))
        assert len(group) == self.q * (self.q**2 - 1)
        todo = set(group)
        first = [*((x, 0, 0, 1) for x in range(1, self.q)), (1, 1, 0, 1)]
        for R in [*first, *sorted(group)]:
            t = self.normalize(R)
            if t not in todo:
                continue
            occ = {
                self.matmul(self.matmul(g, t), (d, self.neg[b], self.neg[c], a))
                for g in group
                for a, b, c, d in [g]
            }
            assert occ <= todo
            todo -= occ
            yield R, len(occ)
        assert not todo

    def cycles(self, R):
        a, b, c, d = R

        def step(x):
            if x == self.q:
                u, v = a, c
            else:
                u, v = self.add[self.mul[a, x], b], self.add[self.mul[c, x], d]
            return self.mul[u, self.inv[v]] if v else self.q

        parts = []
        rest = set(range(self.q + 1))
        while rest:
            l = 0
            x = min(rest)
            while x in rest:
                rest.remove(x)
                l += 1
                x = step(x)
            parts.append(l)
        return sorted(parts)


def census(exe, q):
    f = Field(q)
    result = table(exe, q, f)
    out = Counter()
    for c in result["classes"]:
        for k, r in c["histogram"].items():
            out[k] += r * c["conjugates"]
        c["examples"] = c.pop("coupled")[:2]
    truth = total(q)
    assert truth["coupled"] == result["coupled"]
    assert out.pop("coordinate") + out.pop("basis") == truth["split"]
    assert out == Counter(truth["types"])
    return {"base": f.base, "polynomial": f.polynomial, "totals": truth, **result}


def run(times, inputs):
    with build("framepairs") as exe:
        return [census(exe, q) for q in (4, 8, 9)]

"""Minimum fixed intervals, with the total given. The response may be a whole table."""

from functools import cache
from itertools import combinations

from ._clauses import expand


class Prefixes:
    def __init__(self, n):
        self.n = n
        self.all = (1 << (1 << n)) - 1
        self.bits = [self.all // ((1 << (1 << j)) + 1) << (1 << j) for j in range(n)]
        self.allowed = cache(self._allowed)

    def _allowed(self, h):
        # x and x+h exchange 10 -> 01 at the two ends of each run
        # of selected cuts. The word is little-endian.
        z = self.all
        for b in expand(h & ~(h << 1)):
            z &= self.bits[b]
        for b in expand((h << 1) & ~h):
            z &= ~self.bits[b]
        return z

    def witness(self, truth, h):
        for j, y in enumerate(truth):
            z = (y ^ (y >> h)) & self.allowed(h)
            if z:
                m = (z & -z).bit_length() - 1
                return j, m, m + h
        return None

    def solve(self, truth):
        cuts = [i for i in range(self.n - 1) if self.witness(truth, 1 << i)]
        k = len(cuts)
        # Fill ignored cuts with the value of the previous active cut.
        stretch = [(1 << j) - (1 << i) for i, j in zip(cuts, cuts[1:] + [self.n - 1])]
        legal = {0}
        witnesses = []
        for h in range(1, 1 << k):
            H = sum(stretch[i] for i in expand(h))
            hit = self.witness(truth, H)
            if hit is None:
                legal.add(h)
            else:
                witnesses.append((h, *hit))
        # One useful prefix reading per edge of a forest. Save one for
        # each unanchored component. Test all unions of saved components.
        free = ()
        nodes = 0

        def visit(rem, groups, unions):
            nonlocal free, nodes
            nodes += 1
            if len(groups) > len(free):
                free = groups
            if len(groups) + rem.bit_count() // 2 <= len(free):
                return
            b = rem & -rem
            rest = rem - b
            v = rest
            while v:
                c = b | v
                if all((u | c) in legal for u in unions):
                    visit(rem ^ c, groups + (c,), unions + tuple(u | c for u in unions))
                v = (v - 1) & rest
            visit(rest, groups, unions)

        visit((1 << k) - 1, (), (0,))
        panel = []
        anchored = ((1 << k) - 1) ^ sum(free)
        for U in (*free, anchored):
            group = ([0] if U == anchored else []) + [cuts[j] + 1 for j in expand(U)]
            panel.extend((group[0], x - 1) for x in group[1:])
        assert len(panel) == k - len(free)
        return cuts, free, panel, nodes, witnesses


def exhaustive(n, truth):
    # Small independent comparison against every interval panel.
    target = [tuple(y >> x & 1 for y in truth) for x in range(1 << n)]
    pairs = [
        (x, z)
        for x, z in combinations(range(1 << n), 2)
        if x.bit_count() == z.bit_count() and target[x] != target[z]
    ]
    options = []
    for i, j in combinations(range(n + 1), 2):
        mask = (1 << j) - (1 << i)
        options.append(
            sum(
                1 << k
                for k, (x, z) in enumerate(pairs)
                if (x & mask).bit_count() != (z & mask).bit_count()
            )
        )
    feasible = {0}
    for size in range(n):
        if (1 << len(pairs)) - 1 in feasible:
            return size
        feasible.update({q | p for q in feasible for p in options})
    raise AssertionError

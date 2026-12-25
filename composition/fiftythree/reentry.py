"""Price re-entry from past writes. Keep the offline audit out of the rule."""

from collections import Counter

from ..fortyeight.steering import generate


def bulk(n):
    k = n
    N = 0
    while k > 1:
        N += k
        k = (k + 1) // 2
    return N + 1


def cap(n, w):
    # A dirty cut touches one node on each level, clamped by that level's width.
    L = n
    ans = 0
    while True:
        ans += min(L, w)
        if L == 1:
            return ans
        L = (L + 1) // 2


class Bursts:
    def __init__(self, lengths):
        self.times = [v for count, v in lengths for _ in range(count)]
        self.index = 0

    def __index__(self):
        j = self.index
        self.index += 1
        return self.times[j % len(self.times)]


class Meter:
    def __init__(self):
        self.plans = []

    def start(self, plan, order):
        self.n = len(order)
        self.m = 1 << (self.n - 1).bit_length()
        self.hot = False
        self.writecount = 0
        self.dirty = set()
        self.audit = set()
        self.tree = {}
        self.excess = 0
        self.plan = []
        self.plans.append(self.plan)

    def swap(self, i, a):
        self.writecount += 1
        if self.hot:
            self.dirty.add(i + 1)
        # Validation workload only. Neither observer uses this history.
        self.audit.add(i + 1)

    def update(self, ref, dirty):
        A = set()
        for j in dirty:
            k = self.m + j
            self.tree[k] = [(ref[j][0], -j)]
            while k > 1:
                k //= 2
                if k in A:
                    break
                A.add(k)
        for k in sorted(A, reverse=True):
            self.tree[k] = sorted(
                self.tree.get(2 * k, []) + self.tree.get(2 * k + 1, []), reverse=True
            )[:2]
        return len(A) + len(dirty)

    def check(self, ref):
        n, B = self.n, bulk(self.n)
        assert len(ref) == n
        w = self.writecount
        hot = self.hot
        if hot:
            touch = self.update(ref, self.dirty)
            observe = n - w - touch
            winners = self.tree[1]
        else:
            touch = 0
            observe = n - w - cap(n, w)
            a = b = (-1, 0)
            for i, (v, _) in enumerate(ref):
                z = v, -i
                if z > a:
                    a, b = z, a
                elif z > b:
                    b = z
            winners = [a, b]
        self.excess = min(B, max(0, self.excess + observe))
        if not hot and self.excess == B:
            self.hot = True
            assert self.update(ref, range(n)) == B and winners == self.tree[1]
        elif hot and not self.excess:
            self.hot = False
            self.tree.clear()
        # Independent check of both winners, including ties. Recover exact
        # hypothetical charge on skipped dates *after* freezing the decision.
        assert (
            winners == sorted(((q[0], -i) for i, q in enumerate(ref)), reverse=True)[:2]
        )
        K = {self.m + j for j in self.audit}
        true = 0
        while K:
            true += len(K)
            K = {i // 2 for i in K if i > 1}
        assert true <= cap(n, w)
        if hot:
            assert true == touch
        self.plan.append(
            (n, w, true, observe, int(hot), int(self.hot), self.excess, winners)
        )
        self.audit = set()
        self.dirty.clear()
        self.writecount = 0


def account(P):
    n = P[0][0]
    B = bulk(n)
    optimum = guess = 0
    actual = 0
    cushion = plus = minus = buys = 0
    low = -B
    v = 0
    x = 0
    v0 = 0
    cold = hot = 0
    peak = 0
    jumps = []
    # Independent DP in physical visit units, starting cold and allowing
    # an initial prebuild in hindsight.
    costs = [0, B]
    for j, (_n, w, u, q, ready, next_ready, X, winners) in enumerate(P):
        g = n - w - u
        dp = max(v, low + g)
        low = max(low + g, dp - B)
        optimum += dp - v
        v = dp
        proxy = max(0, x + q - B)
        guess += proxy
        v0 += n
        actual += ready * g
        if not ready:
            cold += 1
            cushion += max(0, g - max(q, -B))
            if next_ready:
                actual -= B
                plus += max(0, x + q - B)
                buys += 1
        else:
            hot += 1
            minus += max(0, -x - q)
        if ready != next_ready:
            jumps.append([j, ready, w, v - actual])
        x = min(B, max(0, x + q))
        assert x == X
        assert guess - actual == 2 * B * buys + plus + minus - (x if next_ready else 0)
        assert 0 <= v - guess <= cushion
        c, h = costs
        c, h = min(c + n, h + w + u), h + w + u
        costs = [c, min(h, c + B)]
        assert costs[0] == v0 - v
        peak = max(peak, v - actual)
    # Price the terminal prefix that stops just as a build is installed.
    shock = max((p[-1] for p in jumps if not p[1]), default=0)
    return [
        n,
        B,
        cold,
        hot,
        buys,
        v0,
        v0 - optimum,
        v0 - actual,
        guess,
        plus,
        minus,
        cushion,
        peak,
        shock,
        jumps,
    ]


def run(times, inputs):
    logs = []
    for freq in [
        [(120, 1)],
        [(120, 5)],
        [(120, 43)],
        [(20, 43), (20, 1)],
        [(31, 43), (3, 1), (3, 43), (24, 1), (4, 43), (7, 1)],
        [(2, 1), (13, 43), (8, 5), (5, 43)],
    ]:
        meter = Meter()
        generate(47, Bursts(freq), meter)
        counts = Counter()
        rows = []
        for P in meter.plans:
            rows.append(account(P))
            for n, w, u, q, hot, f, x, winners in P:
                counts["totalWrites"] += w
                counts["trackedWrites"] += hot * w
                counts["updates"] += hot * u
                counts["scans"] += (1 - hot) * n
                counts["rebuilds"] += (1 - hot) * f * bulk(n)
                counts["verified"] += 1
                counts["winnerTies"] += int(winners[0][0] == winners[1][0])
        assert sum(r[7] for r in rows) == sum(
            counts[k] for k in ("trackedWrites", "updates", "scans", "rebuilds")
        )
        logs.append([freq, counts, rows, [r[:7] for r in meter.plans[0]]])
    return logs

"""Only tracked addresses and the always available count enter steering."""

from functools import cache
from heapq import nlargest

from ..fiftythree.reentry import bulk, cap

N = 48
C = cache(cap)
P = cache(bulk)
FIELDS = [
    "tracked",
    "direct",
    "visits",
    "roots",
    "new",
    "removed",
    "wasted",
    "paid",
    "reward",
    "excess",
    "expire",
    "live",
    "scratch",
    "abandoned",
]


def combine(L):
    return nlargest(2, L)


def patch(m, b, R, V, dirty):
    # Local complete binary tree with unoccupied right children pruned.
    # Return the exact dirty union, checking the update bound elsewhere.
    width = 1 << (m - 1).bit_length()
    parents = set()
    for i in dirty:
        assert i // m == b
        j = width + i % m
        R[j] = [(V[i], -i)]
        while j > 1:
            j >>= 1
            if j in parents:
                break
            parents.add(j)
    for j in sorted(parents, reverse=True):
        R[j] = combine(R.get(2 * j, []) + R.get(2 * j + 1, []))
    return len(parents) + len(dirty)


class Reader:
    def __init__(self, m=8, reserve=48, capped=False, mode="wait", limit=N):
        self.limit = limit
        self.m = m
        self.n = N // m
        assert m * self.n == N and m >= 2
        self.reserve = self.start = reserve
        self.cap = capped
        self.mode = mode
        self.live = {}
        self.credit = 0
        self.score = 0
        self.expire = 0
        self.built = False

    def serve(self, writes, V):
        m = self.m
        fresh = P(m)
        speculative = self.mode == "after"
        cost = fresh if speculative else fresh - m
        active = self.live
        track = removed = wasted = 0
        dirt = {}
        scratch = 0
        for j in range(len(writes)):
            if not active:
                break
            if self.reserve:
                i = writes[j]
                self.reserve -= 1
                track += 1
                if i // m in active:
                    dirt.setdefault(i // m, set()).add(i)
            if not self.reserve or track == self.limit:
                removed += len(active)
                scratch = sum(map(len, dirt.values()))
                active.clear()
                dirt.clear()
        # Cold writes contribute only to the count q. Discard before
        # walking a dirty path if the bound is too high.
        q = N - self.n - len(writes) - C(N, len(writes))
        credit = max(0, min(cost, self.credit + q))
        scratch = max(scratch, sum(map(len, dirt.values())))
        for b, S in dirt.items():
            if 1 + C(m, len(S)) > m:
                del active[b]
                removed += 1
        # Audit only. Count debits for marks that could not feed a repair.
        wasted = sum(i // m not in active for i in writes[:track])
        choose = None
        if (
            q > 0
            and self.reserve >= cost
            and (self.credit if self.mode == "wait" else credit) >= cost
        ):
            choose = next((x for x in range(self.n) if x not in active), None)
        self.built = choose is not None
        self.credit = 0 if self.built else credit
        payment = cost * int(self.built)
        self.reserve -= payment
        scan = work = roots = reward = 0
        wins = []
        for b in range(self.n):
            G = range(m * b, m * b + m)
            if b in active:
                S = dirt.get(b, ())
                u = patch(m, b, active[b], V, S)
                assert u <= C(m, len(S)) and u + 1 <= m
                work += u
                roots += 1
                reward += m - 1 - u
                wins += active[b][1]
            else:
                if b != choose or speculative:
                    wins += combine((V[i], -i) for i in G)
                    scan += m
                if b == choose:
                    active[b] = {}
                    assert patch(m, b, active[b], V, G) == fresh
                    if not speculative:
                        wins += active[b][1]
        bill = track + scan + work + roots + int(self.built) * fresh
        self.score += bill - N
        self.reserve += reward
        expire = max(0, self.reserve - self.start) if self.cap else 0
        self.expire += expire
        self.reserve -= expire
        assert (
            self.score + self.reserve + self.expire == self.start and self.reserve >= 0
        )
        assert bill == N + track + payment - reward
        self.response = result = combine(wins)
        # Verification only, after both the decision and the charge.
        assert result == sorted(((v, -i) for i, v in enumerate(V)), reverse=True)[:2]
        assert all(len(R) == fresh for R in active.values())
        return (
            track,
            scan,
            work,
            roots,
            int(self.built),
            removed,
            wasted,
            payment,
            reward,
            self.score,
            expire,
            fresh * len(active),
            scratch,
            payment if speculative else 0,
        )

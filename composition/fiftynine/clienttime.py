"""Two late messages with all three tasks sharing the optimal knot schedule."""

from .together import kind, verify


def splits(k):
    s, r = 3 * k // 2, (3 * k + 1) // 2
    T = 18 * k - 3
    sites = {a: [j for j in range(1, T + 1) if kind(j) == a] for a in "UQMAE"}
    U, Q, even = sites["U"], sites["Q"], sites["A"]
    x = 2 * k - s + 1
    # Earliest dates of necessary divergence, given all separate minima.
    alpha = U[3 * k - 1]
    PB = [U[2 * k + r - 1], Q[s + k], even[-x]]
    AB = [U[4 * k + s - 1], Q[s + k], even[1 - x]]
    assert min(AB) > min(PB) > alpha
    jobs = {}

    def board(goal, late=False):
        plan = [0] * T
        for t in (sites["E"][:k], [j for j in sites["M"] if j % 5][:k]):
            assert len(t) == k
            for j in t:
                plan[j - 1] = -1
        if goal == "both":
            for j in even[-x:]:
                plan[j - 1] = 1
        if goal == "action":
            plan[even[-x] - 1] = 1
        KQ = [j for j in Q if j % 5][:k]
        rest = [j for j in Q if j not in KQ]
        for j in KQ:
            plan[j - 1] = -1
        for j in rest[:s]:
            plan[j - 1] = 3
        for j in rest[s:]:
            plan[j - 1] = {"action": 3, "point": 0, "both": 7}[goal]
        v = [-1] * k + [1] * (k - 1) + [2] * k
        if goal == "action":
            v += [7] * (3 * k)
        if goal == "point":
            v += [2] * (r - k) + [1] * (r - k + 1)
        if goal == "both":
            v += (
                ([2] * (r - k) + [7] * (k + s))
                if late
                else ([7] * (k + s) + [2] * (r - k))
            )
        for j, b in zip(U, v, strict=False):
            plan[j - 1] = b
        verify(3 * k, goal, plan, 2 * k)
        return plan

    for a in ("point", "action", "both"):
        jobs[a] = board(a)
    jobs["bothPB"] = board("both", True)

    def first(a, b):
        return next(
            j
            for j, (u, v) in enumerate(zip(jobs[a], jobs[b], strict=True), 1)
            if u != v
        )

    assert first("point", "action") == first("point", "both") == alpha
    assert first("point", "bothPB") == min(PB)
    assert first("action", "both") == min(AB)
    return [k, alpha, PB, AB, jobs if k <= 7 else None]


def run(times=None, inputs=None):
    return [splits(k) for k in range(1, 65)]

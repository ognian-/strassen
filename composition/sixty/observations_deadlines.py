"""One noisy singleton, two ordinary acts, one spent-only act. Deadline matching."""

from collections import Counter
from itertools import product
from random import Random

from ..fiftysix import markerdates as old


def match(domains):
    """Cover every job by a distinct allowed slot. No marker is silently reused."""
    used = {}

    def augment(i, seen):
        for slot in domains[i]:
            if slot in seen:
                continue
            seen.add(slot)
            if slot not in used or augment(used[slot], seen):
                used[slot] = i
                return True
        return False

    if all(augment(i, set()) for i in sorted(domains, key=lambda i: len(domains[i]))):
        return {i: slot for slot, i in used.items()}


def calendar(D, h, allow=True):
    """Find a negative schedule. Special slots can host a payment exactly at expiry."""
    n = len(D)
    if any(all(v[a] >= 0 for v in D) for a in range(2)):
        return [], []
    first = [max(v[:2]) for v in D]
    last = [max(v) for v in D]
    # At zero time any clean marker can answer truthfully and needs an ordinary act.
    if min(first) < 1:
        return None
    for end in range(1, min(2 * n, h + 1)):
        for act in range(3):
            dead = {i for i in range(n) if D[i][act] < end}
            if (
                len(dead) == n
                or 2 * len(dead) > end
                or (act == 2 and n + len(dead) > end)
            ):
                continue
            for z in range(n):
                again = z in dead
                if not again and (act != 2 or first[z] < end):
                    continue
                if again and last[z] < end:
                    continue
                special = sorted(t for t in set(first + last) if t < end and allow)
                # With no selected common act at a date only strictly slack tasks fit.
                choices = [
                    [-1]
                    + [
                        a
                        for a in range(3)
                        if any(
                            v[a] == t and (last[i] == t or a < 2 and first[i] == t)
                            for i, v in enumerate(D)
                        )
                    ]
                    for t in special
                ]
                for marks in product(*choices):
                    policy = {
                        t: a for t, a in zip(special, marks, strict=True) if a >= 0
                    }
                    # A second final test can finish with additional truthful slots.
                    finish = (
                        [(end, -1)]
                        if not again
                        else product(range(end, min(h, end + n - 1) + 1), range(3))
                    )
                    for stop, yes in finish:
                        jobs = {}
                        for i, v in enumerate(D):
                            due = min(
                                [end] + [t for t, a in policy.items() if v[a] < t]
                            )
                            if i == z and not again:
                                jobs[i, 1] = [end] if due == end else []
                            else:
                                slots = [
                                    t
                                    for t in range(1, due)
                                    if first[i] > t
                                    or (first[i] == t and policy.get(t, 2) < 2)
                                ]
                                if i not in dead and due == end and act != 2:
                                    if v[yes] >= stop:
                                        continue
                                    slots.extend(range(end + 1, min(stop, last[i]) + 1))
                                jobs[i, 1] = slots
                            if i in dead:
                                if i == z:
                                    jobs[i, 2] = [end]
                                    if v[yes] < stop:
                                        jobs[i, 3] = list(
                                            range(end + 1, min(stop, last[i]) + 1)
                                        )
                                else:
                                    jobs[i, 2] = [
                                        t
                                        for t in range(1, end)
                                        if t < last[i]
                                        or (
                                            t == last[i]
                                            and t in policy
                                            and v[policy[t]] >= t
                                        )
                                    ]
                        found = match(jobs)
                        if found is not None:
                            word = [
                                i
                                for (i, _), t in sorted(
                                    found.items(), key=lambda kv: kv[1]
                                )
                                if t <= end
                            ]
                            assert verify(D, h, word)
                            return word, sorted(policy.items())
    return None


def verify(D, h, word):
    """Independent truthful test on each positive branch of the proposed word."""

    def ordinary(S, t):
        return any(all(D[i][j] >= t for i in S) for j in (0, 1))

    def truthful(S, t):
        for e in range(t, min(h + 1, t + len(S))):
            for j in range(3):
                forced = sorted(max(D[i]) for i in S if D[i][j] < e)
                if len(forced) <= e - t and all(
                    d >= t + k for k, d in enumerate(forced, 1)
                ):
                    return True
        return False

    C = set(range(len(D)))
    L = set()
    for t, i in enumerate(word, 1):
        if t > h:
            return False
        if i in C:
            if not (ordinary(C, t) or (ordinary([i], t + 1) and truthful(C, t + 1))):
                return False
            C.remove(i)
            L.add(i)
        elif i in L:
            if not truthful(C | {i}, t):
                return False
            L.remove(i)
        else:
            return False
    return bool(C or L) and (
        ordinary(C | L, len(word)) or (not C and truthful(L, len(word)))
    )


def run():
    rng = Random(601)
    tally = Counter()
    witness = []
    for n in range(2, 8):
        for j in range(110):
            h = rng.randrange(2, 2 * n + 1)
            D = tuple(
                tuple(rng.choice([-1, *range(1, h + 1)]) for _ in range(3))
                for _ in range(n)
            )
            ok = old.success(D, h)
            w = calendar(D, h)
            assert (w is not None) == ok, (D, h, w)
            slack = w is not None and (not w[1] or calendar(D, h, False) is not None)
            tally[n, int(ok), int(slack)] += 1
            if ok and not slack and len(witness) < 6:
                witness.append([D, h, w])
    collision = []
    for k in range(1, 5):
        cases = [
            ((4, -1, 4), (k, -1, 4), (-1, 4, -1), (-1, 4, 4)),
            ((4, -1, -1), (k, -1, 4), (-1, 4, 4), (-1, 4, 4)),
        ]
        dates = [[calendar(D, 4), calendar(D, 4, False)] for D in cases]
        assert [x[0] is not None for x in dates] == [k == 4, k >= 2]
        collision.append([k, dates])
    urgent = []
    for m in (3, 6, 12, 24):
        D = old.deadlines(old.family(m), 100 * m, 1, 2 * m + 1)
        w = calendar(D, 2 * m + 1)
        assert w and not calendar(D, 2 * m)
        urgent.append([m, w])
    width = []
    for m in (2, 3, 14, 40):
        D = tuple(
            x
            for i in range(m)
            for x in ((2 * m + 1, i or -1, m - i), (i or -1, 2 * m + 1, m - i))
        )
        w = calendar(D, 2 * m + 1)
        assert w and not w[1] and not calendar(D, 2 * m)
        width.append([m, w])
    tight = []
    for m in (2, 3, 4):
        D = tuple((2 * i, -1, 2 * i) for i in range(1, m + 1)) + (
            (-1, 2 * m, 2 * m),
        ) * (2 * m + 1)
        w = calendar(D, 2 * m)
        assert w and not calendar(D, 2 * m, False)
        tight.append([m, w])
    return {
        "control": collision,
        "counts": sorted([*k, v] for k, v in tally.items()),
        "urgent": urgent,
        "essential": witness,
        "width": width,
        "tight": tight,
    }

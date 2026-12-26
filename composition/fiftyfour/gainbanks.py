"""Reprice every ban, forced loss pair and legal upgrade of a forced row."""

from collections import Counter
from itertools import combinations

from gmpy2 import mpq as Q
from gmpy2 import mpz as Z

from ..fiftythree.foxfaces import formula
from ..fortyseven.common import get
from ._takeover import bank, coefficient, decimal, dot, order, vertices
from .common import old


def levelprice(u, r, base, t=0):
    # Literal surviving support at a specified gain with no duplicate row.
    K, A, _ = bank()
    v = [abs(dot(f, u)) for f in K]
    v.extend(abs(dot(A[i], u)) for i in base if i != r)
    assert r in base
    v.append(t)
    v.sort(reverse=True)
    return Q(v[4], v[0])


def shifted(u, p, r, d):
    f = bank()[1][r]
    return (
        Q(order(u, 4), p * abs(dot(f, u)))
        if not d
        else Q(order(u, 4) / p - abs(dot(f, u)), -bank()[0][8][0] * (u[1] - u[2]))
    )


def unit(k, r, p):
    # First lambda for which the threshold is attained at gain one.
    L = [coefficient(bank()[1][r], u, k) for u in vertices(k)]
    t, i = min(((1 / p - b) / m, i) for i, (m, b) in enumerate(L) if m > 0)
    assert t > 0 and [j for j, (m, b) in enumerate(L) if p * (b + t * m) >= 1] == [i]
    return decimal(t), i


def run(times, inputs):
    panel = get("takeover", inputs)
    K, A, B = bank()
    profiles = old("foxfaces")
    ledger = old("fox")
    result = []
    old_tests = Counter()
    all_pairs = []
    for face in profiles["active"]:
        j = face["level"]
        p = Q(ledger["levels"][j][0])
        u = tuple(Z(x) for x in face["point"])
        top = order(u, 1)
        V = [abs(dot(f, u)) for f in K + A]
        above = [i - 18 for i, v in enumerate(V) if v > p * top]
        tied = [i - 18 for i, v in enumerate(V) if v == p * top]
        M = {i for i in above if i >= 0}
        assert (
            sum(i < 0 for i in above) == 4
            and sorted(M) == face["higher"]
            and tied == face["tied"]
        )
        H = sum(1 << j for j in M)
        good = [b for b, v in enumerate(B) if not v & H]
        assert good == face["activeBanks"] and good
        assert Q(panel["fourth"][0]) > p
        classes = Counter()
        winners = Counter()
        for ban, i, n, core, _, purchase in ledger["bans"]:
            if i != j:
                continue
            rule, f, h, count = formula(set(ban))
            forced = M - set(ban)
            assert i == rule and n == count and sorted(f) == core
            assert len(forced) == 2 and forced <= f and set(tied[1:]) <= f - forced
            assert not h or h & set(purchase)
            pair = tuple(sorted(forced))
            classes[pair] += 1
            winners[pair] += n
            old_tests["bans"] += 1
            old_tests["old_winners_with_repeats"] += n
            # Recheck the old admissible losses in a representative plan.
            for lost in combinations(purchase, 2):
                live = set(purchase) - set(lost)
                assert (lost == pair) == (not M & live)
                old_tests["losses"] += 1
            all_pairs.append([ban, i, list(pair), n])
        D = []
        for r in sorted(set.union(*(set(s) for s in classes))):
            a = panel["D"]["rows"][r]
            b = panel["P"]["rows"][r]
            h = Q(a["zero"])
            gain = Q(b["zero"]) / p
            x = vertices(4)[b["events"][0][0]]
            assert gain == shifted(x, p, r, False) and gain > h > 1
            assert order(x, 4) > p * order(x, 1)
            assert x != u and r != 1
            de = unit(4, r, p)
            # Even if the derivative is illegal at the new gain-only contact,
            # the ordinary numerator is valid and supplies the same equality.
            G = [gain * (1 + Q(d, 1000)) for d in (-1, 0, 1)]
            for c in G:
                assert c * abs(dot(A[r], x)) > order(x, 1)
            for pair in classes:
                if r not in pair:
                    continue
                P = next(
                    a0
                    for a1, l, _, _, _, a0 in ledger["bans"]
                    if l == j and set(pair) == M - set(a1)
                )
                # When 1 can mask the fourth, its absence is the only
                # extra requirement on loss and bank at this vertex.
                exclude = abs(dot(A[1], x)) > order(x, 4)
                S = next(z for z in B if not z & 2)
                voters = {i for i in range(36) if S >> i & 1}
                for loss in combinations(P, 2):
                    if r in loss:
                        continue
                    O = voters | (set(P) - set(loss))
                    ok = not (exclude and 1 in O)
                    for d, s in enumerate(G):
                        t = levelprice(x, r, O, s * abs(dot(A[r], x)))
                        assert (t == Q(b["zero"]) / s) == ok
                        if ok:
                            assert (t > p, t == p, t < p) == (d == 0, d == 1, d == 2)
                        old_tests["literal_adjacent"] += 1
            D.append(
                {
                    "row": r,
                    "first": decimal(h),
                    "binding": str(gain),
                    "gain": decimal(gain),
                    "lambda_at_one": de,
                    "max_at_one": unit(1, r, Q(1)),
                }
            )
        result.append(
            {
                "level": j,
                "price": str(p),
                "banks": len(good),
                "pairs": [[list(z), n, winners[z]] for z, n in sorted(classes.items())],
                "upgrades": D,
            }
        )
    assert len({tuple(b) for b, *_ in all_pairs}) == len(all_pairs) == 667
    return {"audit": dict(old_tests), "prices": result, "ban_pairs": all_pairs}

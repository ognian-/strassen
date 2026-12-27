"""A finite two-byte control. The only arithmetic records are the 6,544 supplied tuples."""

from bisect import bisect_left
from collections import Counter
from hashlib import sha256
from itertools import combinations_with_replacement
from math import comb, prod

P = (
    2,
    3,
    5,
    7,
    11,
    13,
    17,
    19,
    23,
    29,
    31,
    37,
    41,
    43,
    47,
    53,
    59,
    61,
    67,
    71,
    73,
    79,
    83,
    89,
    97,
    101,
    103,
    107,
    109,
    113,
    127,
    131,
)
N = 1 << 16


def records():
    rows = []
    for k in (1, 2, 3):
        for t in combinations_with_replacement(range(1, 33), k):
            rows.append((prod(P[i - 1] for i in t), t))
    rows.sort()
    assert len(rows) == len(dict(rows)) == 6544 and rows[-1][0].bit_length() == 22
    return rows


def gamma(e):
    z = 2 * e + 1 if e >= 0 else -2 * e
    return "0" * (z.bit_length() - 1) + format(z, "b")


def gain_sum(b):
    # Total possible saving from one centre on the whole integer line, in bits.
    return sum((2 << ((15 - b - t) // 2)) - 1 for t in range(1, 16 - b))


def pieces(active):
    groups = []
    for x in active:
        if groups and x <= groups[-1][-1] + 2:
            groups[-1].append(x)
        else:
            groups.append([x])
    return groups


def local(group):
    """Retain the previous two widths, and the total Kraft units modulo twelve."""
    states = {(0, 0, 0): (0, 0, ())}
    for x in range(group[0], group[-1] + 3):
        options = (0, 1, 2, 4, 8) if x in group else (0,)
        nxt = {}
        for (u, v, t), (value, load, plan) in states.items():
            for w in options:
                # Close the reward at x-1 after deciding x. Prices 14,13,12,11.
                gain = max(v.bit_length(), u.bit_length() - 2, w.bit_length() - 2)
                k = v, w, (t + w) % 12
                cand = (
                    value + 6 * gain - 5 * w,
                    load + w,
                    plan + ((w,) if x in group else ()),
                )
                if k not in nxt or cand > nxt[k]:
                    nxt[k] = cand
        states = nxt
    return {t: v for (a, b, t), v in states.items()}


def prefix(active):
    """Upper bound by residue and an attaining code with exactly full Kraft sum."""
    assert active[0] == 2 and active[-1] == 65533
    # Positive widths below 10 are dominated for the adjusted score.
    assert max(6 * gain_sum(b) - 5 * (1 << (14 - b)) for b in range(10)) < -6
    groups = pieces(active)
    dp = {0: 0}
    plan = {}
    for g in groups:
        table = local(g)
        nxt = {}
        for a, b in dp.items():
            for t, (value, _, _) in table.items():
                z = (a + t) % 12
                if z not in nxt or b + value > nxt[z]:
                    nxt[z] = b + value
        dp = nxt
        plan.update(zip(g, max(table.values())[2]))
    values = [dp[i] for i in range(12)]
    assert max(values) == 29512 and sum(plan.values()) == 12418
    assert (values[4] + 5 * 16384) // 6 == 18571 and (
        values[3] + 5 * 16383
    ) // 6 == 18570
    # Account for any spare units, including a positive subtree for unused names.
    full = [((values[s % 12] + 5 * s) // 6, s) for s in range(16385)]
    assert max(full) == (18571, 16384) and max(full[:-1]) == (18570, 16383)

    assert [plan[x] for x in (158, 159, 161)] == [4, 0, 4]
    plan[159], plan[161] = 2, 8
    isolated = [
        x
        for j, x in enumerate(active[1:-1], 1)
        if min(active[j + 1] - x, x - active[j - 1]) >= 7
    ]
    assert len(isolated) >= 330
    for x in isolated[:330]:
        assert plan[x] == 4
        plan[x] = 16
    assert sum(plan.values()) == 16384
    best = {x: 15 - w.bit_length() for x, w in plan.items() if w}
    return best, {
        "blocks": len(groups),
        "largest": max(map(len, groups)),
        "adjusted_scores": values,
        "ten_bit_first_last": [isolated[0], isolated[329]],
        "isolated_interior": len(isolated),
    }


def fixed(active):
    best = []
    for x in active:
        if not best or x >= best[-1] + 3:
            best.append(x)
    assert len(best) == 2849
    return {x: 11 for x in best[:2048]}


def canonical(lengths):
    i = prev = 0
    code = {}
    for x, b in sorted(lengths.items(), key=lambda t: (t[1], t[0])):
        i <<= b - prev
        assert 0 <= i < 1 << b
        code[x] = format(i, f"0{b}b")
        i += 1
        prev = b
    return code


def graded(rows):
    out = {}
    for x, t in rows:
        k = len(t)
        count = comb(31 + k, k)
        rank = sum(comb(i + j - 2, j) for j, i in enumerate(t, 1))
        assert 0 <= rank < count
        out[x] = ("0", "10", "11")[k - 1] + format(
            rank, f"0{(count - 1).bit_length()}b"
        )
    return out


def books(rows, active, best):
    full = best.copy()
    extra = min(x for x, b in full.items() if b == 13)
    full[extra] = 14
    full.update({x: 26 for x, _ in rows if x not in full})
    assert sum(1 << (26 - b) for b in full.values()) <= 2**26
    return {
        "joint": canonical({x: 13 for x, _ in rows}),
        "graded": graded(rows),
        "truncated": canonical(
            {x: 12 if i < 1648 else 13 for i, (x, _) in enumerate(rows)}
        ),
        "inside": canonical({x: 12 for x in active}),
        "spaced": canonical(fixed(active)),
        "variable": canonical(best),
        "all_names": canonical(full),
        "grid": canonical({x: 12 for x in range(8, N, 16)}),
    }


def trie(code):
    root = {}
    for x, label in code.items():
        t = root
        for c in label:
            if "end" in t:
                raise ValueError("address has a shorter prefix")
            t = t.setdefault(c, {})
        if t:
            raise ValueError("duplicate or prefix")
        t["end"] = x
    return root


def decode(raw, count, code):
    """Decode count blocks and accept only the unique terminal byte padding."""
    if count < 0:
        raise ValueError("negative count")
    stream = "".join(f"{z:08b}" for z in raw)
    j = 0

    def take(n):
        nonlocal j
        j += n
        if j > len(stream):
            raise ValueError("short input")
        return stream[j - n : j]

    out = bytearray()
    head = trie(code)
    for _ in range(count):
        if take(1) == "0":
            x = int(take(16), 2)
        else:
            t = head
            while "end" not in t:
                t = t.get(take(1))
                if t is None:
                    raise ValueError("unused index")
            k = 0
            while take(1) == "0":
                k += 1
                if k > 22:
                    raise ValueError("oversized correction")
            n = int("1" + take(k), 2)
            x = t["end"] + (n // 2 if n % 2 else -(n // 2))
        if not 0 <= x < N:
            raise ValueError("outside two bytes")
        out.extend(x.to_bytes(2, "big"))
    if stream[j:] != "0" * ((-j) % 8):
        raise ValueError("spurious data")
    return bytes(out)


def pack(bits):
    return (
        int(bits + "0" * ((-len(bits)) % 8), 2).to_bytes((len(bits) + 7) // 8, "big")
        if bits
        else b""
    )


def best_rows(code):
    # Every name whose charge is at most that of a literal, including all ties.
    costs = [17] * N
    winners = [[] for _ in range(N)]
    for x, label in code.items():
        b = len(label)
        if b > 15:
            continue
        r = (1 << ((15 - b) // 2)) - 1
        scores = [1 + b + len(gamma(d)) for d in range(-r, r + 1)]
        assert scores[0] <= 17 < 1 + b + len(gamma(r + 1))
        for y in range(max(0, x - r), min(N, x + r + 1)):
            a = scores[y - x + r]
            if a < costs[y]:
                costs[y] = a
                winners[y].clear()
            if a == costs[y]:
                winners[y].append(x)
    return costs, winners


def audit(code):
    costs, all_best = best_rows(code)
    available = sorted(code)
    words = []
    ties = Counter()
    first = None
    misses = nearest_cost = 0
    addresses = corrections = 0
    for y, cost in enumerate(costs):
        names = sorted(all_best[y])
        ties[len(names) + int(cost == 17)] += 1
        if cost == 17:
            word = "0" + f"{y:016b}"
        else:
            x = min(names, key=lambda z: (abs(z - y), z))
            error = gamma(y - x)
            word = "1" + code[x] + error
            addresses += len(code[x])
            corrections += len(error)
        assert len(word) == cost
        words.append(word)
        j = bisect_left(available, y)
        around = available[max(0, j - 1) : j + 1]
        d = min(abs(x - y) for x in around)
        other, z = min(
            (1 + len(code[x]) + len(gamma(y - x)), x) for x in around if abs(x - y) == d
        )
        paid = min(17, other)
        assert paid >= cost
        nearest_cost += paid
        if cost < paid:
            if first is None:
                first = [y, z, other, names, cost, word]
            misses += 1
    bits = "".join(words)
    assert len(bits) == sum(costs) == N + 16 * costs.count(17) + addresses + corrections
    raw = pack(bits)
    assert decode(raw, N, code) == b"".join(y.to_bytes(2, "big") for y in range(N))
    return {
        "widths": sorted(Counter(map(len, code.values())).items()),
        "bits": len(bits),
        "bytes": len(raw),
        "sha256": sha256(raw).hexdigest(),
        "winning_lengths": sorted(Counter(costs).items()),
        "count_with_literal_tie": sum(
            c == 17 and bool(a) for c, a in zip(costs, all_best)
        ),
        "optimum_counts": sorted(ties.items()),
        "address_bits": addresses,
        "correction_bits": corrections,
        "nearest_capped_bits": nearest_cost,
        "nearest_misses": misses,
        "first": first,
    }


def run():
    rows = records()
    active = [x for x, _ in rows if x < N]
    best, certificate = prefix(active)
    scores = {name: audit(code) for name, code in books(rows, active, best).items()}
    assert scores["graded"]["first"][0] == 4
    observed = {name: N * 17 - a["bits"] for name, a in scores.items()}
    for name, g in (
        ("joint", 6810),
        ("inside", 15975),
        ("spaced", 16384),
        ("variable", 18571),
        ("all_names", 18570),
        ("grid", 20480),
    ):
        assert observed[name] == g
    ring = sorted(
        (P[0] * x + s, j, s) for j, x in enumerate(P[1:9], 2) for s in (-1, 1)
    )
    assert len({x for x, _, _ in ring}) == 16 and ring[-1][0] < 64
    return {
        "ring": ring,
        "upper": [(b, gain_sum(b) * (1 << b)) for b in range(16)],
        "extremes": [
            len(rows),
            len(active),
            active[-1],
            rows[len(active)][0],
            rows[-1][0],
        ],
        "certificate": certificate,
        "formats": scores,
    }

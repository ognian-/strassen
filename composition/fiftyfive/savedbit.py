"""One destination-depth bit bought before the reward is disclosed."""

from hashlib import sha256
from itertools import combinations_with_replacement, product
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftyfour.founders import (
    COHORTS,
    MORE,
    REWARDS,
    R,
    bound,
    gross,
    literal,
    read,
    replay,
)
from ..fiftyfour.native38 import LATEST, unroll
from ..fortyseven.common import past

THRESHOLDS = [[6, 11, 1], [9, 17, 1], [10, 17, 1], [12, 96, 1]]
ALL = (*COHORTS, *MORE, LATEST)
WORDS = tuple(product((0, 1), repeat=4))


def policy(quote):
    # The physical first read is destination depth less one. Gains, joins
    # and quotes on an action are hidden until after acceptance.
    return (0, int(quote <= 15), int(quote <= 15), 1)


def crossing(premium, improvement):
    return premium // improvement + 1 if improvement > 0 else None


def front(costs):
    # Arbitrary deterministic partitions, including ones splitting a tie.
    # Sort groups by their mean before the exchange argument.
    n = len(costs)
    s = sum(costs)
    p = 0
    data = []
    for k, c in enumerate([0, *sorted(costs)]):
        p += c
        gain = [
            max(0, 2 * r * k - p)
            + max(0, 2 * r * (n - k) - (s - p))
            - max(0, 2 * r * n - s)
            for r in REWARDS
        ]
        assert gain[0] == gain[-1] == 0
        data.append([k, *gain[1:3]])
    return [
        t
        for t in data
        if not any(a >= t[1] and b >= t[2] and a + b > sum(t[1:]) for _, a, b in data)
    ]


def worst(net, words):
    # The challenger can choose a different reward per start *after* seeing
    # the bit map. The benchmark still has a single action for each reward.
    def offer(c):
        delta = [
            [(b - a) * g for a, b, g in zip(w, c, v, strict=True)]
            for w, v in zip(words, net, strict=True)
        ]
        return [
            sum(map(max, delta)),
            list(c),
            [REWARDS[d.index(max(d))] for d in delta],
        ]

    return max(offer(c) for c in WORDS)


def robust(net):
    # Minimize regret against a perfect decoder. The reward may depend
    # on the individual address. For fixed words, optimize each row alone.
    losses = [
        [max(max(0, g) - g * a for g, a in zip(v, w, strict=True)) for v in net]
        for w in WORDS
    ]
    return min(
        [
            sum(map(min, zip(losses[i], losses[j], strict=True))),
            list(WORDS[i]),
            list(WORDS[j]),
        ]
        for i, j in combinations_with_replacement(range(len(WORDS)), 2)
    )


def score(rows):
    n = len(rows)
    baseline = gross(rows, THRESHOLDS)
    actions = [r[-1][0] for r in rows]
    costs = [a[3] + a[5] for a in actions]
    assert all(
        12 <= c <= 24 and a[-1] == [1, c - 3] and a[1] == 2 and a[5] == 1
        for a, c in zip(actions, costs, strict=True)
    )
    net = [[2 * r - c for r in REWARDS] for c in costs]
    words = [policy(a[-1][1]) for a in actions]
    low = sum(w[1] for w in words)
    bills = []
    for j, (r, h, buy, old, best, one, two, first, last, exact) in enumerate(baseline):
        delta = sum(w[j] * v[j] for w, v in zip(words, net, strict=True))
        assert first == last and two == one - first
        other = buy - delta
        assert (r in (6, 12) and delta == best) or (
            r in (9, 10) and delta - best == min(delta, -other)
        )
        bills.append(
            [
                r,
                h,
                buy,
                old,
                best,
                one,
                two,
                first,
                exact,
                delta,
                delta - 2 * n,
                delta - best,
                delta - old,
            ]
        )
    vsbest = sum(b[-2] for b in bills)
    vsold = sum(b[-1] for b in bills)
    profile = front(costs)
    assert max(a + b for k, a, b in profile) >= vsbest
    regress = sum(
        max(max(0, g) - g * a for g, a in zip(v, w, strict=True))
        for v, w in zip(net, words, strict=True)
    )
    return {
        "n": n,
        "low": low,
        "bills": bills,
        "once_each": [vsbest - 2 * n, vsold - 2 * n],
        "sixteen_each": [16 * vsbest - 2 * n, 16 * vsold - 2 * n],
        "cross": [
            crossing(2 * n, x)
            for x in [vsbest, vsold, max(a + b for k, a, b in profile)]
        ],
        "pareto": profile,
        "strict": [min(costs) < 18, 19 in costs, max(costs) > 20],
        "after": [worst(net, words), regress, robust(net)],
    }


def archive():
    a, b, c, d, e = [
        past(i, p)
        for i, p in [
            (47, "founders"),
            (52, "founders"),
            (53, "founders"),
            (54, "founders"),
            (54, "native38"),
        ]
    ]
    return [
        a["rows"],
        b["rows"],
        b["repeat_rows"],
        *[g[-1] for g in c["cohorts"]],
        *[g["rows"] for g in d["cohorts"]],
        e["rows"],
    ], d["pins"] | e["pins"]


def run(times, inputs):
    hist, pins = archive()
    src = past(47, "founders")["pins"]
    keys = set()
    seeds = set()
    samples = []
    pooled = [[], [], []]
    for j, (key, registered) in enumerate(zip(ALL, hist, strict=True)):
        with TemporaryDirectory() as d:
            base = R / key
            if j >= 8:
                unroll(key, d)
                base = Path(d)
            root = base / ("temporal/founders/temporal" if j >= 5 else "temporal")
            tables = []
            for f in sorted(root.glob("prefix-*/native.tsv")):
                assert (
                    sha256(f.read_bytes()).hexdigest()
                    == pins[key + "/" + str(f.relative_to(base))]
                )
                tables.extend(read(f))
            X = {t["key"] for t in tables}
            Y = {t["seed"] for t in tables}
            assert len(X) == len(tables) == 120 and len(Y) == 40
            assert X.isdisjoint(keys) and Y.isdisjoint(seeds)
            keys.update(X)
            seeds.update(Y)
            data = replay(times, inputs, root, bound)
            assert all(
                data["pins"][k] == src[k]
                for k in ("a15_founder", "t18_founder_addresses", "t18_founder_predict")
            )
            rows = data["result"]["history"]["rows"]
            assert (
                rows == registered
                and {r[0].removesuffix("-de-novo") for r in rows} == Y
            )
            verified = (
                sum(x[-1] for x in literal(root, rows, tables)) if j >= 7 else None
            )
            lanes = [rows, rows[:32], rows[32:]]
            for part, L in zip(pooled, lanes, strict=True):
                part.extend(L)
            samples.append([key, verified, [score(t) for t in lanes]])
    return {
        "keys": len(keys),
        "seeds": len(seeds),
        "cohorts": samples,
        "pooled": [score(t) for t in pooled],
    }

"""Reprice a first address on T35–37. Count the cost of retaining its answer."""

import subprocess as sp
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftythree.founders import COHORTS, R, bound, read, replay, score
from .common import past

MORE = ("larch3-A35-B35.uaa3dHT0", "larch3-A36-B36.csBR6g6O", "larch3-A37-B37.6OgQcjBT")
REWARDS = (6, 9, 10, 12)


def gross(data, thresholds):
    ts = score(data, thresholds)
    result = []
    for reward, h, _, t, a in ts:
        buy, first, last, one, two = t[:5]
        base = buy if reward >= 10 else 0
        result.append(
            [
                reward,
                h,
                buy,
                base,
                max(0, buy),
                one,
                two,
                first,
                last,
                sum(max(0, x[1]) for x in a),
            ]
        )
    return result


def view(prices, cuts):
    rewards = REWARDS
    # Public bins. A buy instruction for a bin is optimal above its mean.
    groups = [[] for _ in range(len(cuts) + 1)]
    for v in prices:
        groups[sum(v > k for k in cuts)].append(v)
    gains = []
    for reward in rewards:
        gains.append(sum(max(0, len(g) * 2 * reward - sum(g)) for g in groups))
    return [sum(gains), gains, list(map(len, groups))]


def bands(prices):
    choices = sorted(set(prices))[:-1]
    result = []
    for n in range(4):
        candidates = [(view(prices, k)[0], k) for k in combinations(choices, n)]
        if candidates:
            val = max(v for v, k in candidates)
            cuts = [k for v, k in candidates if v == val]
            result.append([n, val, cuts, view(prices, cuts[0])])
    return result


def price(rows, thresholds, trained):
    groups = {}
    for name, lane in [("all", rows), ("earlier", rows[:32]), ("reserve", rows[32:])]:
        v = [x[-1][0] for x in lane]
        costs = [x[3] + x[5] for x in v]
        assert all(
            x[1] == 2 and x[5] == 1 and x[-1][0] == 1 and x[-1][1] + 2 == x[3]
            for x in v
        )
        mean = Fraction(sum(costs), len(costs))
        gap = sum(max(mean - z, 0) for z in costs)
        answer = bands(costs)
        assert answer[-1][1] == sum(max(0, 2 * r - z) for z in costs for r in REWARDS)
        groups[name] = {
            "costs": sorted(Counter(costs).items()),
            "prices": gross(lane, thresholds),
            "best": answer,
            "prior_bins": [[k, view(costs, k)] for k in trained],
            "cross": str(mean / 2),
            "max_value": str(gap),
            "per_read": str(gap / len(costs)),
        }
    return groups


def literal(root, rows, tables):
    # Compare the native *first* action, including regenerated name.
    from a15_founder import Experiment, parse
    from t18_founder_addresses import Shape, apply

    e = Experiment(R)
    actual = {(x["seed"], int(x["step"])): x for x in tables}
    get = lambda name: [
        x for file in sorted(root.glob(f"prefix-*/{name}.tsv")) for x in read(file)
    ]
    pledged = {}
    for x in get("pledges"):
        key = x["seed"]
        addr = [int(x[p], 16) for p in ("m", "d", "x")]
        assert x["source"] == actual[key, 0]["key"]
        assert pledged.setdefault(key, addr) == addr
    actions = {x["seed"]: x for x in get("actions")}
    rem = []
    for name, *_, data in rows:
        t = data[0]
        s = name.removesuffix("-de-novo")
        a = actions[s]
        base = actual[s, 0]
        q = Shape(e, parse(base["clades"])).render(e)
        fee = e.score(q)
        assert q.key.hex() == base["key"]
        assert bound(q, pledged[s]) == t[-1]
        paid = e.work["join"]
        child = apply(e, q, tuple(pledged[s]))
        score = e.score(child)
        assert fee - score == t[1] and e.work["join"] - paid == t[3] == int(a["joins"])
        assert [int(a["id"])] == t[4] and child.key.hex() == a["key"]
        assert score == int(actual[s, 1]["score"])
        rem.append(
            [
                s,
                int(base["group"]),
                child.key.hex(),
                int(child.key.hex() == actual[s, 1]["key"]),
            ]
        )
    assert [r[1] for r in rem] == [i // 4 for i in range(len(rows))]
    return rem


def run(times, inputs):
    z = past(47, "founders")
    prices = z["prices"][:]
    prices.insert(1, [9, 17, 1])
    assert [(r, h, j) for r, h, j, *_ in prices] == [
        (6, 11, 1),
        (9, 17, 1),
        (10, 17, 1),
        (12, 96, 1),
    ]
    pins = {}
    prior = set()
    origins = set()
    train = []
    cohorts = []
    for j, key in enumerate((*COHORTS, *MORE)):
        with TemporaryDirectory() as tmp:
            src = R / key
            if j >= 8:
                bundle = src / "packs/temporal.tar.zst"
                pins[str(bundle.relative_to(R))] = sha256(
                    bundle.read_bytes()
                ).hexdigest()
                sp.run(
                    [
                        "tar",
                        "-C",
                        tmp,
                        "--zstd",
                        "-xf",
                        bundle,
                        "--wildcards",
                        *[
                            f"temporal/founders/temporal/prefix-*/{k}.tsv"
                            for k in ("native", "pledges", "actions")
                        ],
                    ],
                    check=True,
                )
                src = Path(tmp)
            root = src / ("temporal/founders/temporal" if j >= 5 else "temporal")
            table = []
            for path in sorted(root.glob("prefix-*/native.tsv")):
                pins[key + "/" + str(path.relative_to(src))] = sha256(
                    path.read_bytes()
                ).hexdigest()
                table.extend(read(path))
            keys = {r["key"] for r in table}
            origin = {r["seed"] for r in table}
            assert (
                len(keys) == len(table)
                and origin
                and not keys & prior
                and not origin & origins
            )
            prior.update(keys)
            origins.update(origin)
            if j < 7:
                continue
            data = replay(times, inputs, root, bound)
            for k in ("a15_founder", "t18_founder_addresses", "t18_founder_predict"):
                assert data["pins"][k] == z["pins"][k]
            pins.update({k: v for k, v in data["pins"].items() if "prefix-" not in k})
            starts = data["result"]["history"]["rows"]
            assert (
                len(starts) == sum(t["step"] == "0" for t in table) == len(origin) == 40
            )
            same = literal(root, starts, table)
            panels = price(starts, prices, train)
            if not train:
                train = [x[2][0] for x in panels["all"]["best"]]
            cohorts.append(
                {"cohort": key, "rows": starts, "physical": same, "panels": panels}
            )
    return {"pins": pins, "keys": len(prior), "seeds": len(origins), "cohorts": cohorts}

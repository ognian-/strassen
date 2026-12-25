"""T38 native transfers. Price constrained public instructions and deferred bits."""

from hashlib import sha256
from pathlib import Path
from tarfile import open as tar_open
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from .common import past
from .founders import (
    COHORTS,
    MORE,
    REWARDS,
    R,
    bound,
    literal,
    price,
    read,
    replay,
    score,
)

LATEST = "larch3-A38-B38.XgXx0aFq"
RECEIPTS = [
    "105e934b63d996d316538f2c3f1baec073c8993195d7a820ff048a4436706590",
    "3f868e8892442f0881db9c116eed5a778d8c8f947ef71a795c5904dfa5c7a612",
    "34e95306f70cb2189d54ec5787168c35ee287c1e936e485f609411aabc472359",
]


def unroll(key, d):
    f = R / key / "packs/temporal.tar.zst"
    idx = (*MORE[1:], LATEST).index(key)
    assert sha256(f.read_bytes()).hexdigest() == RECEIPTS[idx]
    sources = {
        f"temporal/founders/temporal/prefix-{j}/{k}.tsv"
        for j in range(10)
        for k in ("native", "pledges", "actions")
    }
    with tar_open(f, "r|zst") as archive:
        for record in archive:
            if record.name in sources:
                p = Path(d) / record.name
                assert record.isfile()
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(archive.extractfile(record).read())
                sources.remove(record.name)
    assert not sources


def retention(costs):
    n = len(costs)
    h = sum(x > 17 for x in costs)
    assert min(costs) >= 12 and max(costs) <= 24
    exact = sum(max(0, 2 * r - x) for x in costs for r in REWARDS)
    zero = sum(max(0, 2 * r * n - sum(costs)) for r in REWARDS)
    p = []
    for name in ("bit", "fixed", "serial", "written"):

        def buys(x, r, name=name):
            if r in (6, 12):
                return r == 12
            if r == 9 or name == "bit":
                return x <= 17
            return x <= 20

        value = sum((2 * r - x) * buys(x, r) for x in costs for r in REWARDS)
        # One numeric read or two separate threshold answers. A code
        # of variable length is read in start order, with no free index.
        reads = n + (h if name == "serial" else 0)
        bits = n + (n if name == "fixed" else 0 if name == "bit" else h)
        if name != "bit":
            assert value == exact
        p.append(
            [
                name,
                value,
                reads,
                bits,
                (reads + bits) // (value - zero) + 1 if value > zero else None,
            ]
        )
    # Best possible public threshold code over the support on this cohort.
    # Ignore tied quotes when assigning decisions. A fixed price band
    # crosses no strict decision threshold in any of the four rewards.
    rules = []
    for i in range(12, 21):
        for j in range(i + 1, 24):
            for first in (i, j):
                z = sum(
                    (2 * r - x) * (x <= b)
                    for x in costs
                    for r, b in zip(REWARDS, (11, i, j, 24))
                )
                if z != exact:
                    continue
                extra = sum(x > i if first == i else x <= j for x in costs)
                rules.append([extra, i, j, first])
    return [n, h, zero, exact, p, sorted(rules)]


def run(times, inputs):
    hist = past(47, "founders")
    control = get("founders", inputs)
    thresholds = [[6, 11, 1], [9, 17, 1], [10, 17, 1], [12, 96, 1]]
    keys = set()
    seeds = set()
    pins = {}
    for j, key in enumerate((*COHORTS, *MORE, LATEST)):
        with TemporaryDirectory() as d:
            base = R / key
            if j >= 8:
                unroll(key, d)
                base = Path(d)
            root = base / ("temporal/founders/temporal" if j >= 5 else "temporal")
            table = []
            for f in sorted(root.glob("prefix-*/native.tsv")):
                k = key + "/" + str(f.relative_to(base))
                stamp = sha256(f.read_bytes()).hexdigest()
                if key != LATEST:
                    assert stamp == control["pins"][k]
                else:
                    pins[k] = stamp
                table.extend(read(f))
            X = {t["key"] for t in table}
            Y = {t["seed"] for t in table}
            assert len(X) == len(table) == 120 and len(Y) == 40
            assert X.isdisjoint(keys) and Y.isdisjoint(seeds)
            keys.update(X)
            seeds.update(Y)
            if key != LATEST:
                continue
            data = replay(times, inputs, root, bound)
            for k in ("a15_founder", "t18_founder_addresses", "t18_founder_predict"):
                assert hist["pins"][k] == data["pins"][k]
            rows = data["result"]["history"]["rows"]
            verified = literal(root, rows, table)
            assert len(verified) == len(rows) == len(Y)
    V = price(rows, thresholds, [[17], [17, 20]])
    codes = []
    for A in [*[x["rows"] for x in control["cohorts"]], rows]:
        C = [t[-1][0][3] + t[-1][0][5] for t in A]
        codes.append([retention(costs) for costs in (C, C[:32], C[32:])])
    return {
        "tables": LATEST,
        "receipt": RECEIPTS[-1],
        "keys": len(keys),
        "seeds": len(seeds),
        "pins": pins,
        "rows": rows,
        "checks": verified,
        "payments": score(rows, thresholds),
        "panels": V,
        "uses": codes,
    }

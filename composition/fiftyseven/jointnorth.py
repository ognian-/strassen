"""Can two of the five-edit readers be used in the same live repair?"""

from collections import Counter
from itertools import combinations

from ..fiftyfour._rdic import Catalogue, Trial, paint
from ..fiftysix._incoming import answers, scopes
from ..fiftysix.jointread import EXAMPLES, normal
from ..fortyseven.common import get, past

REQUIRES = ("northgame",)


def trial(v, D, I, s, t):
    j, J = EXAMPLES[s]
    k, K = EXAMPLES[t]
    axes = J + K
    addresses = [list(v.snap)[i] for i in (j, k)]
    earlier = [v.trials[i][0] for i in axes]
    old = [past(56, "jointread")["tests"][q] for q in (s, t)]
    choices = [(J, K)[i] for i in (0, 1)]
    reference = []
    for a, h, record in zip(addresses, choices, old, strict=True):
        assert record["patches"] == h and not v.edges[a]
        d = []
        for m in range(32):
            active = [q for i, q in enumerate(h) if m >> i & 1]
            g = answers(D, I[a], active)
            assert [list(u) for u in g] == sorted(record["rows"][m][1])
            d.append(g)
        reference.append(d)
    fees = Counter()
    for w in range(1024):
        which = [i for i in range(10) if w >> i & 1]
        ids = [axes[i] for i in which]
        if len({earlier[i] for i in which}) != len(which):
            return [j, k, w, "same destination"]
        charge = v.evaluate(ids, require_same=True)
        if charge is None:
            return [j, k, w, "changed upstream input"]
        if charge[0] != v.extra:
            return [j, k, w, "width"]
        for a, b, q in zip(addresses, reference, (w % 32, w // 32), strict=True):
            if answers(D, I[a], ids) != b[q]:
                return [j, k, w, "readout"]
            if w == 1023 or w % 137 == 0:
                bill, incoming, live = normal(v, a, ids)
                assert bill == charge[1] and sorted(incoming) == b[q] and not live
        fees[charge[1] - v.bill - w.bit_count()] += 1
    return [j, k, 1024, sorted(fees.items())]


def readprice(T, removed):
    # Constant conditional decisions can stop after one list.
    free = []
    for i in range(2):
        fixed = 0
        for x in range(32):
            w = [x + 32 * y if not i else y + 32 * x for y in range(32)]
            z = {T[u] for u in w}
            fixed += len(z) == 1
        free.append(fixed)
    total = 512 if removed else 1024
    q = max(free)
    return [free, 2, total * (64 - q) // 32, total]


def run(times, inputs):
    panel = get("northgame", inputs)["games"]
    paint.cache_clear()
    src = Catalogue(times)
    v = Trial(src, ())
    D, I, _, _ = scopes(v)
    trials = [trial(v, D, I, s, t) for s, t in combinations(range(4), 2)]
    prices = {}
    for key, u in panel.items():
        cases = []
        for row in u["rows"]:
            T = [int(any(w & k == k for k in row["triggers"])) for w in range(1024)]
            if int(key):
                assert all(T[w] == T[w ^ 64] for w in range(1024))
            cases.append([row["cuts"], readprice(T, int(key))])
        prices[key] = cases
    return {"readers": trials, "if_joint": prices}

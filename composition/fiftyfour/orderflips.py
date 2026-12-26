"""Small changes of predecessor order on the exact chart keys, after a cold start."""

from collections import Counter, OrderedDict
from itertools import cycle, islice

from ..fiftythree._frames import FRAMES, basis, direct, expand, hot, key, physical
from ..fortyseven.common import get
from .chartlearn import mix, signature
from .common import old


def cohorts():
    result = []
    for j in (77, 0):
        addresses = {}
        for i in range(2 * FRAMES):
            X = physical(2 * FRAMES * j + i)
            S = basis(X)
            addresses.setdefault(key(S), (hot(X), key(S), direct(S)))
            if len(addresses) == 146:
                break
        assert len(addresses) == 146 and all(
            x[0] == bool(j) for x in addresses.values()
        )
        a = list(addresses.values())
        result.append((sorted(a[:73]), sorted(a[73:])))
    h, c = result
    first = h[0][:24] + c[0]
    other = h[0][24:48] + c[1]
    assert len({k for _, k, _ in first + other}) == 194
    a, b = old("metacontrol")["stress"]["words"]
    assert [list(x) for x in first] == a + b
    return first, other


def patterns():
    H = list(range(24))
    C = list(range(24, 97))
    a = H[0]
    b = C[0]
    minimum = [[a, b, b] + H[1:] + C[1:] + [a], [b, a, a] + C[1:] + [b] + H[1:]]
    before = [a, b] + C[1:-1] + H[1:12]
    after = H[12:] + [a] + C[1:-1] + [C[-1]]
    same = [before + middle + after for middle in ([C[-1], b], [b, C[-1]])]
    before = [b] + C[1:] + H[1:]
    after = H[1:] + C[1:] + [a]
    cross = [before + middle + after for middle in ([a, b], [b, a])]
    return {"minimum": minimum, "same": same, "cross": cross}


def distances(V):
    keys = sorted(set(V))
    fresh = []
    last = {}
    for i, x in enumerate(V):
        if x in last:
            j = last[x]
            others = set(V[j + 1 : i])
            marked = x < 24
            bank = 24 if marked else 72
            global_rank = len(others) + 1
            local_rank = sum((v < 24) == marked for v in others) + 1
            if (global_rank <= 96) != (local_rank <= bank):
                fresh.append(
                    [i, x, j, global_rank, local_rank, int(local_rank <= bank) * 2 - 1]
                )
        last[x] = i
    return len(keys), fresh


def replay(stream, data, q, order):
    # Buy the first q tests before consulting the bank. Verify the rest on misses.
    total = Counter()
    out = []
    for i in stream:
        X = mix(expand(data[i][1]))
        mask = signature(X)
        assert data[i][2] == (mask == 127)
        total["requests"] += 1
        for v in order[:q]:
            total["pre"] += 1
            if not (mask >> (v - 1)) & 1:
                total["bypass"] += 1
                break
        else:
            out.append(i)
    keys, diff = distances(out)
    results = []
    for split in (False, True):
        banks = [OrderedDict(), OrderedDict()]
        c = total.copy()
        for i in out:
            flag, u, answer = data[i]
            assert flag == (i < 24)
            b = int(flag and split)
            cap = 96 if not split else (24 if b else 72)
            Q = banks[b]
            c["access"] += 1
            if u in Q:
                Q.move_to_end(u)
                c["hits"] += 1
            else:
                if len(Q) == cap:
                    Q.popitem(last=False)
                    c["evict"] += 1
                m = signature(mix(expand(u)))
                result = True
                for v in order[q:]:
                    c["post"] += 1
                    if not (m >> (v - 1)) & 1:
                        result = False
                        break
                Q[u] = result
                c["writes"] += 1
            assert Q[u] == answer
        c["resident"] = sum(map(len, banks))
        c["payloadWritten"] = 14 * c["writes"]
        results.append(c)
    gain = results[1]["hits"] - results[0]["hits"]
    assert gain == sum(x[-1] for x in diff)
    return [keys, gain, diff, results]


def windows(word):
    return [list(islice(cycle(s), 4096)) for s in (word, word[24:])]


def run(times, inputs):
    order = get("chartlearn", inputs)["known"]["best"][1]
    first, data = cohorts()
    checks = []
    for w in windows(first):
        A, B = replay([first.index(x) for x in w], first, 0, order)[-1]
        checks.append([A["hits"], B["hits"]])
    assert checks == [[0, 1006], [4023, 0]]
    out = {}
    for name, pair in patterns().items():
        u, v = pair
        assert Counter(u) == Counter(v) and len(set(u)) == 97
        idx = [i for i, (x, y) in enumerate(zip(u, v, strict=True)) if x != y]
        if name != "minimum":
            assert len(idx) == 2 and idx[1] == idx[0] + 1
        trials = [[q, *[replay(w, data, q, order) for w in pair]] for q in range(7)]
        assert sorted(x[1] for x in trials[0][1:]) == [-1, 1]
        out[name] = [len(u), idx, trials]
    return {"controls": checks, "second": data, "replays": out}

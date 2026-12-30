"""Lift an actual 5V−1 entrance, and reprice use of a directory and an early signal."""

from fractions import Fraction as Q
from itertools import accumulate, product
from itertools import combinations as choose

from ..fiftyseven import movement_calendar as C
from ..fiftyseven.movement import read


def evolve(w, k0, bits):
    mod = 1 << bits
    k = k0
    R = (5 * pow(3, k, mod) - 1) % mod
    t = ""
    L = []
    P = 4
    M = 0
    for i, b in enumerate(map(int, w)):
        c = (R ^ b) & 1
        k += c - b
        t += str(c)
        u = 3**c * R + c - pow(3, k, mod) * b
        assert u % 2 == 0
        R = (u // 2) % (mod >> (i + 1))
        M = 3**c * M + (1 - c) * 2**i
        P = 3**b * P - (1 - b) * 2**i
        L.append([P, M, k, R])
    return t, L


def lift(w, cell):
    v, p, l, h = cell
    bits = len(w)
    assert bits >= 17 and w.startswith("0") and w.endswith("1") and "00" not in w
    low = 7026
    assert pow(3, low, 131072) == v
    s = w.count("1")
    rows = []
    for d, u in product(range(s - bits, s + 1), range(1 << (bits - 17))):
        x = low + (u << 15)
        t, L = evolve(w, x + d, bits)
        if L[-1][2] != x:
            continue
        P, M, _, _ = L[-1]
        assert P % 2
        n = 1 << (bits + 17)
        target = (((p + 1) << bits) - M) * pow(P + (1 << bits), -1, n) % n
        assert pow(3, x, 1 << bits) == target % (1 << bits)
        K = x
        for j in range(bits, bits + 17):
            if pow(3, K, 1 << (j + 1)) != target % (1 << (j + 1)):
                K += 1 << (j - 2)
            assert pow(3, K, 1 << (j + 1)) == target % (1 << (j + 1))
        if K + d < bits + 80:
            K += 1 << (bits + 15)
        code, proof = evolve(w, K + d, bits + 17)
        assert t == code and proof[-1] == [P, M, K, p]
        assert pow(3, K, 131072) == v
        for i, (a, b, k, _) in enumerate(proof, 1):
            assert k >= 80 and Q(4, 1000) < Q(a, 2**i) <= Q(
                a * 3**80 + b, 3**80 * 2**i
            ) < Q(545, 100)
        assert (
            Q(l, C.M.D)
            < Q(P, 1 << bits)
            <= Q(P * 3**80 + M, (1 << bits) * 3**80)
            < Q(h, C.M.D)
        )
        rows.append([K + d, K, t, P, M, target])
    return sorted(rows)


def entry():
    old = read("movement_calendar", 57)
    assert old["sharp"] == [
        C.contact(7026, 68631, Q("1.746")),
        C.contact(24946, 64535, Q("1.755")),
    ]
    cell = (124105, 68631, 22525681143168, 22582305900000)
    assert old["level5"][-1] == 1
    v, p, l, h = cell
    wins = []
    for m in range(1, 18):
        for w, x, r, a, b in C.rows(m, C.RATE, 6):
            if a >= h or b <= l:
                continue
            t = (x * v + p) % (1 << m)
            n = 0
            for _ in range(m):
                n += t % 2
                t = (3 * t + 1 if t % 2 else t) // 2
            if n >= r:
                assert w.count("1") - n == 6
                wins.append(w)
    roots = []
    for w in ("01011111010110111", "010111011110110111", "0110101111011111010111"):
        rows = lift(w, cell)
        roots.append([w, 1 << (len(w) + 15), rows])
    assert roots[-1][-1] and not any(r[-1] for r in roots[:2])
    w, _, T = roots[-1]
    result = evolve(w, T[0][0], len(w) + 17)[1]
    a, b = T[0][3:5]
    checks = [
        C.contact(7026, 68631, Q(a, 1 << len(w)) + Q(v, 10**18))["words"]
        for v in (-1, 1)
    ]
    assert checks[0] == checks[1]
    return {
        "cell": cell,
        "progressions": roots,
        "smallest": result,
        "offers": [w for w in checks[0] if w[-1] >= 0],
        "wins": wins,
    }


def calendar(n, panels):
    from ..fiftysix import hysteresis as H

    w = read("deadline", 55)["scales"][1]["word"]
    keys = {}
    for t in range(n * 3 + 1):
        keys[t] = H.levels.direct("110" * t + w)
        assert keys[t] == [24 - t, 25 - t]
    hist = {}
    edges = {}
    for fees in product(range(1, 4), repeat=n):
        t = list(accumulate(fees))
        x = [0, 44, 44]
        for a in fees:
            x = [0] + [
                min(j * a + max(x[b], 4 * (14 - j) + x[b - 1]) for j in range(4))
                for b in (1, 2)
            ]
        hits = sum(1 << j for j in t[:-1])
        for z, y, b in hist.setdefault(t[-1], []):
            if x[2] != b:
                edges.setdefault(y ^ hits, [list(z), list(fees), t[-1], b, x[2]])
        hist[t[-1]].append((fees, hits, x[2]))
    lost = []
    for panel in panels:
        mask = sum(1 << j for j in panel)
        examples = [u for e, u in edges.items() if not e & mask]
        lost.append([panel, len(examples), examples[:1]])
    family = sorted(edges, key=int.bit_count)
    core = []
    for x in family:
        if not any(x & y == y for y in core):
            core.append(x)
    for k in range(3 * n):
        good = [
            Q
            for Q in choose(range(1, 3 * n - 2), k)
            if all(x & sum(1 << j for j in Q) for x in core)
        ]
        if good:
            break
    return {"missed": lost, "obligations": len(family), "minimal": core, "optima": good}


def directory():
    from ..fiftysix import mixbank as A

    policies = read("mixbank")["policies"]
    W = A.groups()[0][2]
    assert sum(W.values()) == 17986
    old = read("movement_calendar", 57)["directory"]
    out = []
    for cap in (1424, 1488):

        def row(menu, cap=cap):
            return next(
                t
                for t in policies
                if t["menu"] == menu and t["cap"] == cap and t["train"] == 2
            )

        q = row("pages")
        pages = q["pages"]
        winner = A.price(W, list(map(tuple, pages)), [])[-1]
        assert winner == q["bills"][-1][-1]
        maximum = (cap - A.OVERHEAD) // 40
        allowance = sum(
            sorted((A.tree(k)[0] - 1 for k, h in W.items() if h > 1), reverse=True)[
                :maximum
            ]
        )
        lower = row("mixed")["bills"][-1][-1] - allowance + len(list(W.elements()))
        assert lower > winner
        baseline = next(t[3] for t in old["rows"] if t[:3] == [cap, True, 0])
        assert baseline < winner
        out.append([cap, maximum, allowance, lower, winner, pages, baseline])
    return out


def run(times, inputs):
    z = read("movement_calendar", 57)["date"]
    h = [calendar(n, z["policies"]) for n in (4, 5, 6)]
    assert [list(t) for t in h[0]["optima"]] == z["policies"]
    return {"entrance": entry(), "calendar": h, "directory": directory()}

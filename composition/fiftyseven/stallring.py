"""A marked parity experiment using alternative payments on the signed boards."""

import json
from collections import Counter
from itertools import combinations, pairwise, product

from ..fiftyfour import _signed as s
from ..fiftysix import thirdloan as t
from ..fortyseven.common import past

REQUIRES = ("turngirth",)


def instances():
    source = past(54, "stock")
    previous = past(54, "signedorder")["words"]
    words = s.source()
    p = json.loads(s.FILE.read_text())
    for name in ("508", "509", "539", "565"):
        k = int(name)
        params = s.from_inputs(source["inputs"], k)
        W, _ = s.insert(words[k], p["circuits"][name], p["pairs"])
        for g in previous[name]["groups"]:
            if not g.get("flips"):
                continue
            start = g["start"]
            U = [W[start + i] for i in g["common"]]
            base = W[:start] + U + W[start + len(U) :]
            live = s.history(*params, base)
            assert not s.ledger(base)
            for off, group, _ in g["flips"]:
                assert g["common"][off : off + 4] == group
                j = start + off
                date, h, d = live["slots"][j]
                yield k, j, params, base, (date, frozenset(h), tuple(d))


def pairset(params, root, entry):
    k, kind, x, y, u = entry
    assert kind == 2 and k == root[0]
    _, protected, T = params
    mid = t.take(T, root, entry)
    assert mid and mid[0] == k and u not in root[2]
    all0 = t.splits(u)
    out = []
    for a, b in all0:
        if {a, b} & set(protected):
            continue
        terminal = t.take(T, mid, (k, 1, u, a, b))
        if not terminal or terminal[0] != k:
            continue
        assert terminal[2] == root[2]
        q = t.take(T, terminal, (k, 2, a, b, u))
        if q != mid:
            continue
        assert t.join(a, b) == u
        out.append((a, b))
    p = (min(x, y), max(x, y))
    assert p in out
    return u, [p, *[w for w in out if w != p]], len(all0)


def edge(k, u, P, i, j):
    return [(k, 2, *P[i], u), (k, 1, u, *P[j])]


def path(k, u, P, Z):
    out = []
    for i, j in pairwise(Z):
        out.extend(edge(k, u, P, i, j))
    return out


def double(r, bits):
    assert len(bits) == r and bits[0] == 0
    z = [0]
    for h in (0, 1):
        for i, b in enumerate(bits):
            if b != h:
                z.append(r)
            z.append((i + 1) % r)
    assert len(z) == 3 * r + 1
    return tuple(z)


def turns(bits):
    return (bits[0] ^ bits[-1] ^ 1, *(x ^ y for x, y in pairwise(bits)))


def wordtrace(P, base, j, W):
    assert not s.ledger(W)
    w = base[:j] + W + base[j:]
    assert not s.ledger(w)
    r = s.history(*P, w, {j: j + len(W)})
    assert r["records"][0][:3] == [j, W[0][0], len(W)]
    return [r["peak"], r["debt"], r["records"][0][-1]]


def local(T, root, W):
    k, _H, D = root
    visits = [root]
    for e in W:
        new = t.take(T, visits[-1], e)
        assert new and new[0] == k
        visits.append(new)
    assert visits[-1] == root
    assert all(v[2] == D for v in visits[::2])
    assert len(set(visits[1::2])) == 1
    assert not s.ledger(W)
    return visits


def detail(i, name, j, params, base, root, side):
    u, P, total = pairset(params, root, base[j + side])
    k, H, _D = root
    protected, T = params[1:]
    r = len(P) - 1
    seen = {}
    for m, p in enumerate(P):
        assert not set(p) & set(protected)
        assert t.join(*p) == u
        W = path(k, u, P, (0, m, 0))
        v = local(T, root, W)
        seen[m] = sorted(v[2][1] - set(H - set(P[0])))
        assert seen[m] == sorted(p)
    assert len(set(map(tuple, seen.values()))) == len(P)
    trial = (0, *[a % 2 for a in range(1, r)])
    L = double(r, trial)
    W = path(k, u, P, L)
    visit = local(T, root, W)
    assert len(set(visit[::2])) == r + 1
    upper = wordtrace(params, base, j, W)
    short = []
    F = {}
    for B in product((0, 1), repeat=2):
        bits = (0, *B)
        code = turns(bits)
        z = double(3, bits)
        tiny = path(k, u, P, z)
        states = local(T, root, tiny)
        F[bits] = states
        if not i and not side:
            wordtrace(params, base, j, tiny)
        short.append([bits, z, code])
    assert {q[-1] for q in short} == {(0, 0, 1), (0, 1, 0), (1, 0, 0), (1, 1, 1)}
    assert len({tuple(v[2] for v in visits) for visits in F.values()}) == 1
    assert all(len({v[2 * h + 1] for v in F.values()}) == 1 for h in range(9))
    chains = []
    for a, b in combinations(sorted(F), 2):
        h = next(h for h, (x, y) in enumerate(zip(F[a], F[b], strict=True)) if x != y)
        assert h % 2 == 0 and F[a][h - 1] == F[b][h - 1]
        chains.append([a, b, h])
    return {
        "board": name,
        "offset": j,
        "side": side,
        "date": k,
        "sum": u,
        "full": total,
        "admissible": P,
        "arity": r,
        "visits": len(L),
        "distinct": len(set(visit)),
        "full_check": upper,
        "first_live_change": chains,
        "r3": short if not i and not side else None,
    }


def overlapping(params, base, j, root):
    k, _h, _d = root
    a, _, b, _ = base[j : j + 4]

    def inv(q):
        return (k, 1, q[4], q[2], q[3])

    T = params[2]
    first = t.take(T, root, a)
    second = t.take(T, first, b)
    assert first[0] == k and second and second[0] > k
    trial = [a, b, inv(a), inv(b)] * 2
    assert not s.ledger(trial)
    return [k, second[0]]


def staged(params, base, j, root):
    k, H, D = root
    assert k == 8 and len(H) == 29
    m, _, _ = t.walks(k, set(H), Counter(D), base[j : j + 4], params, True)
    for x in "AB":
        m[x.lower()] = (k, 1, m[x][4], m[x][2], m[x][3])
    start = k, H | {770323}, D
    W = [m[x] for x in "DCABabABabcd"]
    assert not s.ledger(W)
    chain = [start]
    for e in W:
        v = t.take(params[2], chain[-1], e)
        assert v and v[0] == k
        chain.append(v)
    assert chain[-1] == start and max(len(v[1]) for v in chain) == 31
    # Incoming b -> A at rest, A -> (B,a) at the first cut,
    # (B,a) -> b at the other cut. Equal subscripts are stipulated.
    accepted = []
    for A, B, C in product(range(2), repeat=3):
        if not A ^ B ^ C:
            continue
        row = []
        i = 0
        for _ in range(2):
            l = i ^ B
            h = l ^ C
            row.extend([["A", i], ["B", l], ["a", l], ["b", h]])
            i = h ^ A
        assert i == 0
        accepted.append([[A, B, C], row, int(not (B or C))])
    assert sum(r[-1] for r in accepted) == 1
    return {
        "pairs": accepted,
        "cost": sum(x[1] == 2 for x in W),
        "debts": [list(v[2]) for v in chain],
        "stock": [len(v[1]) for v in chain],
    }


def run(times, inputs):
    result = []
    bad = []
    for i, (name, j, params, base, root) in enumerate(instances()):
        for side in [0, 2]:
            result.append(detail(i, name, j, params, base, root, side))
        bad.append([name, j, *overlapping(params, base, j, root)])
        if name == 539:
            mark = staged(params, base, j, root)
    assert len(result) == 20 and len(bad) == 10
    return {"contests": result, "guards": bad, "staged": mark}

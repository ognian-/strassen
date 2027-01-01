"""One compulsory pair in the two-centre corner, through the large partial probe."""

import subprocess
import tempfile
from collections import Counter
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path

import numpy as np

from ..sixty.horizons_subtract import kernel, opposite, rank, visible
from ..sixtyone import horizons_edge as E
from ._write import emit


def sample():
    tables, data = E.menus()
    prior = E.base.old(61, "horizons_edge")
    requests = {}
    masks = []
    for b, (leaves, ledgers) in enumerate(tables.items()):
        masks.append([])
        for j, ((_, miss, _, passed), z) in enumerate(
            zip(prior[b]["obstructions"], ledgers, strict=True)
        ):
            labels = [s for s, c in enumerate(z, 1) if c and (s & 9).bit_count() % 2]
            if miss or not passed:
                masks[-1].append(0)
                continue
            assert len(labels) >= 2
            requests[b, j] = leaves, z, labels[:2]
            masks[-1].append(sum(1 << s for s in labels[:2]))
    assert len(requests) == 141
    # Keep the entire mask-one pool. For the other labels use two trial slots.
    source = Path(E.__file__).with_suffix(".cpp")
    prog = (
        source.read_text()
        .split("if(!row.example[0])")[0]
        .replace("if(x.ask>>j&1)", "if(targets[&row-&cases[0]][i]>>j&1)")
        .replace(
            "int main(){",
            "int targets[10][128]={"
            + ",".join("{" + ",".join(map(str, row)) + "}" for row in masks)
            + "}; int countslots[10][128][16]={}; int main(){",
        )
        .replace(
            "for(int i=0;i<256;i++)for(int j=0;j<(int)ext.size();j++){",
            """for(int i=0;i<256;i++){
            bool need=false;for(auto& r:cases)if(r.active[s])need=true;
            if(!need)break;
            for(int j=0;j<(int)ext.size();j++){""",
        )
    )
    prog += """
        int b=&row-&cases[0];
        auto [u,v,m]=ext[j];
        while(live){
            int h=lead(live);live^=Word(1)<<h;
            cout<<b<<" "<<h<<" "<<s<<" "<<i<<" "<<u<<" "<<v<<" "<<m<<" "<<z<<"\\n";
            if(s!=1 && ++countslots[b][h][s]==2)row.active[s]^=Word(1)<<h;
        }
    }}}}}
    """
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "probe"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-xc++",
                "-I",
                str(source.parent),
                "-O3",
                "-",
                "-o",
                str(path),
            ],
            check=True,
            text=True,
            input=prog,
        )
        records = subprocess.run(
            [str(path)], check=True, text=True, input=data, capture_output=True
        ).stdout
    slots = {}
    for line in records.splitlines():
        b, h, *R = map(int, line.split())
        leaves, z, _ = requests[b, h]
        s, n, counts, _key, u, v = E.state(R)

        def decode(w, n=n, counts=counts, leaves=leaves):
            index = 4 + 2 * n
            a = w & ((1 << index) - 1)
            M = list(counts)
            for i, t in enumerate(leaves, 10):
                if M[t]:
                    a |= ((w >> index) & 1) << i
                    index += 1
                    M[t] -= 1
            assert not any(M)
            return a

        slots.setdefault((b, h, s), []).append((s, decode(u), decode(v)))
    return requests, slots


@lru_cache(None)
def tables(leaves, k):
    o, j = divmod(k, 9)
    L, P, Q = opposite.maps()[j]
    idx = [((i // 2 + 2 * (i % 2)) if o >= 4 else i) ^ (o % 4) for i in range(4)]
    L = L[idx]
    if o >= 4:
        L, P, Q = L.transpose(0, 2, 1), Q.T, P.T
    D = np.array(
        [
            sum((L[j] for j in range(4) if s >> j & 1), np.zeros_like(L[0])) % 2
            for s in range(16)
        ]
    )
    I = np.eye(len(L[0]), dtype=int)
    A = [I] * 10 + [kernel(L[t ^ 1].T) for t in leaves]
    B = [I] * 10 + [kernel(L[t ^ 2]) for t in leaves]

    def obs(H, S):
        return [kernel(kernel(S) @ r.T) @ r % 2 for r in H]

    R = obs(A, P)
    C = obs(B, Q.T)
    M = E.base.target(3, leaves)

    @lru_cache(None)
    def packed(a, b):
        x = [A, B, R, C][a]
        y = [A, B, R, C][b]

        def rep(r, s, t):
            z = (r @ D[s] @ t.T) % 2
            return [sum(int(v) << i for i, v in enumerate(row)) for row in z]

        cells = {
            (i, s, l): rep(x[i], s, y[l])
            for i in (0, 10, 11)
            for l in (0, 10, 11)
            for s in range(16)
        }

        def piece(i, s, l):
            return cells[0 if i < 10 else i, s, 0 if l < 10 else l]

        gap = np.cumsum([0] + [len(q) for q in y]).tolist()

        def mix(i, order):
            F = [0] * len(x[i])
            for l, s in order:
                for j, q in enumerate(piece(i, s, l)):
                    F[j] ^= q << gap[l]
            return tuple(F)

        G = [
            mix(i, [(l, s) for l, s in enumerate(row) if s]) for i, row in enumerate(M)
        ]

        @lru_cache(None)
        def slot(s, u, v):
            W = [(l, s) for l in range(12) if v >> l & 1]
            return tuple(
                z
                for i, r in enumerate(x)
                for z in (mix(i, W) if u >> i & 1 else [0] * len(r))
            )

        g = [z for row in G for z in row]

        def val(s, t):
            return rank(
                a ^ b ^ c for a, b, c in zip(g, slot(*s), slot(*t), strict=True)
            )

        return val

    f, g, h = [packed(*z) for z in ((2, 1), (0, 3), (2, 3))]
    cost, prices, test = visible(3, leaves, k)
    return cost, prices, test, lambda s, t: f(s, t) + g(s, t) - h(s, t)


def point(leaves, z, p, q):
    # At every scalar and skew, require the remaining budget to pay for
    # subtracting both literal products, including off-diagonal entries.
    W, H = E.base.probes(3, leaves)
    a, b = E.base.slack(3, leaves, z)
    for k in (9, *range(1, 9), *range(10, 16)):
        J, l, d, _, _ = W[k]
        f = E.base.scalar(k)
        active = [(u & J, v & l) for s, u, v in (p, q) if f[s]]
        if len(active) < 2 or a[k] >= 4:
            continue
        M = E.base.target(3, leaves)
        rows = [
            sum((f[s] & (J >> i) & (l >> j) & 1) << j for j, s in enumerate(row))
            for i, row in enumerate(M)
        ]
        for u, v in active:
            for i in range(12):
                if u >> i & 1:
                    rows[i] ^= v
        if rank(rows) > d + a[k] - 2:
            return "scalar"
    for k, (L, d, P, Q, M) in H.items():
        if k in (p[0], q[0]) or b[k] >= 8:
            continue
        T = M.copy()
        for s, u, v in (p, q):
            for j, (w, y) in enumerate(Q):
                if not v >> w & 1:
                    continue
                for i, (l, x) in enumerate(P):
                    if u >> l & 1:
                        T[j] ^= (
                            sum(
                                (L[s][a] & y).bit_count()
                                for a in range(3)
                                if x >> a & 1
                            )
                            % 2
                        ) << i
        if rank(T) > d + b[k] - 4:
            return "skew"
    for k in keys():
        c, f, _test, val = tables(leaves, k)
        if val(p, q) != c - f[p[0]] - f[q[0]]:
            return ["large", "partial"][k % 9 != 0]
    return "passes"


@lru_cache(None)
def keys():
    return [
        k
        for k in E.base.old(58, "horizons")["pivots"]["3"]["probes"]
        if k % 9 in (0, 4, 5)
    ]


def changes(q, leaves):
    s, u, v = q
    seen = set()
    for c in [0, 1] if leaves[0] == leaves[1] else [0]:
        for a in permutations(range(3)):

            def act(x, a=a, c=c):
                return (
                    (x & 15)
                    + sum(
                        (x >> (4 + 2 * i) & 3) << (4 + 2 * j) for i, j in enumerate(a)
                    )
                    + sum((x >> (10 + j) & 1) << (10 + (c ^ j)) for j in range(2))
                )

            r = s, act(u), act(v)
            if r not in seen:
                seen.add(r)
                yield r


def run():
    requests, slots = sample()
    stats = Counter()
    witnesses = {}
    signals = []
    eliminated = {}
    together = {}
    for (b, j), (leaves, z, pair) in requests.items():
        # Keep a direct two-update comparison even where a one-update
        # condition later excludes that choice. Include every center type.
        if b not in together:
            p, q = [slots[b, j, s][0] for s in pair]
            c, f, test, val = tables(leaves, 0)
            together[b] = [
                j,
                p,
                q,
                c,
                f[p[0]],
                f[q[0]],
                val(p, (0, 0, 0)),
                val((0, 0, 0), q),
                [[t, val(p, t)] for t in changes(q, leaves)],
            ]

    for (b, j), (leaves, z, pair) in requests.items():
        rows = []
        for s in pair:
            ok = []
            for p in slots[b, j, s]:
                for k in keys():
                    c, f, test, _val = tables(leaves, k)
                    assert c == sum(x * y for x, y in zip(z, f[1:], strict=True))
                    if not test(*p):
                        assert k % 9 == 0
                        stats["individual large failure"] += 1
                        break
                else:
                    ok.append(p)
                    if len(ok) >= 2:
                        break
            if s == 1 and not ok:
                eliminated[f"{b}/{j}"] = [len(slots[b, j, s]), z]
            rows.append(ok)
        if not all(rows):
            signals.append([b, j, "individual"])
            continue
        r = "pair"
        for p, q in product(*rows):
            for t in changes(q, leaves):
                flag = point(leaves, z, p, t)
                stats[flag] += 1
                witnesses.setdefault(flag, [b, j, leaves, z, p, t])
                if flag == "passes":
                    r = flag
                    break
            if r == "passes":
                break
        signals.append([b, j, r])
    return {
        "stats": stats,
        "plans": signals,
        "examples": witnesses,
        "excluded": eliminated,
        "direct": together,
    }


if __name__ == "__main__":
    emit(run)

"""Price a third failure, keeping each preceding paid-for answer."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..sixtytwo import movement_second as old
from ._write import emit

m = old.m
K = set(m.read("movement_global", 62)["K"])


def check(H, stock, losses):
    keys = sorted(stock)
    B = sum(1 << j for j, v in enumerate(keys) if v in m.B)
    truth = [sum(1 << u for u, (_, r, e) in enumerate(H) if r >> j & 1) for j in keys]
    classes = [
        sum(1 << u for u, (w, r, e) in enumerate(H) if w == i)
        for i in {v[0] for v in H}
    ]
    credit = sum(1 << u for u, (w, r, e) in enumerate(H) if e)

    def bits(x):
        while x:
            yield x & -x
            x &= x - 1

    @cache
    def solve(c, t, Q, d):
        a = c | t
        if not a or any(v & a == a for v in classes):
            return -1
        if not d or sum(d + 1 if v & c else int(bool(v & t)) for v in classes) > 1 << d:
            return None
        loss = losses[5 - d] if 5 - d < len(losses) else 0
        used = set()
        for bit in bits(Q):
            j = bit.bit_length() - 1
            q = truth[j] & a
            if d <= 5 - len(losses) and (q == 0 or q == a or q in used):
                continue
            used.update([q, a ^ q])
            turn = Q ^ bit
            paid = turn & B
            drops = [
                sum(w) for w in combinations(bits(paid), min(loss, paid.bit_count()))
            ]
            if all(
                solve(c & h, (t & h) | (c & ~h), turn ^ r, d - 1) is not None
                for h in (q, a ^ q)
                for r in drops
            ):
                return keys[j]
        return None

    w = solve(credit, ((1 << len(H)) - 1) ^ credit, (1 << len(keys)) - 1, 5)
    solve.cache_clear()
    return w


def weak(arcs):
    excepts = m.CORE | {1424}
    forbidden = m.mask(excepts | m.B | {1423})
    pins = m.mask(excepts)
    mobile = m.mask(m.B - {1421})
    by = {m.mask(m.A): 1}
    for v, d in arcs.items():
        h = d - (v & pins).bit_count() - min(2, ((v & mobile).bit_count() + 1) // 2)
        if h > 0:
            s = v & ~forbidden
            by[s] = max(h, by.get(s, 0))
    return sorted(by.items(), key=lambda z: (z[0].bit_count(), -z[1], z[0]))


def deadline():
    # Keep every ordinary probe. A special probe on reply two consumes
    # the whole menu. If deferred to reply three only the saved name remains.
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    src = Path("composition/sixty/movement_double.cpp").read_text()
    src = (
        src.replace(
            "int n, tree[32], calls;",
            """
    int n, tree[32], calls, last;
    bool paid=false;
    bool named(int j) {return (1418<=j&&j<=1421)||(1426<=j&&j<=1429);}""",
        )
        .replace(
            "if (used[j]) continue;",
            """if (used[j]) continue;
            bool special=named(tests[j].id);
            if (special && !(d==4 || (d==3 && !paid && tests[j].id==last))) continue;""",
        )
        .replace(
            "if (!t) continue;",
            """if (!t&&d<4) continue;
            if (special) t|=1ull<<60;""",
        )
        .replace(
            "used[j] = true;",
            """used[j]=true;
            auto initial=paid;
            if(special) paid=true;""",
        )
        .replace("used[j] = false;", """used[j]=false; paid=initial;""")
        .replace(
            '"%d%llu%llu", &n, &full, &clean) == 3',
            '"%d%d%llu%llu", &last, &n, &full, &clean) == 4',
        )
    )
    V = [(a, int(w, 16), e) for a, w, e in m.read("movement_double_games", 60)["rows"]]

    def M(pred):
        return sum(1 << i for i, (a, w, e) in enumerate(V) if pred(a, w, e))

    labels = sorted({a for a, w, e in V})
    truth = [M(lambda a, w, e, j=j: w >> j & 1) for j in range(1669)]
    checked = []
    with TemporaryDirectory() as d:
        path = Path(d) / "timed.cpp"
        path.write_text(src)
        exe = path.with_suffix("")
        check_output(["g++", "-std=c++17", "-O2", path, "-o", exe])
        config = [len(truth), 2**52 - 1, M(lambda a, w, e: e)] + [
            M(lambda a, w, e, l=l: a == l) for l in labels
        ]
        line = " ".join(
            map(str, config + [v for pair in enumerate(truth) for v in pair])
        )
        rows = check_output(
            [exe], text=True, input="".join(f"{j} {line}\n" for j in sorted(m.B))
        ).splitlines()
        for j, q in zip(sorted(m.B), rows, strict=True):
            checked.append([j, *map(int, q.split())])
    return checked


def membership():
    v = old.old.v
    baseline = v.t.read("boundarydraws", 55)[0]["words"]
    total = Counter()
    log = []
    for p in combinations(range(2, 11), 4):
        k = 3 + sum(1 << j for j in p)
        words = baseline.copy()
        tip = ((k ^ 2047) & -(k ^ 2047)).bit_length() - 1
        for j, c in [(0, 1), (tip, 0)]:
            words[j] = words[j][:c] + str(3 - int(words[j][c])) + words[j][c + 1 :]
        R, P = [v.regroup(x, words, {}, Counter()) for x in (k, k ^ 2047)]
        _, _, _, checksum = v.serve(R, P, {}, Counter())
        winners = set()
        actual = 0
        for y, probe in P.items():
            prices = {x: v.join(x, y)[2] for x in R}
            best = min(prices.values())
            chosen = [x for x, w in prices.items() if w == best]
            total.update(lookup=len(chosen))
            winners.update(chosen)
            for x in chosen:
                total.update(pairs=len(R[x]) * len(probe))
                actual += sum(a + 1 for a in R[x]) * sum(b + 1 for b in probe)
        assert checksum == actual
        missing = sum(len(R[x]) - 1 for x in winners)
        total.update(
            scans=1050,
            head=len(winners),
            links=missing + 105 - len(P),
            saved=945 - len(R) - missing,
            checksum=actual,
        )
        log.append([k, len(R), len(P), len(winners), missing, actual])
    return {"total": total, "partitions": log}


PRICES = {
    0: 9,
    2: 9,
    4: 12,
    5: 12,
    6: 9,
    9: 9,
    148: 2,
    151: 3,
    169: 9,
    252: 6,
    273: 3,
    296: 3,
    344: 3,
    420: 3,
    428: 3,
    485: 2,
    497: 2,
    693: 3,
    755: 2,
}


def exclude(arcs):
    # Initially project out the vulnerable names, granting up to two
    # surviving uses independently to each pair of rivals.
    rows = weak(arcs)
    used = [(*rows[i], w) for i, w in PRICES.items()]
    credit = sum(w * d for x, d, w in used)
    values = [sum(w for x, d, w in used if x >> j & 1) for j in range(1669)]
    assert max(values) == 12 and credit == 164
    base = m.mask(j for j, w in enumerate(values) if w >= 8)
    # Discard redundant supersets, but only on the priced columns.
    compressed = {}
    for x, d in rows:
        v = x & base
        compressed[v] = max(compressed.get(v, 0), d)
    slim = []
    for x, d in sorted(
        compressed.items(), key=lambda z: (z[0].bit_count(), -z[1], z[0])
    ):
        if not any(n >= d and y & x == y for y, n in slim[:128]):
            slim.append((x, d))
    print("charged", base.bit_count(), len(slim), flush=True)

    def ones(a):
        while a:
            yield a & -a
            a &= a - 1

    # Carry every test if needed, adding a counterexample whenever all
    # currently enforced tests have passed. Charge integer slack exactly.
    tested = set(range(min(100, len(slim))))
    calls = Counter()
    solutions = []
    # Exchangeable names have identical incidence on every remaining
    # inequality. Include the price components in the signature too.
    groups = {}
    for j in ones(base):
        key = bytes(bool(x & j) for x, _ in slim) + bytes(bool(x & j) for x, *_ in used)
        groups[key] = groups.get(key, 0) | j
    bucket = {j: g for g in groups.values() for j in ones(g)}

    def prove(A, V, k):
        calls[k] += 1
        if sum(calls.values()) > 40000 or len(solutions) >= 20:
            return False
        hits = [(x, w) for x, d, w in used if (A & x).bit_count() < d]
        h = 12 * k - sum(max(0, d - (A & x).bit_count()) * w for x, d, w in used)
        if h < 0:
            return True
        live = [V] + [0] * 12
        for x, w in hits:
            for j in range(12 - w, -1, -1):
                debit = live[j] & x
                live[j + w] |= debit
                live[j] ^= debit
        V = 0
        for z in live[max(0, 12 - h) :]:
            V |= z
        if V.bit_count() < k:
            return True
        best = (2000, 0)
        for i in sorted(tested):
            x, d = slim[i]
            n = d - (x & A).bit_count()
            if n > 0:
                v = x & V
                if v.bit_count() < n:
                    return True
                best = min(best, (v.bit_count(), v))
        if not best[1]:
            for i, (x, d) in enumerate(slim):
                if (x & A).bit_count() < d:
                    tested.add(i)
                    best = ((V & x).bit_count(), V & x)
                    if best[0] < d - (A & x).bit_count():
                        return True
                    break
            else:
                solutions.append([j.bit_length() - 1 for j in ones(A)])
                return True
        choices = best[1]
        while choices:
            bit = choices & -choices
            choices ^= choices & bucket[bit]
            V ^= bit
            if not prove(A | bit, V, k - 1):
                return False
            V &= ~bucket[bit]
        return True

    complete = prove(0, base, 14)
    return {
        "selected": [
            [i, w, d, hex(v)] for i, (v, d, w) in zip(PRICES, used, strict=True)
        ],
        "eligible": base.bit_count(),
        "distinct": len(groups),
        "ordinary": len(rows),
        "projected": len(slim),
        "calls": sorted(calls.items()),
        "solutions": solutions,
        "complete": complete,
    }


def run():
    voucher = deadline()
    print("voucher", [(w[0], w[1]) for w in voucher], flush=True)
    total = membership()
    print("membership", total["total"], flush=True)
    tests, raw, arcs, ids = reconstruct()
    assert len(tests) == 1669 and len(ids) == 650
    bound = exclude(arcs)
    print("priced", bound["calls"], len(bound["solutions"]), flush=True)
    older = m.read("movement_double_policies", 60)["results"][1]["trees"]
    active = []
    for i, tree in older:
        v = m.t.bt.options(i, raw)
        used, _ = m.t.bt.replay(v, tree)
        assert set(used) <= m.SINGLE
        if set(used) & m.B:
            active.append((i, v))
    assert len(active) == 3
    trials = []
    for stock in (m.SINGLE | {1418, 1420}, K | {1420}, m.SINGLE | {1418, 1420, 1426}):
        rows = []
        for i, v in active:
            if not m.SINGLE <= stock and i != 4294983684:
                continue
            rows.append([i, check(v, stock, (1, 1, 1))])
        trials.append([sorted(stock), rows])
        print("third", rows, flush=True)
        if m.SINGLE <= stock and all(v is not None for i, v in rows):
            break
    history = []
    repaired = []
    assert sorted(ids) == sorted(i for i, t in older)
    for i, tree in older:
        v = m.t.bt.options(i, raw)
        used, _ = m.t.bt.replay(v, tree)
        if set(used) <= K - m.B:
            continue
        root = check(v, K - m.B, ())
        if root is not None:
            repaired.append([i, 0, root])
        else:
            repaired.append([i, 1, check(v, K | {1420}, (1, 1, 1))])
    print("patches", len(repaired), [w for w in repaired if w[1]], flush=True)
    for i in [4294983684, 7717535748]:
        V = m.t.bt.options(i, raw)
        history.append(
            [i, [check(V, K, g) for g in ((1, 1), (1, 1, 1), (1, 2), (2, 1))]]
        )
    return {
        "voucher": voucher,
        "late": total,
        "lower": bound,
        "third": trials,
        "patch": repaired,
        "baseline": history,
    }


# Independent forest rebuild. Renumber 95 tip labels in increasing order for
# the internal bit sets. Input and output orders of observations stay fixed.
BUILDER = r"""
#include <stdio.h>
#include <stdint.h>
#include <assert.h>
#include <string.h>
typedef unsigned __int128 W;
typedef uint64_t K;
typedef struct {W v;int membership;K out[27];} node;
enum{size=524288};
static node heads[size];
static W pilot[1705][3],forest[5][94],L[95];
static int total=0;
static node *get(W v){
    K w=((K)v)*0x9e3779b97f4a7c15ULL+(K)(v>>64)*0xa1b7c8e31f514513ULL;
    int j=w>>45;
    while(heads[j].v && heads[j].v!=v)j=(j+1)&(size-1);
    node *p=heads+j;
    if(!p->v){
        assert(v && ++total<size);
        p->v=v;
        for(int i=0;i<1705;i++){
            W *q=pilot[i];
            if(q[2] ? ((q[0]&v)&&(q[1]&v)&&!(q[2]&v)) : q[0]==v)
                p->out[i/64]|=(K)1<<(i%64);
        }
    }
    return p;
}
void record(W *T,int n,int f){
    assert(n==94);
    int prior=31;
    K row[28]={0};
    for(int j=0;j<n;j++){
        node *p=get(T[j]);
        prior&=p->membership;
        for(int k=0;k<27;k++)row[k]|=p->out[k];
    }
    if(!prior){
        row[27]=f;
        fwrite(row,sizeof(K),28,stdout);
    }
}
int main(){
    assert(fread(pilot,sizeof(W),1705*3,stdin)==1705*3);
    assert(fread(forest,sizeof(W),5*94,stdin)==5*94);
    for(int i=0;i<95;i++)L[i]=(W)1<<i;
    for(int f=0;f<5;f++)for(int i=0;i<94;i++)get(forest[f][i])->membership|=1<<f;
    for(int f=0;f<5;f++){
        W *src=forest[f],T[94],R[190];
        for(int i=0;i<95;i++)for(int h=0;h<i;h++){
            W a=L[i],b=L[h];
            for(int j=0;j<94;j++){
                W z=src[j];
                T[j]=!!(a&z)!=!!(b&z)?z^a^b:z;
            }
            record(T,94,f);
        }
        for(int i=0;i<189;i++){
            W a=i<95?L[i]:src[i-95];
            if(a==(((W)1<<95)-1))continue;
            int k=0,b=0;
            for(int j=0;j<94;j++){
                W z=src[j],v=z&~a;
                if(!v){T[k++]=z;continue;}
                if(!(v&(v-1)))continue;
                int t=0;
                for(;t<b && R[t]!=v;t++){}
                if(t==b)R[b++]=v;
            }
            assert(b+k+1==94);
            int n=b;
            for(int j=0;j<95;j++)if(!(L[j]&a))R[n++]=L[j];
            for(int h=0;h<n;h++){
                W w=R[h];
                for(int j=0;j<b;j++){
                    W z=R[j];
                    T[k+j]=(w!=z && (w&z)==w)?z|a:z;
                }
                T[k+b]=w|a;
                record(T,k+b+1,f);
            }
        }
    }
}
"""


def reconstruct():
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    from ..fiftyfive.repairreads import FOREST, JOINT, LEAVES, indices, panel

    changed = sorted(set.union(*map(set, FOREST)) - set.intersection(*map(set, FOREST)))
    heads = {}
    for q in sorted(LEAVES):
        heads.setdefault(tuple(int(bool(t & q)) for t in changed), q)
    tips = sorted(heads.values())
    book = panel()
    tests = [
        (a, b, c)
        for a, b in combinations(tips, 2)
        for c in tips
        if c not in (a, b) and (a, b, c) not in book
    ]
    assert (len(FOREST), len(LEAVES), len(tests), len(book)) == (5, 95, 1669, 36)

    def remap(x):
        assert not x & ~sum(LEAVES)
        return sum(1 << j for j, v in enumerate(LEAVES) if v & x).to_bytes(16, "little")

    source = b"".join(
        remap(x)
        for t in [*book, *tests]
        for x in ((t, 0, 0) if isinstance(t, int) else t)
    )
    source += b"".join(remap(x) for tree in FOREST for x in sorted(tree))
    with TemporaryDirectory() as d:
        path = Path(d) / "trees"
        check_output(
            ["gcc", "-O2", "-march=native", "-x", "c", "-", "-o", path],
            input=BUILDER.encode(),
        )
        output = check_output([path], input=source)
    assert len(output) % 224 == 0
    raw = {}
    for i in range(0, len(output), 224):
        q = int.from_bytes(output[i : i + 216], "little")
        raw.setdefault((output[i + 216], q & JOINT), set()).add(q >> 36)
    by = {}
    for i, z in raw:
        for v in [z] + [z ^ 1 << j for j in indices(JOINT)]:
            by.setdefault(v, set()).add(i)
    arcs = {}
    for a, b in combinations(sorted(raw), 2):
        t = (a[1] ^ b[1]).bit_count()
        if a[0] == b[0] or t > 2:
            continue
        for u in raw[a]:
            for v in raw[b]:
                arcs[u ^ v] = max(arcs.get(u ^ v, 0), 3 - t)
    assert len(arcs) == 26395
    assert m.t.bt.options(4294983684, raw) == [
        (a, int(w, 16), e) for a, w, e in m.read("movement_double_games", 60)["rows"]
    ]
    return tests, raw, arcs, sorted(v for v, z in by.items() if len(z) > 1)


if __name__ == "__main__":
    emit(run)

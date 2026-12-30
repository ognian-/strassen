"""Exposed stop fields and changed neighbors of two fourfold names.

Hypothesis: every long deadline on the installed trees is jointly forced even
when leaf optimizers are free. Test over all actual received transcripts.
"""

from collections import Counter
from functools import cache
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import centres, games, paths
from ..fiftyfour._equal import Library
from ..fiftysix._datescope import books, instance, replay
from .choicesbase import ROOT, archive, normalized, past


def projections():
    """Relax all costs on histories inconsistent with every truthful input."""
    src = ROOT / "composition/fiftysix"
    code = (src / "_datescope.cpp").read_text()
    code = code.replace("target && !(s.u&tracked).any()", "target && !s.u.any()")
    code = code.replace("++calls;", "if(++calls>3500000) throw 0;")
    code = code.replace(
        "bool win=ok({all,all},cap);",
        "bool win; try{win=ok({all,all},cap);} catch(int){cout<<-1<<' '<<calls<<endl;break;}",
    )
    code = code.replace(
        "if(t<=floor)return false;",
        """if(t<=floor)return false;
       if(t==1&&s.u.any()){
       bool good=false;
       for(int j=0;j<l;++j)if(!(s.u-accept[j]).any()){good=true;break;}
       if(!good)return false;}""",
    )
    code = code.replace(
        "bool ok(State s,int t) {",
        """
      unordered_map<State,Record,Hash> honest;
      bool plain(B x,int t){
        if(!x.any())return true;
        for(int j=0;j<l;++j)if(!(x-accept[j]).any())return true;
        if(!t)return false;
        int n=0;for(int j=0;j<l;++j)n+=(x&forced[j]).any();
        if(n>(1<<t))return false;
        State st{x,{}};
        auto &q=honest[st];
        if(q.low>t)return false;
        if(q.high<=t)return true;
        for(int k=0;k<m;++k){
          B a=x&yes[k],b=x-yes[k];
          if(a.any()&&b.any()&&plain(b,t-1)&&plain(a,t-1)){
            q.high=t;return true;
          }
        }
        q.low=t+1;return false;
      }
      bool ok(State s,int t) {""",
    ).replace("if(t<=floor)return false;", "if(t<=floor||!plain(s.u,t-1))return false;")
    cert = []
    with TemporaryDirectory() as d:
        path = Path(d) / "dates"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++20",
                "-O2",
                "-I",
                str(src),
                "-o",
                str(path),
                "-",
            ],
            input=code,
            text=True,
        )
        for sh, A, V, _ in list(games())[:2]:
            rows, n = instance(V, A)
            lines = [f"{len(rows)} {n} 28"]
            lines.extend(f"{x} {b}" for b, x in rows)
            for cap in [8] if n == 14 else [9]:
                lines.append(f"{(1 << n) - 1} {cap} " + "0 " * (2 * n))
            data = check_output(
                [str(path)], input="\n".join(lines) + "\n", text=True
            ).splitlines()
            result = list(map(int, data[0].split()))
            assert result[0] == 0
            cert.append([sh, cap, result])
    return cert


def assigned(sh, A, V, T):
    P, D, truth, rows = paths(A, V, T)
    common = {}
    for leaf, j, t, flip, i, F in rows:
        mask = sum(1 << k for k, q in enumerate(A) if tuple(q) in F)
        common[leaf, t] = common.get((leaf, t), mask) & mask
    assert min(common.values()) > 0
    for honest, expected in [(True, P), (False, [D] * len(P))]:
        forced = [
            max(
                t
                for (i, t), m in common.items()
                if m == 1 << a and (i in truth) == honest
            )
            for a in range(len(P))
        ]
        assert forced == expected
    width = next(j for j in range(8) if len(centres(j)) >= len(A))
    return [sh, P, D, [book(P, D, width, b, V, A, T) for b in range(7)]]


def book(P, D, w, b, V, A, T):
    order = sorted(range(len(P)), key=lambda i: -P[i])
    sizes = [len(centres(i)) for i in range(w + 1)]
    allowed = len(centres(b))

    def possible():
        M = []
        for counts in product(*[range(min(j, len(P)) + 1) for j in sizes]):
            if sum(counts) != len(P):
                continue
            k = sum(j > 0 for j in counts)
            if k > allowed:
                continue
            M.append((counts, k))
        return M

    cases = possible()
    for cap in range(D + 1, D + w + 1):
        m = cap - D
        for counts, k in cases:
            lengths = [j for j, n in enumerate(counts) for _ in range(n)]
            p = [0] * len(P)
            for i, j in zip(order, lengths, strict=True):
                p[i] = j
            if max(t + v for t, v in zip(P, p, strict=True)) > cap:
                continue
            slots = []
            more = (1 << b) - k * (1 + b)
            for j in reversed(range(m + 1)):
                if counts[j]:
                    slots.extend([j] * ((1 << j) - (j + 1) * counts[j]))
                elif more:
                    more -= 1
                    slots.extend([j] * (1 << j))
            if len(slots) < sum(v > m for v in p):
                continue
            q = [v if v <= m else slots.pop() for v in p]
            panel = books(p, q, b)
            check = replay(V, A, T, panel, b)
            assert cap == check[0]
            return [cap, p, q, panel, check[:4]]
    raise AssertionError


def strata():
    price = {tuple(c): a for c, a in past(56, "firstfour")["prices"]}
    L = Library(past(54, "shelves"))
    for v, z in price.items():
        assert z == -L.price(L.pool, (), v)[0]

    # The other date of a four-write choice only needs the largest marginal.
    @cache
    def score(shape, pair, b):
        costs = [[0] * s for s in shape]
        for (c, r), n in zip(pair, (b, 3 - b), strict=True):
            costs[c][r] = n
        credit = sum(price.get(tuple(q), 0) for q in costs)
        best = 0
        for t in costs:
            old = price.get(tuple(t), 0)
            for i in range(len(t) - 1):
                if t[i] == 0:
                    t[i] = 1
                    best = max(best, price[tuple(t)] - old)
                    t[i] = 0
        return credit, credit + best

    def optimum(w):
        slots = {}
        for i, j in enumerate(w):
            slots.setdefault(j, []).append(i)
        shape = tuple(len(slots[j]) for j in range(len(slots)))
        valid = {j: (x, r) for x, t in slots.items() for r, j in enumerate(t[:-1])}
        best = [0, 0]
        dates = [[], []]
        for j in sorted(valid):
            if j + 1 not in valid:
                continue
            for b in (1, 2):
                for a, pay in enumerate(score(shape, (valid[j], valid[j + 1]), b)):
                    if pay > best[a]:
                        best[a] = pay
                        dates[a] = []
                    if pay == best[a] and j + 1 not in dates[a]:
                        dates[a].append(j + 1)
        return tuple((v, tuple(t)) for v, t in zip(best, dates, strict=True))

    hist = Counter()
    examples = {}
    for n in (10, 11, 12):
        for long in combinations(range(n), 8):
            free = [v for v in range(n) if v not in long]
            for first in combinations(long[1:], 3):
                w = [2] * n
                for t in long:
                    w[t] = int(t != long[0] and t not in first)
                result = []
                for b in free[1:] if n == 12 else [None]:
                    x = tuple(
                        3 if b is not None and j in (free[0], b) else v
                        for j, v in enumerate(w)
                    )
                    answers = optimum(x)
                    result.append((x, answers))
                    # An adjacent first and second occurrence of either fourfold name always wins.
                    pos = [[j for j, c in enumerate(w) if c == a] for a in (0, 1)]
                    for a in (0, 1):
                        early = tuple(sorted(t[0] + 1 for t in pos if t[0] + 1 == t[1]))
                        mid = tuple(sorted(t[1] + 1 for t in pos if t[1] + 1 == t[2]))
                        if early:
                            assert answers[a] == ((2195, 3485)[a], early)
                        elif a and mid:
                            assert answers[1] == (3230, mid)
                for a in (0, 1):
                    var = len({y[a][1] for x, y in result})
                    hist[n, a, var] += 1
                    if (n, a, var) not in examples:
                        for x, y in result:
                            z = L.evaluate(x)
                            assert all(
                                (n * L.base - v, t) == u
                                for u, (v, t) in zip(y, z, strict=True)
                            )
                        examples[n, a, var] = result
    return [[key, v, examples[key]] for key, v in sorted(hist.items())]


def _report():
    return {
        "panels": [assigned(*g) for g in list(games())[:2]],
        "supports": strata(),
        "lower": projections(),
    }


def run(times=None, inputs=None):
    return normalized(_report())


if __name__ == "__main__":
    archive("prices", run)

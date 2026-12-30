"""A charge for leaving a Walsh adversary with its unused error.

Use the earlier exact raw solver at the same physical roots. The hypotheses
to test are a one-unit saving on every honest branch and no intermediate
slot count improving on the two endpoint tariffs.
"""

from collections import defaultdict
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stalerows import groups, menus
from .choicesbase import ROOT, archive, normalized, past


def native(jobs):
    """Reuse the original game with an extra depth bound t on truthful branches."""
    src = ROOT / "composition/fiftyfour"
    base = (src / "askdates.cpp").read_text().split("int main()")[0]
    marker = "    if (terminal(x) >= 0)"
    assert base.count(marker) == 1
    base = base.replace(
        "if (l * (t + 1) > lim)", "if (bonus >= 0 && l * (t + 1) > lim)"
    ).replace(
        marker,
        """    if (s.u.any() && t < bonus) return false;
        if(!s.u.any() && bonus < 0) return true;
"""
        + marker,
    )
    # A separate game instance per charge. bonus -1 optimizes truthful paths alone.
    code = (
        "#define main original_game\nint bonus=0;\n"
        + base
        + r"""
#undef main
int main(){
    int n,m,k;
    while(cin>>bonus>>n>>m>>k){
      Game<3> game(n,m,12);
      game.once=false;
      int g[192];for(int i=0;i<n;++i)cin>>g[i];
      while(k--){
        int x,u,hi,lo;cin>>x>>u>>lo>>hi;
        Game<3>::State s{};
        for(int i=0;i<n;++i){
          if(x>>g[i]&1)s.x.set(i);
          if(u>>g[i]&1)s.u.set(i);
        }
        while(lo<hi){
          int d=(lo+hi)/2;
          if(game.ok(s,d))hi=d;
          else lo=d+1;
        }
        if(!game.ok(s,hi))hi=-1;
        cout<<hi<<' ';
      }
      cout<<endl;
    }
}
"""
    )
    with TemporaryDirectory() as td:
        prog = Path(td) / "price"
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
                str(prog),
                "-",
            ],
            input=code,
            text=True,
        )
        for args in jobs:
            responses = check_output([str(prog)], input=args, text=True)
            yield list(map(int, responses.split()))


class Prices:
    def __init__(self):
        self.words = past(54, "hubreads")["masks"]
        self.old = past(55, "stalerows")["raw"]
        self.cases = menus()

    def previous(self, unit):
        i = 0 if unit else 394
        return {(x, u): d for x, u, d, c in self.old[i : i + 394]}

    def batch(self, tests):
        groupsBy = defaultdict(list)
        for i, (unit, x, u, b, lo, hi) in enumerate(tests):
            post = next(
                a
                for a in range(1, 16)
                if all((g ^ a).bit_count() <= 1 for g in range(16) if x >> g & 1)
            )
            groupsBy[unit, post, b].append((i, x, u, lo, hi))
        indices = []
        buf = []
        for (unit, a, b), rows in groupsBy.items():
            items = [
                (w, m if unit else 1 << q, groups(w))
                for w, q, m in self.words
                if (groups(w) ^ a).bit_count() <= 1
            ]
            assert len(items) <= 192
            buf.append(f"{b} {len(items)} {3 if unit else 2} {len(rows)}")
            buf.extend(f"{w} {q}" for w, q, _ in items)
            buf.append(" ".join(str(z) for w, q, z in items))
            for i, x, u, lo, hi in rows:
                indices.append(i)
                buf.append(f"{x} {u} {lo} {hi}")
        return indices, "\n".join(buf) + "\n"


def clue(frontier):
    # Two transmitted bits with one possible flip, k=2, price 11/16 raw per write.
    values = {}
    for unit, exposed, S, rows in frontier:
        if unit or not exposed:
            continue
        values[S] = min((16 * (L + T) + 22 * n, n) for n, L, T, _ in rows)
    costs = []
    for p in product(range(4), repeat=3):
        code = (0,) + p
        sets = [
            sum(1 << j for j, x in enumerate(code) if (x ^ w).bit_count() <= 1)
            for w in range(4)
        ]
        costs.append((max(values[s][0] for s in sets if s), code, sets))
    assert values[15] == (312, 4)
    optimum = min(c[0] for c in costs)
    return {
        "unassisted": values[15],
        "byList": sorted(values.items()),
        "best": [z for z in costs if z[0] == optimum],
    }


def durable():
    # A true OR and the same OR with one extra group fit the same posting.
    # A split reply on two copies is ambiguous even at a known singleton.
    rows = []
    for j in range(4):
        v = next(g for g in range(16) if g.bit_count() == 2 and not g >> j & 1)
        w = v | (1 << j)
        for k in (1, 2, 3):
            common = [
                a
                for a in range(1 << k)
                if a.bit_count() <= 1 and k - a.bit_count() <= 1
            ]
            assert bool(common) == (k < 3)
            rows.append([j, v, w, k, common])
    return rows


def _report():
    P = Prices()
    data = {}

    def request(tests):
        order, text = P.batch(tests)
        yield text
        for i, v in zip(order, results[-1], strict=True):
            data[tuple(tests[i][:4])] = v

    # Paired truthful and final lower bounds, then common decision tree feasibility.
    tests = [
        (unit, x, u, -1, 0, d)
        for unit in (True, False)
        for (x, u), d in P.previous(unit).items()
    ]
    results = []
    rows = []

    def flow():
        yield from request(tests)
        assert all(v >= 0 for v in data.values())
        required = set()
        for unit in (True, False):
            D = P.previous(unit)
            for (exposed, M, g), states in P.cases.items():
                L = max(D[z] for z in states)
                T = max(data[unit, x, u, -1] for x, u in states)
                assert L >= T
                rows.append([unit, exposed, M, g, L, T])
                if L > T:
                    required.update((unit, x, u, L - T, L, L) for x, u in states)
        yield from request(sorted(required))

    for v in native(flow()):
        results.append(v)  # noqa: PERF402
    family = defaultdict(list)
    for unit, exposed, M, g, L, T in rows:
        possible = L == T or all(
            data[unit, x, u, L - T] >= 0 for x, u in P.cases[exposed, M, g]
        )
        family[unit, exposed, M].append([sum(g), L, T, possible, g])
    output = []
    for key in sorted(family):
        raw = family[key]
        frontier = []
        for n in range(1 + max(t[0] for t in raw)):
            small = [t for t in raw if t[0] <= n]
            L = min(t[1] for t in small)
            T = min(t[2] for t in small)
            choices = [z[4] for z in small if z[1:4] == [L, T, True]]
            if not frontier or frontier[-1][1:3] != [L, T]:
                assert choices
                frontier.append([n, L, T, sorted(choices)])
        output.append([*key, frontier])
    return {
        "frontier": output,
        "clue": clue(output),
        "durable": durable(),
        "truth": results[0],
        "cases": len(rows),
        "tested": len(results[1]),
    }


def run(times=None, inputs=None):
    return normalized(_report())


if __name__ == "__main__":
    archive("lists", run)

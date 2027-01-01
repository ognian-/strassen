"""Earliest and latest births in every tight row-26 delivery."""

from functools import cache
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyeight.rightsets_rank import stock
from ..fiftyseven.rightsets import read
from .rightsets_common import emit


def subsets(F):
    k = F
    while k:
        yield k
        k = (k - 1) & F
    yield 0


def table(D, S, W):
    # Reuse the exact lower tests on free-input lifts and up to two
    # helpers. Build only the restricted intervals needed for timing.
    src = Path(__file__).parents[1] / "fiftysix" / "_twoslots.cpp"
    code = (
        src.read_text().split("struct BestPrice")[0]
        + r"""
int main(){
 int start,n;
 while(cin>>start>>n){
     vector<int> V(n);
     for(auto&x:V)cin>>x;
     cout<<shared(start,V,3)<<"\n";
 }
}
"""
    )
    queries = {}
    records = {}
    for i, j, F in product([-1, *D], [-1, *D], subsets(sum(1 << j for j in S))):
        if i >= 0 and i == j:
            continue
        row = []
        ids = [s for s in S if F >> s & 1] + ([j] if j >= 0 else [])
        for l in range(2):
            V = tuple(W[t][l] for t in ids if W[t][l].bit_count() > 1)
            row.extend(
                queries.setdefault((u, V), len(queries))
                for u in (0, W[i][l] if i >= 0 else 0)
            )
        records[i, j, F] = row
    data = "".join(" ".join(map(str, [s, len(v), *v])) + "\n" for s, v in queries)
    with TemporaryDirectory() as d:
        path = Path(d) / "input"
        check_output(
            [
                "c++",
                "-std=c++20",
                "-O1",
                "-I",
                src.parent,
                "-x",
                "c++",
                "-",
                "-o",
                path,
            ],
            input=code,
            text=True,
        )
        costs = list(map(int, check_output([path], text=True, input=data).split()))
    assert len(costs) == len(queries)
    return {
        k: min(costs[a] + costs[d], costs[b] + costs[c])
        for k, (a, b, c, d) in records.items()
    }


def run():
    old = read("rightsets_rank", 58)["price"]["intervals"]
    assert old[-1] == [45] and all(q > p for k, p, q, r in old[:-1])
    W = [V for r, V in stock() if r == 7][26]
    D = tuple(
        i for i, (x, y, z) in enumerate(W) if min(x.bit_count(), y.bit_count()) > 1
    )
    S = tuple(i for i in range(15) if i not in D and i not in (3, 10, 14))
    assert S == (1, 6, 7, 8, 9) and D == (0, 2, 4, 5, 11, 12, 13)
    T = table(D, S, W)
    A = sum(1 << j for j in D if j != 13)
    B = sum(1 << j for j in S)
    direct = {s: W[s][0].bit_count() + W[s][1].bit_count() - 2 for s in S}

    def intervals(i, d, f, last):
        if not d:
            yield T[i, last, f], last, f
        else:
            for j in D:
                if d >> j & 1:
                    for k in subsets(f):
                        yield T[i, j, k] + best(j, d ^ (1 << j), f ^ k, last), j, k

    @cache
    def best(i, d, f, last):
        return min(v for v, _, _ in intervals(i, d, f, last))

    @cache
    def stages(i, d, f):
        L = set()
        for v, j, k in intervals(i, d, f, 13):
            if v == best(i, d, f, 13):
                L.add((i, j, k))
                if d:
                    L.update(stages(j, d ^ (1 << j), f ^ k))
        return L

    out = []
    starts = set()
    for inside in (0, 64, 128, 192):
        obligations = []
        for d, f in product(subsets(A), subsets(B ^ inside)):
            left = best(-1, d, f, 13)
            right = best(-1, A ^ d, B ^ inside ^ f, -1)
            amount = left + right + sum(direct[j] for j in S if inside >> j & 1)
            assert amount >= 24
            if amount == 24:
                h = left + d.bit_count() + f.bit_count() + 2
                obligations.append([d, f, left, right, h])
                starts.add(h)
        prefixes = {m for d, f, *_ in obligations for m in stages(-1, d, f)}
        gaps = []
        for i, j, F in sorted(prefixes):
            if i < 0:
                continue
            for P in subsets(F):
                if not any(P >> u & 1 and W[i][2] & W[u][2] for u in S):
                    continue
                for u in S:
                    if not P >> u & 1:
                        continue
                    dx = sum(direct[t] for t in S if t != u and P >> t & 1)
                    val = T[i, -1, 1 << u] + dx + T[-1, j, F ^ P]
                    gaps.append([val - T[i, j, F], i, j, F, P, u])
        assert min(gaps)[0] > 0
        out.append(
            {
                "inside": inside,
                "optimal": obligations,
                "intervals": len(prefixes),
                "tests": len(gaps),
                "gap": min(gaps),
            }
        )
    return {"starts": sorted(starts), "inherited": old, "bounds": out}


if __name__ == "__main__":
    emit(run)

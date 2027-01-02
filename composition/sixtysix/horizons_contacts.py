"""Reapply the complete LXI stock filters to every lift of each used trace."""

import subprocess
from functools import lru_cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ..sixtyone import horizons_edge as E
from ._write import emit
from .horizons_meta import P, mutual

C = r"""
    array<vector<array<int,5>>,16> query;
    int b,g,i,j,z,s;
    while(cin>>b>>g>>s>>i>>j>>z)query[s].push_back({b,g,i,j,z});
    for(int s=1;s<=15;s++)if(!query[s].empty()){
        vector<Test> a;vector<Allow> full;
        for(auto& m:maps)if(m.setup(s))a.emplace_back(t,m);
        for(auto& m:ranks)if(m.setup(s))full.emplace_back(t,m);
        for(auto [b,g,i,j,z]:query[s]){
            auto& row=cases[b];
            assert(row.active[s]>>g&1);
            bool live=true;
            for(auto& f:a)if(!f.pass(f.loc[i]+f.outer[j]+f.cent[z])){live=false;break;}
            if(live)for(auto&f:full)if(!(row.ok[f.k][f.cost(i,j,z)]>>g&1)){live=false;break;}
            if(live)cout<<b<<" "<<g<<" "<<s<<" "<<i<<" "<<j<<" "<<z<<"\n";
        }
    }
}
"""


@lru_cache(None)
def reps(l, r, s, y):
    # Three disjoint payload ranges, and the same label bit.
    I = [i for i in range(256) if P.trace(s, i, 0, 0) % (1 << 64) == y % (1 << 64)]
    J = [
        j
        for j in range(len(P.EXTERIOR))
        if (P.trace(s, 0, j, 0) >> 64) & 65535 == (y >> 64) & 65535
    ]
    Z = []
    for a in range(5 if l == r else 4):
        for b in range(1 if l == r else 4):
            z = a * 5**l + b * 5**r
            if (P.trace(s, 0, 0, z) >> 80) == (y >> 80):
                Z.append(z)
    return list(product(I, J, Z))


def run():
    data = P.old(65, "horizons_meta")
    trials = P.old(66, "horizons_meta")
    src = Path(E.__file__).with_suffix(".cpp")
    prog = src.read_text().split("    for(int s=1;s<=15;s++){")[0] + C
    menus = E.menus()[1]
    codes = {
        tuple(entry["old"][:2]): row[:2]
        for entry, row in zip(data["studies"], data["counts"], strict=True)
    }
    ctx = {}
    ask = set()
    for trial in trials:
        b, g = trial["ledger"]
        l, r = codes[b, g]
        for n, (s, k, i, j, z, d, _) in enumerate(trial["slots"]):
            if not d:
                continue
            R = reps(l, r, s, P.trace(s, i, j, z))
            assert (i, j, z) in R
            ctx[b, g, n] = [(b, g, s, *x) for x in R]
            ask.update(ctx[b, g, n])
    with TemporaryDirectory() as td:
        p = Path(td) / "probe"
        subprocess.run(
            ["g++", "-std=c++20", "-O1", "-I", str(src.parent), "-xc++", "-", "-o", p],
            input=prog,
            text=True,
            check=True,
        )
        args = menus + "\n".join(" ".join(map(str, row)) for row in sorted(ask)) + "\n"
        out = subprocess.run(
            [p], input=args, text=True, capture_output=True, check=True
        ).stdout
    ok = {tuple(map(int, x.split())) for x in out.splitlines()}
    table = []
    for trial in trials:
        b, g = trial["ledger"]
        l, r = codes[b, g]
        A, B = trial["fixed"]
        sites = []
        clouds = []
        for n, (s, k, i, j, z, d, _) in enumerate(trial["slots"]):
            if not d:
                continue
            R = [x for x in ctx[b, g, n] if x in ok]
            assert (b, g, s, i, j, z) in R
            U = set()
            for *_, h, e, c in R:
                for t in P.options(l, r, h, e, c):
                    X = P.local(h, t)
                    if P.orth(A, X) and P.orth(B, X):
                        U.add(X)
            assert len(U) >= d
            sites.append([n, len(R), len(U)])
            clouds.append((n, sorted(U)))
        cut = mutual(clouds)
        table.append([b, g, sites, cut])
        print(b, g, cut, flush=True)
    return {"counts": [len(ask), len(ok)], "rows": table}


if __name__ == "__main__":
    emit(run)

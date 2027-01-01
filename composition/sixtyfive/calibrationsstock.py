"""LXV. Continuous stock fees. Sum sorted supporting hulls by merging their breakpoints."""

from fractions import Fraction as Q
from itertools import combinations, pairwise
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyfour.calibrationsstock import PATHS, STOCK, old
from ._write import emit

MERGE = r"""
inline int finish(Line z){return z.c+44*z.s;}
inline bool earlier(Line x,Line y,Line a,Line b){
    return K(y.c-x.c)*(a.s-b.s)<K(b.c-a.c)*(x.s-y.s);
}
// Insert in strictly increasing intercept order. At equal intercepts the
// smaller slope comes first. Remove ties at the right endpoint as well.
inline void push(Hull& h,Line z){
    if(!h.empty()&&finish(h.back())<=finish(z))return;
    while(h.size()>1&&!earlier(h[h.size()-2],h.back(),h.back(),z))h.pop_back();
    h.push_back(z);
}
void overlay(Hull& X,const Hull& B){
    static Hull out;
    out.clear();
    auto j=B.begin();
    for(Line x:X){
        while(j!=B.end()&&(j->c<x.c||(j->c==x.c&&j->s<x.s)))push(out,*j++);
        push(out,x);
    }
    for(;j!=B.end();++j)push(out,*j);
    X.swap(out);
}
void add(Hull& B,const Hull& Y,const Hull& Z,int b,int s){
    B.clear();
    if(Y.empty()||Z.empty())return;
    auto i=Y.begin(),j=Z.begin();
    for(;;){
        push(B,{i->c+j->c+b+4*s,i->s+j->s+s});
        if(i+1==Y.end()&&j+1==Z.end())break;
        if(j+1==Z.end()||(i+1!=Y.end()&&earlier(*i,*(i+1),*j,*(j+1))))++i;
        else ++j;
    }
}
void relax(Hull& X,const Hull& Y,const Hull& Z,int b=0,int s=0){
    static Hull B;
    if(X.empty())add(X,Y,Z,b,s);
    else {add(B,Y,Z,b,s);overlay(X,B);}
}
"""
COHORT = r"""
void cohorts(){
    static Level A;
    A[0]={{0,0}};
    for(const auto& X:M){
        for(int s=1;s<int(L);s++){
            int u=s&(s-1);
            add(A[s],A[u],X[countr_zero(unsigned(s))],0,0);
            auto &V=A[s];
            if(!V.empty()&&!beaten(G[s],V.front().c,right(V.back())))overlay(G[s],V);
        }
    }
}
"""


def hulls():
    base = (
        Path(__file__).parent.parent / "sixtyone/calibrationsweight.cpp"
    ).read_text()
    i, j = base.index("    int term ="), base.index("      for (int l = 0; l < N;")
    form = base[i:j].replace("    Costs best;\n    best.fill(INF);", "")
    raw = (
        PATHS[: PATHS.index("void relax")]
        + MERGE
        + PATHS[PATHS.index("struct Polygon") : PATHS.index("int main")]
    )
    raw = (
        raw.replace("// FORM", form)
        .replace("b+2*z", "b+4*z")
        .replace("X[k-1].c+X[k-1].s<=z.c+z.s", "X[k-1].c+44*X[k-1].s<=z.c+44*z.s")
    )
    calc = (
        STOCK[: STOCK.index("void cohorts()")]
        + COHORT
        + STOCK[STOCK.index("Line best(") :]
    )
    calc = calc.replace("u.c+2*u.s", "u.c+44*u.s").replace(
        "int a=2,b=1;", "int a=44,b=1;"
    )
    assert "b+4*z" in raw and "44*z.s" in raw and "44*u.s" in calc
    source = base[: base.index("  Costs form")] + "};\n" + raw + calc
    pairs = list(combinations(old(59, "sharedlengths")["widths"], 2))
    t = [str(len(pairs)), *[f"{a} {b}" for a, b in pairs]]
    for _, _, n, X, _ in old(54, "pascaldata"):
        A = np.frombuffer(bytes.fromhex(X), dtype="<i2")
        t.extend([str(n), " ".join(map(str, A.tolist()))])
    with TemporaryDirectory() as d:
        path = Path(d) / "w"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O2", "-march=native", "-o", path, "-"],
            input=source,
            text=True,
        )
        words = check_output([path], text=True, input="\n".join(t) + "\n").splitlines()
    out = [[] for _ in range(12)]
    for row in words:
        j, c, s, *w = map(int, row.split())
        assert len(w) == 12 and len(set(w)) <= j and c % 4 == 0
        out[j - 1].append([c, s, w])
    return out


def strict(T):
    K = {Q(0), Q(44)}
    for H in T:
        X = [Q(b - a, x - y) for (a, x, _), (b, y, _) in pairwise(H)]
        assert X == sorted(set(X)) and 0 < X[0] and X[-1] < 44
        K.update(X)
    out = []
    I = [0] * 12
    for u, v in pairwise(sorted(K)):
        for j, H in enumerate(T):
            k = I[j]
            if k + 1 < len(H) and Q(H[k + 1][0] - H[k][0], H[k][1] - H[k + 1][1]) == u:
                I[j] += 1
        H = [V[k] for V, k in zip(T, I, strict=True)]
        lo, hi = u, v
        strict_here = True
        for j in range(1, 5):
            for k in range(5, 13):
                if k == 5:
                    a, b = [H[j - 1][q] - H[4][q] for q in range(2)]
                else:
                    a, b = [
                        (k - 5) * H[j - 1][q]
                        + (5 - j) * H[k - 1][q]
                        - (k - j) * H[4][q]
                        for q in range(2)
                    ]
                if a * u.denominator + b * u.numerator <= 0:
                    strict_here = False
                if b > 0:
                    lo = max(lo, Q(-a, b))
                elif b < 0:
                    hi = min(hi, Q(-a, b))
                elif a <= 0:
                    hi = lo
        if lo < hi:
            if out and out[-1][1] == lo and strict_here:
                out[-1][1] = hi
            else:
                out.append([lo, hi])
    return [[str(a + 4), str(b + 4)] for a, b in out]


def run():
    T = hulls()
    for p, _, _, U, _ in old(63, "calibrationsstock")[2:4]:
        assert [min(c + (p - 4) * s for c, s, _ in X) for X in T] == [
            b + p * s for b, s, _ in U
        ]
    intervals = strict(T)
    print([len(x) for x in T], intervals, flush=True)
    return {"fronts": T, "wins": intervals}


if __name__ == "__main__":
    emit(run)

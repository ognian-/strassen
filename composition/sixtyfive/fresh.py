"""Parity of ordered roles on the seventy four-sets, with literal 78-row tests."""

import subprocess
from functools import reduce
from itertools import combinations
from operator import xor
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from ..sixtyfour.fresh import WORDS, check_prime, gates, mask, read, solve, span
from ._write import emit

V = "01234567"
PAIRS, TRIPLES, QUADS = [["".join(w) for w in combinations(V, r)] for r in (2, 3, 4)]


def incl(u, words):
    return sum(1 << i for i, t in enumerate(words) if set(u) <= set(t))


def lower(s, words):
    return sum(1 << i for i, t in enumerate(words) if set(t) <= set(s))


def face(w):
    return w[1:] if w.startswith("o") else "".join(sorted(w))


def data(w):
    """Terms after stripping quartic, and constant for O, from a physical row."""
    if w.startswith("o"):
        return lower(w[1:], PAIRS), 0
    return lower(w[:2], PAIRS), lower(w[0] + w[2:], TRIPLES)


def cochains():
    B24 = [incl(t, QUADS) for t in PAIRS]
    B34 = [incl(t, QUADS) for t in TRIPLES]
    B25 = [incl(t, list(combinations(V, 5))) for t in PAIRS]
    for w in WORDS:
        p, t = data(w)
        observed = 1 << QUADS.index(face(w))
        if w[0] == "o":
            observed ^= (1 << 70) - 1
        for code, rows in [(p, B24), (t, B34)]:
            observed ^= reduce(xor, [u for j, u in enumerate(rows) if code >> j & 1], 0)
        assert observed == mask(w)
    return {
        "ranks": [
            len(rows) - len(solve(rows)[1]) for rows in (B24, B34, B25, B24 + B34)
        ],
        "cut_weights": [
            reduce(xor, [incl(u, QUADS) for u in V[:r]]).bit_count()
            for r in range(1, 5)
        ],
        "roles": len(WORDS),
    }


def setup():
    rng = Random(1)
    roles = {t[1:]: [t] for t in WORDS[:70]}
    for w in WORDS[70:]:
        roles[face(w)].append(w)
    S = list(roles) + [q for q in ["0123", "0145", "2367", "4567"] for _ in range(2)]
    group = {s: rng.sample(v, 2 * S.count(s)) for s, v in roles.items()}
    options = [(group[s].pop(), group[s].pop()) for s in S]
    F = [(mask(a), mask(b)) for a, b in options]
    y, null = solve([a ^ b for a, b in F], reduce(xor, [a for a, _ in F]))
    assert len(null) == 23
    return options, S, y, null


SEARCH = r"""
#include <cstdio>
using L=unsigned long long;
using U=__uint128_t;
U input() {
  L a,b;
  if (scanf("%llu%llu",&a,&b)!=2) __builtin_trap();
  return (U(a)<<64)|b;
}
int wt(U x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int bit(U x) {return L(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
struct Stats {
  int full=0,passed=0,hist[79]={},top=0,arg=-1,last=-1;
  void add(int m,int d) {
    ++passed; ++hist[d];
    if(d>top){top=d;arg=m;last=m;}
    if(d==top){if(m<arg)arg=m; if(m>last)last=m;}
  }
  void print(){
    printf("%d %d %d %d %d",full,passed,top,arg,last);
    for(int t:hist)printf(" %d",t);
    printf("\n");
  }
};
int main(){
  L inc[21];for(L &t:inc)t=input();
  for(int mode=0;mode<2;mode++) {
    L word=input(); int hist[57]={};
    for(int i=0;i<1<<21;i++){
      if(i)word^=inc[__builtin_ctz(i)];
      ++hist[__builtin_popcountll(word)];
    }
    for(int t:hist)printf("%d ",t);
    printf("\n");
  }
  U rows[78][2],dim[2],z=input(),sw[17];
  for(U &v:sw)v=input();
  for(auto &row:rows)for(auto &v:row)v=input();
  for(U &t:dim)t=input();
  Stats old,all;
  for(int i=0;i<(1<<17);i++){
    if(i) z^=sw[__builtin_ctz(i)];
    const int m=i^(i>>1);
    U piv[70]={},tag[70],ker[8];
    int k=0;
    for(int a=0;a<78;a++){
      U v=rows[a][int((z>>a)&1)],u=U(1)<<a;
      while(v){
        int b=bit(v);
        if(!piv[b]){piv[b]=v;tag[b]=u;break;}
        v^=piv[b];u^=tag[b];
      }
      if(!v){
        if(k==8){++k;break;}
        ker[k++]=u;
      }
    }
    if(k!=8)continue;
    all.full++;
    if(m<2048)old.full++;
    int d=wt((dim[0]&~z)|(dim[1]&z));
    if(d<4 || d>54)continue;
    U u=0;
    bool ok=true;
    for(int j=1;j<=255;j++){
      u^=ker[__builtin_ctz(j)];
      if(wt(u)<14){ok=false;break;}
    }
    if(!ok)continue;
    bool seen[256]={};
    int ct=0;
    for(int a=0;a<78;a++){
      int col=0;
      for(U v:ker)col=2*col+int((v>>a)&1);
      if(!seen[col]){++ct;seen[col]=true;}
    }
    all.add(m,ct);
    if(m<2048)old.add(m,ct);
  }
  old.print();all.print();
}
"""


def census(opts, y, null):
    vec = [
        *(incl(p, TRIPLES) for p in PAIRS if "0" not in p),
        *(reduce(xor, [incl(v, TRIPLES) for v in V[:d]]) for d in (1, 3)),
        y,
        *null[:17],
        *(mask(w) for opt in opts for w in opt),
        *(
            sum(1 << i for i, opt in enumerate(opts) if opt[j].startswith("o"))
            for j in (0, 1)
        ),
    ]
    text = "".join(f"{u >> 64} {u % 2**64}\n" for u in vec)
    with TemporaryDirectory() as d:
        path = Path(d) / "fresh"
        subprocess.run(
            ["g++", "-x", "c++", "-", "-O3", "-march=native", "-std=c++20", "-o", path],
            input=SEARCH,
            text=True,
            check=True,
        )
        out = subprocess.check_output([path], input=text, text=True)
    t1, t3, old, new = [list(map(int, s.split())) for s in out.splitlines()]

    def hist(row):
        return {str(i): w for i, w in enumerate(row) if w}

    def stats(r):
        return {
            "full": r[0],
            "passed": r[1],
            "top": r[2],
            "first": r[3],
            "last": r[4],
            "histogram": hist(r[5:]),
        }

    return {
        "T1": hist(t1),
        "T3": hist(t3),
        "eleven": stats(old),
        "seventeen": stats(new),
    }


def words(options, y, null, m):
    z = y ^ reduce(xor, [q for i, q in enumerate(null) if m >> i & 1], 0)
    return [opt[z >> i & 1] for i, opt in enumerate(options)]


def assess(W):
    assert len(set(W)) == 78 and all(w in WORDS for w in W)
    rows = [mask(w) for w in W]
    ker = solve(rows)[1]
    assert reduce(xor, rows) == 0
    if len(ker) != 8:
        return None
    cols = [sum((q >> j & 1) << i for i, q in enumerate(ker)) for j in range(78)]
    o = sum(w[0] == "o" for w in W)
    shortest = min(q.bit_count() for q in span(ker)[1:])
    if not (4 <= o <= 54 and shortest >= 14):
        return None
    pairs = [[i, j] for i, j in combinations(range(78), 2) if cols[i] == cols[j]]
    return {
        "words": W,
        "dimensions": o,
        "shortest": shortest,
        "distinct": len(set(cols)),
        "columns": cols,
        "pairs": pairs,
    }


def audit(d):
    W = d["words"]
    assert all(mask(w) == sum((a % 2) << j for j, a in enumerate(read(w))) for w in W)
    p, t = [reduce(xor, z) for z in zip(*(data(w) for w in W), strict=True)]
    cut, sign = next(
        (k, s)
        for r in (1, 3)
        for k in combinations(V, r)
        for s in (0, 1)
        if p
        == sum(1 << i for i, a in enumerate(PAIRS) if (len(set(k) & set(a)) + s) % 2)
    )
    assert d["pairs"]
    i, j = d["pairs"][0]
    kept = [mask(w) for l, w in enumerate(W) if l not in (i, j)]
    assert len(kept) - len(solve(kept)[1]) == 69
    d.update(
        p=p,
        t=t,
        cut="".join(cut),
        complement=sign,
        t_weight=t.bit_count(),
        additional={str(q): check_prime(W, q) for q in (3, 5, 7)},
    )
    return d


def run():
    opts, S, y, null = setup()
    table = census(opts, y, null)
    assert [table["eleven"][x] for x in ("full", "passed", "top")] == [2034, 1889, 68]
    d = assess(words(opts, y, null, table["seventeen"]["first"]))
    other = assess(words(opts, y, null, table["seventeen"]["last"]))
    assert d["distinct"] == table["seventeen"]["top"] == other["distinct"]
    assert table["seventeen"]["histogram"][str(d["distinct"])] == 2
    return {
        "cochains": cochains(),
        "gates": gates(S),
        "free": len(null),
        "table": table,
        "nearest": audit(d),
        "other": audit(other),
    }


if __name__ == "__main__":
    emit(run)

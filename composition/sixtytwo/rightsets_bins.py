"""Private common fourth mask, committed on every first bin."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone import rightsets_marks as m
from ._write import emit

WRAP = r"""
  if(!on && freeze && d==3 && cap>=0 && address<1024){
    int z=address;
    if((address & ~live(g)) || 1+int(popcount(unsigned(address)))+bool(address & 768)>room){
      address=1024;
      int r=next(g,i,d,used,w,c,due,room,false,true,tree,cap);
      address=z;return r;
    }
    int lower=next(g,i,d,used,w,c,due,room,false,false,tree,cap);
    if(lower==999)return 999;
    address=1024;
    Tree gratis;
    int early=next(g,i,d,used,w,c,due,room,false,true,gratis,lower);
    address=z;
    if(early==lower){tree=move(gratis);return early;}
  }

  if(!on && !freeze && d==4 && delay==1){
    const int z=address;
    if(cap<0)return 999;
    static map<Key,Value> bins_cache;
    Key key{g.a,g.b,g.c,B(i),B(d),B(used),B(w),B(c),B(due),B(room),0};
    auto it=bins_cache.find(key);
    if(it!=bins_cache.end()){
       if(it->second.bill<=cap){tree=it->second.tree;return it->second.bill;}
       if(it->second.cap>=cap)return 999;
    }
    int startcap=cap;
    delay=-1;
    int lower=next(g,i,d,used,w,c,due,room,false,false,tree,cap);
    delay=1;
    if(lower==999)return 999;
    address=1024;
    Tree nofour;
    int best=next(g,i,d,used,w,c,due,room,false,true,nofour,cap);
    address=z;
    if(best<999){
      cap=best-1;tree=move(nofour);
      if(best==lower){bins_cache[key]={best,startcap,tree};return best;}
    }
    int L=live(g);
    auto attempt=legal[L];
    // Restricted upper search only for the unappointed bin of the external 636 control.
    // Mask 6 serves it globally. The others are its six actual fourth masks in the
    // earlier protected-bin optimum. This condition cannot occur on a named route.
    if(g.size()==57 && used==530)attempt={6,272,353,362,384,864,888};
    auto priority=[&](int a){
       return count(tree.begin(),tree.end(),a)+10*(a==40||a==128||a==6);
    };
    stable_sort(attempt.begin(),attempt.end(),[&](int a,int b){return priority(a)>priority(b);});
    for(int mask:attempt){
      if(popcount(unsigned(mask))+bool(mask&768)+2>room)continue;
      address=mask;
      Tree out;
      int r=next(g,i,d,used,w,c,due,room,false,true,out,cap);
      if(r<best){
        best=r;
        cap=best-1;
        tree=move(out);
        if(best==lower)break;
      }
    }
    address=z;
    bins_cache[key]={best,startcap,tree};
    return best;
  }
"""


def bins(M, s, G, a, tokens):
    bill, reg = m.replay(M, s, G, 1, a, tokens)
    it = iter(tokens)

    def visit(t, j, marks):
        x = next(it)
        if x == -2:
            visit(t, j, marks)
            visit(t, j, marks)
        elif x:
            next(it)
            if j == 3:
                mark = x
                if t & G == G and s[3][0] and a != s[0][3]:
                    mark ^= s[0][s[3][0] - 1]
                marks.add(mark)
            for u in M.fork(t, x):
                visit(u, j + 1, marks)

    assert next(it) == s[0][0]
    next(it)
    info = []
    for t in M.fork(M.top, s[0][0]):
        seen = set()
        visit(t, 1, seen)
        assert len(seen) <= 1
        info.append([t.bit_count(), next(iter(seen), 0)])
    return bill["edits"], info, reg


def run():
    old = m.read("rightsets_marks", 60)["examples"]
    prior = m.read("rightsets_marks", 61)
    extra = [s for s, _ in prior["all_named"]]
    M = m.Game()
    G, _ = m.source()
    entries = [(m.reshape(e), e["arrival"]) for e in old] + [(s, M.V) for s in extra]
    tests = {}
    info = []
    for s, target in entries:
        Z, K, V, W = s
        for a in m.addresses(s):
            key = (1, a, sum(V), 969, *m.chunks(target), *Z, *K, *V, *W)
            info.append((s, target, a, tests.setdefault(key, len(tests))))
    src = Path(m.__file__).with_name("rightsets_sibling.cpp").read_text()
    hook = "  if (on || d < 3 || cap < 0)"
    assert src.count(hook) == 1
    with TemporaryDirectory() as d:
        path = Path(d) / "bins"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O2", "-march=native", "-o", path],
            input=src.replace(hook, WRAP + hook).replace(
                "cout << endl;", "cout << endl;cerr << idx << endl;"
            ),
            text=True,
        )
        lines = check_output([path], input=m.data(G, tests), text=True).splitlines()
    answers = []
    for j, line in enumerate(lines):
        idx, a, b, *r = map(int, line.split())
        assert idx == j
        answers.append((b, r[12:]))
    examples, success, patterns = [], [], Counter()
    for i, (s, t, a, q) in enumerate(info):
        b, tree = answers[q]
        obs = []
        if b < 999:
            v, obs, _reg = bins(M, s, t, a, tree)
            assert v == b
        if i < 11:
            examples.append([a, b, obs])
        else:
            patterns[tuple(s[0]), sum(s[2]), b] += 1
            if b < 999:
                success.append([i, b, obs])
    return {
        "controls": examples,
        "feasible": success,
        "profiles": sorted(patterns.items()),
        "policies": [[q, b, T] for q, (b, T) in enumerate(answers) if b < 999],
    }


if __name__ == "__main__":
    emit(run)

"""Reissue at read three, then two, within the physical 36-history branch."""

from itertools import chain
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyfive.rightsets_cold import bins, catalogue, fragments, m
from ._write import emit

MAIN = """
  Set subgroup;
  int root, wk, cert, due, room;
  cin>>subgroup.a>>subgroup.b>>subgroup.c>>root>>wk>>cert>>due>>room;
  delay=0;
  for(mode=0;mode<3;mode++) {
    known.clear();
    for(int q:order) {
      if(!(q&256)||(q&~live(subgroup)))continue;
      address=q;
      Tree tree;
      int b=next(subgroup,2,4,root,wk,cert,due,room,false,true,tree,0);
      if(!b){
        cout<<mode<<" "<<address;
        for(int j:tree)cout<<" "<<j;
        cout<<endl;
      }
    }
  }
}
"""
PRUNE = """
  if(freeze && d==3) {
     Tree lower;
     if(next(g,i,d,used,w,c,due,room,false,false,lower,cap)==999)return 999;
  }
"""


def run():
    M = m.Game()
    info, _ = catalogue(M)
    s, t, a, b, _Y, V = info[85]
    X = fragments(M, V)
    g = M.fork(M.top, V[0])[-1]
    z, k = V[:2]
    h, _mark, _e, _, nc, nd = m.options(z, 1, 0, 3, False, 5, M.b, k, 0)
    assert h == s[2][0] and g.bit_count() == 36 and X[-1][:2] == [355, 2]
    text = (
        m.data(m.source()[0], {})
        + " ".join(map(str, [*m.chunks(g), z, k, nc, nd, sum(s[2]) - h]))
        + "\n"
    )
    src = (
        Path(m.__file__)
        .with_name("rightsets_sibling.cpp")
        .read_text()
        .split("  int idx, room, cap;")[0]
    )
    src = (
        src.replace("int branch(Set,", "int mode; int branch(Set,")
        .replace("  if (on || d < 3", PRUNE + "  if (on || d < 3")
        .replace("if (x & ~L)", "if(d==4 && mode<2 && x!=355)continue; if (x & ~L)")
        .replace(
            "if (on && k !=", "if(d==4 && mode==0 && k!=2)continue; if (on && k !="
        )
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "warm"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O2", "-o", path],
            text=True,
            input=src + MAIN,
        )
        lines = check_output([path], text=True, input=text).splitlines()
    result = [[], [], []]
    for line in lines:
        rule, q, *R = map(int, line.split())
        W = V[:2] + list(chain.from_iterable([*X[:-1], R]))
        cost, y, _ = bins(M, s, t, a, W)
        assert cost == b and y[-1] == [36, q]
        result[rule].append([q, R])
    assert all(any(v == 264 for v, _ in r) for r in result)
    print([[v for v, _ in r] for r in result])
    return {
        "control": [info[i][2:5] for i in [0, 1, 4, 85]],
        "initial": [z, k, h, nc, nd],
        "live": M.live(g),
        "trees": result,
    }


if __name__ == "__main__":
    emit(run)

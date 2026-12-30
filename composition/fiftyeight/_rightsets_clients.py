"""Send a joint late address holding both client and outage fixed on the first read."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive import savedcount as lv
from ..fiftyseven.rightsets import read


def active():
    from ..fortyfive.witness import m, old

    caps = dict(zip(read("clientmenus")["active"], (1, 1, 3, 2, 4, 3), strict=True))
    caps.update(
        dict.fromkeys((19, 45, 73, 86, 99, 112, 139, 155, 165, 169, 173, 178), 1)
    )
    caps.update({139: 2, 155: 2, 165: 2, 169: 2, 178: 2})
    _, trials = m.prepare()
    games = {}
    idx = -1
    for game, report in zip(trials, old("signed")["reports"], strict=True):
        states, bit, goals = game[3]
        for p, _, rows in report["faults"]:
            for s, q, *_ in rows:
                idx += 1
                if idx in caps:
                    assert q == sum(
                        1 << j for j, t in enumerate(states) if (t & p).bit_count() == s
                    )
                    games[idx] = (states, 2 * bit, caps[idx], q, goals)
    return games


def tables(games):
    # The five domain lists, physical count bins and covers are those of LV.
    # Bit j is a whole active client. Keep all feasible late choices per count branch.
    src = (
        Path(lv.__file__)
        .with_name("_savedcount.cpp")
        .read_text()
        .split("void table")[0]
    )
    src = src.replace(
        "for (int v = 0; v < NS; v++) {\n    if (v == u)",
        "for (int v = 0; v < NS; v++) {\n    if (cap[v]>(u==1023?3:1)) continue;\n    if (v == u)",
    )
    src += r"""
int main() {
  input();
  prepare();
  for(int u=0;u<NS;++u){
    int n=min(6,bits(u)+1);
    goods(u,n);
    for(auto C:partitions[n]){
      int a=C[2]?2:C[1]?1:0;
      if(a==0&&u!=1023)continue;
      if(a==2){
        flags z=ALL;
        for(int t:C)if(t)z&=feasible[t][0];
        if(z) cout<<u<<" 2 "<<C[0]<<" "<<C[1]<<" "<<C[2]<<" "<<C[3]<<" "<<z<<"\n";
        continue;
      }
      cout<<u<<" "<<a<<" "<<C[0]<<" "<<C[1]<<" 0 0";
      for(int t:C) if(t)
        for(int v=0;v<NS;++v) if(cap[v]<=(a?1:3)) cout<<" "<<feasible[t][v];
      cout<<"\n";
    }
  }
}
"""
    with TemporaryDirectory() as d:
        path = Path(d) / "tab"
        check_output(
            ["g++", "-std=c++20", "-O1", "-x", "c++", "-", "-o", path],
            input=src.encode(),
        )
        data = check_output([path], input=lv.pack(games)[2].encode())
    return data.splitlines()


def union(answers):
    z = 0
    for a in answers:
        z |= a
    return z


def command(v):
    return [i for i in range(1024) if i.bit_count() <= v]


FULL = (1 << 21) - 1


def screen():
    games = active()
    rows = tables(games)
    out = {}
    single = command(1)
    for line in rows:
        u, a, c, e, g, f, *bits = map(int, line.split())
        if a == 2:
            replies = [bits]
            words = [0]
        elif a:
            replies = [bits[:11], bits[11:]]
            words = single
        else:
            replies = [bits]
            words = command(3)
        profiles = [FULL] * 3
        for b in replies:
            if a == 1:
                one = 0
                two = three = four = 0
                for j in (1, 3, 5, 7, 9):
                    v = b[j] | b[j + 1]
                    four |= v & three
                    three |= v & two
                    two |= v & one
                    one |= v
                p = b[0] | b[7]
                cover = [two | p, three | p, four | p]
            else:
                z = FULL
                cover = []
                for h in (1, 2, 3):
                    for raw in lv.stocks(h):
                        z &= union(
                            r
                            for v, r in zip(words, b, strict=True)
                            if not v & ~(raw | 64)
                        )
                    cover.append(z)
            profiles = [x & y for x, y in zip(profiles, cover, strict=True)]
        for h, x in enumerate(profiles, 1):
            box = out.setdefault((h, a), {})
            if x:
                box.setdefault(x, (u, [c, e, g, f], replies))
    rec = []
    for h in (1, 2, 3):
        allp = {x: (a, *v) for (j, a), d in out.items() if h == j for x, v in d.items()}
        top = [x for x in allp if not any(x != y and x & y == x for y in allp)]
        n = next(
            i
            for i in range(1, 4)
            if any(union(z) == FULL for z in combinations(top, i))
        )
        rec.append(
            [
                h,
                [len(out.get((h, a), {})) for a in range(3)],
                n,
                [[x, *allp[x]] for x in sorted(top)],
            ]
        )
    return rec, lv.pack(games)[0]

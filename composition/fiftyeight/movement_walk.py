"""Directed work lower bound and both leaf charges in the actual tied walk."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyseven.movement import read

BODY = r"""
  int id, base;
  while (cin >> id >> base) {
    t.start(id);
    int floor = 0;
    for (int which : {base, int(names.size())-1}) {
      auto &o=names[which];
      Walk v(g,o);
      bool ok=v.opening()&&v.finish();
      assert(ok && v.length==48);
      if(!floor) {
        Mark x=g.root;
        int forced=0;
        for(int gate : {24,31,37,41}) {
          x=g.next(x,gate);
          forced+=popcount(g.record(x).arcs);
        }
        floor=popcount(g.record(g.root).arcs)+max(6,forced);
        x=g.next(g.root,v.path[0]);
        int until=0;
        bool fixed=true;
        for(int j=1;j<48;j++) {
          floor+=min(8,47-j);
          if(fixed) {
            floor+=popcount(g.record(x).arcs);
            if(v.path[j]<50)until=j;
            else fixed=false;
          }else ++floor;
          x=g.next(x,v.path[j]);
        }
        for(const auto &[z,r]:g.memory) {
          if(r.epoch!=g.epoch)continue;
          for(auto h=r.tried & ~r.yes;h;h&=h-1) {
            int depth=countr_zero(h), j=39+depth-popcount(z);
            if(j>=1 && j<=until) floor+=popcount(r.arcs);
          }
        }
        assert(floor>=394);
      }
      assert(v.work>=floor);
      Shift s(g,v.path,18,4);
      s.budget=2048;
      s.stop_at_floor=true;
      Schedule target;
      auto p=s.run(target);
      assert(p<=v.charge && s.work<=1506 && p[1]+p[2]==p[0]);
      array<int32_t,8> row{id, floor,v.work,s.work,v.charge[1],v.charge[2],p[1],p[2]};
      cout.write(reinterpret_cast<char *>(row.data()),sizeof(row));
    }
  }
}
"""


def board(old):
    import numpy as np

    from ..fiftyfour.namepolicies import axes, subsets, unrank
    from ..fiftyfour.smoothcuts import keys

    K = keys()

    def condition(j):
        a, S = old["readings"][j]
        return a, {k for k, u in enumerate(axes()[a]) if tuple(S) in subsets(u)}

    B = [condition(t) for t in (41, 16, 34)]

    def query(k):
        x = unrank(int(k))
        p, q, r = [x[j] in A for j, A in B]
        return (0 if q else 1) if p else (2 if r else 3)

    return K, np.asarray([query(k) for k in K])


def measure(K, Y, menu):
    import numpy as np

    from ..fiftythree.walks import source

    folder = Path(__file__).parents[1] / "fiftysix"
    code = (folder / "stopwalk.cpp").read_text().split("  int id;")[0] + BODY
    data = (
        source()
        + str(len(menu))
        + "\n"
        + "".join(" ".join(map(str, row)) + "\n" for row in menu)
    )
    data += "".join(f"{i} {j}\n" for i, j in zip(K, Y, strict=True))
    with TemporaryDirectory() as d:
        path = Path(d) / "walk"
        cpp = path.with_suffix(".cpp")
        cpp.write_text(code)
        check_call(["g++", "-std=c++20", "-O3", "-I", folder, cpp, "-o", path])
        raw = check_output([path], input=data.encode())
        m = np.frombuffer(raw, dtype="=i4").reshape(len(K), 2, 8)
        assert np.all(m[:, :, 0] == K[:, None])
        return m


def run(times, inputs):
    from itertools import product

    old = read("stopwork")
    control = read("movement_walk", 57)
    base = old["prices"][1][2][-1]
    assert base[2:6] == [41, 16, 34, [12, 14, 15, 3]]
    menu = [old["names"][j] for j in base[5]] + [control["names"][control["winner"]]]
    K, Y = board(old)
    assert len(K) == 116820
    M = measure(K, Y, menu)
    charges = []
    for j in range(4):
        T = M[Y == j]
        assert len(T) == base[6][j][0]
        credit = T[:, :, 2:].sum(0)
        if not j:
            assert credit[1, [0, 2, 3]].tolist() == control["total"][control["winner"]]
        charges.append(credit.tolist())
    result = []
    for choice in product((0, 1), repeat=4):
        for modes in product((0, 1), repeat=4):
            w = 2 * len(K)
            a = b = 0
            for j, (k, r) in enumerate(zip(choice, modes, strict=True)):
                x, y, u, v, p, q = charges[j][k]
                w += x + r * y
                a += p if r else u
                b += q if r else v
            count = 4 - sum(choice) + int(any(choice))
            result.append(
                [
                    w + 1000 * (a + b) + 48 * count,
                    [a, b],
                    count,
                    w,
                    list(choice),
                    list(modes),
                ]
            )
    anchor = next(x for x in result if x[-2:] == [[0, 0, 0, 0], [0, 1, 1, 1]])
    assert anchor[:2] == [base[0] + 192, base[-1]]
    same = [t for t in result if t[1] == base[-1]]
    return {
        "charges": charges,
        "lower": [int(M[:, 0, 1].min()), int(M[:, 0, 1].sum())],
        "control": anchor,
        "all": min(result),
        "equal": min(same),
        "equal_count": len(same),
        "introduced": min(q for q in result if any(q[-2])),
        "caps": [min(t for t in result if t[2] <= j) for j in range(1, 5)],
    }

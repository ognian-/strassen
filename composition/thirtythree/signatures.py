"""Comparison-equivalent post-insertion lists with explicit multiplicities."""

from ..twentynine.jones import source, compiled, tables, old, payload
from tempfile import TemporaryDirectory
from subprocess import check_output
from .common import get


def run(times, inputs):
    budget = 176
    _, _, laws = tables()
    v = old("representations")
    b = old("boundary")
    data = "\n".join(" ".join(map(str, t)) for law in laws for t in law)
    code = source()
    code = (
        code.rsplit("  long long nodes = 0;", 1)[0]
        + """
    for(auto &t:bank){
       map<vector<long long>,vector<int>> groups;
       for(auto &c:t){
         vector<long long> key(c.price.begin(),c.price.end());
         for(auto h:{c.bounds.lo,c.bounds.hi})for(auto v:h)key.push_back(v);
         for(auto &r:c.rules)for(auto v:r)key.push_back(v);
         groups[key].push_back(c.id);
       }
       cout<<groups.size()<<endl;
       for(auto &r:groups){for(int j:r.second)cout<<j<<" ";cout<<endl;}
    }
    return 0;
    }
    """
    )
    out = []
    with TemporaryDirectory() as d:
        exe = compiled(d, code, "lists")
        for r in get("jones", inputs)["results"]:
            i = r["edit"]
            sets = [
                [r[2:] for r in v[i]["post"] if r[0] == side and r[1] <= budget]
                for side in (1, 0)
            ]
            sets[1].extend(r[2:] for r in b[i] if r[1] <= budget)
            raw = iter(
                check_output(
                    [exe],
                    text=True,
                    input="\n".join(payload(budget, i, 1, data, sets + [[], []])),
                ).splitlines()
            )
            sizes = list(map(int, next(raw).split()))
            assert sizes[:2] == r["filtered"][:2]
            for j, n in enumerate(sizes):
                blocks = [
                    list(map(int, next(raw).split())) for _ in range(int(next(raw)))
                ]
                assert sum(map(len, blocks)) == n == len(set(sum(blocks, [])))
                if n:
                    out.append(
                        [i, j, n, len(blocks), [q for q in blocks if len(q) > 1]]
                    )
    return out

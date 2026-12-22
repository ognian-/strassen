"""Group by all reachable branch answers at narrowing, keeping physical IDs."""

from ..twentynine import jones as j
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
from subprocess import check_output
from .common import get


def run(times, inputs):
    budget = 200
    _, _, laws = j.tables()
    v = j.old("representations")
    b = j.old("boundary")
    data = "\n".join(" ".join(map(str, t)) for law in laws for t in law)
    code = j.source().split("            Rules fresh;")[0]
    code = code.replace(
        "  long long nodes = 0;",
        """map<int,vector<int>> groups[2];
    for(int h:{2,3})for(auto &u:bank[h])groups[h-2][u.id]={};
    long long nodes=0;""",
    ).replace("++work[1];", "++work[1];groups[0][r.id].push_back(work[0]);")
    code += """
            Rules fresh;
            auto before=z;
            for(auto &a:pre(z.lo))fresh.compare(t.price,a,1,true,a[0]==a[1]);
            fresh.tidy();
            all.push_back(&fresh);
            int status=!narrow(z,all)?0:1+(before.lo!=z.lo||before.hi!=z.hi);
            all.pop_back();
            groups[1][t.id].push_back(3*work[1]+status);
            groups[0][r.id].push_back(-3*(t.id+1)-status);
            if(status){for(auto x:z.lo)for(auto p:{&groups[0][r.id],&groups[1][t.id]})p->push_back(-1000000-x);
            for(auto x:z.hi)for(auto p:{&groups[0][r.id],&groups[1][t.id]})p->push_back(-2000000-x);}
          }
          all.pop_back();
        }
      }
    }
    cout<<work[0]<<" "<<work[1]<<" "<<work[4]<<endl;
    for(auto &m:groups){
      map<vector<int>,vector<int>> answers;
      for(auto &q:m)answers[q.second].push_back(q.first);
      cout<<answers.size()<<endl;
      for(auto &q:answers){
        cout<<q.first.size();
        for(int i:q.second)cout<<" "<<i;
        cout<<endl;
      }
    }
    }
    """
    with TemporaryDirectory() as d:
        blind = j.compiled(d, j.blind_source(budget + 1), "blind")
        odd = j.compiled(d, j.prefix(False, budget + 1), "odd")
        exe = j.compiled(d, code, "sig")

        def one(r):
            i = r["edit"]
            pre = j.scan(blind, i, laws[0], True)
            extra = j.scan(odd, i, laws[1])
            sets = [
                [r[2:] for r in v[i]["post"] if r[0] == side and r[1] <= budget]
                for side in (1, 0)
            ]
            sets[1].extend(r[2:] for r in b[i] if r[1] <= budget)
            sets.append(
                sorted({tuple(r[2:]) for r in v[i]["pre"] + pre if r[1] <= budget})
            )
            sets.append([r[2:] for r in extra if r[0] == 1])
            lines = iter(
                check_output(
                    [exe],
                    text=True,
                    input="\n".join(j.payload(budget, i, 1, data, sets)),
                ).splitlines()
            )
            assert list(map(int, next(lines).split())) == r["filtered"]
            assert list(map(int, next(lines).split())) == [
                r["work"][k] for k in [0, 1, 4]
            ]
            out = []
            for n in r["filtered"][2:]:
                gs = [
                    list(map(int, next(lines).split())) for _ in range(int(next(lines)))
                ]
                assert (
                    sum(len(t) - 1 for t in gs)
                    == len({x for t in gs for x in t[1:]})
                    == n
                )
                out.append([n, len(gs), gs])
            return [i, out]

        with ThreadPoolExecutor(3) as pool:
            return list(pool.map(one, get("jones", inputs)["results"]))

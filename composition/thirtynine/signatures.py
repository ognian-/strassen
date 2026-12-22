"""Group by all reachable branch answers at narrowing, keeping physical IDs."""

from ..twentynine import jones as j
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
from subprocess import check_output
from .common import get


def run(times, inputs):
    budget = 216
    _, _, laws = j.tables()
    v = j.old("representations")
    b = j.old("boundary")
    data = "\n".join(" ".join(map(str, t)) for law in laws for t in law)
    code = "#include <numeric>\n" + j.source().split("            Rules fresh;")[0]
    code = code.replace(
        "  long long nodes = 0;",
        """map<int,vector<int>> groups[2];
    for(int h:{2,3})for(auto &u:bank[h])groups[h-2][u.id]={};
    map<vector<int>,vector<int>> entries;
    map<vector<Z>,vector<int>> active;
    long long same=0,errors=0;
    long long repeated=0,different=0;
    vector<int> first;
    long long nodes=0;""",
    ).replace("++work[1];", "++work[1];groups[0][r.id].push_back(work[0]);")
    code += """
            Rules fresh;
            auto before=z;
            for(auto &a:pre(z.lo))fresh.compare(t.price,a,1,true,a[0]==a[1]);
            fresh.tidy();
            all.push_back(&fresh);
            int status=!narrow(z,all)?0:1+(before.lo!=z.lo||before.hi!=z.hi);
            if(status){
              int k=-1,w=0;
              vector<int> key,answer;
              auto add=[](vector<int>&v,const Box&b){
                v.insert(v.end(),b.lo.begin(),b.lo.end());
                v.insert(v.end(),b.hi.begin(),b.hi.end());
              };
              add(key,z);
              for(int i=0;i<10;i++)if(z.hi[i]-z.lo[i]>w)k=i,w=z.hi[i]-z.lo[i];
              if(k>=0){
                for(int sign:{0,1}){
                  Box b=z;
                  int mid=z.lo[k]+w/2;
                  if(sign)b.lo[k]=mid+1;else b.hi[k]=mid;
                  bool ok=narrow(b,all);
                  answer.push_back(ok);
                  if(ok)add(answer,b);
                }
                vector<Z> full(key.begin(),key.end());
                set<Rule> live;
                for(auto stack:all)for(auto &h:*stack){
                  Z maximum=h[10];
                  for(int i=0;i<10;++i)maximum+=h[i]*(h[i]>0?z.hi[i]:z.lo[i]);
                  if(maximum<=0)continue;
                  auto a=h;
                  for(int i=0;i<10;i++)if(z.hi[i]==z.lo[i]){
                     a[10]+=a[i]*z.lo[i]; a[i]=0;
                  }
                  Z g=0; for(auto v:a)g=std::gcd(g,v);
                  if(g>1)for(auto &v:a)v/=g;
                  live.insert(a);
                }
                for(auto &h:live)full.insert(full.end(),h.begin(),h.end());
                auto [item,fresh_key]=active.emplace(full,answer);
                if(!fresh_key){ ++same; errors+=item->second!=answer; }
                auto [it,new_]=entries.emplace(key,answer);
                if(!new_){
                  repeated++;
                  if(it->second!=answer){
                    different++;
                    if(first.empty()){
                      first=key;
                      first.insert(first.end(),it->second.begin(),it->second.end());
                      first.insert(first.end(),answer.begin(),answer.end());
                    }
                  }
                }
              }
            }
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
    cout<<active.size()<<" "<<same<<" "<<errors<<" "<<entries.size()<<" "<<repeated<<" "<<different;
    for(int q:first)cout<<" "<<q;
    cout<<endl;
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
            comparison = list(map(int, next(lines).split()))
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
            assert comparison[2] == 0
            return [i, comparison[:6]]

        with ThreadPoolExecutor(3) as pool:
            return list(pool.map(one, get("jones")["results"]))

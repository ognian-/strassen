"""Necessary common clock for arbitrary commuting-order permutations on 538."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyfour.choicesfree import CPP as OLD
from ..sixtyfour.choicesfree import contacts, inputs, s
from ._write import emit

POST = r"""
 // Precompute possible times of each selected payment in each relevant projection.
 vector<int> fixed;
 int touch[130][3]{}, nt[130]{};
 bool join[130]{};
 unsigned ban[130]{};
 struct Span{int i;unsigned times;};
 struct Cache{
    vector<M> keys;
    vector<vector<Span>> offers;
 };
 Cache memo[160];
 for(int t=0;t<terms;t++){
   vector<Event> slots;
   for(Event e:T[t].events){
     if(e.i<0)slots.push_back(e);
     else {
       touch[e.i][nt[e.i]++]=t;
       if(e.op==1||e.op==3)join[e.i]=true;
     }
   }
   if(slots.empty())continue;
   for(Event e:T[t].events)if(e.i>=0&&e.op==3)
      for(Event f:slots)if(f.take)ban[e.i]|=1u<<f.k;
   if(!T[t].scope)continue;
   fixed.push_back(t);
   for(M u:tab[t]->good){
     vector<Event> seq;
     vector<Span> span;
     for(Event e:T[t].events)if(e.i>=0&&(bit(var[e.i])&u)){
        seq.push_back(e);span.push_back({e.i,0});
     }
     auto merge=[&](auto&& self,int a,int b,bool h,int owed)->bool{
       if(a==int(seq.size())&&b==int(slots.size()))return h==T[t].end&&!owed;
       bool any=false;
       auto advance=[&](Event e)->bool{
         if(e.take!=h||(e.op==2&&!owed)||(e.op==3&&owed))return false;
         return self(self,a+(e.i>=0),b+(e.i<0),!h,owed+(e.op==1)-(e.op==2));
       };
       if(a<int(seq.size())&&(b==int(slots.size())||slots[b].k>0)&&advance(seq[a])){
          any=true;
          int l=b?slots[b-1].k+1:1;
          int r=b<int(slots.size())?slots[b].k:16;
          for(int i=l;i<=r;i++)span[a].times|=1u<<i;
       }
       if(b<int(slots.size())&&(slots[b].k==0||a==int(seq.size())||seq[a].i>0)&&advance(slots[b]))any=true;
       return any;
     };
     assert(merge(merge,0,0,T[t].start,0));
     memo[t].keys.push_back(u);
     memo[t].offers.push_back(span);
   }
 }
 unsigned base[130]{};
 for(int i=0;i<130;i++){
    assert(nt[i]==3);
    base[i]=((i==0)?2u:(join[i]?65534u:131070u))&~ban[i];
 }
 long long pass=0, matched=0,failed[131]{};
 vector<M> keys;
 for(int a=0;a<335;a++){
  for(M y:results[a]){
    unsigned times[130];copy(base,base+130,times);
    bool ok=true;
    for(int t:fixed)if(!T[t].omitted[a]){
       auto &m=memo[t];
       auto k=find(m.keys.begin(),m.keys.end(),y&T[t].scope);
       assert(k!=m.keys.end());
       for(auto [i,z]:m.offers[k-m.keys.begin()])if(!(times[i]&=z)){ok=false;break;}
       if(!ok)break;
    }
    if(!ok)continue;
    matched++;
    int recent[160]{};
    for(int i=0;i<130;i++)if(y&bit(var[i])){
       auto [u,v,w]=touch[i];
       int p=max({recent[u],recent[v],recent[w]});
       if(!(times[i]>>p)){failed[i]++;ok=false;break;}
       recent[u]=recent[v]=recent[w]=p+countr_zero(times[i]>>p);
    }
    if(!ok)continue;
    pass++;
    M r=128*a+weight(y)+weight(y&twice);
    for(int i=0;i<n;i++)r=r*2+((y>>i)&1);
    keys.push_back(r);
  }
 }
 sort(keys.begin(),keys.end());
 cout<<visited<<" "<<raw<<" "<<matched<<" "<<pass<<"\n";
 cout.write((const char*)keys.data(),keys.size()*sizeof(M));
}
"""
CPP = OLD[: OLD.index(" // Common clock required")] + POST


def encode(data):
    P, L, paid, V, old, proof = data
    I, _protected, T = P
    counts = Counter(V)
    assert Counter(counts.values()) == {2: 63, 4: 1}
    pair = list(contacts(L, old))
    assert len(pair) == 335
    labels = {}
    compact = [
        labels.setdefault((v, k if counts[v] > 2 else -1), len(labels))
        for k, v in enumerate(V)
    ]
    lines = [[len(old), len(labels)], *[[i, d] for i, (d, *_) in zip(compact, paid)]]
    for t in sorted(old):
        skip = [k for k, (a, b) in enumerate(pair) if t in L[a] + L[b]]
        events = []
        for i, (d, *op) in enumerate(paid):
            if t not in op[1:]:
                continue
            take = t in s.sides(op)[0]
            role = (1 if t == op[-1] else 3) if op[0] == 2 else (2 if t == op[1] else 0)
            events.append([i, d, int(take), role])
        for k, r in enumerate(T):
            if t in r[1:]:
                events.append([-1, k, int(t in s.sides(r)[0]), 0])
        lines.append(
            [int(t in I), int(t in proof["terminal"]), len(skip), len(events), *skip]
        )
        lines.extend(events)
    return pair, compact, lines


def execute(program, lines):
    with TemporaryDirectory() as d:
        path = Path(d) / "commute"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-", "-o", str(path)],
            input=program,
            text=True,
        )
        s0 = check_output(
            [str(path)],
            input="".join(" ".join(map(str, row)) + "\n" for row in lines).encode(),
        )
    header, values = s0.split(b"\n", 1)
    import sys

    stats = list(map(int, header.split()))
    assert len(values) == 16 * stats[-1]
    result = [
        int.from_bytes(values[k : k + 16], sys.byteorder)
        for k in range(0, len(values), 16)
    ]
    return stats, result


def run():
    _pair, _compact, lines = encode(inputs())
    stats, keys = execute(CPP, lines)
    print(stats, flush=True)
    by = Counter((k >> 67) // 128 for k in keys)
    return {
        "counts": stats,
        "by": sorted(by.items()),
        "lengths": sorted(Counter((k >> 67) % 128 for k in keys).items()),
    }


if __name__ == "__main__":
    emit(run)

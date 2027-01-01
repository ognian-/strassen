"""Local shuffles of the 538 fixed calls against every retained subsequence."""

from bisect import bisect_right
from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone.choicesrepair import s
from ..sixtythree.choicesretime import CPP as TWO
from ..sixtytwo.choicesredate import AnyDate, checker, contacts, inputs
from ._write import emit

CPP = (
    TWO[: TWO.index("   auto list=events;")]
    + r"""
   for(M t=scope;;t=(t-1)&scope){
     vector<Event> seq,slots;
     for(Event e:events){
       if(e.i<0)slots.push_back(e);
       else if(bit(var[e.i])&t)seq.push_back(e);
     }
     auto merge=[&](auto&& self,int a,int b,bool h,int owed)->bool{
       if(a==int(seq.size())&&b==int(slots.size()))return h==end&&!owed;
       auto advance=[&](Event e)->bool{
         if(e.take!=h||(e.op==2&&!owed)||(e.op==3&&owed))return false;
         return self(self,a+(e.i>=0),b+(e.i<0),!h,owed+(e.op==1)-(e.op==2));
       };
       if(a<int(seq.size())&&(b==int(slots.size())||slots[b].k>0)&&advance(seq[a]))return true;
       if(b<int(slots.size())&&(slots[b].k==0||a==int(seq.size())||seq[a].i>0)&&advance(slots[b]))return true;
       return false;
     };
     if(merge(merge,0,0,start,0))v.good.push_back(t);
     if(!t)break;
   }
"""
    + TWO[TWO.index("   return &v;") : TWO.index(" int variations;")]
    + r"""
 solve(bit(var[0]),0,all,~Opt());
 // Common clock required on unaffected terms. We may ignore one of
 // the 129 stock coordinates. k slots completed fixes their whole state.
 M init[17]{},hit[146]{},take[146]{},ignore[335]{};
 for(int t=0;t<min(terms,128);t++){
   if(T[t].start)init[0]|=bit(t);
   for(int a=0;a<335;a++)if(T[t].omitted[a])ignore[a]|=bit(t);
   for(Event e:T[t].events){
      int a=e.i<0?130+e.k:e.i;
      hit[a]|=bit(t);if(e.take)take[a]|=bit(t);
   }
 }
 for(int k=0;k<16;k++)init[k+1]=init[k]^hit[130+k];
 bool join[130]{},hidden[16]{};
 for(int t=0;t<terms;t++)for(Event e:T[t].events){
    if(e.i>=0&&(e.op==1||e.op==3))join[e.i]=true;
    if(t>=128&&e.i<0&&e.take)hidden[e.k]=true;
 }
 auto test=[&](int a,M y)->int{
    auto ok=[&](int p,int k,M state){
       return !((init[k]^state^take[p])&hit[p]&~ignore[a]);
    };
    auto advance=[&](unsigned m,int p,M state)->unsigned{
       unsigned out=0;
       for(;m;m&=m-1){
         int k=countr_zero(m);
         if(!ok(p,k,state))continue;
         if(join[p]){
           if(k==16)continue;
           M wants=take[k+130];
           if(wants&take[p])continue;
           if(!hidden[k]&&!(wants&(ignore[a]|~(init[k]^state))))continue;
         }
         out|=1u<<k;
         while(k<16&&ok(130+k,k,state^hit[p]))out|=1u<<++k;
       }
       return out;
    };
    M state=hit[0];
    unsigned reach=2;
    for(int k=1;k<16&&ok(130+k,k,state);k++)reach|=1u<<(k+1);
    int last=0,z=0;
    unsigned before=0;
    for(int p=1;p<130;p++){
      z=max(z,var[p]);
      if(!(y&bit(var[p])))continue;
      unsigned next=advance(reach,p,state);
      bool can=before&&!(hit[p]&hit[last]);
      if(can){
         auto swapped=advance(before,p,state^hit[last]);
         next|=advance(swapped,last,state^hit[last]^hit[p]);
      }
      before=reach;reach=next;
      if(!before&&!reach)return z;
      state^=hit[p];last=p;
    }
    return reach&(1u<<16)?-1:n-1;
 };
 vector<M> keys;
 for(int i=0;i<335;i++){
  M mask=0,bad=1;
  for(M y:results[i]){
   if((y&mask)==bad)continue;
   int t=test(i,y);
   if(t>=0){mask=bit(t+1)-1;bad=y&mask;continue;}
   M r=128*i+weight(y)+weight(y&twice);
   for(int a=0;a<n;a++)r=r*2+((y>>a)&1);
   keys.push_back(r);
  }
 }
 sort(keys.begin(),keys.end());
 assert(adjacent_find(keys.begin(),keys.end())==keys.end());
 cout<<visited<<" "<<raw<<" "<<keys.size()<<"\n";
 cout.write((const char*)keys.data(),keys.size()*sizeof(M));
}
"""
)
CPP = CPP.replace("set<M> results", "vector<M> results").replace(
    "results[j].insert", "results[j].push_back"
)


def run():
    data = inputs()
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
    with TemporaryDirectory() as d:
        path = Path(d) / "retime"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-", "-o", str(path)],
            input=CPP,
            text=True,
        )
        s0 = check_output(
            [str(path)],
            input="".join(" ".join(map(str, row)) + "\n" for row in lines).encode(),
        )
    header, values = s0.split(b"\n", 1)
    import sys

    stats = list(map(int, header.split()))
    size = stats[2]
    print(stats, flush=True)
    assert len(values) == 16 * size

    def key(i):
        return int.from_bytes(values[16 * i : 16 * i + 16], sys.byteorder)

    check = checker((P, L, [[AnyDate(), *q] for k, *q in paid], V, old, proof))
    hist = Counter()
    stops = Counter()
    offset = 0
    calls = 0
    while offset < size:
        calls += 1
        if calls % 10000 == 0:
            print(calls, offset, flush=True)
        assert calls < 70000
        u = key(offset)
        idx, total = divmod(u >> len(labels), 128)
        seq = [i for i, j in enumerate(compact) if u >> (len(labels) - 1 - j) & 1]
        assert len(seq) == total
        selected = sum(1 << j for j in seq)
        n, z, passable = check(*pair[idx], selected, True)
        assert not passable
        # Same length fixes the total insertion budget. Every transition
        # at a reached pointer reads at most its two next subsequence slots.
        bound = (
            0 if z + 2 >= len(seq) else len(labels) - 1 - max(compact[: seq[z + 1] + 1])
        )
        stop = bisect_right(range(size), u | ((1 << bound) - 1), lo=offset, key=key)
        hist[idx, "candidates"] += stop - offset
        hist[idx, "visits"] += n
        hist[idx, "words"] += 1
        hist[idx, "prefix"] = max(hist[idx, "prefix"], z)
        stops[z] += stop - offset
        offset = stop
    return {
        "clock": "free",
        "counts": stats,
        "stops": sorted(stops.items()),
        "pairs": [
            [
                i,
                a,
                b,
                hist[i, "candidates"],
                hist[i, "words"],
                hist[i, "visits"],
                hist[i, "prefix"],
            ]
            for i, (a, b) in enumerate(pair)
        ],
    }


if __name__ == "__main__":
    emit(run)

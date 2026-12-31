"""Retain every optimal outward transition of the LVII stock tapes."""

from collections import defaultdict
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .loops import o

DETAILS = """
  for(int j=1;j<int(slots.size());j++){
    int a=slots[j];
    if(mask[a])cout<<"start "<<j<<" "<<a<<"\\n";
  }
  for(int i:queue){
     if(!mask[i])continue;
     cout<<"active "<<i<<" "<<h[i]<<" "<<mask[i]<<"\\n";
     for(int p:down[i]){
        for(auto e:g.out[p])if(e.v==i)
           for(auto b:g.out[i])if(b.v==p&&b.l==-e.l)
              cout<<"edge "<<p<<" "<<i<<" "<<e.l<<"\\n";
     }
     if(fresh.count(i))for(int r:fresh.at(i)){
         int x=newvalue[abs(r)];
         if(want[index.at(x)]==h[i]+1)
            cout<<"target "<<i<<" "<<x<<" "<<r<<"\\n";
     }
  }
"""


def source():
    there = Path(o.__file__).parent
    original = (there / "_outwalk.cpp").read_text()
    p = original.index("  U from = 0;")
    return there, original[:p] + DETAILS + original[p:]


def execute():
    there, src = source()
    with TemporaryDirectory() as tmp:
        cpp = Path(tmp) / "w.cpp"
        exe = cpp.with_suffix("")
        cpp.write_text(src)
        check_output(
            ["g++", "-std=c++17", "-O2", "-I", str(there), "-o", str(exe), str(cpp)]
        )
        return check_output([exe], text=True, input=o.jobs()[-1])


def parse(raw):
    d = defaultdict(list)
    for line in raw.splitlines():
        c, *data = line.split()
        d[c].append(list(map(int, data)))
        if c == "paid":
            yield d
            d = defaultdict(list)
    assert not d


def count(record):
    a = defaultdict(int)
    for slot, x in record["start"]:
        a[x] += 1
    for i, j, e in record["edge"]:
        a[j] += a[i]
    return [
        len(a),
        len(record["edge"]),
        len(record["target"]),
        sum(a.values()),
        sum(a[t] for t, x, e in record["target"]),
    ]


def scripts(record, tape):
    saved = defaultdict(list)
    for slot, x in record["start"]:
        saved[x].append((slot, ()))
    for i, j, e in record["edge"]:
        for slot, old in saved[i]:
            saved[j].append((slot, old + (e,)))
    terms = {x: k for k, (x, p, t) in enumerate(record["price"])}
    result = []
    for i, x, e in record["target"]:
        k = terms[x]
        for slot, path in saved[i]:
            outward = path + (e,)
            assert tape[slot] != outward[0] and len(outward) == record["price"][k][1]
            result.append((k, slot, outward))
    assert len(set(result)) == len(result)
    return sorted(result)


def prefix_groups(paths, tape):
    words = [tape[:j] + w for x, j, w in paths]
    held = []
    for t in range(max(map(len, words)) + 1):
        ids = {}
        groups = []
        key = []
        for i, w in enumerate(words):
            p = w[:t]
            k = ids.setdefault(p, len(ids))
            if k == len(groups):
                groups.append(0)
            groups[k] |= 1 << paths[i][0]
            key.append(k)
        if held and held[-1][1] == key:
            held[-1][0] = t
        else:
            held.append([t, key, groups])
    return held


def bits(m):
    while m:
        i = m & -m
        yield i.bit_length() - 1
        m ^= i


def facets(masks):
    out = []
    for m in sorted(set(masks), key=lambda x: (-x.bit_count(), x)):
        if not any((m & n) == m for n in out):
            out.append(m)
    return out


def separate(masks, full):
    # Simplicial elimination by real offers, with an exact final branch.
    available = facets(masks)
    cover = []
    packing = 0
    rem = full
    while rem:
        for i in bits(rem):
            offer = [v & rem for v in available if v >> i & 1]
            total = 0
            for v in offer:
                total |= v
            if total in offer:
                cover.append(total)
                packing |= 1 << i
                rem ^= total
                break
        else:
            return packing, cover, rem
    return packing, cover, 0

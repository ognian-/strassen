"""Interleave longer starts on both ends. Retain the complete common-placement test."""

import json
from collections import Counter
from itertools import accumulate, combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone import movement_fours as f
from ._write import emit

CODE = r"""
int w[2][8], visits,limit;
bool starts8(B inner, B sums,int k,int mode){
    if (++visits>limit) return false;
    int side=k&1,len=1+(k>>1);
    if(k==14) {
        if(mode) {
            assert(__builtin_popcountll(inner)==1);
            int i=lo(inner),x=i+w[0][7],y=i+w[1][7];
            if (x==y || x>=64 || y>=64 || sums!=(bit(x)|bit(y))) return false;
        }
        return true;
    }
    int last=w[side][len-1];
    for(B p=inner&(sums>>last);p&&visits<=limit;p&=p-1){
        int c=lo(p),z=c+last;
        int d=depth;
        bool ok=true;
        for(int j=len-2;j>=0;j--){
            z+=w[side][j];
            if(z<=33||used[z]) {ok=false;break;}
            trail[depth++]=z;used[z]=true;
        }
        w[side][len]=c;
        bool pass=ok&&starts8(inner^bit(c),sums^bit(c+last),k+1,mode);
        while(depth>d)used[trail[--depth]]=false;
        if(pass)return true;
    }
    return false;
}
"""
INSERT = r"""
            int off=index==6?2250:1791;
            if(count<=off || count>off+256) continue;
            w[0][0]=lo(live^twice);
            w[1][0]=lo(live^twice^bit(w[0][0]));
            printf("a %d",count);
            for (int mode:{0,1}) {
                visits=0;limit=20000;
                bool ok=starts8(twice,sums,0,mode);
                assert(depth==0);
                printf(" %d %d",ok?1:visits>limit?-1:0,visits);
            }
            printf("\n");
"""


def run():
    src = Path(f.__file__).with_suffix(".cpp").read_text()
    src = src.replace("int main()", CODE + "int main()")
    gate = "if(!first(live,twice,sums))"
    src = src.replace(gate, INSERT + gate)
    result = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "movement"
        cpp = exe.with_suffix(".cpp")
        cpp.write_text(src)
        check_output(["g++", "-std=c++17", "-O3", cpp, "-o", exe])
        for i, skip in [(6, 2250), (7, 1791)]:
            p, q = list(f.palettes(3))[i]
            rows = check_output(
                [exe],
                input=" ".join(map(str, (i, 4, 4, 20000000, *p, *q))) + "\n",
                text=True,
            ).splitlines()
            tally = list(map(int, rows[-2].split()))
            assert tally[3] == [24767, 18099][i - 6] and tally[5] == 256
            cases = []
            found = []
            pending = []
            for row in rows[:-2]:
                mark, *numbers = row.split()
                v = list(map(int, numbers))
                if mark == "a":
                    assert v[0] == skip + len(cases) + 1
                    cases.append(v[1:])
                elif mark == "w":
                    assert v[1] == 17
                    pending.append(v)
                else:
                    assert mark == "s"
                    for contacts, n, *order in pending:
                        core = [order, v[:4], v[4:]]
                        dist = [
                            b - a
                            for u in core
                            for a, b in combinations(accumulate(u, initial=0), 2)
                        ]
                        assert (
                            len(dist) == len(set(dist))
                            and sum(f.critical(572, core)) == contacts
                        )
                        lift = f.placement(core)
                        assert lift.get("forced") or lift.get("verified")
                        found.append([core, lift])
                    pending = []
            assert len(found) == tally[8] and len(cases) == 256
            levels = Counter((a, b) for a, _, b, _ in cases)
            result.append(
                {
                    "record": tally,
                    "first": skip + 1,
                    "levels": sorted(levels.items()),
                    "visits": [sum(v[j] for v in cases) for j in (1, 3)],
                    "solutions": found,
                }
            )
    assert json.loads(json.dumps(f.controls())) == f.read("movement_physical", 60)
    return {"records": result, "physical": True}


if __name__ == "__main__":
    emit(run)

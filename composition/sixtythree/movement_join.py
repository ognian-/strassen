"""A third eight-letter end test with a small physical seam between them."""

import json
from collections import Counter
from itertools import accumulate, combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone import movement_fours as f
from ..sixtytwo.movement_eight import CODE
from ._write import emit

SEAM = r"""
            if(mode==2) {
                int s=w[0][7]+i+w[1][7];
                if(used[s] || s<=33) return false;
                int a=w[0][6]+w[0][7]+i;
                int b=w[1][6]+w[1][7]+i;
                if(a<=33||b<=33||used[a]||used[b]||a==b||a==s||b==s) return false;
            }
"""
ROOT = r"""
            if (count<=512) {
                w[0][0]=lo(live^twice);
                w[1][0]=lo(live^twice^bit(w[0][0]));
                printf("a %d",count);
                for (int mode:{0,1,2}) {
                    visits=0;limit=20000;
                    bool ok=starts8(twice,sums,0,mode);
                    assert(depth==0);
                    printf(" %d %d", ok?1:visits>limit?-1:0,visits);
                }
                printf("\n");
            }
"""


def run():
    src = Path(f.__file__).with_suffix(".cpp").read_text()
    local = CODE.replace("if (x==y", SEAM + "if (x==y")
    gate = "if(!first(live,twice,sums))"
    assert src.count(gate) == 1 and local.count(SEAM) == 1
    src = src.replace("int main()", local + "int main()").replace(gate, ROOT + gate)
    d, p = next(iter(f.palettes(3)))
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "joins"
        cpp = exe.with_suffix(".cpp")
        cpp.write_text(src)
        check_output(["g++", "-std=c++17", "-O3", "-march=native", cpp, "-o", exe])
        rows = check_output(
            [exe],
            text=True,
            input=" ".join(map(str, (0, 4, 4, 4500000, *d, *p))) + "\n",
        ).splitlines()
    tally = list(map(int, rows[-2].split()))
    local = []
    pending = []
    results = []
    for row in rows[:-2]:
        tag, *rest = row.split()
        n, *w = map(int, rest)
        if tag == "a":
            assert n == len(local) + 1
            local.append(w)
        elif tag == "w":
            assert w[0] == 17 == len(w[1:])
            pending.append((n, w[1:]))
        else:
            assert tag == "s"
            small = [n, *w]
            for contacts, path in pending:
                core = [path, small[:4], small[4:]]
                dist = [
                    b - a
                    for word in core
                    for a, b in combinations(accumulate(word, initial=0), 2)
                ]
                assert (
                    len(dist) == len(set(dist))
                    and sum(f.critical(572, core)) == contacts
                )
                lift = f.placement(core)
                assert lift.get("forced") or lift.get("verified")
                results.append([core, lift])
            pending = []
    assert (
        not pending
        and len(results) == tally[8]
        and len(local) == 512
        and tally[5] > 512
    )
    assert json.loads(json.dumps(f.controls())) == f.read("movement_physical", 60)
    return {
        "cases": sorted(Counter(tuple(x[::2]) for x in local).items()),
        "calls": [sum(w[j] for w in local) for j in (1, 3, 5)],
        "tally": tally,
        "lifts": results,
        "new": tally[5] - 155,
        "remaining": 199313 - tally[5] + 155,
        "controls": True,
    }


if __name__ == "__main__":
    emit(run)

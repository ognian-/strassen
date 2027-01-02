"""The next two-short-path partition. Complete start tally and bounded continuation."""

from itertools import accumulate, combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone import movement_fours as f
from ._write import emit


def run():
    src = Path(f.__file__).with_suffix(".cpp").read_text()
    src = src.replace("int x[4];", "int x[5];").replace(
        "for(int g:core) {", "for(int g:core)for(int extra:core){"
    )
    src = src.replace(
        "if(k==4&&g==f)continue;",
        """if(k==3&&extra!=core[0])continue;
        if(k==5&&(extra==f||extra==g||f==g))continue;""",
    )
    src = src.replace("t.x[k-1]=w;", "t.x[3]=extra;t.x[k-1]=w;")
    src = src.replace("z+=t.x[j];", "z+=t.x[j];assert(z<128);")
    # Bound only the expensive path recursion. A fully paid prefix
    # remains a delivery even when a later recursive call hits the cap.
    src = src.replace(
        "if(!first(live,twice,sums))",
        "if(calls>=budget)continue; if(!first(live,twice,sums))",
    )
    with TemporaryDirectory() as d:
        exe = Path(d) / "shape"
        check_output(
            ["g++", "-std=c++17", "-O3", "-march=native", "-x", "c++", "-", "-o", exe],
            input=src,
            text=True,
        )
        probes = []
        for i, (deg, prices) in enumerate(f.palettes(3)):
            endpoints = [j for j, t in enumerate(deg, 1) if t == 1]
            assert sum(sorted(endpoints)[-2:]) + 96 < 128
            wire = " ".join(map(str, (i, 3, 5, 350000, *deg, *prices))) + "\n"
            lines = check_output([exe], text=True, input=wire).splitlines()
            tally = list(map(int, lines[-2].split()))
            pending = []
            lifts = []
            for row in lines[:-2]:
                mark, *v = row.split()
                v = list(map(int, v))
                if mark == "w":
                    assert v[1] == 17
                    pending.append(v)
                else:
                    for hits, _, *path in pending:
                        core = [path, v[:3], v[3:]]
                        dist = [
                            b - a
                            for part in core
                            for a, b in combinations(accumulate(part, initial=0), 2)
                        ]
                        assert (
                            len(dist) == len(set(dist))
                            and sum(f.critical(572, core)) == hits
                        )
                        lifts.append([core, f.critical(572, core), f.placement(core)])
                    pending = []
            assert not pending and len(lifts) == tally[8]
            probes.append([tally, lifts])
            print(tally, flush=True)
    return {"prices": probes, "contacts": f.read("movement_physical", 60)}


if __name__ == "__main__":
    emit(run)

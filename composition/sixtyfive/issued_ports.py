"""One-port perturbations of the forty-one separated controls."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._write import emit
from .issued_cross import CODE, HEAD, MAIN, read, stock


def run():
    data = read("issued_tail", 64)["data"]
    L = sorted({x for t in data for x in t["changes"][2:]})
    N = sorted({v ^ (1 << k) for v in L for k in range(14)} - set(L))
    # Equal weight to each hole budget. First visit all pairs containing
    # one old choice, then take the first 64 viable double perturbations.
    assert len(L) == 41 and len(N) + len(L) < 700
    P = L + N
    more = (
        MAIN.replace("int V[128][70];", "int V[700][70];int extra=0;")
        .replace("if(!ok)continue;", "if(!ok || (a>=41 && ++extra>64))continue;")
        .replace("<<visits-base", '<<visits-base<<" "<<extra<<" -1"')
    )
    src = (
        CODE[: CODE.index(" void init(Word")]
        + HEAD
        + CODE[
            CODE.index(" bool compute") : CODE.index(" for(auto &e:E){\n    cin>>e.i")
        ]
        + more
    )
    s = stock() + " ".join(map(str, [len(P), *P])) + "\n"
    with TemporaryDirectory() as d:
        path = Path(d) / "ports"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O2", "-march=native", "-o", path],
            text=True,
            input=src,
        )
        result = check_output([path], text=True, input=s)
    found = set()
    work = []
    hits = 0
    for line in result.splitlines():
        p, q, r, *V = map(int, line.split())
        if V[-1] == -1:
            work.append([p, q, r, *V[:-1]])
        else:
            assert len(V) == 3
            found.add((p, q, r, *sorted(V)))
            hits += 1
    assert len(work) == 286
    old = set(map(tuple, read("issued_cross", 65)["all"]))
    assert old <= found
    return {
        "size": len(P),
        "work": work,
        "hits": hits,
        "known": len(old),
        "all": sorted(found),
    }


if __name__ == "__main__":
    emit(run)

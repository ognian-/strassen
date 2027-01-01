"""Private outgoing tables at two offered ranks with a fixed commissioned palette."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtythree.rightsets_exit import committed, lv, mask, positions, read, rebuild
from ..sixtythree.rightsets_pressure import MAIN, prior
from ._write import emit


def run():
    g = lv.extend()
    nodes = sorted(g.nodes)
    idx = {v: i for i, v in enumerate(nodes)}
    graph = {i: {a: idx[w] for a, w in g.next[x].items()} for i, x in enumerate(nodes)}
    assert len(graph) == 4129 and sum(map(len, graph.values())) == 17679
    paid_ids = sorted({idx[v] for D in g.dates for v in D})
    W = {i: lv.name(g, nodes[i]) for i in paid_ids}
    bank = [[len(idx), 0]]
    bank.extend(
        [i, -1, 0, len(row), *(v for a, b in row.items() for v in (a, b))]
        for i, row in graph.items()
    )
    src = (
        MAIN.replace("int j,k;", "int j,k,h2;")
        .replace("cin>>j>>k", "cin>>j>>h2>>k")
        .replace(
            "setp(width[ask[j].first],0);",
            "setp(width[ask[j].first],0); setp(width[ask[h2].first],0);",
        )
    )
    data = []
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-",
                "-std=c++20",
                "-O1",
                "-march=native",
                "-I",
                Path(prior.__file__).parent,
                "-o",
                path,
            ],
            text=True,
            input=src,
        )
        for e, (R, p, old, single) in enumerate(
            zip(
                read("rightsets_eml", 60)["options"][:3],
                read("rightsets_equations", 60),
                read("rightsets_palette", 61)["instances"],
                read("rightsets_exit", 63)["colors"],
                strict=True,
            )
        ):
            Q = R["transfer"]["certificate"]["offers"]
            ids = {t: i for i, (t, c) in enumerate(Q)}
            paid = defaultdict(list)
            lines = bank + [[len(paid_ids)]]
            for i in paid_ids:
                c = R["codes"][W[i]]
                lines.append([i, c])
                paid[c].append(i)
            lines.extend(Q)
            seen = {t: set(U) for j, t, *_, U in single["changing"]}
            oldlists = set(single["original"][2])
            cases = []
            rows = []
            for a, b in combinations([3407, 3621, 3753, 3565], 2):
                detached = graph.copy()
                detached[a] = {}
                detached[b] = {}
                ok = committed(detached, paid, Q)
                V = rebuild(ok, p, None)
                more = sorted(set(V[-1]) - oldlists - seen[a] - seen[b])
                strict = sorted(
                    v
                    for v in V[-1]
                    if not any(w & v == w for w in oldlists | seen[a] | seen[b])
                )
                tests = sorted(set(V[-1]) | oldlists | {mask(old["subset"][0])})
                ix = len(cases)
                assert all(ok(x) for x in tests)
                for v in tests:
                    lines.append([ids[a], ids[b], v.bit_count(), *positions(v)])
                    cases.append((a, b, v, v in V[-1]))
                rows.append(
                    {
                        "pair": [a, b],
                        "changed": V[:-1],
                        "count": len(V[-1]),
                        "new": more,
                        "independent": strict,
                        "first": ix,
                        "stop": len(cases),
                    }
                )
                print(e, a, b, V[3], len(V[-1]), len(more), flush=True)
            text = check_output(
                [path],
                text=True,
                input="".join(" ".join(map(str, row)) + "\n" for row in lines),
            )
            cert = []
            for (a, b, w, chosen), L in zip(cases, text.splitlines(), strict=True):
                i, c, k, t, *V = map(int, L.split())
                assert ids[a] == i and k == c + len(V) - 2 * t
                fail = k > 128 or bool(t and V[2 * t - 1] < 0)
                cert.append([w, chosen, c, k, fail, V[2 * t :], V[: 2 * t]])
            for y in rows:
                cases = cert[y["first"] : y["stop"]]
                y["profiles"] = sorted(
                    Counter((z, v, f) for _, z, _, v, f, _, _ in cases).items()
                )
            data.append({"rows": rows, "cert": cert})
    return data


if __name__ == "__main__":
    emit(run)

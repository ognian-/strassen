"""Send exact literal trigger faces to a signed entry, bill or issued script."""

from itertools import combinations

from ..fiftyfour._rdic import Catalogue, Trial, counts, packed, paint, patches
from ..fiftysix.raystrip import profile, strip
from ..fiftysix.returnface import jones
from ..fortyseven.common import get, past

REQUIRES = ("northgame",)


def commands(v, obj, m):
    hub = v.trials[obj["slot"]][0]
    change = {
        v.trials[u][0]: v.trials[u][1] for i, u in enumerate(obj["ids"]) if m >> i & 1
    }
    answers = []
    for rank in obj["controller"]:
        incoming = {a: q.copy() for a, q in v.sent.items()}
        fees, width = 0, 0
        for a in v.snap:
            g = tuple(sorted(set.union(*incoming[a].values())))
            t, adj, C, B, b = paint(v.bad[a], g)
            if a in change or a == hub:
                options = patches(adj, C)
                if a == hub:
                    entry = obj["lists"][obj["incoming_type"][m]]
                    assert [list(u) for u in t] == entry["incoming"]
                    opt = options[rank]
                else:
                    assert t == v.snap[a][0] and change[a] in options
                    opt = change[a]
                col = C | dict(opt)
                assert all(col[i] != col[j] for i in col for j in adj[i])
                B = packed(t, col)
                b = sum(counts(B))
            width += len(B) - 1
            fees += b
            sent = v.send(a, B)
            for y, *_ in v.edges[a]:
                incoming[y][a] = sent[y]
        assert (
            44653 + width == 44931
            and width == v.extra
            and fees == obj["actual_bills_by_rank"][m][rank]
        )
        answers.append(fees)
    return answers


def offer(x):
    return [int(bool(x & 4)), int(x & 5 == 5), int(x == 7)]


def run(times, inputs):
    panel = get("northgame", inputs)["games"]["1"]
    cube = past(55, "contingent")["examples"][1]
    paid = past(56, "jointread")["tests"][0]
    faces = jones()
    assert faces == past(56, "returnface")["signed"]
    assert cube["ids"] == [21, 100, 274] and cube["controller"] == [4, 0]
    paint.cache_clear()
    v = Trial(Catalogue(times), ())
    histories = []
    for i in range(8):
        bills = commands(v, cube, i)
        assert bills[1] - bills[0] == int(i & 2 != 0)
        effects = []
        for j, t in enumerate(offer(i)):
            effects.append(
                [
                    t,
                    faces["errors"][i][t],
                    bills[t] - cube["bills"][8 + i],
                    int(t != cube["branch"][i]),
                ]
            )
            assert not any(effects[-1][1 : j + 2])
        histories.append([i, bills, effects])
    roster = []
    for row in panel["rows"]:
        points = strip(row["cuts"])
        ordered = sorted(row["triggers"], key=lambda k: (k.bit_count(), k))
        first = ordered[0]
        rep = next(v for v in ordered if v.bit_count() >= 3)
        pos = [i for i in range(10) if rep >> i & 1]
        cases = []
        for axes in combinations(pos, 3):
            start = rep - sum(1 << j for j in axes)
            ids = []
            for x in range(8):
                t = start + sum(1 << j for i, j in enumerate(axes) if x >> i & 1)
                U = [q for i, q in enumerate(points) if t >> i & 1]
                assert (profile(U, True) is None) == (x == 7)
                ids.append(t)
            assert all(not (t & 64) for t in ids)
            cases.append([axes, ids])
        if first.bit_count() == 2:
            q = [points[i] for i in range(10) if first >> i & 1]
            assert profile(q, True) is None
            assert all(profile([r], True) is not None for r in q)
        roster.append([row["cuts"], first, rep, cases])
    return {
        "script": histories,
        "inputs": cube["ids"],
        "slot": cube["slot"],
        "translation": faces["offers"],
        "faces": roster,
        "single_list": paid["slot"],
    }

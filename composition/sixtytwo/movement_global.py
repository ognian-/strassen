"""The interval between two outages has a sharp common-stock value."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._write import emit
from .movement_second import legal, m


def hard():
    # The voucher survives to a later date only if no B was used at date two.
    src = Path("composition/sixty/movement_double.cpp").read_text()
    src = (
        src.replace(
            "int n, tree[32], calls;",
            """
    int n, tree[32], calls, last;
    bool paid=false;
    bool named(int j) {return (1418<=j&&j<=1421)||(1426<=j&&j<=1429);}""",
        )
        .replace(
            "if (used[j]) continue;",
            """
            if (used[j]) continue;
            bool inB=named(tests[j].id);
            if (inB && d!=4&&(d==5||paid||tests[j].id!=last)) continue;""",
        )
        .replace(
            "if (!t) continue;",
            """if (!t&&d<4) continue;
            if (d==4&&inB) t|=1ull<<60;""",
        )
        .replace(
            "used[j] = true;",
            """used[j]=true;
            auto initial=paid;
            if(inB) paid=true;""",
        )
        .replace("used[j] = false;", """used[j]=false; paid=initial;""")
        .replace(
            '"%d%llu%llu", &n, &full, &clean) == 3',
            '"%d%d%llu%llu", &last, &n, &full, &clean) == 4',
        )
    )
    V = [(a, int(w, 16), e) for a, w, e in m.read("movement_double_games", 60)["rows"]]
    M = lambda pred: sum(1 << i for i, (a, w, e) in enumerate(V) if pred(a, w, e))
    labels = sorted({a for a, w, e in V})
    assert len(V) == 52 and len(labels) == 3
    truth = [M(lambda a, w, e, j=j: w >> j & 1) for j in range(1669)]
    checked = []
    with TemporaryDirectory() as d:
        temp = Path(d) / "voucher.cpp"
        temp.write_text(src)
        exe = temp.with_suffix("")
        check_output(["g++", "-std=c++17", "-O2", temp, "-o", exe])
        for j in [-1, *sorted(m.B)]:
            q = [f"{i} {x}" for i, x in enumerate(truth) if j < 0 or i != 1424]
            t = [j, len(q), 2**52 - 1, M(lambda a, w, e: e)] + [
                M(lambda a, w, e, l=l: a == l) for l in labels
            ]
            s = [" ".join(map(str, t))] + q
            ok, calls = map(
                int, check_output([exe], text=True, input="\n".join(s) + "\n").split()
            )
            assert ok == 0
            checked.append([j, calls])
    return checked


def prices(arcs):
    old = m.read("movement_outage", 61)
    allB = m.mask(m.B)
    # Test the previous selected rows against the actual ordinary and strengthened demands.
    U = m.mask(m.CORE | {1424})
    ordinary = {(x & ~U, d - (x & U).bit_count()) for x, d in arcs.items()} | {
        (m.mask(m.A), 1),
        (allB, 2),
    }
    new = []
    for idx, _, d, x in old["second"]["rows"]:
        q = int(x, 16)
        if (q, d) not in ordinary:
            assert (q | (allB ^ (1 << 1421)), d + 1) in ordinary
            new.append(idx)
    assert new == [963]
    prices = m.read("movement_double_prices", 60)
    out = {}
    for name, obj in [
        ("first", old["first"]),
        ("second", old["second"]),
        ("single", prices["single"]),
        ("double", prices["double"]),
    ]:
        charges = []
        for i, w, d, x in obj["rows"]:
            bits = int(x, 16) & allB
            if bits:
                charges.append([i, w, d, [j for j in sorted(m.B) if bits >> j & 1]])
        out[name] = [obj["unit"], sum(w * d for _, w, d, _ in obj["rows"]), charges]
    return out


def run():
    _, raw, arcs, ids = m.t.tables()
    Q = m.read("movement_double_policies", 60)["results"][1]["trees"]
    K = (m.SINGLE | {1418, 1424}) - {1243}
    assert sorted(ids) == sorted(i for i, _ in Q) and len(ids) == 650 and len(K) == 20
    saved = 0
    patch = []
    failures = []
    for i, tree in Q:
        V = m.t.bt.options(i, raw)
        used, _ = m.t.bt.replay(V, tree)
        if set(used) <= K - m.B:
            saved += 1
            continue
        # A tree wholly outside B is insensitive to the losses. Try it first.
        root = legal(V, K - m.B) or legal(V, K)
        assert root
        patch.append([i, root[0]])
        if i == 7717535748:
            assert not legal(V, K, 0)
    for i in [36, 2147483684]:
        assert not legal(m.t.bt.options(i, raw), (K | {1243}) - {938})
        failures.append(i)
    V = m.t.bt.options(7717535748, raw)
    blocks = []
    for j, (a, x, r) in enumerate(V):
        for k, (b, y, s) in enumerate(V):
            if a >= b or not (r and s):
                continue
            bits = [z for z in sorted(K) if ((x ^ y) >> z) & 1]
            if len(set(bits) & m.B) == 3 and len(bits) == 4:
                blocks.append([j, k, bits])
    assert blocks
    return {
        "K": sorted(K),
        "retained": saved,
        "patch": patch,
        "exposed": blocks,
        "control": failures,
        "voucher": hard(),
        "prices": prices(arcs),
    }


if __name__ == "__main__":
    emit(run)

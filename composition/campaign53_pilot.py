"""Exact feasibility checks for the proposed Jones atlas. No searches for inputs."""

import json
from itertools import product
from math import isqrt
from string import ascii_lowercase as letters

from . import residuals
from .eml import Graph
from .twentyfour.packing import determinant
from .twentytwo import all_masks


def fixture(**changes):
    return dict(zip(letters, residuals.almost(True))) | changes


def readings(env):
    return residuals.constraints(tuple(env[k] for k in letters))


def failures(q):
    return [i for i, t in enumerate(q, 1) if t]


def derivative(g, env, key):
    """First variations in a single input, preserving both ports of a square."""
    values = g.run(env)
    d = []
    for op, *args in g.nodes:
        if op == "load":
            d.append(int(args[0] == key))
        else:
            i, j = args
            if op == "*":
                d.append(values[i] * d[j] + d[i] * values[j])
            elif op == "+":
                d.append(d[i] + d[j])
            else:
                assert op == "-"
                d.append(d[i] - d[j])
    return d


def small_chart(g, roots):
    # o occurs only as -o^2 in Q5. The minor is linear in o, even off the zero set.
    columns = "aefhjlmnopquvx"
    reduced = [i for i in range(14) if i not in (2, 4)]
    for o in (0, 1, 2111, 2112):
        env = fixture(o=o)
        cols = {k: derivative(g, env, k) for k in columns}
        J = [[cols[k][j] for k in columns] for j in roots]
        D = [[cols[k][roots[i]] for k in columns if k not in "fo"] for i in reduced]
        assert determinant(D) == 2400
        assert determinant(J) == 163200 * o
    active = "".join(k for k in letters if k != "k" and not env[k])
    free = "".join(k for k in letters if k not in "k" + active + columns)
    assert active == "bcdgirst" and free == "wyz"
    return {
        "columns": columns,
        "active": active,
        "free": free,
        "reduced_minor": 2400,
        "minor": "163200 o",
    }


def edits(B):
    """At the real point o = sqrt(B), represent o by its integral offset."""
    base = fixture()
    assert base["o"] == 0 and isqrt(B) ** 2 != B

    def mask(moves):
        point = base.copy()
        for k, shift in moves:
            point[k] += shift
        q = list(readings(point))
        q[4] -= B
        # The omitted cross term -2*offset*sqrt(B) cannot cancel an integer.
        if point["o"]:
            q[4] = 1
        return failures(q)

    assert not mask([])
    singles = {}
    for k in letters.replace("k", ""):
        for sign in (-1, 1):
            if k != "o" and base[k] + sign < 0:
                continue
            if len(q := mask([(k, sign)])) == 1:
                singles.setdefault(q[0], []).append((k, sign))
    assert set(singles) == {1, 2, 3, 5, 7, 8, 11, 12, 13, 14}
    assert singles[7] == [("u", -1)] and singles[11] == [("c", 1)]
    assert mask(singles[7] + singles[11]) == [7]
    # Check every corner of both maximal label sets in every allowed orientation.
    counts = {}
    for omit in (7, 11):
        labels = sorted(set(singles) - {omit})
        count = 0
        for axes in product(*(singles[i] for i in labels)):
            assert len({k for k, _ in axes}) == len(axes)
            for bits in product((False, True), repeat=len(axes)):
                moves = [a for a, yes in zip(axes, bits) if yes]
                assert mask(moves) == [j for j, yes in zip(labels, bits) if yes]
            count += 1
        counts[omit] = count
    return {
        "singletons": singles,
        "maximal_cubes_by_omitted_label": counts,
        "corners_checked": sum(counts.values()) * 2**9,
    }


def formal_edits(g, roots):
    """Verify private supports. XXII switches 10 of these by one, and resets r."""
    axes = {
        1: "w",
        2: "g",
        3: "f",
        5: "o",
        7: "r",
        8: "v",
        10: "i",
        11: "c",
        12: "b",
        13: "s",
        14: "t",
    }
    for label, key in axes.items():
        slot = g.ids["load", key]
        assert [i for i, j in enumerate(roots, 1) if g.support[j] >> slot & 1] == [
            label
        ]
    verified = [i for i in axes if i != 7]
    for flags in product((False, True), repeat=len(verified)):
        labels = [i for i, yes in zip(verified, flags) if yes]
        mask = sum(1 << (i - 1) for i in labels)
        assert failures(all_masks.residuals(mask)) == labels
    _, o0, *_ = all_masks.params(32, 0, 0, 0)
    for i, value in [(1, 9), (2, 14), (3, -35), (5, -(2 * o0 + 1))]:
        assert all_masks.residuals(1 << (i - 1))[i - 1] == value
    return {
        "unit_edits": {"w": 9, "g": 14, "f": -35, "o": "-(2 o0 + 1)"},
        "private_inputs": axes,
        "corners_checked_without_r": 2 ** len(verified),
        "r_increment_by_identity": "16 (2r+1) y^4 (a^2-1) > 0",
    }


def archived_controls():
    g, roots, out = residuals.graph()
    fixtures = []
    for small in (True, False):
        point = residuals.almost(small)
        q = residuals.constraints(point)
        values = g.run(dict(zip(letters, point)))
        assert tuple(values[i] for i in roots) == q
        assert values[out] == (point[10] + 2) * (1 - sum(x * x for x in q))
        fixtures.append(failures(q))
    assert fixtures == [[5], [11]]
    B = readings(fixture())[4]
    o = isqrt(B)
    line = [readings(fixture(o=j))[4] for j in (o, o + 1)]
    assert (B, o, line) == (4456449, 2111, [128, -4095])
    assert [failures(readings(fixture(f=f))) for f in (16, 18, 17, 19)] == [
        [3, 5],
        [3, 5],
        [5],
        [3, 5],
    ]
    return {
        "fixtures": fixtures,
        "B": B,
        "floor": o,
        "adjacent_residuals": line,
        "formal_edits": formal_edits(g, roots),
        "small_chart": small_chart(g, roots),
        "small_edits": edits(B),
        "residuals": g.compare(roots),
        "polynomial": g.compare([out]),
    }


def rewrite(g):
    """Use c*(u+1)-c once instead of c*u. Leave every other port unchanged."""
    c, u = (g.ids["load", k] for k in "cu")
    slot = g.ids["*", c, u]
    assert [
        i for i, (op, *args) in enumerate(g.nodes) if op != "load" and c in args
    ] == [slot]
    h, mapping = Graph(), []
    for i, (op, *args) in enumerate(g.nodes):
        if i == slot:
            shift = h.node("+", mapping[u], h.node("load", 1))
            extra = h.node("*", mapping[c], shift)
            j = h.node("-", extra, mapping[c])
        elif op == "load":
            j = h.node(op, *args)
        else:
            j = h.node(op, *(mapping[k] for k in args))
        mapping.append(j)
    return h, mapping, extra


def retention():
    g, roots, out = residuals.graph()
    h, ports, extra = rewrite(g)
    costs = [g.measure(roots)["shared"], h.measure([ports[i] for i in roots])["shared"]]
    assert costs == [120, 122]
    target, ids = g.lower()
    exp_c = target.ids["E", ids[g.ids["load", "c"]], target.ids["load", 1]]
    assert target.support[ids[roots[10]]] >> exp_c & 1
    old_gates = set()
    new_gates = set()
    masks = set()
    signed = set()
    sample = []
    for c in range(32):
        before, after = fixture(c=c, u=0), fixture(c=c, u=1)
        for env in (before, after):
            v, w = g.run(env), h.run(env)
            assert v == [w[i] for i in ports]
            assert readings(env) == tuple(v[j] for j in roots)
            assert w[extra] == c * (1 + env["u"])
            for name in "cu":
                d = derivative(h, env, name)
                assert [d[i] for i in ports] == derivative(g, env, name)
        first, last = readings(before), readings(after)
        assert first == readings(fixture(u=0))
        assert last[10] == -c * (c + 2)
        assert [j for j, x in enumerate(last, 1) if x and j != 5] == ([11] if c else [])
        du = derivative(g, before, "u")
        assert du[roots[10]] == -2 * c and du[out] == 0
        old_gates.add(
            tuple(v for v, node in zip(g.run(before), g.nodes) if node[0] != "load")
        )
        new_gates.add(h.run(before)[extra])
        masks.add(tuple(failures(last)))
        signed.add(last)
        if c < 3 or c == 31:
            sample.append(
                {
                    "c": c,
                    "before": failures(first),
                    "after": failures(last),
                    "slope": du[roots[10]],
                    "Q11": last[10],
                }
            )
    counts = list(map(len, (old_gates, new_gates, masks, signed)))
    assert counts == [1, 32, 2, 32]
    return {
        "shared_gates": costs,
        "old_gate_vectors": counts[0],
        "new_intermediate_values": counts[1],
        "future_masks": counts[2],
        "future_signed": counts[3],
        "records": sample,
        "eml_exp_c_node": exp_c,
    }


def run():
    return {"controls": archived_controls(), "retention": retention()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))

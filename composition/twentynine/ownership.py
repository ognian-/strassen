"""Owners through two switches, cache conversions and terminal stock."""

from itertools import combinations, product

from ..twentyeight import eml as e
from ..twentyeight import rotations as r
from ..twentyeight import stock as s
from .common import old


class Held(e.Patch):
    prior = None

    def total(self, locations, q):
        if q or not self.fresh:
            return super().total(locations, q)
        group = set(locations)
        if self.prior and self.prior[0] <= group:
            used, y, owners = self.prior
            assert owners == [self.inputs[i] for i in sorted(used)]
            for j in sorted(group - used):
                y = self.add(y, self.inputs[j], 1)
        else:
            y = super().total(locations, q)
        self.prior = (group, y, [self.inputs[i] for i in sorted(group)])
        return y


def walsh():
    X, *_ = e.prior.prior.prior.old.prior.walsh_data()
    rows = []
    for row in old("eml")["rows"]:
        if row["blocks"] != 3:
            continue
        edits = row["edits"]
        assert not list(e.variants(X, edits))
        plans = []
        for i, j in combinations(range(1, len(edits)), 2):
            for a, b, c in product(
                *(e.options(X, t) for t in [edits[:i], edits[i:j], edits[j:]])
            ):
                if a[1] == b[1] or b[1] == c[1]:
                    continue
                bills = []
                for cls in [e.Patch, Held]:
                    g = cls(X, edits, True)
                    g.begin(a)
                    g.update(a, i)
                    g.exchange(a, b, "shared")
                    g.update(b, j - i)
                    g.exchange(b, c, "shared")
                    g.update(c, len(edits) - j)
                    g.close(c)
                    data = g.finish(False)
                    bills.append([data["source"], data["gates"], data["peak"]])
                plans.append([bills[1], bills[0], i, j, a, b, c])
        if plans:
            rows.append([edits, len(plans), min(plans)])
        else:
            rows.append([edits, 0])
    return rows


def stock():
    panel = old("stock")["result"]
    proof, extra = panel["examples"]["two/2"]
    from plan29_input import hydrate_bridge_node

    p = s.prior
    binding, interfaces, t, nodes, initial, _, _, interface = p.old.prior.setup()
    ops = [hydrate_bridge_node(v) for v in proof["steps"]]
    assert p.old.prior.selector(binding, interfaces, t, ops)
    assert p.old.replay(ops, initial, interface) == (proof["heights"], proof["guards"])
    bank = p.prior.Search(nodes, initial, interface)
    trace = proof["heights"]
    assert (
        len(bank.live)
        + 7
        - 2
        + sum(len(b) - len(a) for a, b in (bank.fwd, bank.back, bank.target))
        == trace[-1]
        == 31
    )
    available = [
        i
        for i, x in enumerate(ops[-1].produced_terms)
        if p.signed(x.factors) not in bank.sealed | {bank.G, bank.Z}
    ]
    return dict(
        count=panel["wins"]["two/2"],
        resident=trace,
        stream=available,
        initial=len(bank.live),
    )


def conversions():
    before = old("rotations")
    table = r.get("rotations", r.XXVI)
    out = []
    for v, z in zip(table, before, strict=True):
        assert all(w for k, g, w in z)
        prices = {k: g for k, g, _ in z}
        for spare, fee in product(range(3), (1, 2)):
            pv, pw = [
                r.pair_cost(v["profiles"][i]["profiles"], i, spare) for i in [0, 1]
            ]
            assert all(a <= b for a, b in zip(pv, pw))
            a, b = [prices[f"{kind}/1/{spare}/{fee}"] for kind in ("values", "wire")]
            assert a <= b
            out.append([a, b, a + 1, sum(x < y for x, y in zip(pv, pw))])
    return out


def run(times, inputs):
    return dict(eml=walsh(), rotations=conversions(), stock=stock())

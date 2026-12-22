"""Price the complete Cartesian product of the archived bank choices."""

from ..thirtythree import transport
from .common import past
import json
from itertools import product


def library(layers):
    menus = {}
    for layer in layers:
        for key, row in layer:
            catalog = menus.setdefault(tuple(key), [])
            for v in row["front"]:
                v = json.loads(json.dumps(v))
                if v not in catalog:
                    catalog.append(v)

    def optimize(shared):
        best = {}
        trials = 0
        for address in product(*(range(len(z)) for z in menus.values())):
            slots = {}
            bill = 0
            for key, options, i in zip(menus, menus.values(), address):
                k, v, hist, code = options[i]
                support = seen = 0
                for h, a, b, *extra in code:
                    support |= a | b
                    for row in extra:
                        support |= row
                    assert not seen & h
                    seen |= h
                assert support.bit_count() == k
                # A position is a coordinate on a particular quotient.
                # Only change the deleted reading, never the mask.
                name = key[:2] if shared else key
                slots[name] = slots.get(name, 0) | support
                bill += v
            cost = sum(v.bit_count() for v in slots.values())
            offer = [bill, address, list(slots.values())]
            best[cost] = min(best.get(cost, offer), offer)
            trials += 1
        rows = []
        for cost, t in sorted(best.items()):
            if not rows or rows[-1][1] > t[0]:
                rows.append([cost, *t])
        return dict(trials=trials, front=rows)

    return dict(
        menus=list(map(list, menus.items())),
        private=optimize(False),
        joint=optimize(True),
    )


def run(times, inputs):
    result = transport.run(times, inputs, 5)
    layers = [past(i, "transport") for i in [32, 33]]
    control = library(layers)
    assert [
        v[:2]
        for v in control["private"]["front"][:: len(control["private"]["front"]) - 1]
    ] == [[53, 338], [61, 268]]
    return dict(
        previous=control["private"], extension=result, **library(layers + [result])
    )

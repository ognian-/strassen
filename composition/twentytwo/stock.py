"""Two-sided stock envelopes on the named Plan 29 literal presentations."""

import json
from collections import Counter, defaultdict
from functools import reduce
from hashlib import sha256
from itertools import permutations

from ..hosts import _interfaces, missing


def signed(a, b, scale=1):
    r = a.copy()
    for k, v in b.items():
        r[k] += scale * v
    return Counter({k: x for k, x in r.items() if x})


def columns(d):
    r = Counter()
    for w, v in d.items():
        r[w.column] += v
    return r


def compose(left, right):
    """Delta, lower stock requirement, upper column excursions, upper weight excursion."""
    d, r, h, p = left
    e, s, k, q = right
    return (signed(d, e), r | signed(s, d, -1), h | signed(columns(d), k, 1),
            max(p, d.total() + q))


EMPTY = Counter(), Counter(), Counter(), 0


def step(node):
    d = signed(Counter(node.produced_terms), Counter(node.required_terms), -1)
    return d, Counter(node.required_terms), +columns(d), max(0, d.total())


def envelope(nodes):
    return reduce(compose, map(step, nodes), EMPTY)


def active(profile, source):
    _, r, h, p = profile
    return (r <= source, max(signed(columns(source), h).values(), default=0) <= 1,
            source.total() + p)


def selector(binding, interfaces, trial, nodes, introduced=None):
    """For the original basis only introduced services are retested by Plan 29."""
    from u3_plan29_host_relations import _selector_lift_services

    ids = trial["selector_ids"]
    assert ids
    for sel in ids:
        _, allowed = _selector_lift_services(binding, interfaces, sel)
        if all((introduced is not None and n.node_id not in introduced)
               or n.role not in {"fixed_service", "decoded_family"}
               or set(n.represented_service_ids) & allowed for n in nodes):
            return True
    return False


def guards(nodes, interface):
    required, produced = Counter(), Counter()
    suppliers = []
    uses = []
    for n in nodes:
        required.update(n.required_terms)
        produced.update(n.produced_terms)
        uses.extend(n.resource_ids)
        if n.role != "target_relation":
            suppliers.extend(n.required_terms + n.produced_terms)
    target = interface["target_witness"]
    extra = produced - required
    names = {w.term_sha256 for w in required - produced}
    return dict(target_from_designated_g=target not in suppliers and extra[target] == 1,
                protected_preserved=interface["protected_m_witness_id"] not in names,
                anchor_preserved=not names.intersection(interface["sealed_anchor_witness_ids"]),
                resource_unique=len(uses) == len(set(uses)), r2_ready=extra[interface["r2_witness"]] > 0)


def signature(c):
    return tuple(sorted((w.term_sha256, n) for w, n in c.items() if n))


def run(times, inputs):
    from plan21_fixture_data import replay_named_source
    from plan29_input import hydrate_bridge_presentation, load_plan28_input
    from u3_plan29_focus import (
        _dependency_only_order,
        _interface_by_id,
        _simulate_order,
    )

    folder = inputs.parent / "plan29"
    payload = (folder / "plan29.json").read_bytes()
    assert sha256(payload).hexdigest() == json.loads(
        (folder / "checkpoint.json").read_bytes())["values"]["artifact"]["sha256"]
    archive = json.loads(payload)
    binding = load_plan28_input()
    assert binding.artifact_sha256 == archive["input"]["artifact_sha256"]
    source = tuple(x.witness for x in replay_named_source().terms)
    initial = Counter(source)
    assert max(columns(initial).values()) == 1
    interfaces = _interfaces(binding.document["handoff"])
    apps = archive["basis_host_applications"]["applications"]
    shell = archive["focus"]["shell_context"]
    tasks = [("basis", a["literal_trial"], a) for a in apps]
    tasks += [("direct", t, {}) for t in shell["trials"]]
    tasks += [("selector", t, {}) for t in shell["selector_frontiers"]["trials"]]
    records, extras = [], defaultdict(dict)
    for group, t, app in tasks:
        pres = hydrate_bridge_presentation(t["selected_presentation"])
        by_id = {n.node_id: n for n in pres.execution_nodes}
        nodes = tuple(by_id[i] for i in t["node_ids"])
        records.append((group, t, app, nodes))
        for n in nodes:
            if n.role != "target_relation":
                extras[t["demand_id"]][n.node_id] = n

    rows, counts = [], defaultdict(Counter)
    for group, t, app, nodes in records:
        c = counts[group]
        interface = _interface_by_id(interfaces, t["demand_id"])
        ceiling = int(interface["peak_ceiling"])
        g = guards(nodes, interface)
        assert all(dict(t["guard_vector"])[k] == v for k, v in g.items())
        if app:
            introduced = dict(app["target_node_counter"])
            admitted = selector(binding, interfaces, t, nodes, introduced)
            assert admitted == app["selector_membership"]
        admitted = selector(binding, interfaces, t, nodes)
        c["trials"] += 1
        c["all_services_allowed"] += admitted
        profiles, deficits = [], []
        for perm in permutations(range(len(nodes))):
            order = tuple(nodes[i] for i in perm)
            prof = envelope(order)
            d, r, h, p = prof
            for cut in range(1, len(order)):
                assert compose(envelope(order[:cut]), envelope(order[cut:])) == prof
            req = r - initial
            assert req == missing(order, source)
            dep, collision, peak = active(prof, initial)
            literal = _simulate_order(source, order)
            assert dep == _dependency_only_order(source, order)[0]
            assert (dep and collision) == literal[0]
            if literal[0]:
                assert peak == literal[1]
            # Diagnostic with the *least* hypothetical addition. Never added to actual supplies.
            augmented = source + tuple(req.elements())
            if max(columns(Counter(augmented)).values()) == 1:
                ok, top, _ = _simulate_order(augmented, order)
                _, no_clash, cap = active(prof, Counter(augmented))
                assert ok == no_clash and (not ok or top == cap)
                c["hypothetical_valid_initial"] += 1
                c["hypothetical_collision_free"] += ok
            c["orders"] += 1
            c["ready"] += dep
            c["capacity_only"] += collision and peak <= ceiling
            c["executable"] += dep and collision and peak <= ceiling and admitted and all(g.values())
            profiles.append((perm, signature(req), sorted(h.items()), p))
            deficits.append(req)
        assert len(profiles) == t["orders_checked"]
        minima = sorted({signature(x) for x in deficits if not any(y < x for y in deficits)})
        c["incomparable"] += len(minima) > 1
        c["stock_classes"] += len(set(signature(x) for x in deficits))
        c["envelope_classes"] += len({(signature(envelope(tuple(nodes[i] for i in perm))[1]),
                                        tuple(h), p) for perm, r, h, p in profiles})
        # Same named demand, one more archived supplier, with *all* services under one selector.
        # This is a bounded diagnostic on the literal node words, not permission for new hosts.
        additions = Counter()
        for key, candidate in sorted(extras[t["demand_id"]].items()):
            if key in t["node_ids"]:
                continue
            extended = nodes + (candidate,)
            additions["tried"] += 1
            if not selector(binding, interfaces, t, extended):
                continue
            additions["admitted"] += 1
            allowed = all(guards(extended, interface).values())
            for order in permutations(extended):
                dep, safe, peak = active(envelope(order), initial)
                assert dep == _dependency_only_order(source, order)[0]
                assert (dep and safe) == _simulate_order(source, order)[0]
                additions["orders"] += 1
                additions["ready"] += dep
                additions["literal"] += dep and safe and peak <= ceiling and allowed
        c.update({"extra_" + k: v for k, v in additions.items()})
        rows.append(dict(group=group, trial=t["trial_id"], delta=signature(d),
                         guards=g, selector=admitted, minima=minima, profiles=profiles, extra=additions))
    return dict(source=signature(initial), counts=dict(counts), trials=rows)

"""Two additional Plan 29 suppliers. Keep every prefix and every named side."""

import json
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations
from time import perf_counter

from ..campaign22 import ARCHIVE as PRIOR
from ..hosts import _interfaces
from ..twentytwo.stock import active, columns, envelope, guards, selector, signature


def shelf():
    """Trace Plan 27's inherited fixed services directly to the Plan 23 source."""
    from u3_plan22_actions import compile_action_census
    from u3_plan22_context import compile_context_foundation
    from u3_plan22_interfaces import compile_interface_atlas
    from u3_plan23_ingress import _service_rows

    f = compile_context_foundation(compile_interface_atlas(), compile_action_census())
    return _service_rows(f)[0]


def setup():
    from plan21_fixture_data import replay_named_source
    from plan29_input import hydrate_bridge_presentation, load_plan28_input
    from u3_plan29_focus import _interface_by_id

    folder = PRIOR.parent / "plan29"
    payload = (folder / "plan29.json").read_bytes()
    assert (
        sha256(payload).hexdigest()
        == json.loads((folder / "checkpoint.json").read_bytes())["values"]["artifact"]["sha256"]
    )
    archive = json.loads(payload)
    binding = load_plan28_input()
    assert binding.artifact_sha256 == archive["input"]["artifact_sha256"]
    initial = Counter(x.witness for x in replay_named_source().terms)
    assert max(columns(initial).values()) == 1
    interfaces = _interfaces(binding.document["handoff"])
    apps = archive["basis_host_applications"]["applications"]
    shell = archive["focus"]["shell_context"]
    tasks = (
        [a["literal_trial"] for a in apps] + shell["trials"] + shell["selector_frontiers"]["trials"]
    )
    records, extras = {}, defaultdict(dict)
    for t in tasks:
        pres = hydrate_bridge_presentation(t["selected_presentation"])
        by_id = {n.node_id: n for n in pres.execution_nodes}
        nodes = tuple(by_id[i] for i in t["node_ids"])
        records[t["trial_id"]] = (t, nodes)
        for n in nodes:
            if n.role != "target_relation":
                extras[t["demand_id"]][n.node_id] = n
    t, nodes = next(v for k, v in records.items() if k.startswith("dc56932"))
    named = set(extras[t["demand_id"]]) - set(t["node_ids"])
    outer = {k: n for g in extras.values() for k, n in g.items() if k not in t["node_ids"]}
    assert len(named) == 1 and len(outer) == 21
    interface = _interface_by_id(interfaces, t["demand_id"])
    return binding, interfaces, t, nodes, initial, sorted(named), outer, interface


def orders(nodes, initial, ceiling):
    """Increment each signed term separately, checking columns after each node."""
    from u3_plan29_focus import _simulate_order

    keys = sorted(
        {w for n in nodes for w in n.required_terms + n.produced_terms}, key=lambda w: w.term_sha256
    )
    by_id = {w: i for i, w in enumerate(keys)}
    cols = sorted({w.column for w in keys})
    start = [initial[k] for k in keys]
    occupied = columns(initial)
    free = [occupied[c] for c in cols]
    col = [cols.index(w.column) for w in keys]
    raw = [
        (tuple(by_id[w] for w in n.required_terms), tuple(by_id[w] for w in n.produced_terms))
        for n in nodes
    ]
    c = Counter()
    deficits = Counter()
    for k, p in enumerate(permutations(range(6))):
        stock, h = start.copy(), free.copy()
        holes, top = [0] * len(keys), free.copy()
        peak = weight = initial.total()
        for i in p:
            a, b = raw[i]
            for j in a:
                stock[j] -= 1
                h[col[j]] -= 1
                if -stock[j] > holes[j]:
                    holes[j] = -stock[j]
            for j in b:
                stock[j] += 1
                x = col[j]
                h[x] += 1
                if h[x] > top[x]:
                    top[x] = h[x]
            weight += len(b) - len(a)
            peak = max(weight, peak)
        n = sum(holes)
        deficits[n] += 1
        safe = max(top) <= 1
        augmented = top.copy()
        for i, v in enumerate(holes):
            augmented[col[i]] += v
        hypothetical = max(augmented) <= 1
        c["orders"] += 1
        c["ready"] += not n
        c["collision_ceiling"] += safe and peak <= ceiling
        c["literal"] += not n and safe and peak <= ceiling
        c["hypothetical"] += hypothetical
        c["hypothetical_ceiling"] += hypothetical and peak + n <= ceiling
        if not n or hypothetical or k % 120 == 0:
            order = tuple(nodes[i] for i in p)
            req = Counter({keys[i]: v for i, v in enumerate(holes) if v})
            prof = envelope(order)
            assert prof[1] - initial == req and active(prof, initial) == (not n, safe, peak)
            if not n or hypothetical:
                ok, cap, _ = _simulate_order(tuple((initial + req).elements()), order)
                assert ok == hypothetical and (not ok or cap == peak + n)
            c["controls"] += 1
    return dict(counts=c, deficits=sorted(deficits.items()))


def scan(services, nodes, initial, interface, minima):
    from plan17_records import term_sum
    from u3_plan28_bridge import _compile_templates, _node

    r2 = interface["r2_witness"]
    ports = set.union(*map(set, minima))
    assert all(max(m.values()) == 1 for m in minima)
    profiles = defaultdict(list)
    needed = 1 + sum(n.required_terms.count(r2) - n.produced_terms.count(r2) for n in nodes)
    assert needed > 0
    for s in services:
        op = s.operation
        assert term_sum(op.required_terms) == term_sum(op.produced_terms)
        out = op.produced_terms
        key = (frozenset(ports.intersection(out)), out.count(r2) - op.required_terms.count(r2))
        profiles[key].append(s)
    summary = Counter()
    tried = []
    for a, b in combinations_with_replacement(profiles, 2):
        x, y = profiles[a], profiles[b]
        mass = len(x) * len(y) if a != b else len(x) * (len(x) - 1) // 2
        if not mass:
            continue
        summary["pairs"] += mass
        cover = any(set(m) <= a[0] | b[0] for m in minima)
        ready = a[1] + b[1] >= needed
        summary["r2"] += mass * ready
        summary["covered"] += mass * cover
        if not (ready and cover):
            continue
        summary["both"] += mass
        choices = combinations(x, 2) if a == b else ((s, t) for s in x for t in y)
        for s, t in choices:
            suppliers = _compile_templates((s, t), ())
            assert len(suppliers) == 2
            extended = nodes + tuple(_node(v, i + 4) for i, v in enumerate(suppliers))
            g = guards(extended, interface)
            if not all(g.values()):
                continue
            summary["guards"] += 1
            q = orders(extended, initial, int(interface["peak_ceiling"]))
            summary["executable"] += q["counts"]["literal"]
            tried.append([s.service_id, t.service_id, q])
    assert summary["pairs"] == len(services) * (len(services) - 1) // 2
    # Ignore all consumption and collisions. Starting even with every original
    # node available, can the relevant missing witnesses be produced at all?
    rules = [(set(s.operation.required_terms), set(s.operation.produced_terms)) for s in services]
    rules += [(set(n.required_terms), set(n.produced_terms)) for n in nodes]
    pool = set(initial)
    layers = [len(pool)]
    while True:
        extra = set()
        for req, out in rules:
            if req <= pool:
                extra.update(out)
        if extra <= pool:
            break
        pool.update(extra)
        layers.append(len(pool))
    return dict(
        services=len(services),
        counts=summary,
        r2_needed=needed,
        orders=tried,
        profiles=sorted(
            [sorted(w.term_sha256 for w in a), b, len(x)] for (a, b), x in profiles.items()
        ),
        layers=layers,
        absent=sorted(w.term_sha256 for w in ports | {r2} if w not in pool),
    )


def run(times, inputs):
    from plan17_records import term_sum
    from u3_plan29_host_relations import _selector_lift_services

    start = perf_counter()
    binding, interfaces, t, nodes, initial, named, outer, interface = setup()
    assert selector(binding, interfaces, t, nodes)
    holes = [envelope(order)[1] - initial for order in permutations(nodes)]
    minima = [
        m for i, m in enumerate(holes) if m not in holes[:i] and not any(y < m for y in holes)
    ]
    assert len(minima) == 2
    for n in (*nodes, *outer.values()):
        assert term_sum(n.required_terms) == term_sum(n.produced_terms)
    times["binding"] = perf_counter() - start
    start = perf_counter()
    rows = []
    for a, b in combinations(sorted(outer), 2):
        full = nodes + (outer[a], outer[b])
        admitted = selector(binding, interfaces, t, full)
        g = guards(full, interface)
        log = orders(full, initial, int(interface["peak_ceiling"]))
        rows.append(dict(extra=[a, b], guards=g, admitted=admitted, **log))
    times["outer"] = perf_counter() - start
    start = perf_counter()
    services = shelf()
    assert len(services) == 37030
    assert {s.service_id for s in services} == set(binding.document["handoff"]["service_ids"])
    # Even removing the selector does not add a producer of the shared deficit.
    (shared,) = set.intersection(*(set(m) for m in minima))
    assert shared not in initial and not any(shared in n.produced_terms for n in nodes)
    assert not any(shared in s.operation.produced_terms for s in services)
    times["source"] = perf_counter() - start
    start = perf_counter()
    scans = []
    for sel in t["selector_ids"]:
        _, allowed = _selector_lift_services(binding, interfaces, sel)
        pool = [s for s in services if s.service_id in allowed]
        assert len(pool) == len(allowed)
        scans.append([sel, scan(pool, nodes, initial, interface, minima)])
    times["scan"] = perf_counter() - start
    return dict(
        trial=t["trial_id"],
        named=named,
        base=t["node_ids"],
        minima=sorted(map(signature, minima)),
        ceiling=interface["peak_ceiling"],
        r2=interface["r2_witness"].term_sha256,
        outer=rows,
        scans=scans,
    )

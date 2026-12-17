"""Plan 29 executable boundaries, using the pinned chart and named live source.

No Plan 27 databases or machine-specific campaign metadata are needed here.
"""
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

from .lift import coefficients, lift, support
from .recovery import SHAPE


def missing(order, source):
    """Least extra multiset needed by this order, ignoring other guards."""
    available = Counter(source)
    need = Counter()
    for node in order:
        consume = Counter(node.required_terms)
        deficit = consume - available
        need.update(deficit)
        available.update(deficit)
        available.subtract(consume)
        available.update(node.produced_terms)
    return need


def prerequisites(nodes, source):
    """Inclusion-minimal extra source multisets over all literal orders."""
    minima = []
    for order in permutations(nodes):
        need = missing(order, source)
        if not any(prev <= need for prev in minima):
            minima = [prev for prev in minima if not need < prev] + [need]
    return minima


def _interfaces(handoff):
    from plan29_input import hydrate_term_witness

    demands = []
    for row in handoff["demands"]:
        interface = dict(row["payload"])
        for name in ("target_witness", "r2_witness"):
            interface[name] = hydrate_term_witness(interface[name])
        demands.append(interface)
    lifts = []
    for row in handoff["selectors"]:
        if row["membership_encoding"] != "little_endian_bitset_over_service_universe":
            raise ValueError("unexpected selector encoding")
        bits = int.from_bytes(bytes.fromhex(row["membership_hex"]), "little")
        members = [x for i, x in enumerate(handoff["service_ids"]) if bits >> i & 1]
        if len(members) != row["member_count"] or bits.bit_count() != len(members):
            raise ValueError("selector membership mismatch")
        lifts.append(dict(lift_id=row["lift_id"], service_ids=members))
    return dict(interfaces=demands, selector_lifts=lifts)


def _classify(trials, source, interfaces):
    from plan29_input import hydrate_bridge_presentation
    from u3_plan29_focus import _interface_by_id, _presentation_trial

    counts = Counter()
    distinct = set()
    alternatives = {}
    for trial in trials:
        presentation = hydrate_bridge_presentation(trial["selected_presentation"])
        by_id = {node.node_id: node for node in presentation.execution_nodes}
        nodes = tuple(by_id[x] for x in trial["node_ids"])
        rebuilt = _presentation_trial(
            label=trial["label"], source=source, nodes=nodes,
            interface=_interface_by_id(interfaces, trial["demand_id"]),
            selector_ids=trial["selector_ids"], input_frontier_id=trial["input_frontier_id"],
        )
        # Plan 29 adds shell-specific status fields after this calculation.
        for key in rebuilt.keys() - {"status", "trial_id"}:
            if trial[key] != rebuilt[key]:
                raise ValueError(f"guard replay mismatch in {key}")
        required = tuple(x.factors for x in presentation.external_required_terms)
        produced = tuple(x.factors for x in presentation.external_produced_terms)
        residual = coefficients(SHAPE, required)
        if coefficients(SHAPE, produced) != residual:
            raise ValueError("external coefficient mismatch")
        # A re-lift may change a signed occurrence. Never install it as a node.
        if lift(SHAPE, tuple(map(support, produced)), residual) is None:
            raise ArithmeticError("known signed presentation failed to lift")
        needs = prerequisites(nodes, source)
        signatures = sorted(tuple(sorted((w.term_sha256, n) for w, n in need.items()))
                            for need in needs)
        distinct.update(signatures)
        if len(signatures) > 1:
            alternatives[trial["trial_id"]] = signatures
        if any(not need for need in needs) != bool(rebuilt["dependency_ready_order_count"]):
            raise ValueError("prefix deficits disagree with the order simulator")
        counts["signed_equalities"] += 1
        counts["complete_routes"] += int(rebuilt["status"] == "complete_route")
        counts[f"minimum_extra_{min(sum(x.values()) for x in needs)}"] += 1
        counts["incomparable_choices"] += int(len(needs) > 1)
        counts["blocked_by_source"] += int(rebuilt["first_failed_gate"] == "source_multiset_complete")
    return dict(counts, distinct_minimal_requirements=len(distinct), alternatives=alternatives)


def replay():
    """Rebuild the two-host census and replay the recorded direct shell trials."""
    from plan21_fixture_data import replay_named_source
    from plan29_input import load_plan28_input
    from u3_plan29_host_relations import compile_basis_host_applications

    folder = Path(__file__).resolve().parents[1] / "artifacts" / "plan29"
    payload = (folder / "plan29.json").read_bytes()
    if sha256(payload).hexdigest() != json.loads(
            (folder / "checkpoint.json").read_bytes())["values"]["artifact"]["sha256"]:
        raise ValueError("Plan 29 checkpoint mismatch")
    archive = json.loads(payload)
    binding = load_plan28_input()
    if binding.artifact_sha256 != archive["input"]["artifact_sha256"]:
        raise ValueError("wrong Plan 28 input")
    source = tuple(x.witness for x in replay_named_source().terms)
    interfaces = _interfaces(binding.document["handoff"])
    census = compile_basis_host_applications(
        basis=archive["relation_basis"], binding=binding,
        live_handoff=dict(source_terms=source), interfaces=interfaces,
    )
    if census != archive["basis_host_applications"]:
        raise ValueError("new host substitutions differ from Plan 29")
    shell = archive["focus"]["shell_context"]
    return {
        "incidence_checks": census["directed_host_incidence_checks"],
        "selector_matches": sum(x["selector_membership"] for x in census["applications"]),
        "basis": _classify([x["literal_trial"] for x in census["applications"]], source, interfaces),
        "direct": _classify(shell["trials"], source, interfaces),
        "selectors": _classify(shell["selector_frontiers"]["trials"], source, interfaces),
    }

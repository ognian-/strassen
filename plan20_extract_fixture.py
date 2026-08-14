#!/usr/bin/env python3
"""One-shot extractor for the compact Plan-20 component recipe fixture.

This is not imported by the normal path.  It reruns only the weight-28
ancestry locus, emits the measured digest, then serves the encoded payload on
stdin so automation can pass it directly to ``apply_patch`` without terminal
truncation.
"""

from __future__ import annotations

import base64
from collections import Counter
import json
from types import SimpleNamespace
import sys
import time
import zlib

from plan20_fixture_data import BEST_CORE_ID
from u3_branch import stable_digest
from u3_plan18_terminals import compile_terminal_atlas
from u3_plan19_context import (
    apply_named_relation, compile_context_campaign, merge_equivalent_states,
)
from u3_plan19_demands import compile_context_demands
from u3_plan19_search import (
    _child_retained, _initial_states, _merge_retained, _proposal_order,
    bind_coordinate_entrances,
)
from u3_plan20_component import (
    _make_edge, compact_state_recipe, reverse_minimum_depth_dag, state_recipe,
)


def extract() -> tuple[dict[str, object], str]:
    started = time.time()
    print("EXTRACT context", flush=True)
    context = compile_context_campaign()
    foundation = compile_context_demands()
    entrances = bind_coordinate_entrances(context, foundation)
    relations = compile_terminal_atlas().directed_relations
    states = _initial_states(entrances, merge_equivalent_states)
    edges = []
    edge_certificates = {}
    dispositions: Counter[str] = Counter()
    attempts = 0

    frontier = tuple(sorted(states.values(), key=lambda row: row.future_id))
    order, bindings = _proposal_order(frontier, relations, 1)
    for proposal in order:
        if proposal.source_class != "full":
            continue
        parent, relation = bindings[proposal.proposal_id]
        if len(parent.state.terms) + relation.cost_change != 28:
            continue
        attempts += 1
        result, reason = apply_named_relation(
            parent.state, relation,
            expected_required_owners=dict(proposal.matched_owner_assignment),
            interaction_kind="descendant", interaction_id=proposal.proposal_id,
        )
        if result is None:
            dispositions[reason] += 1
            continue
        child = _child_retained(parent, result, proposal)
        old = states.get(child.future_id)
        edge = _make_edge(parent, result, proposal, relation, old is not None)
        edges.append(edge)
        edge_certificates[edge.edge_id] = {
            "edge": edge.to_data(),
            "source_recipe": state_recipe(parent.state),
            "producer_result_recipe": state_recipe(result),
        }
        states[child.future_id] = child if old is None else _merge_retained(
            old, child, merge_equivalent_states,
        )
        dispositions["duplicate" if old else "new"] += 1

    parents = tuple(sorted((
        row for row in states.values()
        if row.minimum_depth == 2 and len(row.state.terms) == 28
    ), key=lambda row: row.future_id))
    print("EXTRACT parents", len(parents), len(edges), attempts,
          time.time() - started, flush=True)
    order, bindings = _proposal_order(parents, relations, 2)
    for proposal in order:
        if proposal.source_class != "full":
            continue
        parent, relation = bindings[proposal.proposal_id]
        if relation.cost_change != -3:
            continue
        attempts += 1
        result, reason = apply_named_relation(
            parent.state, relation,
            expected_required_owners=dict(proposal.matched_owner_assignment),
            interaction_kind="descendant", interaction_id=proposal.proposal_id,
        )
        if result is None:
            dispositions[reason] += 1
            continue
        if len(result.terms) != 25:
            raise RuntimeError("4->1 edge did not make weight 25")
        child = _child_retained(parent, result, proposal)
        old = states.get(child.future_id)
        edge = _make_edge(parent, result, proposal, relation, old is not None)
        edges.append(edge)
        edge_certificates[edge.edge_id] = {
            "edge": edge.to_data(),
            "source_recipe": state_recipe(parent.state),
            "producer_result_recipe": state_recipe(result),
        }
        states[child.future_id] = child if old is None else _merge_retained(
            old, child, merge_equivalent_states,
        )
        dispositions["duplicate" if old else "new"] += 1

    ties = tuple(sorted((
        row.state for row in states.values()
        if row.minimum_depth == 3 and len(row.state.terms) == 25
    ), key=lambda row: row.future_id))
    if (len(parents) != 288 or len(ties) != 288
            or len(edge_certificates) != len(edges)):
        raise RuntimeError("targeted tied-frontier population changed")
    all_states = tuple(row.state for row in sorted(
        states.values(), key=lambda row: row.future_id,
    ))
    local = SimpleNamespace(
        retained_states=all_states, accepted_edges=tuple(edges),
    )
    dags = {}
    ancestry_futures = set()
    ancestry_edge_ids = set()
    for state in ties:
        dag = reverse_minimum_depth_dag(local, state.future_id)
        dags[state.future_id] = dag.to_data()
        ancestry_futures.update(dag.vertex_future_ids)
        ancestry_edge_ids.update(dag.edge_ids)
    state_by_future = {row.future_id: row for row in all_states}
    edge_by_id = {row.edge_id: row for row in edges}
    if not ancestry_futures <= set(state_by_future):
        raise RuntimeError("global reverse DAG lost a materialized state")
    if not ancestry_edge_ids <= set(edge_by_id):
        raise RuntimeError("global reverse DAG lost a literal accepted edge")
    ancestry_states = tuple(state_by_future[row]
                            for row in sorted(ancestry_futures))
    ancestry_edges = tuple(edge_by_id[row]
                           for row in sorted(ancestry_edge_ids))
    local_entries = tuple(row for row in entrances
                          if row.state.core_id == BEST_CORE_ID)
    search_rows = {
        row.state.future_id: {
            "entrance_id": row.entrance_id,
            "interaction_kinds": list(row.interaction_kinds),
            "lift_tiers": list(row.lift_tiers),
            "action_ids": list(row.action_ids),
            "provenance_ids": list(row.provenance_ids),
        } for row in local_entries
    }
    payload = {
        "schema": "plan20_compact_replay_fixture_v3",
        "local_entrances": [state_recipe(row.state) for row in sorted(
            local_entries, key=lambda row: row.state.future_id,
        )],
        "local_search_rows": search_rows,
        "t25": [compact_state_recipe(row) for row in ties],
        "global_component": {
            "state_recipes": [state_recipe(row) for row in ancestry_states],
            "accepted_edges": [edge_certificates[row.edge_id]
                               for row in ancestry_edges],
            "endpoint_future_ids": [row.future_id for row in ties],
            "state_future_sha256": stable_digest([
                row.future_id for row in ancestry_states
            ]),
            "accepted_edge_sha256": stable_digest([
                edge_certificates[row.edge_id] for row in ancestry_edges
            ]),
        },
        "global_dags": dags,
        "global": {
            "tie_count": len(ties), "parent_count": len(parents),
            "targeted_attempt_count": attempts,
            "accepted_edge_count": len(edges),
            "ancestry_state_count": len(ancestry_states),
            "ancestry_edge_count": len(ancestry_edges),
            "dispositions": dict(sorted(dispositions.items())),
            "future_sha256": stable_digest([row.future_id for row in ties]),
            "dag_sha256": stable_digest(dags),
        },
    }
    raw = json.dumps(
        payload, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")
    encoded = base64.b85encode(zlib.compress(raw, 9)).decode("ascii")
    print("EXTRACT ready", len(raw), len(encoded), stable_digest(payload),
          dict(dispositions), len(ancestry_states), len(ancestry_edges),
          time.time() - started, flush=True)
    return payload, encoded


if __name__ == "__main__":
    PAYLOAD, ENCODED = extract()
    for command in sys.stdin:
        if command.strip() == "PAYLOAD":
            print(ENCODED, flush=True)
        elif command.startswith("CHUNK "):
            fields = command.split()
            if len(fields) != 3:
                print("CHUNK_ERROR", flush=True)
                continue
            offset, count = (int(value) for value in fields[1:])
            print(ENCODED[offset:offset + count], flush=True)
        elif command.strip() == "SHA":
            print(stable_digest(PAYLOAD), flush=True)
        elif command.strip() == "QUIT":
            break

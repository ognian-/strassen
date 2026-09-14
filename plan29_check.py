#!/usr/bin/env python3
"""Independent inner checker for the bounded Plan-29 artifact."""

from __future__ import annotations

from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from typing import Iterable, Mapping, Sequence

from plan29_fixture_data import (
    B478_DEMAND_ID, CLEAN_DEMAND_ID,
    EXPECTED_BASIS_EDGES, EXPECTED_CLOSED_LOOPS, EXPECTED_FIBERS,
    EXPECTED_GRAMMAR_HOLE_DEMANDS, EXPECTED_GRAMMAR_HOLE_WITNESSES,
    EXPECTED_PAIR_EDGES, EXPECTED_SELECTORS, EXPECTED_TERMINALS,
    MAX_FRONTIER_SECONDS, MAX_LIVE_STATES,
    PLAN28_ARTIFACT_PATH, PLAN28_ARTIFACT_SHA256, PLAN28_COMMIT,
    PLAN30_RECOMMENDATIONS,
)
from u3_branch import stable_digest


class Plan29CheckError(ValueError):
    """A literal equation, finite census, impact row, or decision failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29CheckError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, *names: str) -> tuple[object, ...]:
    for name in names:
        value = _field(row, name)
        if isinstance(value, Sequence) and not isinstance(
            value, (str, bytes, bytearray),
        ):
            return tuple(value)
    return ()


def _valid_id(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _term(row: object) -> tuple[str, tuple[tuple[int, int], ...]]:
    _require(isinstance(row, Mapping), "literal witness is not an object")
    identifier = row.get("term_sha256")
    column = row.get("column")
    entries = tuple(tuple(pair) for pair in _rows(row, "entries"))
    factors = tuple(tuple(factor) for factor in _rows(row, "factors"))
    _require(
        _valid_id(identifier) and type(column) is int and 0 <= column < 91_125
        and len(factors) == 3 and all(
            len(factor) == 9 and any(factor)
            and all(type(value) is int for value in factor)
            for factor in factors
        ) and entries == tuple(sorted(entries))
        and all(len(pair) == 2 and type(pair[0]) is int
                and 0 <= pair[0] < 729 and type(pair[1]) is int and pair[1]
                for pair in entries),
        "literal witness factors or entries are malformed",
    )
    expanded: Counter[int] = Counter()
    for first, a in enumerate(factors[0]):
        for second, b in enumerate(factors[1]):
            for third, c in enumerate(factors[2]):
                if a * b * c:
                    expanded[(first * 9 + second) * 9 + third] += a * b * c
    expanded_entries = tuple(sorted(
        (cell, value) for cell, value in expanded.items() if value
    ))
    _require(expanded_entries == entries,
             "literal factors do not expand to the stored 729 entries")
    payload = {
        "schema": "plan17_literal_term_witness_v1", "column": column,
        "entries": [list(pair) for pair in entries],
        "factors": [list(factor) for factor in factors],
        "spatial_class": row.get("spatial_class", ""),
        "profile": row.get("profile", ""), "flexible": row.get("flexible"),
    }
    _require(stable_digest(payload) == identifier,
             "literal witness digest does not bind its body")
    return str(identifier), entries


def _sum_terms(rows: Iterable[object]) -> tuple[tuple[int, int], ...]:
    total: Counter[int] = Counter()
    for row in rows:
        _identifier, entries = _term(row)
        total.update(dict(entries))
    return tuple(sorted((cell, value) for cell, value in total.items() if value))


def _check_equation(required: object, produced: object, label: str) -> None:
    left, right = _rows({"x": required}, "x"), _rows({"x": produced}, "x")
    _require(left and right and _sum_terms(left) == _sum_terms(right),
             f"{label} is not an exact 729-coordinate equation")


def _data_digest(value: object) -> str:
    return stable_digest(value)


def _object_data(value: object) -> object:
    method = getattr(value, "to_data", None)
    return method() if callable(method) else value


def _repository_contains_bound_commit() -> bool:
    """Check the declared Plan-28 base against this repository, read-only."""

    root = Path(__file__).resolve().parent
    try:
        resolved = subprocess.run(
            ["git", "-C", str(root), "rev-parse", f"{PLAN28_COMMIT}^{{commit}}"],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=10,
        ).stdout.decode("ascii").strip()
        ancestor = subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor",
             PLAN28_COMMIT, "HEAD"],
            check=False, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
        return False
    return resolved == PLAN28_COMMIT and ancestor.returncode == 0


def _check_frozen_input(report: Mapping[str, object]) -> object:
    """Reload Plan 28 and compare every compact handoff field literally."""

    from plan29_input import load_plan28_input

    binding = load_plan28_input(PLAN28_ARTIFACT_PATH)
    input_data = _field(report, "input")
    manifest = _field(report, "manifest")
    _require(isinstance(input_data, Mapping)
             and isinstance(manifest, Mapping),
             "campaign lost its frozen input or manifest")
    _require(_field(input_data, "repository_base_commit") == PLAN28_COMMIT
             and _field(manifest, "repository_base_commit") == PLAN28_COMMIT
             and _repository_contains_bound_commit(),
             "Plan-28 repository commit is not bound to this checkout")
    _require(_data_digest(input_data) == _data_digest(binding.to_data()),
             "serialized Plan-28 input differs from a fresh compact rebuild")
    return binding


def _valid_sha256(value: object) -> bool:
    return _valid_id(value)


def _check_environment_snapshot(snapshot: object, label: str) -> Mapping[str, object]:
    """Validate the internal, replayable claims in one read-only snapshot."""

    from plan29_environment import (
        DETERMINISTIC_ENVIRONMENT_KEYS, EXPECTED_SETUP_SHA256,
        PINNED_SETUP_COMMIT,
    )

    _require(isinstance(snapshot, Mapping), f"{label} snapshot is absent")
    row = snapshot
    expected_keys = tuple(DETERMINISTIC_ENVIRONMENT_KEYS)
    deterministic = _field(row, "deterministic_environment")
    _require(
        _field(row, "kind") == "plan29_read_only_environment_snapshot"
        and _field(row, "access_mode") == "read_only"
        and _field(row, "neighbor_writes_performed") is False
        and _field(row, "environment_install_or_upgrade_performed") is False
        and _field(row, "repository_path_is_scientific_identity_input") is False
        and _field(row, "setup_binding_source")
        == f"git_object:{PINNED_SETUP_COMMIT}:SETUP.md"
        and _field(row, "setup_sha256") == EXPECTED_SETUP_SHA256
        and _field(row, "campaign_interpreter_matches_apoly") is True
        and _field(row, "campaign_python_executable")
        == _field(row, "apoly_python_executable")
        and tuple(_field(row, "deterministic_environment_keys", ()))
        == expected_keys
        and isinstance(deterministic, Mapping)
        and set(deterministic) == set(expected_keys)
        and deterministic.get("PYTHONHASHSEED") == "0"
        and all(deterministic.get(name) == "1"
                for name in expected_keys if name != "PYTHONHASHSEED"),
        f"{label} snapshot lost its read-only Environment-A binding",
    )
    for name in (
        "setup_sha256", "worktree_setup_sha256", "status_sha256",
        "tracked_diff_sha256", "staged_diff_sha256",
        "untracked_list_sha256", "apoly_explicit_sha256",
        "apoly_runtime_sha256",
    ):
        _require(_valid_sha256(_field(row, name)),
                 f"{label} snapshot has a malformed {name}")
    for name in (
        "setup_byte_count", "worktree_setup_byte_count", "status_byte_count",
        "tracked_diff_byte_count", "staged_diff_byte_count",
        "untracked_list_byte_count",
    ):
        value = _field(row, name)
        _require(type(value) is int and value >= 0,
                 f"{label} snapshot has a malformed {name}")
    head = _field(row, "neighbor_head")
    _require(type(head) is str and len(head) == 40
             and all(character in "0123456789abcdef" for character in head),
             f"{label} snapshot has a malformed neighbor HEAD")
    repository = _field(row, "neighbor_repository")
    setup_path = _field(row, "setup_path")
    _require(type(repository) is str and Path(repository).is_absolute()
             and setup_path == str(Path(repository) / "SETUP.md"),
             f"{label} snapshot paths are inconsistent")
    status_rows = _field(row, "status_rows")
    _require(isinstance(status_rows, Sequence)
             and not isinstance(status_rows, (str, bytes, bytearray))
             and all(type(value) is str and value for value in status_rows)
             and tuple(status_rows) == tuple(sorted(status_rows)),
             f"{label} snapshot status rows are malformed")
    empty_digest = sha256(b"").hexdigest()
    for prefix in ("status", "tracked_diff", "staged_diff", "untracked_list"):
        if _field(row, f"{prefix}_byte_count") == 0:
            _require(_field(row, f"{prefix}_sha256") == empty_digest,
                     f"{label} empty {prefix} has a nonempty digest")
    if _field(row, "status_byte_count") == 0:
        _require(not status_rows,
                 f"{label} empty status bytes contain status rows")
    setup_matches = (
        _field(row, "worktree_setup_sha256") == _field(row, "setup_sha256")
        and _field(row, "worktree_setup_byte_count")
        == _field(row, "setup_byte_count")
    )
    _require(_field(row, "worktree_setup_matches_binding") is setup_matches,
             f"{label} setup-match flag is not derived from its hashes")
    # The snapshot stores the resolved interpreter path, while conda reports
    # the ``python`` symlink spelling in the hashed runtime JSON.  Check both
    # canonical spellings instead of trusting the digest as an opaque token.
    executable = Path(str(_field(row, "apoly_python_executable")))
    runtime_digests = set()
    for spelling in (str(executable), str(executable.parent / "python")):
        runtime = {
            "executable": spelling,
            "python_version": _field(row, "apoly_python_version"),
            "implementation": _field(row, "apoly_python_implementation"),
            "deterministic_environment": dict(deterministic),
        }
        runtime_bytes = json.dumps(
            runtime, sort_keys=True, separators=(",", ":"),
        ).encode("ascii")
        runtime_digests.add(sha256(runtime_bytes).hexdigest())
    _require(_field(row, "apoly_runtime_sha256") in runtime_digests,
             f"{label} runtime digest does not bind its inner fields")
    return row


def _expected_environment_comparison(
    before: Mapping[str, object], after: Mapping[str, object],
) -> dict[str, object]:
    from plan29_environment import EXPECTED_SETUP_SHA256

    keys = (
        "setup_sha256", "worktree_setup_sha256", "neighbor_head",
        "status_sha256", "tracked_diff_sha256", "staged_diff_sha256",
        "untracked_list_sha256", "apoly_explicit_sha256",
        "apoly_runtime_sha256", "apoly_python_executable",
        "campaign_python_executable", "campaign_interpreter_matches_apoly",
    )
    changed = tuple(key for key in keys if before[key] != after[key])
    git_keys = set(keys) - {
        "setup_sha256", "apoly_explicit_sha256", "apoly_runtime_sha256",
        "apoly_python_executable", "campaign_python_executable",
        "campaign_interpreter_matches_apoly",
    }
    return {
        "kind": "plan29_environment_snapshot_comparison",
        "changed_fields": list(changed), "identical": not changed,
        "setup_binding_unchanged": (
            before["setup_sha256"] == after["setup_sha256"]
            == EXPECTED_SETUP_SHA256
        ),
        "apoly_environment_unchanged": (
            before["apoly_explicit_sha256"] == after["apoly_explicit_sha256"]
            and before["apoly_runtime_sha256"] == after["apoly_runtime_sha256"]
            and before["apoly_python_executable"]
            == after["apoly_python_executable"]
            and before["campaign_python_executable"]
            == after["campaign_python_executable"]
            and before["campaign_interpreter_matches_apoly"] is True
            and after["campaign_interpreter_matches_apoly"] is True
        ),
        "campaign_interpreter_matches_apoly": (
            before["campaign_interpreter_matches_apoly"] is True
            and after["campaign_interpreter_matches_apoly"] is True
            and before["campaign_python_executable"]
            == before["apoly_python_executable"]
            and after["campaign_python_executable"]
            == after["apoly_python_executable"]
        ),
        "neighbor_state_changed_concurrently": any(
            key in git_keys for key in changed
        ),
        "causal_attribution_claimed": False,
        "plan29_access_mode": "read_only",
    }


def _check_environment(report: Mapping[str, object]) -> None:
    environment = _field(report, "environment")
    _require(isinstance(environment, Mapping),
             "campaign lost its Environment-A evidence")
    before = _check_environment_snapshot(_field(environment, "before"), "before")
    after = _check_environment_snapshot(_field(environment, "after"), "after")
    expected = _expected_environment_comparison(before, after)
    comparison = _field(environment, "comparison")
    _require(isinstance(comparison, Mapping)
             and _data_digest(comparison) == _data_digest(expected),
             "Environment-A comparison is not derived from its snapshots")
    _require(expected["identical"] is True
             and expected["setup_binding_unchanged"] is True
             and expected["apoly_environment_unchanged"] is True
             and expected["campaign_interpreter_matches_apoly"] is True,
             "Environment A or the neighboring repository changed")


def _check_relation_basis(data: Mapping[str, object], basis: object) -> None:
    _require(
        data.get("source_artifact_sha256") == PLAN28_ARTIFACT_SHA256
        and data.get("evaluated_pair_count") == EXPECTED_PAIR_EDGES
        and data.get("retained_edge_count") == EXPECTED_BASIS_EDGES
        and data.get("vertex_count") == EXPECTED_TERMINALS
        and data.get("fiber_count") == EXPECTED_FIBERS
        and data.get("closed_loop_count") == EXPECTED_CLOSED_LOOPS
        and data.get("complete") is True
        and data.get("orientation_policy")
        == "undirected_basis_host_pareto_orientation_only"
        and data.get("free_bridge_node_count") == 0,
        "relation-basis census or authority boundary changed",
    )
    expected = basis.to_data()
    _require(_data_digest(data) == _data_digest(expected),
             "serialized relation basis differs from the exact rebuild")
    for fiber in _rows(data, "fibers"):
        vertices = len(_rows(fiber, "vertices"))
        edges = _rows(fiber, "edges")
        _require(len(edges) == max(0, vertices - 1),
                 "one relation fiber is not a spanning tree")
        for edge in edges:
            _require(
                _field(edge, "exact_effect_equal") is True
                and _field(edge, "equations_verified") == 729
                and _field(edge, "host_orientation_required") is True
                and _field(edge, "free_supplier") is False,
                "relation edge was promoted beyond an undirected equality",
            )
    for loop in _rows(data, "closed_loops"):
        _require(
            _field(loop, "support_minimal") is True
            and _field(loop, "exact_complete_effect_zero") is True
            and _field(loop, "use_mode")
            == "delete_only_after_full_host_multiset_match"
            and _field(loop, "free_supplier") is False,
            "closed loop became an empty-to-loop production",
        )


def _check_shell(data: Mapping[str, object], shell: object) -> None:
    _require(_data_digest(data) == _data_digest(shell.to_data()),
             "serialized L1 shell differs from its exact rebuild")
    audit = _field(data, "audit")
    _require(
        _field(audit, "grammar_hole_demand_count")
        == EXPECTED_GRAMMAR_HOLE_DEMANDS
        and _field(audit, "grammar_hole_witness_count")
        == EXPECTED_GRAMMAR_HOLE_WITNESSES
        and _field(audit, "plan26_shell_row_count") == 240
        and _field(audit, "demand_facing_row_count") == 12
        and _field(audit, "undirected_primitive_count") == 8
        and _field(audit, "directed_primitive_count") == 16
        and _field(audit, "directed_composite_count") == 26
        and _field(audit, "undirected_composite_count") == 13
        and _field(audit, "complete") is True,
        "smallest-shell census changed",
    )
    for kind in ("primitives", "composites"):
        for row in _rows(data, kind):
            _check_equation(_field(row, "required_terms"),
                            _field(row, "produced_terms"), kind)
    joint = _field(data, "b478_joint")
    _check_equation(_field(joint, "required_terms"),
                    _field(joint, "produced_terms"), "b478 joint")
    _require(_field(joint, "atomic_joint_required") is True
             and _field(joint, "sequentially_executable") is False,
             "b478 colliding primitives were falsely sequentialized")


def _witness_id(value: object) -> str:
    identifier = _field(value, "term_sha256")
    _require(_valid_id(identifier), "literal witness has no valid identity")
    return str(identifier)


def _literal_counter(rows: Sequence[object]) -> Counter[str]:
    result: Counter[str] = Counter()
    for row in rows:
        identifier, _entries = _term(row)
        result[identifier] += 1
    return result


def _canonical_counter(counter: Counter[str]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted((identifier, count) for identifier, count in counter.items()
                        if count))


def _stored_counter(value: object, label: str) -> tuple[tuple[str, int], ...]:
    rows = _rows({"rows": value}, "rows")
    result: list[tuple[str, int]] = []
    for row in rows:
        _require(isinstance(row, Sequence)
                 and not isinstance(row, (str, bytes, bytearray))
                 and len(row) == 2 and _valid_id(row[0])
                 and type(row[1]) is int and row[1] > 0,
                 f"{label} has a malformed counter row")
        result.append((str(row[0]), int(row[1])))
    frozen = tuple(result)
    _require(frozen == tuple(sorted(frozen))
             and len({identifier for identifier, _count in frozen}) == len(frozen),
             f"{label} is not a canonical counter")
    return frozen


def _register_columns(
    columns: dict[str, int], rows: Sequence[object], label: str,
) -> Counter[str]:
    result: Counter[str] = Counter()
    for row in rows:
        identifier, _entries = _term(row)
        column = _field(row, "column")
        _require(type(column) is int, f"{label} term has no column")
        previous = columns.setdefault(identifier, column)
        _require(previous == column,
                 f"{label} gives one witness two support columns")
        result[identifier] += 1
    return result


def _step_ids(
    state: Counter[str], required: Counter[str], produced: Counter[str],
    columns: Mapping[str, int],
) -> tuple[bool, Counter[str], tuple[int, ...]]:
    if required - state:
        return False, state.copy(), ()
    result = state - required
    result.update(produced)
    support: Counter[int] = Counter()
    for identifier, count in result.items():
        _require(identifier in columns,
                 "operational state contains an unbound witness")
        support[columns[identifier]] += count
    collisions = tuple(sorted(column for column, count in support.items()
                              if count > 1))
    return not collisions, result, collisions


def _check_b478(
    b478: object, *, shell: object, live_handoff: object, interfaces: object,
) -> None:
    """Recompute the decisive missing-port reduction and every guard."""

    _require(isinstance(b478, Mapping), "campaign lost its b478 experiment")
    joint = _field(b478, "joint")
    expected_joint = _object_data(_field(shell, "b478_joint"))
    _require(isinstance(joint, Mapping)
             and _data_digest(joint) == _data_digest(expected_joint),
             "b478 focus does not use the checked atomic joint")
    expected_producers = {
        str(_field(row, "producer_id")): _object_data(row)
        for row in _rows(shell, "b478_source_producers")
    }
    _require(len(expected_producers) == 2,
             "checked shell lost the two b478 source producers")
    matches = tuple(row for row in _rows(interfaces, "interfaces", "demands")
                    if _field(row, "demand_id") == B478_DEMAND_ID)
    _require(len(matches) == 1, "live interfaces lost the b478 demand")
    interface = matches[0]
    lifts = tuple(row for row in _rows(interfaces, "selector_lifts", "selectors")
                  if _field(row, "demand_id") == B478_DEMAND_ID)
    _require(len(lifts) == 5, "live interfaces lost a b478 selector lift")

    columns: dict[str, int] = {}
    source: Counter[str] = Counter()
    for witness in _rows(live_handoff, "source_terms"):
        identifier = _witness_id(witness)
        column = _field(witness, "column")
        _require(type(column) is int, "live source witness has no column")
        previous = columns.setdefault(identifier, column)
        _require(previous == column,
                 "live source gives one witness two support columns")
        source[identifier] += 1

    target_id = _witness_id(_field(interface, "target_witness"))
    r2_id = _witness_id(_field(interface, "r2_witness"))
    protected_id = str(_field(interface, "protected_m_witness_id"))
    sealed_ids = {str(value) for value in _field(
        interface, "sealed_anchor_witness_ids", (),
    )}
    baseline = Counter(_witness_id(row) for row in _field(
        interface, "missing_companions", (),
    ))
    peak_ceiling = _field(interface, "peak_ceiling")
    _require(baseline and type(peak_ceiling) is int,
             "b478 interface lost its baseline or peak ceiling")
    relation_id = _field(interface, "relation_id")
    _require(_field(joint, "demand_id") == B478_DEMAND_ID
             and _field(joint, "target_relation_id") == relation_id
             and _field(joint, "target_witness_id") == target_id
             and _field(joint, "atomic_joint_required") is True
             and _field(joint, "sequentially_executable") is False,
             "b478 joint is not bound to the designated G relation")

    joint_required_rows = _rows(joint, "required_terms")
    joint_produced_rows = _rows(joint, "produced_terms")
    joint_required = _register_columns(
        columns, joint_required_rows, "b478 joint required",
    )
    joint_produced = _register_columns(
        columns, joint_produced_rows, "b478 joint produced",
    )
    _check_equation(joint_required_rows, joint_produced_rows, "b478 joint")

    trials = _rows(b478, "trials")
    _require(_field(b478, "schema") == "plan29_b478_joint_trials_v1"
             and _field(b478, "demand_id") == B478_DEMAND_ID
             and _field(b478, "trial_count") == len(trials) == 2,
             "b478 did not retain exactly two bounded trials")
    seen_producers: set[str] = set()
    derived_statuses: Counter[str] = Counter()
    for trial in trials:
        _require(isinstance(trial, Mapping), "b478 trial is malformed")
        producer = _field(trial, "producer")
        _require(isinstance(producer, Mapping), "b478 producer is absent")
        producer_id = str(_field(producer, "producer_id"))
        _require(producer_id in expected_producers
                 and _data_digest(producer)
                 == _data_digest(expected_producers[producer_id])
                 and producer_id not in seen_producers,
                 "b478 trial is not one checked source producer")
        seen_producers.add(producer_id)
        producer_required_rows = _rows(producer, "required_terms")
        producer_produced_rows = _rows(producer, "produced_terms")
        producer_required = _register_columns(
            columns, producer_required_rows, "b478 producer required",
        )
        producer_produced = _register_columns(
            columns, producer_produced_rows, "b478 producer produced",
        )

        total_required = producer_required + joint_required
        total_produced = producer_produced + joint_produced
        common = total_required & total_produced
        external_required = total_required - common
        external_produced = total_produced - common
        recorded_required_rows = _rows(trial, "external_required_terms")
        recorded_produced_rows = _rows(trial, "external_produced_terms")
        _require(_literal_counter(recorded_required_rows) == external_required
                 and _literal_counter(recorded_produced_rows)
                 == external_produced,
                 "b478 reduced exterior was not derived from producer plus joint")
        _check_equation(recorded_required_rows, recorded_produced_rows, "b478")

        first_ok, after_producer, first_collisions = _step_ids(
            source, producer_required, producer_produced, columns,
        )
        if first_ok:
            second_ok, final_state, second_collisions = _step_ids(
                after_producer, joint_required, joint_produced, columns,
            )
        else:
            second_ok, final_state, second_collisions = False, after_producer, ()
        missing = external_required - source
        missing_counter = _canonical_counter(missing)
        augmented = source.copy()
        augmented.update(missing)
        hypothetical_final = augmented - external_required
        hypothetical_final.update(external_produced)
        final_support: Counter[int] = Counter()
        for identifier, count in hypothetical_final.items():
            final_support[columns[identifier]] += count
        final_collisions = tuple(sorted(
            column for column, count in final_support.items() if count > 1
        ))
        hypothetical_peak = sum(augmented.values())
        after_hypothetical_producer = augmented - producer_required
        after_hypothetical_producer.update(producer_produced)
        hypothetical_peak = max(
            hypothetical_peak, sum(after_hypothetical_producer.values()),
        )
        after_hypothetical_joint = (
            after_hypothetical_producer - joint_required
        )
        after_hypothetical_joint.update(joint_produced)
        hypothetical_peak = max(
            hypothetical_peak, sum(after_hypothetical_joint.values()),
        )
        baseline_size = sum(baseline.values())
        missing_size = sum(missing.values())
        strict_reduction = missing_size < baseline_size
        missing_subcounter = not (missing - baseline)

        represented = {str(value) for value in _field(
            producer, "represented_service_ids", (),
        )}
        eligible = tuple(sorted(
            str(_field(lift, "lift_id")) for lift in lifts
            if represented & {str(value) for value in _field(
                lift, "service_ids", (),
            )}
        ))
        resources = tuple(str(value) for value in _field(
            producer, "resource_ids", (),
        )) + tuple(str(value) for value in _field(joint, "resource_ids", ()))
        target_from_g = external_produced[target_id] == 1
        protected = protected_id not in external_required
        anchors = not (sealed_ids & set(external_required))
        guards = (
            ("source_multiset_complete", not missing),
            ("execution_order_ready", first_ok and second_ok),
            ("target_from_designated_g", target_from_g),
            ("protected_preserved", protected),
            ("anchor_preserved", anchors),
            ("resource_unique", len(resources) == len(set(resources))),
            ("collision_free", not final_collisions),
            ("peak_ceiling", hypothetical_peak <= peak_ceiling),
            ("r2_ready", external_produced[r2_id] > 0),
        )
        old_defect = (baseline_size, 1, 0, 1, 0, sum(source.values()))
        new_defect = (
            missing_size, 0 if first_ok and second_ok else 1,
            len(final_collisions), 0 if external_produced[r2_id] > 0 else 1,
            int(_field(producer, "primitive_cost", 1))
            + int(_field(joint, "shell_primitive_cost", 2)),
            hypothetical_peak,
        )
        pareto_dominates = (
            all(new <= old for new, old in zip(
                new_defect, old_defect, strict=True,
            )) and any(new < old for new, old in zip(
                new_defect, old_defect, strict=True,
            ))
        )
        pareto_class = (
            "strict_dominance" if pareto_dominates
            else "guard_priority_tradeoff" if strict_reduction
            else "canonical_tie"
        )
        first_failed = next((name for name, passed in guards if not passed), None)
        guarded = all(dict(guards)[name] for name in (
            "target_from_designated_g", "protected_preserved",
            "anchor_preserved", "resource_unique", "collision_free",
            "peak_ceiling",
        ))
        status = (
            "complete_route" if all(passed for _name, passed in guards)
            else "strict_operational_improvement"
            if pareto_dominates and guarded
            else "exact_port_hit_no_improvement"
            if strict_reduction else "context_blocked_relation"
        )
        derived_statuses[status] += 1
        actual_predicates = {
            "missing_source_counter": _stored_counter(
                _field(trial, "missing_source_counter"), "b478 missing source",
            ),
            "baseline_missing_size": _field(trial, "baseline_missing_size"),
            "missing_subcounter": _field(trial, "missing_subcounter"),
            "strict_missing_multiplicity_reduction": _field(
                trial, "strict_missing_multiplicity_reduction",
            ),
            "causal_deficit_reduction": _field(
                trial, "causal_deficit_reduction",
            ),
            "pareto_class": _field(trial, "pareto_class"),
            "old_defect_vector": tuple(_field(trial, "old_defect_vector", ())),
            "new_defect_vector": tuple(_field(trial, "new_defect_vector", ())),
            "guard_vector": tuple(tuple(row) for row in _rows(
                trial, "guard_vector",
            )),
            "first_failed_gate": _field(trial, "first_failed_gate"),
            "eligible_lift_ids": tuple(_field(trial, "eligible_lift_ids", ())),
            "producer_step_collision_columns": tuple(_field(
                trial, "producer_step_collision_columns", (),
            )),
            "joint_step_collision_columns": tuple(_field(
                trial, "joint_step_collision_columns", (),
            )),
            "final_collision_columns": tuple(_field(
                trial, "final_collision_columns", (),
            )),
            "resource_ids": tuple(_field(trial, "resource_ids", ())),
            "resource_reuse": _field(trial, "resource_reuse"),
            "hypothetical_peak_weight": _field(
                trial, "hypothetical_peak_weight",
            ),
            "source_replay": _field(trial, "source_replay"),
            "target_replay": _field(trial, "target_replay"),
            "collapsed_k4_replay": _field(trial, "collapsed_k4_replay"),
            "exact_729_replay": _field(trial, "exact_729_replay"),
            "atomic_joint_not_false_sequentialized": _field(
                trial, "atomic_joint_not_false_sequentialized",
            ),
            "status": _field(trial, "status"),
        }
        expected_predicates = {
            "missing_source_counter": missing_counter,
            "baseline_missing_size": baseline_size,
            "missing_subcounter": missing_subcounter,
            "strict_missing_multiplicity_reduction": strict_reduction,
            "causal_deficit_reduction": strict_reduction,
            "pareto_class": pareto_class,
            "old_defect_vector": old_defect, "new_defect_vector": new_defect,
            "guard_vector": guards, "first_failed_gate": first_failed,
            "eligible_lift_ids": eligible,
            "producer_step_collision_columns": first_collisions,
            "joint_step_collision_columns": second_collisions,
            "final_collision_columns": final_collisions,
            "resource_ids": tuple(sorted(set(resources))),
            "resource_reuse": len(resources) != len(set(resources)),
            "hypothetical_peak_weight": hypothetical_peak,
            "source_replay": not missing, "target_replay": target_from_g,
            "collapsed_k4_replay": external_produced[r2_id] > 0,
            "exact_729_replay": True,
            "atomic_joint_not_false_sequentialized": True, "status": status,
        }
        for name, expected in expected_predicates.items():
            _require(actual_predicates[name] == expected,
                     f"b478 {name} was not independently derived")
        trial_payload = {key: value for key, value in trial.items()
                         if key != "trial_id"}
        _require(_field(trial, "trial_id") == stable_digest(trial_payload),
                 "b478 trial digest does not bind its literal row")
    _require(seen_producers == set(expected_producers)
             and _field(b478, "status_counts")
             == dict(sorted(derived_statuses.items())),
             "b478 producer or status census changed")
    result_payload = {key: value for key, value in b478.items()
                      if key != "result_id"}
    _require(_field(b478, "result_id") == stable_digest(result_payload),
             "b478 result digest does not bind its trials")


def _check_exterior(
    exterior: object, *, binding: object, live_handoff: object,
    interfaces: object,
) -> None:
    """Rebuild the bounded five-node exterior experiment literally.

    This is only a 5! schedule census. Re-running it in the checker binds the
    selected consumer, all node bodies, the exact exterior, the missing
    counter, every guard, and the reported status without trusting a digest.
    """

    _require(isinstance(exterior, Mapping),
             "campaign lost its exterior experiment")
    from u3_plan29_focus import compile_exterior_fourth_node

    expected = compile_exterior_fourth_node(
        binding=binding, live_handoff=live_handoff, interfaces=interfaces,
    )
    _require(_data_digest(exterior) == _data_digest(expected),
             "exterior trial differs from its fresh exact reconstruction")
    _check_equation(_field(exterior, "external_required_terms"),
                    _field(exterior, "external_produced_terms"), "exterior")
    _require(_field(exterior, "orders_checked") == 120
             and _field(exterior, "candidate_template_count") == 1,
             "named fourth-node test is not the complete 5! singleton test")
    payload = {key: value for key, value in exterior.items()
               if key != "trial_id"}
    _require(_field(exterior, "trial_id") == stable_digest(payload),
             "exterior trial digest does not bind its literal row")


def _hydrate_clean_outcome(row: object) -> object:
    """Round-trip one serialized Plan-28 outcome through its strict record."""

    _require(isinstance(row, Mapping), "clean outcome is not an object")
    from plan28_bridge_records import BridgeOutcome, Plan28BridgeRecordError

    try:
        outcome = BridgeOutcome.create(
            selector_id=_field(row, "selector_id"),
            lift_id=_field(row, "lift_id"),
            demand_id=_field(row, "demand_id"),
            disposition=_field(row, "disposition"),
            reason=_field(row, "reason"),
            bridge_ids=tuple(_field(row, "bridge_ids", ())),
            closest_frontier_id=_field(row, "closest_frontier_id"),
            best_missing_counter=_stored_counter(
                _field(row, "best_missing_counter", ()),
                "clean outcome best missing",
            ),
            represented_service_count=_field(
                row, "represented_service_count",
            ),
            represented_service_ids_sha256=_field(
                row, "represented_service_ids_sha256",
            ),
            strictly_improves_entire_stratum=_field(
                row, "strictly_improves_entire_stratum",
            ),
            target_on_exceptional_divisor=_field(
                row, "target_on_exceptional_divisor",
            ),
            family_wide_cokernel_separator=_field(
                row, "family_wide_cokernel_separator",
            ),
            finite_incidence_separator=_field(
                row, "finite_incidence_separator",
            ),
            interface_width=_field(row, "interface_width"),
            states_generated=_field(row, "states_generated"),
            states_merged=_field(row, "states_merged"),
            states_rejected=_field(row, "states_rejected"),
            states_scheduled=_field(row, "states_scheduled"),
            states_queued=_field(row, "states_queued"),
            rejection_counts=tuple(
                tuple(value) for value in _rows(row, "rejection_counts")
            ),
            retained_presentation_count=_field(
                row, "retained_presentation_count",
            ),
            retention_exhausted=_field(row, "retention_exhausted"),
            elapsed_milliseconds=_field(row, "elapsed_milliseconds"),
            peak_rss_bytes=_field(row, "peak_rss_bytes"),
        )
    except (Plan28BridgeRecordError, TypeError, ValueError) as exc:
        raise Plan29CheckError("clean outcome hydration failed") from exc
    _require(outcome.to_data() == dict(row),
             "clean outcome identity does not bind its complete row")
    return outcome


def _clean_scientific_projection(row: Mapping[str, object]) -> dict[str, object]:
    """Drop only nondeterministic process measurements from a clean replay."""

    projected = dict(row)
    projected.pop("result_id", None)
    normalized_outcomes = []
    for value in _rows(row, "outcomes"):
        _require(isinstance(value, Mapping), "clean outcome is not an object")
        normalized = dict(value)
        # These measurements depend on the checker process. ``outcome_id``
        # binds them in each artifact, but none is a scientific search key.
        normalized.pop("outcome_id", None)
        normalized.pop("elapsed_milliseconds", None)
        normalized.pop("peak_rss_bytes", None)
        normalized_outcomes.append(normalized)
    projected["outcomes"] = normalized_outcomes
    return projected


def _check_clean(
    clean: object, *, live_handoff: object, interfaces: object,
    paused_handoff: object, shell: object,
) -> None:
    """Freshly replay the declared P0/P1/P2, at-most-three-supplier search."""

    _require(isinstance(clean, Mapping)
             and _field(clean, "schema") == "plan29_clean_shell_search_v1"
             and _field(clean, "demand_id") == CLEAN_DEMAND_ID,
             "campaign lost its clean-shell bounded search")
    from dataclasses import asdict
    from plan29_input import Plan29InputError, hydrate_closest_frontier
    from u3_plan28_bridge import BridgeSearchLimits
    from u3_plan29_focus import run_clean_shell_search

    limits = _field(clean, "limits")
    _require(isinstance(limits, Mapping), "clean search limits are absent")
    state_limit = _field(limits, "max_live_states")
    seconds = _field(limits, "seconds_per_selector")
    _require(type(state_limit) is int and 0 < state_limit <= MAX_LIVE_STATES
             and type(seconds) in {int, float}
             and 0 < seconds <= MAX_FRONTIER_SECONDS,
             "clean search exceeds its declared state or time scope")
    expected_limits = asdict(BridgeSearchLimits(
        max_live_states=state_limit,
        seconds_per_selector=seconds,
        max_bridge_nodes=3,
        max_candidates_per_transition=4_096,
        max_retained_presentations_per_demand=50_000,
    ))
    _require(_data_digest(limits) == _data_digest(expected_limits),
             "clean search changed its declared finite limits")

    result_payload = {key: value for key, value in clean.items()
                      if key != "result_id"}
    _require(_field(clean, "result_id") == stable_digest(result_payload),
             "clean search digest does not bind its complete rows")

    outcomes = tuple(_hydrate_clean_outcome(row)
                     for row in _rows(clean, "outcomes"))
    try:
        frontiers = tuple(hydrate_closest_frontier(row)
                          for row in _rows(clean, "closest_frontiers"))
    except Plan29InputError as exc:
        raise Plan29CheckError("clean closest-frontier hydration failed") from exc
    _require(len(outcomes) == len(frontiers) == 5,
             "clean search did not retain five outcome/frontier pairs")
    outcome_by_selector = {row.selector_id: row for row in outcomes}
    frontier_by_selector = {row.selector_id: row for row in frontiers}
    _require(len(outcome_by_selector) == len(frontier_by_selector) == 5
             and set(outcome_by_selector) == set(frontier_by_selector),
             "clean outcomes and closest frontiers do not share five selectors")
    for selector_id, outcome in outcome_by_selector.items():
        frontier = frontier_by_selector[selector_id]
        _require(
            outcome.demand_id == frontier.demand_id == CLEAN_DEMAND_ID
            and outcome.closest_frontier_id == frontier.frontier_id
            and outcome.best_missing_counter == frontier.best_missing_counter
            and outcome.states_generated == frontier.states_generated
            and outcome.states_merged == frontier.states_merged
            and outcome.states_rejected == frontier.states_rejected
            and outcome.states_scheduled == frontier.states_scheduled
            and outcome.states_queued == frontier.states_queued
            and outcome.rejection_counts == frontier.rejection_counts,
            "clean outcome is not bound to its exact closest frontier",
        )

    fresh = run_clean_shell_search(
        live_handoff=live_handoff, interfaces=interfaces,
        paused_handoff=paused_handoff, shell=shell,
        state_limit=state_limit, seconds=seconds,
    )
    _require(
        _data_digest(_clean_scientific_projection(clean))
        == _data_digest(_clean_scientific_projection(fresh)),
        "clean search differs from its fresh exact reconstruction",
    )
    scheduled = max(row.states_scheduled for row in outcomes)
    queued = max(row.states_queued for row in outcomes)
    positive = tuple(_rows(clean, "applicable_bridges"))
    resource_reasons = {
        "wall_time_limit", "semantic_state_limit", "soft_rss_limit",
        "hard_rss_limit", "candidate_transition_limit",
        "retained_presentation_limit", "preimage_capacity_limit",
        "flexible_attempt_limit",
    }
    observed_reasons = {row.reason for row in outcomes}
    budget_exit = next((reason for reason in sorted(observed_reasons)
                        if reason in resource_reasons), None)
    expected_status = (
        "complete_route" if positive else
        "budget_exhausted" if budget_exit is not None else
        "incomplete_error" if queued else "scoped_exhaustive_miss"
    )
    _require(
        _field(clean, "selector_count") == 5
        and _field(clean, "states_scheduled") == scheduled
        and _field(clean, "states_queued") == queued
        and _field(clean, "queue_drained") is (queued == 0)
        and _field(clean, "status") == expected_status
        and _field(clean, "resource_exit") == budget_exit
        and _field(clean, "scope_statement")
        == "complete only for P0/P1/P2 and <=3 suppliers",
        "clean queue result or bounded scientific scope changed",
    )


def _check_selector_frontier_evidence(
    shell_context: object, *, binding: object, interfaces: object,
    shell: object,
) -> dict[str, Mapping[str, object]]:
    """Recompute the 75 exact posting/reachability equality witnesses."""

    atlas = _field(shell_context, "selector_frontiers")
    _require(isinstance(atlas, Mapping)
             and _field(atlas, "schema")
             == "plan29_l1_selector_frontier_atlas_v1",
             "shell context lost its all-selector frontier atlas")
    signatures = _rows(atlas, "signatures")
    trials = _rows(atlas, "trials")
    _require(
        _field(atlas, "selector_count") == len(signatures) == 75
        and _field(atlas, "affected_selector_count") == 50
        and _field(atlas, "original_hole_selector_count") == 40
        and _field(atlas, "newly_affected_selector_count") == 10
        and _field(atlas, "unaffected_selector_count") == 25
        and _field(atlas, "trial_count") == len(trials) == 70
        and _field(atlas, "complete") is True,
        "all-selector L1 frontier census is incomplete",
    )
    document = _field(binding, "document")
    bridges = _field(document, "bridges")
    outcomes = {_field(row, "selector_id"): row
                for row in _rows(bridges, "outcomes")}
    frontiers = {_field(row, "frontier_id"): row
                 for row in _rows(bridges, "closest_frontiers")}
    lifts = {_field(row, "lift_id"): row
             for row in _rows(interfaces, "selector_lifts", "selectors")}
    primitives = {_field(row, "primitive_id"): row
                  for row in _rows(shell, "primitives")}
    _require(len(outcomes) == 75 and len(primitives) == 16,
             "selector evidence lost its frozen outcomes or L1 grammar")
    by_selector: dict[str, Mapping[str, object]] = {}
    for signature in signatures:
        _require(isinstance(signature, Mapping),
                 "selector frontier signature is malformed")
        selector_id = str(_field(signature, "selector_id"))
        _require(selector_id in outcomes and selector_id not in by_selector,
                 "selector frontier signatures are absent or duplicated")
        outcome = outcomes[selector_id]
        demand_id = str(_field(signature, "demand_id"))
        lift_id = str(_field(signature, "lift_id"))
        frontier_id = str(_field(signature, "frontier_id"))
        _require(
            demand_id == _field(outcome, "demand_id")
            and lift_id == _field(outcome, "lift_id")
            and frontier_id == _field(outcome, "closest_frontier_id")
            and frontier_id in frontiers and lift_id in lifts,
            "selector signature is not bound to its frozen outcome",
        )
        frontier = frontiers[frontier_id]
        presentation = _field(frontier, "presentation")
        baseline = _stored_counter(
            _field(signature, "baseline_missing_counter"),
            "selector baseline missing",
        )
        _require(
            baseline == _stored_counter(
                _field(outcome, "best_missing_counter"),
                "frozen outcome missing",
            ) == _stored_counter(
                _field(presentation, "missing_source_counter"),
                "frozen presentation missing",
            ),
            "selector signature changed its exact baseline multiset",
        )
        old_rows = _rows(signature, "old_posting_rows")
        new_rows = _rows(signature, "new_posting_rows")
        _require(len(old_rows) == len(new_rows) == len(baseline),
                 "selector posting rows do not cover the baseline witnesses")
        baseline_map = dict(baseline)
        relevant_ids: set[str] = set()
        for old, new in zip(old_rows, new_rows, strict=True):
            witness_id = str(_field(old, "witness_id"))
            _require(
                witness_id in baseline_map
                and _field(new, "witness_id") == witness_id
                and _field(old, "multiplicity") == baseline_map[witness_id]
                and _field(new, "multiplicity") == baseline_map[witness_id]
                and tuple(_field(old, "fixed_service_ids", ()))
                == tuple(_field(new, "fixed_service_ids", ()))
                and tuple(_field(old, "l1_primitive_ids", ())) == (),
                "selector old/new posting rows are not an exact delta",
            )
            for primitive_id in _field(new, "l1_primitive_ids", ()):
                _require(primitive_id in primitives and any(
                    _witness_id(term) == witness_id for term in _field(
                        primitives[primitive_id], "produced_terms", (),
                    )
                ), "selector posting names a non-producing L1 primitive")
                relevant_ids.add(str(primitive_id))
        posting_payload = lambda rows: {
            "schema": "plan29_exact_frontier_posting_signature_v1",
            "rows": list(rows),
        }
        old_posting_id = stable_digest(posting_payload(old_rows))
        new_posting_id = stable_digest(posting_payload(new_rows))
        nodes = _rows(presentation, "execution_nodes")
        node_counter = tuple(sorted(Counter(
            str(_field(row, "node_id")) for row in nodes
        ).items()))
        supplier_count = sum(_field(row, "role") != "target_relation"
                             for row in nodes)
        lift = lifts[lift_id]

        def reachability(posting_id: str) -> str:
            return stable_digest({
                "schema": "plan29_declared_frontier_reachability_v1",
                "entrance_policy": "exact_current_missing_port_only",
                "selector_id": selector_id, "demand_id": demand_id,
                "lift_id": lift_id, "selector_scope": _field(lift, "scope"),
                "member_service_ids": list(sorted(set(_field(
                    lift, "service_ids", (),
                )))),
                "frontier_id": frontier_id,
                "presentation_id": _field(presentation, "bridge_id"),
                "node_counter": [list(row) for row in node_counter],
                "baseline_missing_counter": [list(row) for row in baseline],
                "remaining_supplier_capacity": 3 - supplier_count,
                "posting_signature_id": posting_id,
            })

        old_reach = reachability(old_posting_id)
        new_reach = reachability(new_posting_id)
        expected_fields = {
            "supplier_count": supplier_count,
            "remaining_supplier_capacity": 3 - supplier_count,
            "old_posting_signature_id": old_posting_id,
            "new_posting_signature_id": new_posting_id,
            "old_declared_reachability_id": old_reach,
            "new_declared_reachability_id": new_reach,
            "l1_primitive_ids": tuple(sorted(relevant_ids)),
            "posting_changed": old_posting_id != new_posting_id,
            "declared_reachability_changed": old_reach != new_reach,
        }
        for name, expected in expected_fields.items():
            actual = _field(signature, name)
            if name == "l1_primitive_ids":
                actual = tuple(actual)
            _require(actual == expected,
                     f"selector frontier {name} was not independently derived")
        payload = {key: value for key, value in signature.items()
                   if key != "signature_id"}
        _require(_field(signature, "signature_id") == stable_digest(payload),
                 "selector frontier digest does not bind its evidence")
        by_selector[selector_id] = signature

    for trial in trials:
        selector_ids = tuple(_field(trial, "selector_ids", ()))
        primitive_id = str(_field(trial, "primitive_id"))
        _require(len(selector_ids) == 1 and selector_ids[0] in by_selector
                 and primitive_id in _field(
                     by_selector[selector_ids[0]], "l1_primitive_ids", (),
                 ), "selector frontier trial is not a declared L1 incidence")
        _check_equation(_field(trial, "external_required_terms"),
                        _field(trial, "external_produced_terms"),
                        "selector frontier L1 trial")
        baseline = Counter(dict(_stored_counter(_field(
            by_selector[selector_ids[0]], "baseline_missing_counter",
        ), "selector trial baseline")))
        current = Counter(dict(_stored_counter(_field(
            trial, "missing_source_counter",
        ), "selector trial current")))
        causal = sum(current.values()) < sum(baseline.values())
        subcounter = not (current - baseline)
        old_defect = tuple(_field(trial, "old_defect_vector", ()))
        new_defect = tuple(_field(trial, "new_defect_vector", ()))
        dominates = bool(old_defect and len(old_defect) == len(new_defect)
                         and all(new <= old for new, old in zip(
                             new_defect, old_defect, strict=True,
                         )) and any(new < old for new, old in zip(
                             new_defect, old_defect, strict=True,
                         )))
        pareto = (
            "strict_dominance" if dominates
            else "canonical_tie" if old_defect == new_defect
            else "guard_priority_tradeoff"
            if old_defect[:4] != new_defect[:4]
            else "cost_only"
        )
        _require(
            _field(trial, "strict_missing_multiplicity_reduction") is causal
            and _field(trial, "missing_subcounter") is subcounter
            and _field(trial, "pareto_class") == pareto,
            "selector frontier trial classification was not rederived",
        )
        payload = {key: value for key, value in trial.items()
                   if key != "trial_id"}
        _require(_field(trial, "trial_id") == stable_digest(payload),
                 "selector frontier trial digest does not bind its body")
    atlas_payload = {key: value for key, value in atlas.items()
                     if key != "atlas_id"}
    _require(_field(atlas, "atlas_id") == stable_digest(atlas_payload),
             "selector frontier atlas digest does not bind its rows")
    return by_selector


def _check_focus(
    focus: Mapping[str, object], *, shell: object,
    live_handoff: object, interfaces: object, binding: object,
) -> None:
    shell_context = _field(focus, "shell_context")
    from u3_plan29_focus import (
        compile_selector_impact_partition, compile_shell_context_trials,
    )

    expected_shell_context = compile_shell_context_trials(
        shell=shell, live_handoff=live_handoff, interfaces=interfaces,
        plan28_document=_field(binding, "document"),
    )
    _require(_data_digest(shell_context) == _data_digest(expected_shell_context),
             "serialized shell contexts differ from the fresh exact rebuild")
    _require(_field(shell_context, "trial_count") == 12
             and _field(shell_context, "port_count") == 12,
             "direct L1 context trials are incomplete")
    for trial in _rows(shell_context, "trials"):
        _check_equation(_field(trial, "external_required_terms"),
                        _field(trial, "external_produced_terms"),
                        "shell context")
        _require(_field(trial, "exact_729_replay") is True,
                 "shell context lacks exact replay")
    selector_signatures = _check_selector_frontier_evidence(
        shell_context, binding=binding, interfaces=interfaces, shell=shell,
    )
    b478 = _field(focus, "b478")
    _check_b478(
        b478, shell=shell, live_handoff=live_handoff, interfaces=interfaces,
    )
    exterior = _field(focus, "exterior")
    _check_exterior(
        exterior, binding=binding, live_handoff=live_handoff,
        interfaces=interfaces,
    )
    clean = _field(focus, "clean")
    _check_clean(
        clean, live_handoff=live_handoff, interfaces=interfaces,
        paused_handoff=_field(_field(binding, "document"), "handoff"),
        shell=shell,
    )
    impact = _field(focus, "selector_impact")
    expected_impact = compile_selector_impact_partition(
        plan28_document=_field(binding, "document"), shell=shell,
        shell_context=expected_shell_context, b478=b478,
        clean=clean, exterior=exterior,
    )
    _require(_data_digest(impact) == _data_digest(expected_impact),
             "serialized selector impact differs from its exact rebuild")
    impact_rows = _rows(impact, "rows")
    _require(
        _field(impact, "selector_count") == EXPECTED_SELECTORS
        and len(impact_rows) == EXPECTED_SELECTORS
        and len({_field(row, "selector_id") for row in impact_rows})
        == EXPECTED_SELECTORS
        and _field(impact, "fresh_count") == 56
        and _field(impact, "proven_unaffected_count") == 19,
        "75-selector impact partition is incomplete",
    )
    for row in impact_rows:
        payload = {key: value for key, value in row.items()
                   if key != "impact_id"}
        _require(_field(row, "impact_id") == stable_digest(payload),
                 "selector impact row digest changed")
        selector_id = str(_field(row, "selector_id"))
        _require(selector_id in selector_signatures,
                 "selector impact lacks its exact frontier signature")
        signature = selector_signatures[selector_id]
        proof = _field(row, "proof")
        _require(isinstance(proof, Mapping),
                 "selector impact lost its proof")
        if _field(row, "mode") == "proven_unaffected_inheritance":
            _require(
                _field(signature, "declared_reachability_changed") is False
                and _field(proof, "old_posting_signature_id")
                == _field(signature, "old_posting_signature_id")
                and _field(proof, "new_posting_signature_id")
                == _field(signature, "new_posting_signature_id")
                and _field(proof, "old_declared_reachability_id")
                == _field(signature, "old_declared_reachability_id")
                and _field(proof, "new_declared_reachability_id")
                == _field(signature, "new_declared_reachability_id"),
                "unaffected selector lacks an exact equality proof",
            )
    focus_payload = {key: value for key, value in focus.items()
                     if key != "atlas_id"}
    _require(_field(focus, "atlas_id") == stable_digest(focus_payload),
             "focus atlas digest does not bind its inner rows")


def _check_plan27_pause(report: Mapping[str, object], binding: object) -> None:
    """Re-read only the six allowed metadata rows and bind the pause evidence."""

    from plan29_input import verify_bound_plan27_metadata

    plan27 = _field(report, "plan27")
    _require(isinstance(plan27, Mapping),
             "campaign lost its Plan-27 pause evidence")
    observed_rows = _rows(plan27, "metadata_records")
    expected_rows = tuple(
        row.to_data() for row in verify_bound_plan27_metadata(binding)
    )
    _require(len(expected_rows) == 6
             and _field(plan27, "metadata_rows_checked") == len(expected_rows)
             and _data_digest(observed_rows) == _data_digest(expected_rows),
             "Plan-27 metadata identities differ from immutable fresh reads")
    for row in observed_rows:
        _require(_field(row, "physical_database_bytes_hashed") is False
                 and _field(row, "path_is_scientific_identity_input") is False,
                 "Plan-27 pause evidence hashed population bytes or bound a path")
    _require(
        tuple(_field(plan27, "active_processes_before", ())) == ()
        and tuple(_field(plan27, "active_processes_after", ())) == ()
        and _field(plan27, "population_tables_read") is False
        and _field(plan27, "checker_resumed") is False
        and _field(plan27, "databases_modified") is False,
        "Plan 27 was not preserved as paused evidence",
    )
    before = _field(plan27, "process_observation_before")
    after = _field(plan27, "process_observation_after")
    try:
        before_time = datetime.fromisoformat(before)
        after_time = datetime.fromisoformat(after)
    except (TypeError, ValueError) as exc:
        raise Plan29CheckError(
            "Plan-27 process observations have malformed timestamps"
        ) from exc
    _require(before_time.tzinfo is not None and after_time.tzinfo is not None
             and before_time <= after_time,
             "Plan-27 process observations are not ordered aware timestamps")


def _check_host_application_censuses(
    report: Mapping[str, object], *, basis: object, shell: object,
    binding: object, live_handoff: object, interfaces: object,
    focus: Mapping[str, object],
) -> tuple[int, int]:
    """Freshly rebuild both finite named-host application censuses."""

    from u3_plan29_host_relations import (
        compile_basis_host_applications, compile_named_shell_applications,
    )

    expected_basis = compile_basis_host_applications(
        basis=basis, binding=binding, live_handoff=live_handoff,
        interfaces=interfaces,
    )
    observed_basis = _field(report, "basis_host_applications")
    _require(isinstance(observed_basis, Mapping)
             and _data_digest(observed_basis) == _data_digest(expected_basis),
             "typed basis applications differ from the fresh named-host census")
    _require(
        _field(observed_basis, "typed_edge_count") == 3_089
        and _field(observed_basis, "named_host_count") == 2
        and _field(observed_basis, "directed_host_incidence_checks") == 12_356
        and _field(observed_basis, "exact_host_match_count") == 8
        and _field(observed_basis, "application_count") == 8
        and _field(observed_basis, "nonmatching_check_count") == 12_348
        and _field(observed_basis, "complete") is True,
        "typed basis named-host census is incomplete",
    )
    match_counts = _field(observed_basis, "match_counts_by_frontier")
    clean_frontier_id = _field(_field(binding, "clean_shell_frontier"),
                               "frontier_id")
    exterior_frontier_id = _field(_field(binding, "exterior_frontier"),
                                  "frontier_id")
    _require(isinstance(match_counts, Mapping)
             and _field(match_counts, str(clean_frontier_id), 0) == 8
             and _field(match_counts, str(exterior_frontier_id), 0) == 0,
             "typed basis matches are not exactly eight clean and zero exterior")
    basis_rows = _rows(observed_basis, "applications")
    for row in basis_rows:
        payload = {key: value for key, value in row.items()
                   if key != "application_id"}
        _require(
            _field(row, "application_id") == stable_digest(payload)
            and _field(row, "exact_host_multiset_match") is True
            and _field(row, "application_authority")
            == "this_exact_named_host_only"
            and _field(row, "free_supplier") is False,
            "one typed basis host application lost its literal authority",
        )
        trial = _field(row, "literal_trial")
        _check_equation(_field(trial, "external_required_terms"),
                        _field(trial, "external_produced_terms"),
                        "typed basis host application")

    expected_shell = compile_named_shell_applications(
        shell=shell, binding=binding, live_handoff=live_handoff,
        interfaces=interfaces, exterior_result=_field(focus, "exterior"),
    )
    observed_shell = _field(report, "named_shell_applications")
    _require(isinstance(observed_shell, Mapping)
             and _data_digest(observed_shell) == _data_digest(expected_shell),
             "named shell applications differ from the fresh finite census")
    _require(
        _field(observed_shell, "primitive_orientation_count") == 16
        and _field(observed_shell, "context_count") == 3
        and _field(observed_shell, "application_checks") == 48
        and _field(observed_shell, "complete") is True,
        "named shell application census is incomplete",
    )
    shell_rows = _rows(observed_shell, "rows")
    _require(len(shell_rows) == 48, "named shell census lost an application row")
    for row in shell_rows:
        payload = {key: value for key, value in row.items()
                   if key != "application_id"}
        hits = tuple(_field(row, "produced_missing_port_ids", ()))
        triggered = bool(hits)
        trial = _field(row, "literal_trial")
        _require(
            _field(row, "application_id") == stable_digest(payload)
            and _field(row, "exact_missing_port_incidence") is triggered,
            "named shell row lost its exact missing-port incidence",
        )
        if trial is not None:
            _require(triggered
                     and _field(row,
                                "within_supplier_limit_after_application") is True,
                     "shell trial was admitted without incidence and capacity")
            _check_equation(_field(trial, "external_required_terms"),
                            _field(trial, "external_produced_terms"),
                            "named shell host application")
    return len(basis_rows), len(shell_rows)


def check_plan29_campaign(
    report: Mapping[str, object], *, basis: object | None = None,
    shell: object | None = None, live_handoff: object | None = None,
    interfaces: object | None = None, rebuild: bool = True,
) -> dict[str, object]:
    """Rebuild finite mathematics and check operational rows literally."""

    _require(_field(report, "schema") == "plan29_relation_guided_campaign_v1"
             and _field(report, "kind")
             == "plan29_relation_guided_campaign_report",
             "input is not a Plan-29 campaign")
    binding = _check_frozen_input(report)
    _check_environment(report)
    if basis is None:
        from u3_plan29_relation_basis import compile_relation_basis
        basis = compile_relation_basis(PLAN28_ARTIFACT_PATH)
    if shell is None:
        from u3_plan29_shell import compile_plan29_shell
        shell = compile_plan29_shell()
    if rebuild:
        from u3_plan29_relation_basis import verify_relation_basis
        _require(verify_relation_basis(basis, PLAN28_ARTIFACT_PATH),
                 "independent relation-basis rebuild failed")
    if live_handoff is None:
        from u3_plan27_handoff import compile_plan27_handoff
        live_handoff = compile_plan27_handoff()
    if interfaces is None:
        from u3_plan27_interfaces import compile_demand_interfaces
        interfaces = compile_demand_interfaces(live_handoff)
    relation_data = _field(report, "relation_basis")
    shell_data = _field(report, "shell")
    _require(isinstance(relation_data, Mapping)
             and isinstance(shell_data, Mapping),
             "campaign lost its exact finite atlases")
    _check_relation_basis(relation_data, basis)
    _check_shell(shell_data, shell)
    incidence = _field(report, "basis_incidence")
    _require(
        _field(incidence, "edge_count") == EXPECTED_BASIS_EDGES
        and _field(incidence, "exact_hole_hit_count") == 0
        and _field(incidence, "named_frontier_matched_loop_count") == 1
        and _field(incidence, "host_orientations_admitted") == 1
        and _field(incidence, "free_supplier_nodes_admitted") == 0,
        "basis incidence promoted an unplaced equality",
    )
    loop_trials = _rows(incidence, "named_frontier_matched_loops")
    _require(len(loop_trials) == 1
             and _field(loop_trials[0], "before_supplier_count") == 3
             and _field(loop_trials[0], "after_supplier_count") == 0
             and _field(loop_trials[0], "pareto_class") == "strict_dominance"
             and _field(loop_trials[0], "free_supplier") is False,
             "matched clean loop did not normalize three suppliers to zero")
    focus = _field(report, "focus")
    _require(isinstance(focus, Mapping), "campaign lost its focus atlas")
    _check_focus(
        focus, shell=shell, live_handoff=live_handoff, interfaces=interfaces,
        binding=binding,
    )
    basis_host_rows, shell_host_rows = _check_host_application_censuses(
        report, basis=basis, shell=shell, binding=binding,
        live_handoff=live_handoff, interfaces=interfaces, focus=focus,
    )
    from u3_plan29 import decide_plan30
    expected_decision = decide_plan30(focus)
    decision = _field(report, "decision")
    _require(_data_digest(decision) == _data_digest(expected_decision)
             and _field(decision, "recommendation") in PLAN30_RECOMMENDATIONS
             and _field(decision, "exactly_one_recommendation") is True,
             "Plan-30 recommendation does not follow the measured result")
    gates = _field(report, "phase_gates")
    _require(isinstance(gates, Mapping) and all(gates.values()),
             "one Plan-29 phase gate is incomplete")
    _check_plan27_pause(report, binding)
    payload = {
        "schema": "plan29_independent_check_v1", "passed": True,
        "complete": True, "metadata_only_plan27": True,
        "relation_basis_id": _field(relation_data, "atlas_id"),
        "shell_catalog_id": _field(shell_data, "catalog_id"),
        "focus_atlas_id": _field(focus, "atlas_id"),
        "decision_id": _field(decision, "decision_id"),
        "basis_edges_checked": EXPECTED_BASIS_EDGES,
        "shell_primitives_checked": len(_rows(shell_data, "primitives")),
        "shell_composites_checked": len(_rows(shell_data, "composites")),
        "basis_host_applications_checked": basis_host_rows,
        "named_shell_application_checks": shell_host_rows,
        "selectors_checked": EXPECTED_SELECTORS,
        "plan27_checker_complete": False,
    }
    payload["report_id"] = stable_digest(payload)
    return payload


def check_plan29_artifact(path: str | Path) -> dict[str, object]:
    source = Path(path)
    try:
        encoded = source.read_bytes()
        document = json.loads(encoded)
    except (OSError, json.JSONDecodeError) as error:
        raise Plan29CheckError("Plan-29 artifact is unreadable") from error
    _require(isinstance(document, Mapping), "Plan-29 JSON root is not an object")
    canonical = json.dumps(document, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True).encode("ascii")
    _require(canonical == encoded, "Plan-29 artifact is not canonical JSON")
    checked = check_plan29_campaign(document, rebuild=True)
    embedded = _field(document, "independent_check")
    _require(_data_digest(checked) == _data_digest(embedded),
             "embedded independent check differs from replay")
    campaign_payload = {
        key: value for key, value in document.items()
        if key not in {
            "campaign_id", "environment", "runtime",
            "exactly_one_plan30_recommendation",
        }
    }
    _require(_field(document, "campaign_id") == stable_digest(campaign_payload),
             "campaign ID does not bind its scientific payload")
    _require(_field(document, "exactly_one_plan30_recommendation") is True,
             "campaign lost recommendation cardinality")
    return checked | {
        "artifact_sha256": sha256(encoded).hexdigest(),
        "artifact_byte_count": len(encoded),
    }


__all__ = [
    "Plan29CheckError", "check_plan29_artifact", "check_plan29_campaign",
]

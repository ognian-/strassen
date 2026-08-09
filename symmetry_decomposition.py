#!/usr/bin/env python3
"""Exact Plan-5 Phase-1 modular orbit and fixed-point certificates.

The acting group is not assumed in advance.  ``build_report`` first runs the
epsilon-equivariance gate on every one of the sixteen declared paired gadget /
tensor permutations.  Every later computation uses only the residual paired
subgroup recorded by that gate.

All module arithmetic in this file is over GF(2).  The large fixed spaces are
computed from exact cycle-sum boundary maps: fixed vectors of a permutation
module are the indicator vectors of its cycles.  This keeps the 34,500-atom
calculation exact without constructing a dense 34,500-square matrix.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from functools import reduce
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
from typing import Iterable, Sequence

from brent import check_brent, matrix_multiplication_target, strassen_decomposition
from deformation import brent_jacobian, orbit_tangent_data, stabilizer_lie_algebra
from exact_linalg import BaseRing, nullspace, rank
from finite_normal_form import FORMAT_222
from gadget_isotropy import U2Isotropy, _build_u2_isotropy, permute_bits
from gadget_universe import build_universe, gf2_rank, pop
from secondary_syzygies import (
    ATOM_BOUNDARY_RANK,
    GADGET_MODULE_DIMENSION,
    HIGHER_RELATION_NULLITY,
    MOVE_ATOM_COUNT,
    PERSISTED_MOVES_SHA256,
    TENSOR_MODULE_DIMENSION,
    higher_relation_certificate,
)
from uniform_search import strassen_keys


ROOT = Path(__file__).resolve().parent
DEFAULT_REPORT = ROOT / "evidence" / "p5-phase-1-symmetry.json"
# The proper-residual fixture can have 34,500 singleton atom-orbit records.
# The cap covers that worst supported residual report while remaining finite.
MAX_REPORT_BYTES = 64 * 1024 * 1024
MAX_JSON_INTEGER_DIGITS = 20
REPORT_SCHEMA_VERSION = 1
SCOPE_STATEMENT = "modular setting; orbit and fixed-point data"
GF2 = BaseRing.prime_field(2)
DECLARED_GROUP_NAME = "G16"
GROUP_ELEMENT_COUNT = 16
GOAL_COVERING_COUNT = 448
WEIGHT3_ATOM_COUNT = 3_000
WEIGHT4_ATOM_COUNT = 31_500
EXPECTED_REGULARITY = 135
EXPECTED_WEIGHT3_REGULARITY = 9
EXPECTED_NEUTRAL_TOGGLE_COUNT = 24
EXPECTED_DSTAR_BASIS_SUPPORT = 25


class SymmetryVerificationError(ValueError):
    """A Phase-1 action, orbit, fixed-space, or report certificate is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SymmetryVerificationError(message)


def _canonical_hash(value: object) -> str:
    payload = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")
    return sha256(payload).hexdigest()


def _permutation_hash(permutation: Sequence[int], width: int) -> str:
    digest = sha256()
    digest.update(b"P5A-phase1-permutation-v1\0")
    digest.update(len(permutation).to_bytes(8, "little"))
    for value in permutation:
        digest.update(int(value).to_bytes(width, "little"))
    return digest.hexdigest()


def _member_hash(members: Sequence[int]) -> str:
    digest = sha256()
    digest.update(b"P5A-phase1-orbit-members-v1\0")
    for member in members:
        digest.update(int(member).to_bytes(4, "little"))
    return digest.hexdigest()


def _histogram(values: Iterable[int]) -> dict[str, int]:
    counts = Counter(values)
    return {str(key): counts[key] for key in sorted(counts)}


def _xor(values: Iterable[int]) -> int:
    output = 0
    for value in values:
        output ^= value
    return output


def _boundary(support: Sequence[int]) -> int:
    return _xor(1 << coordinate for coordinate in support)


def _independent_bit_rank(vectors: Iterable[int]) -> int:
    """Low-pivot GF(2) row elimination, distinct from the shared helper."""

    basis: dict[int, int] = {}
    for supplied in vectors:
        require(isinstance(supplied, int) and not isinstance(supplied, bool)
                and supplied >= 0, "GF(2) bit vector is malformed")
        value = supplied
        while value:
            lowest = value & -value
            if lowest in basis:
                value ^= basis[lowest]
            else:
                basis[lowest] = value
                break
    return len(basis)


def _transpose_bit_columns(
    columns: Sequence[int], ambient_dimension: int
) -> tuple[int, ...]:
    """Transpose bit-packed columns to exact bit-packed rows.

    Large Phase-1 maps have at most 1,000 ambient rows but as many as 34,500
    columns.  Transposition lets both rank paths eliminate at most 1,000 rows.
    """

    require(isinstance(ambient_dimension, int)
            and not isinstance(ambient_dimension, bool)
            and ambient_dimension >= 0,
            "transpose ambient dimension is malformed")
    rows = [0] * ambient_dimension
    for column_index, supplied in enumerate(columns):
        require(supplied.bit_length() <= ambient_dimension,
                "column exceeds its declared ambient dimension")
        value = supplied
        while value:
            bit = value & -value
            rows[bit.bit_length() - 1] |= 1 << column_index
            value ^= bit
    return tuple(rows)


def _certified_rank(
    vectors: Iterable[int], label: str, ambient_dimension: int
) -> int:
    materialized = tuple(vectors)
    transposed_rows = _transpose_bit_columns(materialized, ambient_dimension)
    # Column rank equals row rank.  The first sweep is the shared high-pivot
    # implementation; the second is this module's low-pivot implementation.
    primary = gf2_rank(transposed_rows)
    independent = _independent_bit_rank(transposed_rows)
    require(primary == independent,
            f"independent GF(2) ranks disagree for {label}")
    return primary


def _cycles(permutation: Sequence[int], domain: Sequence[int]) -> tuple[tuple[int, ...], ...]:
    domain_tuple = tuple(domain)
    domain_set = set(domain_tuple)
    require(len(domain_set) == len(domain_tuple), "cycle domain contains duplicates")
    require(all(isinstance(value, int) and not isinstance(value, bool)
                for value in permutation), "permutation contains a noninteger")
    require({permutation[value] for value in domain_tuple} == domain_set,
            "permutation does not preserve its declared cycle domain")
    unseen = set(domain_tuple)
    cycles: list[tuple[int, ...]] = []
    # Iterate one sorted domain once.  Repeated ``min(unseen)`` is quadratic
    # for the identity on 34,500 atoms (34,500 singleton cycles).
    for start in sorted(domain_tuple):
        if start not in unseen:
            continue
        current = start
        cycle: list[int] = []
        while current in unseen:
            unseen.remove(current)
            cycle.append(current)
            current = permutation[current]
        require(current == start, "permutation traversal did not close at its start")
        cycles.append(tuple(cycle))
    require(not unseen, "cycle traversal left domain points unseen")
    return tuple(cycles)


def _orbits(
    permutations: Sequence[Sequence[int]], domain: Sequence[int]
) -> tuple[tuple[int, ...], ...]:
    domain_tuple = tuple(domain)
    domain_set = set(domain_tuple)
    require(permutations, "an acting group must contain an element")
    for permutation in permutations:
        require({permutation[value] for value in domain_tuple} == domain_set,
                "acting permutation does not preserve the orbit domain")
    unseen = set(domain_tuple)
    output: list[tuple[int, ...]] = []
    for start in sorted(domain_tuple):
        if start not in unseen:
            continue
        orbit = {start}
        frontier = [start]
        while frontier:
            source = frontier.pop()
            for permutation in permutations:
                destination = permutation[source]
                if destination not in orbit:
                    orbit.add(destination)
                    frontier.append(destination)
        require(orbit <= domain_set, "orbit escaped its declared domain")
        record = tuple(sorted(orbit))
        output.append(record)
        unseen.difference_update(orbit)
    require(not unseen, "orbit traversal left domain points unseen")
    return tuple(output)


def _orbit_certificate(
    orbits: Sequence[Sequence[int]], domain: Sequence[int]
) -> tuple[list[dict[str, object]], list[int]]:
    domain_tuple = tuple(domain)
    local_position = {member: position for position, member in enumerate(domain_tuple)}
    assignment = [-1] * len(domain_tuple)
    records: list[dict[str, object]] = []
    for orbit_id, supplied in enumerate(orbits):
        members = tuple(sorted(supplied))
        require(members, "empty orbit record")
        for member in members:
            require(member in local_position, "orbit member is outside the domain")
            position = local_position[member]
            require(assignment[position] == -1, "orbit partition overlaps")
            assignment[position] = orbit_id
        records.append({
            "orbit_id": orbit_id,
            "representative": members[0],
            "size": len(members),
            "members_sha256": _member_hash(members),
        })
    require(all(value >= 0 for value in assignment), "orbit partition is incomplete")
    return records, assignment


def _compose(left: Sequence[int], right: Sequence[int]) -> tuple[int, ...]:
    require(len(left) == len(right), "cannot compose different permutation domains")
    return tuple(left[right[index]] for index in range(len(left)))


def _validate_full_domain_permutation(
    supplied: object, domain_size: int, label: str
) -> tuple[int, ...]:
    """Return an exact permutation, rejecting malformed coordinates cleanly."""

    require(type(supplied) is tuple,
            f"{label} must be an exact tuple permutation")
    permutation = supplied
    require(len(permutation) == domain_size,
            f"{label} does not cover its {domain_size}-coordinate domain")
    for source, destination in enumerate(permutation):
        require(type(destination) is int,
                f"{label}[{source}] must be an exact integer")
        require(0 <= destination < domain_size,
                f"{label}[{source}] is outside its coordinate domain")
    require(len(set(permutation)) == domain_size,
            f"{label} is not bijective on its full coordinate domain")
    return permutation


def _gate_one(
    action: U2Isotropy | None = None,
    masks: Sequence[int] | None = None,
    goal: int | None = None,
) -> tuple[
    dict[str, object], U2Isotropy, list[int], int, tuple[int, ...]
]:
    """Run epsilon-equivariance before constructing any downstream object."""

    if action is None and masks is None and goal is None:
        action, built_masks, goal = _build_u2_isotropy()
        masks = built_masks
    else:
        require(type(action) is U2Isotropy,
                "Gate 1 requires a typed declared paired action")
        require(isinstance(masks, Sequence) and not isinstance(masks, (str, bytes)),
                "Gate 1 requires a gadget-mask sequence")
        require(isinstance(goal, int) and not isinstance(goal, bool) and goal >= 0,
                "Gate 1 requires a nonnegative tensor goal")
    require(type(action) is U2Isotropy, "Gate 1 lost its paired action")
    require(isinstance(masks, Sequence), "Gate 1 lost its gadget masks")
    normalized_masks = list(masks)
    require(all(isinstance(mask, int) and not isinstance(mask, bool) and mask >= 0
                and mask.bit_length() <= TENSOR_MODULE_DIMENSION
                for mask in normalized_masks),
            "Gate 1 gadget masks are malformed")
    require(isinstance(goal, int) and not isinstance(goal, bool),
            "Gate 1 tensor goal is malformed")
    require(len(normalized_masks) == GADGET_MODULE_DIMENSION,
            "declared gadget universe no longer has 1,000 elements")
    require(type(action.gadget_permutations) is tuple,
            "declared gadget actions must be an exact tuple")
    require(type(action.tensor_permutations) is tuple,
            "declared tensor actions must be an exact tuple")
    declared_order = len(action.gadget_permutations)
    require(declared_order > 0, "declared paired action is empty")
    require(len(action.gadget_permutations) == len(action.tensor_permutations),
            "declared paired action has mismatched lengths")

    # Validate every declared element before hashing, composition, or residual
    # selection.  This makes malformed coordinates a typed Gate-1 rejection,
    # never an IndexError/OverflowError or a transformation-monoid residual.
    gadget_permutations = tuple(
        _validate_full_domain_permutation(
            permutation, GADGET_MODULE_DIMENSION,
            f"declared gadget action g{index:02d}",
        )
        for index, permutation in enumerate(action.gadget_permutations)
    )
    tensor_permutations = tuple(
        _validate_full_domain_permutation(
            permutation, TENSOR_MODULE_DIMENSION,
            f"declared tensor action g{index:02d}",
        )
        for index, permutation in enumerate(action.tensor_permutations)
    )

    paired_index = {
        (gadget, tensor): index
        for index, (gadget, tensor) in enumerate(zip(
            gadget_permutations, tensor_permutations
        ))
    }
    require(len(paired_index) == declared_order,
            "declared paired action contains duplicates")
    identity_gadget = tuple(range(GADGET_MODULE_DIMENSION))
    identity_tensor = tuple(range(TENSOR_MODULE_DIMENSION))
    require((identity_gadget, identity_tensor) in paired_index,
            "declared paired identity is missing")
    identity_index = paired_index[(identity_gadget, identity_tensor)]
    # Validate the supplied paired action as a finite group before naming any
    # residual.  Tensor actions may repeat (the adversarial fixture uses the
    # trivial tensor representation), while paired elements remain distinct.
    for left_gadget, left_tensor in zip(
        gadget_permutations, tensor_permutations
    ):
        for right_gadget, right_tensor in zip(
            gadget_permutations, tensor_permutations
        ):
            composite = (
                _compose(left_gadget, right_gadget),
                _compose(left_tensor, right_tensor),
            )
            require(composite in paired_index,
                    "declared paired action is not closed")
    declared_paired_group_validated = True

    records: list[dict[str, object]] = []
    residual: list[int] = []
    for element_index, (gadget_permutation, tensor_permutation) in enumerate(zip(
        gadget_permutations, tensor_permutations
    )):
        label = f"g{element_index:02d}"
        failing_gadget: int | None = None
        satisfied = 0
        for source, mask in enumerate(normalized_masks):
            equality_holds = (
                permute_bits(mask, tensor_permutation)
                == normalized_masks[gadget_permutation[source]]
            )
            if equality_holds:
                satisfied += 1
            elif failing_gadget is None:
                failing_gadget = source
        attempted = GADGET_MODULE_DIMENSION
        failed_equalities = attempted - satisfied
        equivariant = failed_equalities == 0
        if equivariant:
            residual.append(element_index)
        records.append({
            "label": label,
            "declared_index": element_index,
            "gadget_permutation_sha256": _permutation_hash(gadget_permutation, 2),
            "tensor_permutation_sha256": _permutation_hash(tensor_permutation, 1),
            "gadget_action_valid": True,
            "tensor_action_valid": True,
            "gadget_checks_completed": attempted,
            "equivariance_equalities_attempted": attempted,
            "equivariance_equalities_satisfied": satisfied,
            "equivariance_equalities_failed": failed_equalities,
            "tensor_coordinate_count": TENSOR_MODULE_DIMENSION,
            "equivariant": equivariant,
            "first_failing_gadget": failing_gadget,
            "failure": None if equivariant else "epsilon-equivariance failed",
        })

    require(residual, "epsilon-equivariance gate left no identity action")
    residual_set = set(residual)
    multiplication: list[list[int]] = []
    for left_index in residual:
        row: list[int] = []
        for right_index in residual:
            composite = (
                _compose(gadget_permutations[left_index],
                         gadget_permutations[right_index]),
                _compose(tensor_permutations[left_index],
                         tensor_permutations[right_index]),
            )
            require(composite in paired_index,
                    "declared paired action is not closed")
            result = paired_index[composite]
            require(result in residual_set,
                    "verified-equivariant residual is not a subgroup")
            row.append(result)
        multiplication.append(row)
    require(identity_index in residual_set,
            "paired identity failed epsilon-equivariance")

    residual_labels = [f"g{index:02d}" for index in residual]
    attempted_total = sum(int(record["equivariance_equalities_attempted"])
                          for record in records)
    satisfied_total = sum(int(record["equivariance_equalities_satisfied"])
                          for record in records)
    failed_total = sum(int(record["equivariance_equalities_failed"])
                       for record in records)
    require(attempted_total == satisfied_total + failed_total,
            "Gate-1 equality counters do not reconcile")
    failed_elements = [
        record["label"] for record in records if not record["equivariant"]
    ]
    gate = {
        "gate": "Gate 1 -- epsilon-equivariance",
        "executed_before_downstream_computation": True,
        "declared_group": DECLARED_GROUP_NAME,
        "declared_order": declared_order,
        "declared_paired_group_validated": declared_paired_group_validated,
        "declared_elements": records,
        "total_gadget_element_equalities_checked": attempted_total,
        "total_equivariance_equalities_attempted": attempted_total,
        "total_equivariance_equalities_satisfied": satisfied_total,
        "total_equivariance_equalities_failed": failed_total,
        "tensor_module_dimension": TENSOR_MODULE_DIMENSION,
        "failed_elements": failed_elements,
        "declared_action_fully_equivariant": not failed_elements,
        "residual_verified_element_indices": residual,
        "residual_verified_element_labels": residual_labels,
        "residual_verified_order": len(residual),
        "identity_label": f"g{identity_index:02d}",
        "residual_multiplication_table_declared_indices": multiplication,
        "result": "pass" if not failed_elements else "residual-pass",
    }
    return gate, action, normalized_masks, goal, tuple(residual)


def _actual_group_record(
    gate: dict[str, object], action: U2Isotropy, residual: Sequence[int]
) -> dict[str, object]:
    element_records = gate["declared_elements"]
    require(isinstance(element_records, list), "Gate-1 element records are malformed")
    digests = [
        {
            "label": f"g{index:02d}",
            "gadget_permutation_sha256": element_records[index][
                "gadget_permutation_sha256"
            ],
            "tensor_permutation_sha256": element_records[index][
                "tensor_permutation_sha256"
            ],
        }
        for index in residual
    ]
    goal_covering = tuple(action.goal_covering_indices)
    require(len(goal_covering) == GOAL_COVERING_COUNT,
            "goal-covering domain no longer has 448 gadgets")
    return {
        "group_id": "P5A-PHASE1-ACTUAL-GROUP",
        "source_declared_group": DECLARED_GROUP_NAME,
        "order": len(residual),
        "element_labels": [f"g{index:02d}" for index in residual],
        "paired_action_digests": digests,
        "paired_action_sha256": _canonical_hash(digests),
        "gadget_domain_size": GADGET_MODULE_DIMENSION,
        "tensor_domain_size": TENSOR_MODULE_DIMENSION,
        "goal_covering_domain_size": GOAL_COVERING_COUNT,
        "goal_covering_indices": list(goal_covering),
        "scope": SCOPE_STATEMENT,
    }


def _cycle_index_record(
    labels: Sequence[str],
    permutations: Sequence[Sequence[int]],
    full_domain: Sequence[int],
    restricted_domain: Sequence[int],
    full_orbit_count: int,
    restricted_orbit_count: int,
) -> dict[str, object]:
    records: list[dict[str, object]] = []
    full_fixed_total = 0
    restricted_fixed_total = 0
    for label, permutation in zip(labels, permutations):
        full_cycles = _cycles(permutation, full_domain)
        restricted_cycles = _cycles(permutation, restricted_domain)
        full_fixed = sum(len(cycle) == 1 for cycle in full_cycles)
        restricted_fixed = sum(len(cycle) == 1 for cycle in restricted_cycles)
        full_fixed_total += full_fixed
        restricted_fixed_total += restricted_fixed
        records.append({
            "element": label,
            "full_cycle_length_histogram": _histogram(map(len, full_cycles)),
            "full_fixed_points": full_fixed,
            "goal_covering_cycle_length_histogram": _histogram(
                map(len, restricted_cycles)
            ),
            "goal_covering_fixed_points": restricted_fixed,
        })
    order = len(permutations)
    require(full_fixed_total % order == 0
            and full_fixed_total // order == full_orbit_count,
            "full-domain point orbits do not reconcile with weight-1 Burnside")
    require(restricted_fixed_total % order == 0
            and restricted_fixed_total // order == restricted_orbit_count,
            "goal-covering point orbits do not reconcile with weight-1 Burnside")
    return {
        "reconciliation_method": (
            "direct weight-1 Burnside coefficient for the recorded actual group"
        ),
        "production_g16_orbit_census_reconciliation_applicable": order == 16,
        "per_element_cycle_index": records,
        "full_weight_1_burnside_numerator": full_fixed_total,
        "full_weight_1_subset_orbits": full_fixed_total // order,
        "goal_covering_weight_1_burnside_numerator": restricted_fixed_total,
        "goal_covering_weight_1_subset_orbits": restricted_fixed_total // order,
    }


def _point_orbit_data(
    action: U2Isotropy,
    masks: Sequence[int],
    residual: Sequence[int],
    actual_group: dict[str, object],
) -> tuple[dict[str, object], tuple[tuple[int, ...], ...], list[int]]:
    permutations = tuple(action.gadget_permutations[index] for index in residual)
    labels = tuple(f"g{index:02d}" for index in residual)
    full_domain = tuple(range(GADGET_MODULE_DIMENSION))
    goal_domain = tuple(action.goal_covering_indices)
    full_orbits = _orbits(permutations, full_domain)
    goal_orbits = _orbits(permutations, goal_domain)
    full_records, full_assignment = _orbit_certificate(full_orbits, full_domain)
    goal_records, goal_assignment = _orbit_certificate(goal_orbits, goal_domain)
    cycle_index = _cycle_index_record(
        labels, permutations, full_domain, goal_domain,
        len(full_orbits), len(goal_orbits),
    )
    require(sum(record["size"] for record in full_records)
            == GADGET_MODULE_DIMENSION, "full gadget orbits do not total 1,000")
    require(sum(record["size"] for record in goal_records)
            == GOAL_COVERING_COUNT, "goal-covering orbits do not total 448")
    return ({
        "acting_group_id": actual_group["group_id"],
        "acting_group_order": actual_group["order"],
        "full_gadget_domain": {
            "size": GADGET_MODULE_DIMENSION,
            "orbit_count": len(full_orbits),
            "orbit_size_histogram": _histogram(map(len, full_orbits)),
            "orbits": full_records,
            "orbit_assignment": full_assignment,
        },
        "goal_covering_domain": {
            "size": GOAL_COVERING_COUNT,
            "indices": list(goal_domain),
            "orbit_count": len(goal_orbits),
            "orbit_size_histogram": _histogram(map(len, goal_orbits)),
            "orbits": goal_records,
            "orbit_assignment": goal_assignment,
        },
        "cycle_index_reconciliation": cycle_index,
        "scope": SCOPE_STATEMENT,
    }, full_orbits, full_assignment)


def _induced_atom_actions(
    action: U2Isotropy,
    residual: Sequence[int],
    atom_supports: Sequence[Sequence[int]],
) -> tuple[tuple[tuple[int, ...], ...], list[dict[str, object]]]:
    lookup = {tuple(support): index for index, support in enumerate(atom_supports)}
    require(len(lookup) == MOVE_ATOM_COUNT, "atom fixture contains duplicates")
    permutations: list[tuple[int, ...]] = []
    records: list[dict[str, object]] = []
    for group_index in residual:
        gadget_permutation = action.gadget_permutations[group_index]
        image: list[int] = []
        for atom_index, support in enumerate(atom_supports):
            transformed = tuple(sorted(gadget_permutation[value] for value in support))
            require(transformed in lookup,
                    f"group element g{group_index:02d} sends atom {atom_index} outside fixture")
            image.append(lookup[transformed])
        permutation = tuple(image)
        require(set(permutation) == set(range(MOVE_ATOM_COUNT)),
                "induced atom action is not bijective")
        require(all(len(atom_supports[index]) == len(atom_supports[permutation[index]])
                    for index in range(MOVE_ATOM_COUNT)),
                "induced atom action mixes weight strata")
        require(all(
            _boundary(atom_supports[permutation[index]])
            == permute_bits(_boundary(atom_supports[index]), gadget_permutation)
            for index in range(MOVE_ATOM_COUNT)
        ), "atom boundary does not intertwine the induced action")
        cycles = _cycles(permutation, tuple(range(MOVE_ATOM_COUNT)))
        permutations.append(permutation)
        records.append({
            "element": f"g{group_index:02d}",
            "permutation_sha256": _permutation_hash(permutation, 2),
            "cycle_count": len(cycles),
            "cycle_length_histogram": _histogram(map(len, cycles)),
            "fixed_atoms": sum(len(cycle) == 1 for cycle in cycles),
            "boundary_intertwining_checked_atoms": MOVE_ATOM_COUNT,
            "weight_strata_preserved": True,
        })
    require(len(set(permutations)) == len(permutations),
            "residual action is not faithful on the move atoms")
    return tuple(permutations), records


def _atom_orbit_data(
    atom_supports: Sequence[Sequence[int]],
    atom_permutations: Sequence[Sequence[int]],
    atom_action_records: list[dict[str, object]],
    gadget_orbits: Sequence[Sequence[int]],
    gadget_assignment: Sequence[int],
    actual_group: dict[str, object],
) -> tuple[dict[str, object], tuple[tuple[int, ...], ...], list[int]]:
    atom_domain = tuple(range(MOVE_ATOM_COUNT))
    atom_orbits = _orbits(atom_permutations, atom_domain)
    atom_records, atom_assignment = _orbit_certificate(atom_orbits, atom_domain)

    per_atom_orbit_gadget: dict[tuple[int, int], int] = defaultdict(int)
    per_gadget_total = [0] * GADGET_MODULE_DIMENSION
    per_gadget_weight3 = [0] * GADGET_MODULE_DIMENSION
    for atom_index, support in enumerate(atom_supports):
        atom_orbit = atom_assignment[atom_index]
        for gadget in support:
            per_atom_orbit_gadget[(atom_orbit, gadget)] += 1
            per_gadget_total[gadget] += 1
            if len(support) == 3:
                per_gadget_weight3[gadget] += 1
    require(set(per_gadget_total) == {EXPECTED_REGULARITY},
            "the atom fixture lost exact 135-regularity")
    require(set(per_gadget_weight3) == {EXPECTED_WEIGHT3_REGULARITY},
            "the weight-3 atom fixture lost exact 9-regularity")

    orbit_weight_counts = Counter()
    refined_records: list[dict[str, object]] = []
    for record, members in zip(atom_records, atom_orbits):
        atom_orbit_id = int(record["orbit_id"])
        weights = {len(atom_supports[member]) for member in members}
        require(len(weights) == 1, "one atom orbit crosses weight strata")
        weight = next(iter(weights))
        orbit_weight_counts[weight] += len(members)
        touched_gadget_orbits = sorted({
            gadget_assignment[gadget]
            for member in members for gadget in atom_supports[member]
        })
        degrees: list[dict[str, object]] = []
        for gadget_orbit_id in touched_gadget_orbits:
            values = [
                per_atom_orbit_gadget.get((atom_orbit_id, gadget), 0)
                for gadget in gadget_orbits[gadget_orbit_id]
            ]
            require(len(set(values)) == 1,
                    "atom-orbit incidence is not regular on a gadget orbit")
            degree = values[0]
            require(degree > 0, "zero incidence was serialized as a refinement")
            degrees.append({
                "gadget_orbit_id": gadget_orbit_id,
                "gadget_orbit_size": len(gadget_orbits[gadget_orbit_id]),
                "per_gadget_incidence": degree,
                "incidence_pair_count": degree * len(gadget_orbits[gadget_orbit_id]),
            })
        refined = dict(record)
        refined.update({
            "atom_weight": weight,
            "stabilizer_order": int(actual_group["order"]) // len(members),
            "gadget_orbit_incidence_degrees": degrees,
        })
        refined_records.append(refined)
    require(orbit_weight_counts
            == Counter({3: WEIGHT3_ATOM_COUNT, 4: WEIGHT4_ATOM_COUNT}),
            "atom orbit weights do not reconcile with the fixture strata")

    gadget_regularities: list[dict[str, object]] = []
    for gadget_orbit_id, members in enumerate(gadget_orbits):
        total_values = {per_gadget_total[gadget] for gadget in members}
        weight3_values = {per_gadget_weight3[gadget] for gadget in members}
        require(total_values == {EXPECTED_REGULARITY}
                and weight3_values == {EXPECTED_WEIGHT3_REGULARITY},
                "per-gadget regularity does not refine over a gadget orbit")
        gadget_regularities.append({
            "gadget_orbit_id": gadget_orbit_id,
            "gadget_orbit_size": len(members),
            "weight_3_atoms_per_gadget": EXPECTED_WEIGHT3_REGULARITY,
            "weight_4_atoms_per_gadget": (
                EXPECTED_REGULARITY - EXPECTED_WEIGHT3_REGULARITY
            ),
            "all_atoms_per_gadget": EXPECTED_REGULARITY,
        })

    return ({
        "acting_group_id": actual_group["group_id"],
        "acting_group_order": actual_group["order"],
        "atom_count": MOVE_ATOM_COUNT,
        "weight_strata": {"3": WEIGHT3_ATOM_COUNT, "4": WEIGHT4_ATOM_COUNT},
        "induced_action": atom_action_records,
        "orbit_count": len(atom_orbits),
        "orbit_size_histogram": _histogram(map(len, atom_orbits)),
        "orbit_weight_size_histogram": {
            f"weight-{weight}/size-{size}": count
            for (weight, size), count in sorted(Counter(
                (len(atom_supports[orbit[0]]), len(orbit)) for orbit in atom_orbits
            ).items())
        },
        "orbits": refined_records,
        "orbit_assignment": atom_assignment,
        "regularity_refinement": {
            "incidence_total": sum(len(support) for support in atom_supports),
            "every_gadget_all_atoms": EXPECTED_REGULARITY,
            "every_gadget_weight_3_atoms": EXPECTED_WEIGHT3_REGULARITY,
            "every_gadget_weight_4_atoms": (
                EXPECTED_REGULARITY - EXPECTED_WEIGHT3_REGULARITY
            ),
            "per_gadget_orbit": gadget_regularities,
        },
        "boundary_intertwiner": {
            "source_dimension": MOVE_ATOM_COUNT,
            "rank": ATOM_BOUNDARY_RANK,
            "kernel_nullity": HIGHER_RELATION_NULLITY,
            "target_gadget_dimension": GADGET_MODULE_DIMENSION,
            "image_equals_syzygy_kernel": True,
        },
        "scope": SCOPE_STATEMENT,
    }, atom_orbits, atom_assignment)


def _cycle_sum_tensor_vectors(
    cycles: Sequence[Sequence[int]], masks: Sequence[int]
) -> tuple[int, ...]:
    return tuple(_xor(masks[index] for index in cycle) for cycle in cycles)


def _cycle_sum_atom_boundaries(
    cycles: Sequence[Sequence[int]], atom_boundaries: Sequence[int]
) -> tuple[int, ...]:
    return tuple(_xor(atom_boundaries[index] for index in cycle) for cycle in cycles)


def _fixed_space_data(
    action: U2Isotropy,
    residual: Sequence[int],
    masks: Sequence[int],
    atom_supports: Sequence[Sequence[int]],
    atom_permutations: Sequence[Sequence[int]],
    gadget_orbits: Sequence[Sequence[int]],
    atom_orbits: Sequence[Sequence[int]],
    actual_group: dict[str, object],
) -> dict[str, object]:
    atom_boundaries = tuple(_boundary(support) for support in atom_supports)
    boundary_rank = _certified_rank(
        atom_boundaries, "full atom boundary", GADGET_MODULE_DIMENSION
    )
    epsilon_rank = _certified_rank(
        masks, "full gadget evaluation", TENSOR_MODULE_DIMENSION
    )
    require(epsilon_rank == TENSOR_MODULE_DIMENSION,
            "gadget evaluation is no longer surjective")
    require(GADGET_MODULE_DIMENSION - epsilon_rank == ATOM_BOUNDARY_RANK,
            "syzygy dimension no longer reconciles with atom-boundary rank")
    require(boundary_rank == ATOM_BOUNDARY_RANK,
            "atom boundary rank no longer equals 936")
    require(MOVE_ATOM_COUNT - boundary_rank == HIGHER_RELATION_NULLITY,
            "relator nullity no longer equals 33,564")

    per_element: list[dict[str, object]] = []
    for group_index, atom_permutation in zip(residual, atom_permutations):
        label = f"g{group_index:02d}"
        gadget_permutation = action.gadget_permutations[group_index]
        tensor_permutation = action.tensor_permutations[group_index]
        gadget_cycles = _cycles(
            gadget_permutation, tuple(range(GADGET_MODULE_DIMENSION))
        )
        tensor_cycles = _cycles(
            tensor_permutation, tuple(range(TENSOR_MODULE_DIMENSION))
        )
        atom_cycles = _cycles(atom_permutation, tuple(range(MOVE_ATOM_COUNT)))
        fixed_gadget_dimension = len(gadget_cycles)
        fixed_tensor_dimension = len(tensor_cycles)
        fixed_atom_dimension = len(atom_cycles)
        fixed_evaluation_rank = _certified_rank(
            _cycle_sum_tensor_vectors(gadget_cycles, masks),
            f"{label} fixed-gadget evaluation",
            TENSOR_MODULE_DIMENSION,
        )
        fixed_syzygy_dimension = fixed_gadget_dimension - fixed_evaluation_rank
        fixed_boundary_rank = _certified_rank(
            _cycle_sum_atom_boundaries(atom_cycles, atom_boundaries),
            f"{label} fixed-atom boundary",
            GADGET_MODULE_DIMENSION,
        )
        fixed_relator_dimension = fixed_atom_dimension - fixed_boundary_rank
        require(0 <= fixed_syzygy_dimension <= ATOM_BOUNDARY_RANK,
                "syzygy fixed-space dimension is out of range")
        require(0 <= fixed_relator_dimension <= HIGHER_RELATION_NULLITY,
                "relator fixed-space dimension is out of range")
        require(fixed_boundary_rank <= fixed_syzygy_dimension,
                "image of fixed atoms exceeds the fixed boundary image")
        per_element.append({
            "element": label,
            "element_order": max(map(len, gadget_cycles)),
            "gadget_module": {
                "dimension": GADGET_MODULE_DIMENSION,
                "g_plus_identity_rank": (
                    GADGET_MODULE_DIMENSION - fixed_gadget_dimension
                ),
                "g_plus_identity_nullity": fixed_gadget_dimension,
                "cycle_count_certificate": fixed_gadget_dimension,
            },
            "tensor_module": {
                "dimension": TENSOR_MODULE_DIMENSION,
                "g_plus_identity_rank": (
                    TENSOR_MODULE_DIMENSION - fixed_tensor_dimension
                ),
                "g_plus_identity_nullity": fixed_tensor_dimension,
                "cycle_count_certificate": fixed_tensor_dimension,
            },
            "syzygy_kernel": {
                "dimension": ATOM_BOUNDARY_RANK,
                "fixed_gadget_cycle_space_dimension": fixed_gadget_dimension,
                "fixed_cycle_evaluation_rank": fixed_evaluation_rank,
                "g_plus_identity_rank": (
                    ATOM_BOUNDARY_RANK - fixed_syzygy_dimension
                ),
                "g_plus_identity_nullity": fixed_syzygy_dimension,
            },
            "atom_module": {
                "dimension": MOVE_ATOM_COUNT,
                "g_plus_identity_rank": MOVE_ATOM_COUNT - fixed_atom_dimension,
                "g_plus_identity_nullity": fixed_atom_dimension,
                "cycle_count_certificate": fixed_atom_dimension,
            },
            "atom_boundary_image": {
                "dimension": ATOM_BOUNDARY_RANK,
                "g_plus_identity_rank": (
                    ATOM_BOUNDARY_RANK - fixed_syzygy_dimension
                ),
                "g_plus_identity_nullity": fixed_syzygy_dimension,
                "equals_syzygy_kernel": True,
            },
            "relator_kernel": {
                "dimension": HIGHER_RELATION_NULLITY,
                "fixed_atom_cycle_space_dimension": fixed_atom_dimension,
                "fixed_cycle_boundary_rank": fixed_boundary_rank,
                "g_plus_identity_rank": (
                    HIGHER_RELATION_NULLITY - fixed_relator_dimension
                ),
                "g_plus_identity_nullity": fixed_relator_dimension,
            },
            "fixed_section_nonexactness": {
                "fixed_boundary_image_dimension": fixed_syzygy_dimension,
                "boundary_of_fixed_atom_dimension": fixed_boundary_rank,
                "defect": fixed_syzygy_dimension - fixed_boundary_rank,
                "interpretation": (
                    "fixed sections need not preserve exactness in characteristic 2"
                ),
            },
            "rank_nullity_reconciled": True,
        })

    label_to_position = {f"g{index:02d}": position
                         for position, index in enumerate(residual)}
    paired_lookup = {
        (action.gadget_permutations[index], action.tensor_permutations[index]): index
        for index in residual
    }
    identity_index = next(index for index in residual
                          if action.gadget_permutations[index]
                          == tuple(range(GADGET_MODULE_DIMENSION)))
    cyclic: dict[tuple[int, ...], list[int]] = defaultdict(list)
    for generator_index in residual:
        powers: list[int] = []
        current = identity_index
        while current not in powers:
            powers.append(current)
            composite = (
                _compose(action.gadget_permutations[generator_index],
                         action.gadget_permutations[current]),
                _compose(action.tensor_permutations[generator_index],
                         action.tensor_permutations[current]),
            )
            require(composite in paired_lookup,
                    "cyclic-subgroup multiplication left the residual group")
            current = paired_lookup[composite]
        cyclic[tuple(sorted(powers))].append(generator_index)

    cyclic_records: list[dict[str, object]] = []
    for subgroup, generators in sorted(cyclic.items(), key=lambda item: (len(item[0]), item[0])):
        subgroup_permutations = tuple(action.gadget_permutations[index]
                                      for index in subgroup)
        subgroup_orbits = _orbits(
            subgroup_permutations, tuple(range(GADGET_MODULE_DIMENSION))
        )
        evaluation_rank = _certified_rank(
            _cycle_sum_tensor_vectors(subgroup_orbits, masks),
            f"cyclic subgroup {subgroup} invariant evaluation",
            TENSOR_MODULE_DIMENSION,
        )
        kernel_invariants = len(subgroup_orbits) - evaluation_rank
        generator_fixed_values = {
            per_element[label_to_position[f"g{index:02d}"]]["syzygy_kernel"][
                "g_plus_identity_nullity"
            ]
            for index in generators
        }
        require(generator_fixed_values == {kernel_invariants},
                "cyclic subgroup invariants disagree with generator fixed spaces")
        cyclic_records.append({
            "subgroup_id": "C-" + "-".join(f"g{index:02d}" for index in subgroup),
            "order": len(subgroup),
            "element_labels": [f"g{index:02d}" for index in subgroup],
            "generator_labels": [f"g{index:02d}" for index in generators],
            "gadget_invariant_section_dimension": len(subgroup_orbits),
            "invariant_cycle_evaluation_rank": evaluation_rank,
            "syzygy_kernel_invariant_section_dimension": kernel_invariants,
        })

    group_gadget_cycle_vectors = _cycle_sum_tensor_vectors(gadget_orbits, masks)
    group_evaluation_rank = _certified_rank(
        group_gadget_cycle_vectors, "full-group invariant evaluation",
        TENSOR_MODULE_DIMENSION,
    )
    group_kernel_invariants = len(gadget_orbits) - group_evaluation_rank
    group_atom_cycle_vectors = _cycle_sum_atom_boundaries(atom_orbits, atom_boundaries)
    group_fixed_boundary_rank = _certified_rank(
        group_atom_cycle_vectors, "full-group invariant atom boundary",
        GADGET_MODULE_DIMENSION,
    )
    group_relator_invariants = len(atom_orbits) - group_fixed_boundary_rank

    return {
        "acting_group_id": actual_group["group_id"],
        "acting_group_order": actual_group["order"],
        "field": "GF(2)",
        "dimensions": {
            "gadget_module": GADGET_MODULE_DIMENSION,
            "tensor_module": TENSOR_MODULE_DIMENSION,
            "gadget_evaluation_rank": epsilon_rank,
            "syzygy_kernel": ATOM_BOUNDARY_RANK,
            "atom_module": MOVE_ATOM_COUNT,
            "atom_boundary_image": boundary_rank,
            "relator_kernel": HIGHER_RELATION_NULLITY,
        },
        "intertwiner_dimension_reconciliation": {
            "epsilon": {
                "source": GADGET_MODULE_DIMENSION,
                "rank": epsilon_rank,
                "kernel": GADGET_MODULE_DIMENSION - epsilon_rank,
                "target": TENSOR_MODULE_DIMENSION,
            },
            "atom_boundary": {
                "source": MOVE_ATOM_COUNT,
                "rank": boundary_rank,
                "kernel": MOVE_ATOM_COUNT - boundary_rank,
                "target_image": ATOM_BOUNDARY_RANK,
            },
        },
        "per_element": per_element,
        "invariant_sections": {
            "full_group": {
                "gadget_module": len(gadget_orbits),
                "gadget_invariant_evaluation_rank": group_evaluation_rank,
                "syzygy_kernel": group_kernel_invariants,
                "atom_module": len(atom_orbits),
                "fixed_atom_boundary_rank": group_fixed_boundary_rank,
                "relator_kernel": group_relator_invariants,
                "fixed_boundary_image_defect": (
                    group_kernel_invariants - group_fixed_boundary_rank
                ),
            },
            "cyclic_subgroups": cyclic_records,
        },
        "method": (
            "exact cycle-sum boundary ranks over GF(2); no averaging or division "
            "by the even group order"
        ),
        "scope": SCOPE_STATEMENT,
    }


def _named_gadget(gadget: object) -> tuple[frozenset[str], frozenset[str], frozenset[str]]:
    fa, fb, fc = gadget  # type: ignore[misc]
    return (
        frozenset(f"A{i + 1}{j + 1}" for i, j in fa),
        frozenset(f"B{i + 1}{j + 1}" for i, j in fb),
        frozenset(f"C{i + 1}{j + 1}" for i, j in fc),
    )


def _toggle_data(
    action: U2Isotropy,
    residual: Sequence[int],
    atom_supports: Sequence[Sequence[int]],
    atom_permutations: Sequence[Sequence[int]],
    atom_orbits: Sequence[Sequence[int]],
    atom_assignment: Sequence[int],
    actual_group: dict[str, object],
) -> dict[str, object]:
    gadgets, masks, goal, naive, *_ = build_universe(2, cap=2)
    require(len(gadgets) == GADGET_MODULE_DIMENSION,
            "toggle universe differs from the Gate-1 universe")
    naive_set = frozenset(naive)
    require(all(frozenset(action.gadget_permutations[index][value]
                          for value in naive_set) == naive_set
                for index in residual), "naive source is not fixed by the acting group")

    profile = Counter()
    neutral: list[int] = []
    for atom_index, support in enumerate(atom_supports):
        overlap = len(naive_set & set(support))
        delta = len(support) - 2 * overlap
        profile[(len(support), overlap, delta)] += 1
        if delta == 0:
            neutral.append(atom_index)
        require(delta >= 0, "a short toggle unexpectedly decreases naive weight")
    require(len(neutral) == EXPECTED_NEUTRAL_TOGGLE_COUNT,
            "neutral-toggle count is not 24")
    require(all(len(atom_supports[index]) == 4 for index in neutral),
            "a neutral naive-source toggle is not weight 4")
    neutral_set = set(neutral)
    neutral_orbit_ids = sorted({atom_assignment[index] for index in neutral})
    require(all(set(atom_orbits[orbit_id]) <= neutral_set
                for orbit_id in neutral_orbit_ids),
            "the neutral toggle set is not a union of full atom orbits")
    require(set().union(*(set(atom_orbits[orbit_id]) for orbit_id in neutral_orbit_ids))
            == neutral_set, "neutral toggle orbit union is incomplete")

    named_to_index = {_named_gadget(gadget): index
                      for index, gadget in enumerate(gadgets)}
    strassen_indices = tuple(named_to_index[key] for key in strassen_keys())
    require(len(set(strassen_indices)) == 7, "Strassen fixture has duplicate gadgets")
    require(_xor(masks[index] for index in strassen_indices) == goal,
            "Strassen fixture does not evaluate to the target")
    dstar = _xor(1 << index for index in naive_set) \
        ^ _xor(1 << index for index in strassen_indices)
    require(pop(dstar) == 15, "d* no longer has gadget weight 15")
    require(_xor(masks[index] for index in range(GADGET_MODULE_DIMENSION)
                 if (dstar >> index) & 1) == 0, "d* is not a syzygy")

    echelon: dict[int, int] = {}
    origin: dict[int, int] = {}
    pivot_atom_indices: list[int] = []
    for atom_index, support in enumerate(atom_supports):
        residual_vector = _boundary(support)
        while residual_vector:
            highest = residual_vector.bit_length() - 1
            if highest in echelon:
                residual_vector ^= echelon[highest]
            else:
                echelon[highest] = residual_vector
                origin[highest] = atom_index
                pivot_atom_indices.append(atom_index)
                break
    require(len(echelon) == ATOM_BOUNDARY_RANK,
            "greedy atom basis no longer has rank 936")
    require(all(len(atom_supports[index]) == 3 for index in pivot_atom_indices),
            "greedy minimum-weight atom basis uses a weight-4 atom")
    certificate = higher_relation_certificate()
    require(tuple(pivot_atom_indices) == certificate.pivot_atom_indices,
            "greedy pivot atoms differ from the certified boundary pivots")

    residual_dstar = dstar
    reduction_sequence: list[int] = []
    reconstruction = 0
    while residual_dstar:
        highest = residual_dstar.bit_length() - 1
        require(highest in echelon, "d* is outside the certified atom image")
        residual_dstar ^= echelon[highest]
        atom_index = origin[highest]
        reduction_sequence.append(atom_index)
        reconstruction ^= _boundary(atom_supports[atom_index])
    require(reconstruction == dstar, "d* basis reconstruction is incorrect")
    require(len(reduction_sequence) == EXPECTED_DSTAR_BASIS_SUPPORT
            and len(set(reduction_sequence)) == EXPECTED_DSTAR_BASIS_SUPPORT,
            "d* basis support no longer has 25 vectors")
    support_set = frozenset(reduction_sequence)
    subset_orbit = {
        frozenset(permutation[index] for index in support_set)
        for permutation in atom_permutations
    }
    stabilizer_labels = [
        f"g{group_index:02d}"
        for group_index, permutation in zip(residual, atom_permutations)
        if frozenset(permutation[index] for index in support_set) == support_set
    ]
    require(len(subset_orbit) * len(stabilizer_labels) == int(actual_group["order"]),
            "d* basis-support orbit/stabilizer does not reconcile")
    intersections = Counter(atom_assignment[index] for index in support_set)
    individual_records = [{
        "atom_index": atom_index,
        "atom_support": list(atom_supports[atom_index]),
        "atom_orbit_id": atom_assignment[atom_index],
        "atom_orbit_size": len(atom_orbits[atom_assignment[atom_index]]),
        "atom_stabilizer_order": (
            int(actual_group["order"])
            // len(atom_orbits[atom_assignment[atom_index]])
        ),
    } for atom_index in sorted(support_set)]

    return {
        "acting_group_id": actual_group["group_id"],
        "acting_group_order": actual_group["order"],
        "neutral_weight_4_toggles_at_naive_source": {
            "source_scope": "arrows with source exactly the fixed naive presentation",
            "arbitrary_source_neutrality_claimed": False,
            "count": len(neutral),
            "atom_indices": neutral,
            "is_union_of_atom_orbits": True,
            "atom_orbit_ids": neutral_orbit_ids,
            "orbit_records": [{
                "atom_orbit_id": orbit_id,
                "orbit_size": len(atom_orbits[orbit_id]),
                "stabilizer_order": (
                    int(actual_group["order"]) // len(atom_orbits[orbit_id])
                ),
            } for orbit_id in neutral_orbit_ids],
            "complete_one_toggle_profile": {
                f"weight-{weight}/overlap-{overlap}/delta-{delta}": count
                for (weight, overlap, delta), count in sorted(profile.items())
            },
        },
        "dstar_greedy_basis_support": {
            "dstar_gadget_weight": pop(dstar),
            "dstar_gadget_mask_hex": format(dstar, "x"),
            "greedy_basis_dimension": len(echelon),
            "greedy_basis_weight": 3,
            "basis_vector_count": len(support_set),
            "basis_atom_indices": sorted(support_set),
            "reduction_sequence_atom_indices": reduction_sequence,
            "basis_vectors": individual_records,
            "reconstruction_matches_dstar": True,
            "support_set_orbit_size": len(subset_orbit),
            "support_set_stabilizer_order": len(stabilizer_labels),
            "support_set_stabilizer_labels": stabilizer_labels,
            "support_set_orbit_member_digests": sorted(
                _member_hash(tuple(sorted(member))) for member in subset_orbit
            ),
            "atom_orbit_intersections": [{
                "atom_orbit_id": orbit_id,
                "selected_basis_vectors": intersections[orbit_id],
            } for orbit_id in sorted(intersections)],
            "is_union_of_full_atom_orbits": all(
                intersections[orbit_id] == len(atom_orbits[orbit_id])
                for orbit_id in intersections
            ),
            "exact_word_distance_claimed": False,
        },
        "scope": SCOPE_STATEMENT,
    }


def _pack_binary(values: Sequence[object], ring: BaseRing) -> int:
    output = 0
    for index, value in enumerate(values):
        if ring.coerce(value):  # type: ignore[arg-type]
            output |= 1 << index
    return output


def _binary_rows_hash(rows: Sequence[int], width: int, domain: bytes) -> str:
    digest = sha256()
    digest.update(domain + b"\0")
    byte_width = (width + 7) // 8
    for row in rows:
        digest.update(row.to_bytes(byte_width, "little"))
    return digest.hexdigest()


def _gf2_tangent_data() -> dict[str, object]:
    source = strassen_decomposition(GF2)
    target = matrix_multiplication_target(FORMAT_222, GF2)
    require(check_brent(source, target).valid,
            "GF(2) Strassen fixture does not satisfy the Brent equations")
    jacobian = brent_jacobian(source, FORMAT_222)
    jacobian_rows = tuple(_pack_binary(row, GF2) for row in jacobian.entries)
    independent_jacobian_rank = _independent_bit_rank(jacobian_rows)
    require(independent_jacobian_rank == jacobian.coefficient_rank
            == rank(jacobian.entries, GF2),
            "fresh GF(2) Jacobian rank computations disagree")
    kernel = nullspace(jacobian.entries, GF2)
    kernel_vectors = tuple(_pack_binary(vector, GF2) for vector in kernel)
    require(len(kernel_vectors) == jacobian.nullity,
            "GF(2) Jacobian kernel basis has the wrong nullity")
    require(_independent_bit_rank(kernel_vectors) == len(kernel_vectors),
            "GF(2) Jacobian kernel basis is dependent")
    require(all(all(pop(row & vector) % 2 == 0 for row in jacobian_rows)
                for vector in kernel_vectors),
            "GF(2) Jacobian kernel basis contains a nonkernel vector")

    tangents = orbit_tangent_data(source, FORMAT_222)
    tangent_vectors = tuple(_pack_binary(direction, GF2)
                            for direction in tangents.directions)
    independent_tangent_rank = _independent_bit_rank(tangent_vectors)
    require(independent_tangent_rank == tangents.tangent_rank,
            "fresh GF(2) orbit-tangent ranks disagree")
    require(all(all(pop(row & vector) % 2 == 0 for row in jacobian_rows)
                for vector in tangent_vectors),
            "a declared-action tangent lies outside the GF(2) Jacobian kernel")
    stabilizer = stabilizer_lie_algebra(tangents)
    parameter_kernel_vectors = tuple(
        _pack_binary(vector, GF2) for vector in stabilizer.parameter_kernel_basis
    )
    require(_independent_bit_rank(parameter_kernel_vectors) == stabilizer.dimension,
            "GF(2) action-parameter kernel basis is dependent")
    quotient = jacobian.nullity - tangents.tangent_rank
    require(quotient >= 0, "GF(2) orbit tangents exceed the Jacobian kernel")

    rational_reference = {"jacobian_rank": 61, "jacobian_nullity": 23,
                          "orbit_tangent_rank": 23,
                          "first_order_quotient_dimension": 0}
    gf2_values = {"jacobian_rank": jacobian.coefficient_rank,
                  "jacobian_nullity": jacobian.nullity,
                  "orbit_tangent_rank": tangents.tangent_rank,
                  "first_order_quotient_dimension": quotient}
    return {
        "row_id": "RR-P0-DEFORMATION-TO-MODULI/GF2-TANGENT-RECOMPUTE",
        "coefficient_field": "GF(2)",
        "characteristic": 2,
        "matrix_format": "<2,2,2>",
        "fixture": "brent.strassen_decomposition(GF(2))",
        "equation_count": jacobian.equation_count,
        "variable_count": jacobian.variable_count,
        "jacobian_rank": jacobian.coefficient_rank,
        "jacobian_nullity": jacobian.nullity,
        "jacobian_rows_hex": [format(row, "x") for row in jacobian_rows],
        "jacobian_rows_sha256": _binary_rows_hash(
            jacobian_rows, jacobian.variable_count, b"P5A-GF2-Jacobian"
        ),
        "jacobian_kernel_basis_hex": [format(vector, "x")
                                      for vector in kernel_vectors],
        "jacobian_kernel_basis_sha256": _binary_rows_hash(
            kernel_vectors, jacobian.variable_count, b"P5A-GF2-Jacobian-kernel"
        ),
        "jacobian_variable_order": [variable.label for variable in jacobian.variables],
        "declared_action_scope": "term gauges and P/Q/R sandwich Lie generators",
        "declared_action_parameter_count": len(tangent_vectors),
        "declared_action_generator_labels": list(tangents.generator_labels),
        "declared_action_tangent_vectors_hex": [format(vector, "x")
                                                for vector in tangent_vectors],
        "declared_action_orbit_tangent_rank": tangents.tangent_rank,
        "declared_action_parameter_kernel_basis_hex": [
            format(vector, "x") for vector in parameter_kernel_vectors
        ],
        "declared_action_parameter_kernel_dimension": stabilizer.dimension,
        "first_order_quotient_dimension": quotient,
        "every_declared_action_tangent_in_jacobian_kernel": True,
        "fresh_recomputation_checks": {
            "exact_linalg_rank": rank(jacobian.entries, GF2),
            "independent_bit_jacobian_rank": independent_jacobian_rank,
            "independent_bit_orbit_tangent_rank": independent_tangent_rank,
            "kernel_basis_rank": _independent_bit_rank(kernel_vectors),
        },
        "characteristic_zero_reference_data_only": {
            "values": rational_reference,
            "agrees_with_fresh_GF2_values": rational_reference == gf2_values,
            "inherited_as_GF2_claim": False,
            "comparison_is_data_only": True,
        },
        "phase_6_consumer": {
            "row_id": "RR-P5-TANGENT-STABILIZER-DECOMPOSITION",
            "state": "OPEN",
            "prerequisite": "ambient GF(2) point-stabilizer enumeration",
        },
        "parent_row": {
            "row_id": "RR-P0-DEFORMATION-TO-MODULI",
            "state": "OPEN",
            "local_or_coarse_moduli_dimension_claimed": False,
        },
        "scope": SCOPE_STATEMENT,
    }


def _scan_claim_language(value: object) -> None:
    terms = ("irre" + "ducible", "semi" + "simple", "iso" + "typic")
    if isinstance(value, str):
        lowered = value.lower()
        require(not any(term in lowered for term in terms),
                "report contains prohibited characteristic-2 decomposition language")
    elif isinstance(value, list):
        for item in value:
            _scan_claim_language(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            _scan_claim_language(key)
            _scan_claim_language(item)


def build_report_for_declared_action(
    action: U2Isotropy,
    masks: Sequence[int],
    goal: int,
    *,
    require_production_fixture: bool = False,
) -> dict[str, object]:
    """Build a report using exactly the residual selected by Gate 1.

    ``require_production_fixture`` pins the repository's certified G16 input;
    the general path intentionally accepts and propagates a proper residual
    subgroup when some otherwise valid declared paired elements fail epsilon
    equivariance.
    """

    # This call is deliberately first.  No orbit, atom, fixed-space, toggle, or
    # tangent object has been built when the residual group is selected.
    gate, action, masks, goal, residual = _gate_one(action, masks, goal)
    if require_production_fixture:
        require(gate["declared_order"] == GROUP_ELEMENT_COUNT,
                "production fixture no longer declares G16")
        require(residual == tuple(range(GROUP_ELEMENT_COUNT))
                and gate["failed_elements"] == [],
                "production fixture no longer retains all sixteen elements")
        require(gate["total_equivariance_equalities_attempted"] == 16_000
                and gate["total_equivariance_equalities_satisfied"] == 16_000
                and gate["total_equivariance_equalities_failed"] == 0,
                "production Gate-1 counters no longer certify 16,000 equalities")
    actual_group = _actual_group_record(gate, action, residual)
    point_data, gadget_orbits, gadget_assignment = _point_orbit_data(
        action, masks, residual, actual_group
    )

    relation_certificate = higher_relation_certificate()
    require(relation_certificate.fixture_sha256 == PERSISTED_MOVES_SHA256,
            "atom fixture is not the primary certified fixture")
    atom_supports = relation_certificate.atom_supports
    require(len(atom_supports) == MOVE_ATOM_COUNT,
            "primary atom fixture no longer has 34,500 atoms")
    atom_permutations, atom_action_records = _induced_atom_actions(
        action, residual, atom_supports
    )
    atom_data, atom_orbits, atom_assignment = _atom_orbit_data(
        atom_supports, atom_permutations, atom_action_records,
        gadget_orbits, gadget_assignment, actual_group,
    )
    fixed_data = _fixed_space_data(
        action, residual, masks, atom_supports, atom_permutations,
        gadget_orbits, atom_orbits, actual_group,
    )
    toggle_data = _toggle_data(
        action, residual, atom_supports, atom_permutations,
        atom_orbits, atom_assignment, actual_group,
    )
    tangent_data = _gf2_tangent_data()
    report: dict[str, object] = {
        "schema_version": REPORT_SCHEMA_VERSION,
        "deliverable_id": "P5A-SYMMETRY",
        "phase": 1,
        "implementation_state": "implemented_pending_independent_review",
        "review_state": "pending",
        "scope_statement": SCOPE_STATEMENT,
        "coefficient_field": "GF(2)",
        "characteristic": 2,
        "gate_1_epsilon_equivariance": gate,
        "actual_acting_group": actual_group,
        "point_orbits": point_data,
        "move_atom_orbits": atom_data,
        "fixed_spaces": fixed_data,
        "toggle_explanation_targets": toggle_data,
        "gf2_brent_tangent_recomputation": tangent_data,
        "primary_certificates": {
            "atom_fixture": "u2_syzygies_w4.json",
            "atom_fixture_sha256": PERSISTED_MOVES_SHA256,
            "higher_relation_payload_sha256": (
                relation_certificate.compact_payload_sha256
            ),
            "higher_relation_scope": relation_certificate.scope,
        },
        "research_boundaries": {
            "RR-P5-MODULE-LIFTS": "OPEN",
            "RR-P0-DEFORMATION-TO-MODULI": "OPEN",
            "RR-P5-TANGENT-STABILIZER-DECOMPOSITION": "OPEN until Phase 6",
            "rational_or_integral_module_lift_claimed": False,
            "full_tensor_stabilizer_claimed": False,
            "Brauer_character_claimed": False,
            "exact_word_distance_claimed": False,
        },
        "report_input_policy": {
            "maximum_bytes": MAX_REPORT_BYTES,
            "maximum_integer_digits": MAX_JSON_INTEGER_DIGITS,
            "regular_non_symlink_file_required": True,
            "bounded_binary_read": True,
            "utf8_required": True,
            "duplicate_object_keys_rejected": True,
            "floating_and_nonfinite_numbers_rejected": True,
            "recursive_exact_types_and_keys_required": True,
        },
        "commands": [
            "python symmetry_decomposition.py --verify-report evidence/p5-phase-1-symmetry.json",
            "python -O symmetry_decomposition.py --verify-report evidence/p5-phase-1-symmetry.json",
            "python p5_phase1_checks.py",
            "python -O p5_phase1_checks.py",
        ],
    }
    _scan_claim_language(report)
    return report


def build_report() -> dict[str, object]:
    """Recompute the production Phase-1 report from primary certified data."""

    action, masks, goal = _build_u2_isotropy()
    return build_report_for_declared_action(
        action, masks, goal, require_production_fixture=True
    )


def verify_report(report: object) -> dict[str, object]:
    """Recompute every value and reject any report/certificate mutation."""

    expected = build_report()
    verify_report_against_expected(report, expected)
    return expected


def verify_report_against_expected(report: object, expected: object) -> None:
    """Validate against one already recomputed exact report.

    Acceptance checks use this after one full recomputation so both required
    mutation fixtures exercise the same verifier without repeating the costly
    34,500-atom construction in the same process.
    """

    require(type(report) is dict, "Phase-1 report root must be a strict object")
    require(type(expected) is dict,
            "exact Phase-1 comparison report must be a strict object")
    _scan_claim_language(report)
    _strict_report_match(report, expected)


def _strict_report_match(actual: object, expected: object, path: str = "$") -> None:
    """Recursive schema/value match with exact Python types.

    Normal equality is unsafe for certificates because ``True == 1`` and
    ``1.0 == 1``.  The recomputed report is the closed recursive schema: every
    object key, list length, leaf type, and leaf value must match exactly.
    """

    require(type(actual) is type(expected),
            f"report type mismatch at {path}: "
            f"{type(actual).__name__} != {type(expected).__name__}")
    if type(expected) is dict:
        actual_dict = actual
        expected_dict = expected
        require(set(actual_dict) == set(expected_dict),  # type: ignore[arg-type]
                f"report object keys differ at {path}")
        for key in expected_dict:  # type: ignore[union-attr]
            _strict_report_match(
                actual_dict[key], expected_dict[key],  # type: ignore[index]
                f"{path}.{key}",
            )
        return
    if type(expected) is list:
        actual_list = actual
        expected_list = expected
        require(len(actual_list) == len(expected_list),  # type: ignore[arg-type]
                f"report list length differs at {path}")
        for index, (actual_item, expected_item) in enumerate(
            zip(actual_list, expected_list)  # type: ignore[arg-type]
        ):
            _strict_report_match(actual_item, expected_item, f"{path}[{index}]")
        return
    require(actual == expected, f"report value differs at {path}")


def _duplicate_rejecting_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    output: dict[str, object] = {}
    for key, value in pairs:
        if key in output:
            raise SymmetryVerificationError(
                f"duplicate JSON object key in Phase-1 report: {key!r}"
            )
        output[key] = value
    return output


def _reject_json_float(token: str) -> object:
    raise SymmetryVerificationError(
        f"floating JSON number is forbidden in Phase-1 report: {token!r}"
    )


def _reject_json_constant(token: str) -> object:
    raise SymmetryVerificationError(
        f"nonfinite JSON number is forbidden in Phase-1 report: {token!r}"
    )


def _parse_bounded_json_int(token: str) -> int:
    digits = token[1:] if token.startswith("-") else token
    if len(digits) > MAX_JSON_INTEGER_DIGITS:
        raise SymmetryVerificationError(
            "integer token exceeds the Phase-1 report digit cap"
        )
    try:
        return int(token)
    except ValueError as exc:
        raise SymmetryVerificationError(
            f"malformed integer token in Phase-1 report: {token!r}"
        ) from exc


def _bounded_regular_bytes(path: Path) -> bytes:
    require(isinstance(path, Path), "Phase-1 report path must be a Path")
    try:
        metadata = path.lstat()
    except OSError as exc:
        raise SymmetryVerificationError(
            f"could not inspect Phase-1 report {path}"
        ) from exc
    require(stat.S_ISREG(metadata.st_mode),
            "Phase-1 report must be a regular non-symlink file")
    require(metadata.st_size <= MAX_REPORT_BYTES,
            f"Phase-1 report exceeds the {MAX_REPORT_BYTES}-byte input cap")

    flags = os.O_RDONLY
    flags |= getattr(os, "O_CLOEXEC", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise SymmetryVerificationError(
            f"could not open Phase-1 report {path}"
        ) from exc
    try:
        opened_metadata = os.fstat(descriptor)
        require(stat.S_ISREG(opened_metadata.st_mode),
                "opened Phase-1 report is not a regular file")
        require(opened_metadata.st_size <= MAX_REPORT_BYTES,
                f"Phase-1 report exceeds the {MAX_REPORT_BYTES}-byte input cap")
        chunks: list[bytes] = []
        bytes_read = 0
        while bytes_read <= MAX_REPORT_BYTES:
            chunk = os.read(
                descriptor,
                min(65_536, MAX_REPORT_BYTES + 1 - bytes_read),
            )
            if not chunk:
                break
            chunks.append(chunk)
            bytes_read += len(chunk)
        require(bytes_read <= MAX_REPORT_BYTES,
                f"Phase-1 report exceeds the {MAX_REPORT_BYTES}-byte input cap")
        return b"".join(chunks)
    except OSError as exc:
        raise SymmetryVerificationError(
            f"could not read Phase-1 report {path}"
        ) from exc
    finally:
        os.close(descriptor)


def load_report(path: Path = DEFAULT_REPORT) -> dict[str, object]:
    try:
        payload = _bounded_regular_bytes(path)
        text = payload.decode("utf-8", errors="strict")
        data = json.loads(
            text,
            object_pairs_hook=_duplicate_rejecting_object,
            parse_int=_parse_bounded_json_int,
            parse_float=_reject_json_float,
            parse_constant=_reject_json_constant,
        )
    except SymmetryVerificationError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
        raise SymmetryVerificationError(
            f"could not decode Phase-1 report {path} as strict UTF-8 JSON"
        ) from exc
    require(type(data) is dict, "Phase-1 report root must be an object")
    return data


def write_report(path: Path = DEFAULT_REPORT) -> dict[str, object]:
    report = build_report()
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8")
    require(len(encoded) <= MAX_REPORT_BYTES,
            "generated Phase-1 report exceeds its own input byte cap")
    path.write_bytes(encoded)
    return report


def orbit_assignment_mutation(report: dict[str, object]) -> dict[str, object]:
    fixture = deepcopy(report)
    assignments = fixture["point_orbits"]["full_gadget_domain"]["orbit_assignment"]
    require(isinstance(assignments, list) and len(assignments) == GADGET_MODULE_DIMENSION,
            "orbit-assignment fixture target is malformed")
    assignments[0] = (assignments[0] + 1) % int(
        fixture["point_orbits"]["full_gadget_domain"]["orbit_count"]
    )
    return fixture


def fixed_space_mutation(report: dict[str, object]) -> dict[str, object]:
    fixture = deepcopy(report)
    claims = fixture["fixed_spaces"]["per_element"]
    require(isinstance(claims, list) and claims,
            "fixed-space fixture target is malformed")
    claims[0]["relator_kernel"]["g_plus_identity_nullity"] += 1
    return fixture


def _summary(report: dict[str, object]) -> str:
    group = report["actual_acting_group"]
    points = report["point_orbits"]
    atoms = report["move_atom_orbits"]
    tangent = report["gf2_brent_tangent_recomputation"]
    return (
        f"P5A Phase 1 computational certificate: PASS; "
        f"actual group order={group['order']}; "
        f"gadget/goal orbits={points['full_gadget_domain']['orbit_count']}/"
        f"{points['goal_covering_domain']['orbit_count']}; atom orbits="
        f"{atoms['orbit_count']}; GF(2) Jacobian rank/nullity="
        f"{tangent['jacobian_rank']}/{tangent['jacobian_nullity']}; orbit tangent="
        f"{tangent['declared_action_orbit_tangent_rank']}"
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write-report", nargs="?", const=str(DEFAULT_REPORT))
    group.add_argument("--verify-report", nargs="?", const=str(DEFAULT_REPORT))
    args = parser.parse_args(argv)
    if args.write_report is not None:
        report = write_report(Path(args.write_report))
    elif args.verify_report is not None:
        report = load_report(Path(args.verify_report))
        verify_report(report)
    else:
        report = build_report()
    print(SCOPE_STATEMENT)
    print(_summary(report))


if __name__ == "__main__":
    main()

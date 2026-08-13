#!/usr/bin/env python3
"""Independent Environment-A controls for Plan 17.

This checker deliberately reconstructs the algebra and finite populations
from literal compiler objects.  It does not import coordinator reports or
their acceptance booleans.  SymPy is used for independent exact relation
ranks; the already provisioned neighboring checkout is only snapshotted.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import combinations, product

try:  # optional in the ordinary project interpreter
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover
    nx = None
    sp = None

from plan17_environment import (
    compare_environment_snapshots, environment_snapshot,
)
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan14_blocks import coordinate_block26_control
from u3_plan14_molecules import open_seed_molecules, singleton_index_by_goal
from u3_symmetry import U3Symmetry, goal_cells, symmetry_group


class Plan17ApolyCheckError(RuntimeError):
    """An independent Plan-17 reconstruction disagreed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan17ApolyCheckError(message)


def _require_apoly() -> None:
    _require(sp is not None and nx is not None,
             "run this checker in the existing read-only apoly environment")


def _sparse_vector(entries: tuple[tuple[int, int], ...]) -> object:
    _require_apoly()
    values = [sp.Integer(0)] * 729
    for cell, coefficient in entries:
        values[cell] += sp.Integer(coefficient)
    return sp.Matrix(values)


def _acted_factor_signature(
    column: int, term: object, element: U3Symmetry,
) -> tuple[int, tuple[tuple[object, ...], ...]]:
    """Act directly on one factor triple without Plan-17 orbit helpers."""

    factors: list[list[object]] = [[0] * 9 for _ in range(3)]
    for source_factor, vector in enumerate(term.factors):
        for source_entry, coefficient in enumerate(vector):
            if coefficient == 0:
                continue
            target_factor, (row, column_entry) = element.map_factor_entry(
                source_factor, divmod(source_entry, 3),
            )
            target_entry = 3 * row + column_entry
            _require(factors[target_factor][target_entry] == 0,
                     "independent symmetry merged two factor entries")
            factors[target_factor][target_entry] = coefficient
    return element.column_image(column), tuple(tuple(row) for row in factors)


@lru_cache(maxsize=1)
def _independent_root_stabilizer() -> tuple[U3Symmetry, ...]:
    """Filter all 1,296 target symmetries against literal R26 factors."""

    control = coordinate_block26_control()
    source = tuple(sorted(
        (column, term.factors)
        for column, term in zip(control.indices, control.decomposition.terms)
    ))
    output = tuple(
        element for element in symmetry_group()
        if tuple(sorted(
            _acted_factor_signature(column, term, element)
            for column, term in zip(
                control.indices, control.decomposition.terms
            )
        )) == source
    )
    identity = U3Symmetry.identity()
    active = set(output)
    _require(len(output) == len(active) and identity in active
             and all(element.inverse() in active for element in output)
             and all(left.then(right) in active
                     for left in output for right in output),
             "independently filtered root symmetries are not a subgroup")
    return output


def replay_independent_report() -> dict[str, object]:
    """Rebuild all seed-factorization identities with SymPy coordinates."""

    _require_apoly()
    from u3_plan17_replay import compile_replay_atlas

    atlas = compile_replay_atlas()
    _require(len(atlas.entries) == len(atlas.patches)
             == len(atlas.factorizations) == len(atlas.diamonds) == 5
             and len(atlas.flips) == 2,
             "replay atlas finite populations changed")
    ranks = []
    minimal_circuit_count = 0
    equation_checks = 0
    for relation in atlas.factorizations:
        source = tuple(row.entries for row in relation.refinement_terms)
        target = relation.seed_term.entries
        matrix = sp.Matrix.hstack(
            *(_sparse_vector(entries) for entries in (*source, target))
        )
        coefficient = sp.Matrix([1, 1, 1, 1, -1])
        _require(matrix * coefficient == sp.zeros(729, 1),
                 "independent F4-seed identity failed")
        ranks.append(int(matrix.rank()))
        _require(int(matrix.rank()) == 4
                 and all(int(matrix[:, keep].rank()) == 4
                         for omitted in range(5)
                         for keep in ([index for index in range(5)
                                       if index != omitted],)),
                 "independent F4-seed circuit test failed")
        minimal_circuit_count += 1
        equation_checks += 729
    flip_ranks = []
    minimal_flip_circuit_count = 0
    for flip in atlas.flips:
        columns = tuple(row.entries for row in (
            *flip.left_terms, *flip.right_terms,
        ))
        matrix = sp.Matrix.hstack(
            *(_sparse_vector(entries) for entries in columns)
        )
        coefficient = sp.Matrix([1, 1, -1, -1])
        rank = int(matrix.rank())
        _require(matrix * coefficient == sp.zeros(729, 1),
                 "independent factorization flip failed")
        _require(rank == 3
                 and all(int(matrix[:, keep].rank()) == 3
                         for omitted in range(4)
                         for keep in ([index for index in range(4)
                                       if index != omitted],)),
                 "independent factorization flip circuit test failed")
        flip_ranks.append(rank)
        minimal_flip_circuit_count += 1
        equation_checks += 729
    payload = {
        "kind": "plan17_apoly_replay_control",
        "entry_count": len(atlas.entries),
        "factorization_count": len(atlas.factorizations),
        "flip_count": len(atlas.flips),
        "factorization_rank_histogram": dict(sorted(Counter(ranks).items())),
        "flip_rank_histogram": dict(sorted(Counter(flip_ranks).items())),
        "minimal_factorization_circuit_count": minimal_circuit_count,
        "minimal_flip_circuit_count": minimal_flip_circuit_count,
        "coefficient_equations_checked": equation_checks,
        "atlas_sha256": atlas.atlas_sha256,
        "producer_report_dictionary_imported": False,
        "status": "passed",
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def _add_sparse_independent(
    *values: tuple[tuple[int, int], ...],
) -> tuple[tuple[int, int], ...]:
    total: Counter[int] = Counter()
    for value in values:
        total.update(dict(value))
    return tuple(sorted((cell, coefficient)
                        for cell, coefficient in total.items()
                        if coefficient))


def _negate_sparse_independent(
    value: tuple[tuple[int, int], ...],
) -> tuple[tuple[int, int], ...]:
    return tuple((cell, -coefficient) for cell, coefficient in value)


def _canonical_signed_factor_signature(
    column: int, factors: tuple[tuple[int, ...], ...],
    signed_entries: tuple[tuple[int, int], ...],
) -> tuple[object, ...]:
    """Normalize factor gauge without a Plan-17 completion helper."""

    leading = tuple(next(value for value in factor if value)
                    for factor in factors)
    _require(all(value in (-1, 1) for value in leading),
             "independent term has a non-unit leading factor")
    canonical = tuple(tuple(sign * value for value in factor)
                      for sign, factor in zip(leading, factors))
    presentation_sign = leading[0] * leading[1] * leading[2]
    return presentation_sign, column, canonical, signed_entries


def _literal_term_signature(term: object) -> tuple[object, ...]:
    return _canonical_signed_factor_signature(
        int(term.column), tuple(tuple(row) for row in term.factors),
        tuple(term.entries),
    )


def _acted_term_signature(
    term: object, element: U3Symmetry,
) -> tuple[object, ...]:
    column, factors = _acted_factor_signature(term.column, term, element)
    action = element.cell_permutation()
    entries = tuple(sorted((action[cell], coefficient)
                           for cell, coefficient in term.entries))
    return _canonical_signed_factor_signature(column, factors, entries)


def _signature_term_key(value: tuple[object, ...]) -> tuple[object, ...]:
    return value[1], value[3]


@lru_cache(maxsize=1)
def _support_column_index() -> dict[tuple[int, int, int], int]:
    return {row.factor_support_masks: row.index for row in compile_columns()}


def _independent_cap_two_residual(
    entries: tuple[tuple[int, int], ...],
) -> tuple[object, ...] | None:
    """Recognize an exact unit rank-one residual from its sparse tensor."""

    if not entries or any(coefficient not in (-1, 1)
                          for _, coefficient in entries):
        return None
    cells = {(cell // 81, (cell // 9) % 9, cell % 9): coefficient
             for cell, coefficient in entries}
    supports = tuple(tuple(sorted({key[axis] for key in cells}))
                     for axis in range(3))
    support_box_size = len(supports[0]) * len(supports[1]) \
        * len(supports[2])
    if (not all(1 <= len(row) <= 2 for row in supports)
            or len(cells) != support_box_size):
        return None
    a_support, b_support, c_support = supports
    a0, b0, c0 = a_support[0], b_support[0], c_support[0]
    base = cells.get((a0, b0, c0))
    if base not in (-1, 1):
        return None
    a_sign = {a: cells.get((a, b0, c0), 0) for a in a_support}
    b_sign = {b: cells.get((a0, b, c0), 0) * base for b in b_support}
    c_sign = {c: cells.get((a0, b0, c), 0) * base for c in c_support}
    if any(value not in (-1, 1) for value in (
        *a_sign.values(), *b_sign.values(), *c_sign.values(),
    )):
        return None
    if any(cells.get((a, b, c))
           != a_sign[a] * b_sign[b] * c_sign[c]
           for a, b, c in product(a_support, b_support, c_support)):
        return None
    factors = []
    for support, signs in (
        (a_support, a_sign), (b_support, b_sign), (c_support, c_sign),
    ):
        factor = [0] * 9
        for index in support:
            factor[index] = signs[index]
        factors.append(tuple(factor))
    masks = tuple(sum(1 << index for index in support)
                  for support in supports)
    column = _support_column_index().get(masks)
    if column is None:
        return None
    return _canonical_signed_factor_signature(
        column, tuple(factors), entries,
    )


def third_arm_independent_report() -> dict[str, object]:
    """Independently enumerate the declared typed residual shell."""

    _require_apoly()
    from collections import defaultdict
    from u3_plan17_replay import compile_replay_atlas

    atlas = compile_replay_atlas()
    by_seed = defaultdict(list)
    for row in atlas.factorizations:
        by_seed[row.seed_term.term_key].append(row)
    result_rows = []
    for _, target_rows in sorted(by_seed.items()):
        target_rows = tuple(sorted(
            target_rows, key=lambda row: row.factorization_id,
        ))
        target_seed = target_rows[0].seed_term
        target_seed_signature = _literal_term_signature(target_seed)
        target_ports = tuple(sorted(
            _literal_term_signature(term)
            for term in target_rows[0].source_singletons
        ))
        target_goal = target_rows[0].goal_pair
        transported_arms: dict[
            tuple[tuple[object, ...], ...], tuple[tuple[object, ...], ...]
        ] = {}
        shell: dict[tuple[object, ...], tuple[object, ...]] = {}
        typed_bijections = 0
        portable_sources = set()
        for source in sorted(
            atlas.factorizations, key=lambda row: row.factorization_id,
        ):
            context = (source.seed_term,) + source.source_singletons \
                + source.refinement_terms
            for element in symmetry_group():
                images = tuple(_acted_term_signature(term, element)
                               for term in context)
                if images[0] != target_seed_signature:
                    continue
                if tuple(sorted(images[1:3])) != target_ports:
                    continue
                action = element.cell_permutation()
                if tuple(sorted((action[source.goal_pair[0]],
                                 action[source.goal_pair[1]]))) != target_goal:
                    continue
                if any(term.spatial_class
                       != spatial_class(compile_columns()[int(image[1])])
                       for term, image in zip(context, images)):
                    continue
                arm = tuple(sorted(images[3:], key=_signature_term_key))
                _require(_add_sparse_independent(
                    *(value[3] for value in arm)
                ) == target_seed.entries,
                    "independent typed transport lost the seed identity")
                arm_key = tuple(_signature_term_key(value) for value in arm)
                transported_arms[arm_key] = arm
                for value in arm:
                    key = _signature_term_key(value)
                    old = shell.setdefault(key, value)
                    _require(old == value,
                             "typed shell has two factors for one exact term")
                typed_bijections += 1
                portable_sources.add(source.factorization_id)
        for row in target_rows:
            arm = tuple(sorted(
                (_literal_term_signature(term)
                 for term in row.refinement_terms),
                key=_signature_term_key,
            ))
            arm_key = tuple(_signature_term_key(value) for value in arm)
            transported_arms[arm_key] = arm
            for value in arm:
                shell.setdefault(_signature_term_key(value), value)

        candidates = tuple(sorted(shell.values(), key=_signature_term_key))
        _require(len(candidates) == 12,
                 "independent typed candidate shell is not twelve terms")
        arms = dict(transported_arms)
        checked = 0
        residual_hits = 0
        for triple in combinations(candidates, 3):
            if len({int(value[1]) for value in triple}) < 3:
                continue
            checked += 1
            residual = _add_sparse_independent(
                target_seed.entries,
                *(_negate_sparse_independent(value[3]) for value in triple),
            )
            fourth = _independent_cap_two_residual(residual)
            if fourth is None or int(fourth[1]) in {
                int(value[1]) for value in triple
            }:
                continue
            residual_hits += 1
            arm = tuple(sorted((*triple, fourth), key=_signature_term_key))
            if _add_sparse_independent(*(value[3] for value in arm)) \
                    == target_seed.entries:
                arms[tuple(_signature_term_key(value)
                           for value in arm)] = arm
        known = {
            tuple(sorted((term.term_key for term in row.refinement_terms)))
            for row in target_rows
        }
        novel = set(arms) - known
        _require(checked == 220 and len(arms) == 4,
                 "independent typed completion population changed")
        for arm in arms.values():
            _require(sum((_sparse_vector(value[3]) for value in arm),
                         sp.zeros(729, 1))
                     == _sparse_vector(target_seed.entries),
                     "independent third-arm identity failed")
        result_rows.append({
            "seed_column": target_seed.column,
            "candidate_term_count": len(candidates),
            "checked_triple_count": checked,
            "arm_count": len(arms),
            "novel_arm_count": len(novel),
            "typed_bijection_count": typed_bijections,
            "residual_rank_one_hit_count": residual_hits,
            "portable_source_factorization_count": len(portable_sources),
        })
    novel_by_seed = {row["seed_column"]: row["novel_arm_count"]
                     for row in result_rows}
    _require(novel_by_seed == {19_419: 2, 23_381: 3, 53_344: 2}
             and all(row["typed_bijection_count"] == 10
                     and row["residual_rank_one_hit_count"] == 16
                     and row["portable_source_factorization_count"] == 5
                     for row in result_rows),
             "independent typed third-arm shell changed")
    payload = {
        "kind": "plan17_apoly_third_arm_control",
        "seed_count": len(result_rows),
        "arm_count": sum(row["arm_count"] for row in result_rows),
        "novel_arm_count": sum(row["novel_arm_count"]
                               for row in result_rows),
        "candidate_term_count_per_seed": [
            row["candidate_term_count"] for row in result_rows
        ],
        "checked_triple_count_per_seed": [
            row["checked_triple_count"] for row in result_rows
        ],
        "producer_completion_function_imported": False,
        "complete_declared_typed_shell": True,
        "status": "passed",
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def orbit_independent_report() -> dict[str, object]:
    """Re-enumerate the root stabilizer directly from the ambient action."""

    group = _independent_root_stabilizer()
    root = coordinate_block26_control()
    root_set = set(root.indices)
    _require(len(group) == 6 and all(
        {element.column_image(column) for column in root_set} == root_set
        for element in group
    ), "independent root stabilizer does not preserve the 26-term word")
    fixed = [sum(element.column_image(column) == column
                 for column in root.indices) for element in group]
    burnside = sum(fixed) // len(group)
    # Direct orbits are rebuilt without consulting the producer report.
    unseen = set(root.indices)
    orbit_sizes = []
    while unseen:
        leader = min(unseen)
        orbit = {
            element.column_image(leader) for element in group
        }
        _require(orbit <= set(root.indices),
                 "independent root orbit left the literal word")
        orbit_sizes.append(len(orbit))
        unseen -= orbit
    _require(burnside == len(orbit_sizes) == 6,
             "independent direct/Burnside root count disagrees")
    payload = {
        "kind": "plan17_apoly_orbit_control",
        "root_stabilizer_order": len(group),
        "burnside_fixed_counts": sorted(fixed),
        "root_column_orbits": burnside,
        "root_column_orbit_size_histogram": dict(sorted(Counter(
            orbit_sizes
        ).items())),
        "ambient_target_group_order": len(symmetry_group()),
        "producer_orbit_functions_imported": False,
        "status": "passed",
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def composition_independent_report() -> dict[str, object]:
    """Independently enumerate both triple lanes and literal boundaries."""

    molecules = {row.seed_index: row for row in open_seed_molecules()}
    group = _independent_root_stabilizer()
    observed = {
        element.column_image(seed)
        for seed in (19_419, 53_344, 23_381) for element in group
    }
    low = {
        row.seed_index for row in molecules.values()
        if row.edge_distance == 1 and row.curvature == 1
    }

    def disjoint(values: tuple[int, ...]) -> bool:
        goals = [goal for seed in values
                 for goal in molecules[seed].goal_pair]
        return len(goals) == len(set(goals)) == 2 * len(values)

    first = tuple(triple for triple in combinations(sorted(observed), 3)
                  if disjoint(triple))
    second = tuple(sorted({
        tuple(sorted((high, *pair)))
        for high in observed for pair in combinations(sorted(low), 2)
        if disjoint((high, *pair))
    }))
    _require((len(first), len(second)) == (396, 10_134),
             "independent raw three-seed populations changed")
    singleton_map = singleton_index_by_goal()
    root = set(coordinate_block26_control().indices)
    anchor = set(fixed_anchor().indices)
    records = compile_columns()
    targets = set(goal_cells())
    boundary_sizes = Counter()
    open_count = 0
    private_obstructed_count = 0
    for lane, triples in (("observed", first), ("mixed", second)):
        for seeds in triples:
            boundary = Counter()
            for seed in seeds:
                for cell, coefficient in molecules[seed].boundary_entries:
                    boundary[cell] += coefficient
                    if not boundary[cell]:
                        del boundary[cell]
            removed = {
                singleton_map[goal] for seed in seeds
                for goal in molecules[seed].goal_pair
            }
            support = (root - removed) | set(seeds)
            _require(len(support) == 23 and anchor <= support,
                     "independent three-seed core is not typed weight 23")
            private = []
            for cell, coefficient in sorted(boundary.items()):
                owners = tuple(sorted(
                    index for index in support
                    if cell in records[index].box_cells
                ))
                if (coefficient == 1 and cell not in targets
                        and len(owners) == 1 and owners[0] in seeds):
                    private.append((cell, coefficient, owners[0]))
            _require(len(private) == len(boundary),
                     "independent private support-cell obstruction failed")
            private_obstructed_count += 1
            boundary_sizes[(lane, len(boundary))] += 1
            open_count += bool(boundary)
    _require(open_count == 10_530
             and private_obstructed_count == 10_530
             and boundary_sizes == Counter({
                 ("observed", 18): 396,
                 ("mixed", 10): 10_134,
             }), "independent three-seed boundary census changed")
    payload = {
        "kind": "plan17_apoly_composition_control",
        "observed_seed_count": len(observed),
        "low_seed_count": len(low),
        "observed_triple_count": len(first),
        "mixed_triple_count": len(second),
        "open_core_count": open_count,
        "private_support_word_exclusion_count": private_obstructed_count,
        "all_boundary_cells_target_zero_private_seed_owned": True,
        "boundary_size_histogram": {
            f"{lane}:{size}": count
            for (lane, size), count in sorted(boundary_sizes.items())
        },
        "status": "passed",
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=1)
def apoly_report() -> dict[str, object]:
    """Run independent controls between read-only environment snapshots."""

    _require_apoly()
    before = environment_snapshot()
    replay = replay_independent_report()
    third_arm = third_arm_independent_report()
    orbit = orbit_independent_report()
    composition = composition_independent_report()
    after = environment_snapshot()
    comparison = compare_environment_snapshots(before, after)
    _require(comparison["apoly_environment_unchanged"],
             "shared apoly package inventory changed during Plan 17 check")
    payload = {
        "kind": "plan17_apoly_independent_report",
        "status": "passed",
        "environment": "apoly_read_only",
        "replay": replay,
        "third_arm": third_arm,
        "orbit": orbit,
        "composition": composition,
        "environment_before": before,
        "environment_after": after,
        "environment_comparison": comparison,
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "producer_report_dictionaries_imported": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


if __name__ == "__main__":
    import json
    print(json.dumps(apoly_report(), indent=2, sort_keys=True))


__all__ = [
    "Plan17ApolyCheckError", "apoly_report",
    "composition_independent_report", "nx", "orbit_independent_report",
    "replay_independent_report", "sp", "third_arm_independent_report",
]

#!/usr/bin/env python3
"""Import-safe 16-element cube-induced subgroup for the U2 gadget universe.

The older construction lives inside scripts with import-time reports.  This
module exposes the same action without output or census work at import time.
It acts both on the 1,000 gadget columns and on the 64 tensor coordinates.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from functools import lru_cache

from gadget_universe import build_universe, pop


class IsotropyVerificationError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise IsotropyVerificationError(message)


V = {
    "A11": (0, 0, 1), "B11": (1, 0, 1),
    "A21": (1, 1, 1), "B12": (0, 1, 1),
    "A12": (0, 0, 0), "B21": (1, 0, 0),
    "A22": (1, 1, 0), "B22": (0, 1, 0),
}
NAME_OF = {point: name for name, point in V.items()}
TYPE_A = frozenset(name for name in V if name.startswith("A"))


def _indices(name: str) -> tuple[int, int]:
    return int(name[1]), int(name[2])


def _c_entry(a_name: str, b_name: str) -> str:
    a_name, b_name = sorted((a_name, b_name), key=lambda name: name[0])
    (i, _), (_, k) = _indices(a_name), _indices(b_name)
    return f"C{i}{k}"


def _named_gadget(gadget) -> tuple[frozenset[str], frozenset[str], frozenset[str]]:
    def side(form, letter):
        return frozenset(f"{letter}{i + 1}{j + 1}" for i, j in form)
    fa, fb, fc = gadget
    return side(fa, "A"), side(fb, "B"), side(fc, "C")


def _cube_maps():
    for coordinate_permutation in itertools.permutations(range(3)):
        for flips in itertools.product((0, 1), repeat=3):
            yield {
                name: NAME_OF[tuple(point[coordinate_permutation[i]] ^ flips[i]
                                    for i in range(3))]
                for name, point in V.items()
            }


def permute_bits(word: int, permutation: tuple[int, ...]) -> int:
    """Apply a point permutation (source index -> destination index)."""
    result = 0
    value = word
    while value:
        bit = value & -value
        source = bit.bit_length() - 1
        result |= 1 << permutation[source]
        value ^= bit
    return result


@dataclass(frozen=True)
class U2Isotropy:
    gadget_permutations: tuple[tuple[int, ...], ...]
    tensor_permutations: tuple[tuple[int, ...], ...]
    goal_covering_indices: tuple[int, ...]

    @property
    def order(self) -> int:
        return len(self.gadget_permutations)


def _build_u2_isotropy() -> tuple[U2Isotropy, list[int], int]:
    gadgets, masks, goal, _, *_ = build_universe(2, cap=2)
    named = [_named_gadget(gadget) for gadget in gadgets]
    named_to_index = {gadget: i for i, gadget in enumerate(named)}
    naive_named = [
        (frozenset({f"A{i + 1}{j + 1}"}),
         frozenset({f"B{j + 1}{k + 1}"}),
         frozenset({f"C{i + 1}{k + 1}"}))
        for i in range(2) for j in range(2) for k in range(2)
    ]

    gadget_permutations = []
    tensor_permutations = []
    for name_map in _cube_maps():
        image_a = frozenset(name_map[name] for name in TYPE_A)
        if image_a not in (TYPE_A, frozenset(V) - TYPE_A):
            continue
        swap = image_a != TYPE_A
        c_map: dict[str, str] = {}
        consistent = True
        for fa, fb, fc in naive_named:
            a_name, b_name, c_name = next(iter(fa)), next(iter(fb)), next(iter(fc))
            c_image = (_c_entry(name_map[b_name], name_map[a_name]) if swap
                       else _c_entry(name_map[a_name], name_map[b_name]))
            if c_name in c_map and c_map[c_name] != c_image:
                consistent = False
                break
            c_map[c_name] = c_image
        if not consistent:
            continue

        def transform(gadget):
            fa, fb, fc = gadget
            source_a, source_b = (fb, fa) if swap else (fa, fb)
            return (
                frozenset(name_map[name] for name in source_a),
                frozenset(name_map[name] for name in source_b),
                frozenset(c_map[name] for name in fc),
            )

        if {transform(gadget) for gadget in naive_named} != set(naive_named):
            continue
        gadget_permutation = tuple(named_to_index[transform(gadget)] for gadget in named)

        tensor_permutation = [-1] * 64
        for source, gadget in enumerate(gadgets):
            if not all(len(form) == 1 for form in gadget):
                continue
            source_mask = masks[source]
            destination_mask = masks[gadget_permutation[source]]
            require(pop(source_mask) == pop(destination_mask) == 1,
                    "singleton gadget did not map to a tensor coordinate")
            tensor_permutation[source_mask.bit_length() - 1] = (
                destination_mask.bit_length() - 1)
        require(all(destination >= 0 for destination in tensor_permutation),
                "tensor-coordinate action is incomplete")
        gadget_permutations.append(gadget_permutation)
        tensor_permutations.append(tuple(tensor_permutation))

    goal_covering = tuple(i for i, mask in enumerate(masks) if mask & goal)
    action = U2Isotropy(tuple(gadget_permutations), tuple(tensor_permutations),
                        goal_covering)
    return action, masks, goal


def validate_u2_isotropy(action: U2Isotropy, masks: list[int], goal: int) -> None:
    """Exact group, equivariance, and goal/domain invariance checks."""
    require(action.order == 16, f"expected group order 16, got {action.order}")
    require(len(set(action.gadget_permutations)) == action.order,
            "duplicate gadget permutations")
    require(len(set(action.tensor_permutations)) == action.order,
            "duplicate tensor permutations")
    identity_gadgets = tuple(range(len(masks)))
    identity_tensor = tuple(range(64))
    require(identity_gadgets in action.gadget_permutations, "gadget identity missing")
    require(identity_tensor in action.tensor_permutations, "tensor identity missing")

    gadget_set = set(action.gadget_permutations)
    tensor_set = set(action.tensor_permutations)
    paired_set = set(zip(action.gadget_permutations, action.tensor_permutations))
    for gadget_permutation, tensor_permutation in zip(
            action.gadget_permutations, action.tensor_permutations):
        require(len(set(gadget_permutation)) == len(masks),
                "gadget action is not bijective")
        require(len(set(tensor_permutation)) == 64,
                "tensor action is not bijective")
        require(permute_bits(goal, tensor_permutation) == goal,
                "tensor action does not preserve the goal")
        for source, mask in enumerate(masks):
            require(permute_bits(mask, tensor_permutation) == masks[gadget_permutation[source]],
                    "epsilon is not equivariant under the proposed action")

    for left_gadget, left_tensor in zip(action.gadget_permutations,
                                        action.tensor_permutations):
        for right_gadget, right_tensor in zip(action.gadget_permutations,
                                              action.tensor_permutations):
            gadget_composite = tuple(left_gadget[right_gadget[i]]
                                     for i in range(len(masks)))
            tensor_composite = tuple(left_tensor[right_tensor[i]] for i in range(64))
            require(gadget_composite in gadget_set, "gadget permutations are not closed")
            require(tensor_composite in tensor_set, "tensor permutations are not closed")
            require((gadget_composite, tensor_composite) in paired_set,
                    "paired gadget/tensor action is not closed")

    goal_covering = set(action.goal_covering_indices)
    require(len(goal_covering) == 448, "expected 448 goal-covering columns")
    for permutation in action.gadget_permutations:
        require({permutation[i] for i in goal_covering} == goal_covering,
                "goal-covering domain is not invariant")


@lru_cache(maxsize=1)
def get_u2_isotropy() -> U2Isotropy:
    """Build and validate the action once. Importing this module does nothing."""
    action, masks, goal = _build_u2_isotropy()
    validate_u2_isotropy(action, masks, goal)
    return action


def main() -> None:
    action, masks, goal = _build_u2_isotropy()
    validate_u2_isotropy(action, masks, goal)

    # Mutation fixture: duplicate a paired action element.  This preserves the
    # tuple lengths but must fail the distinctness/group gate, including under
    # ``python -O``.
    bad_action = U2Isotropy(
        action.gadget_permutations[:-1] + (action.gadget_permutations[0],),
        action.tensor_permutations[:-1] + (action.tensor_permutations[0],),
        action.goal_covering_indices,
    )
    rejected = False
    try:
        validate_u2_isotropy(bad_action, masks, goal)
    except IsotropyVerificationError:
        rejected = True
    require(rejected, "duplicate-action mutation was not rejected")

    print("U2 cube-induced chart subgroup: PASS")
    print(f"order={action.order}, gadgets=1000, tensor_coordinates=64, "
          f"goal_covering={len(action.goal_covering_indices)}")
    print("duplicate-action mutation: REJECTED")


if __name__ == "__main__":
    main()

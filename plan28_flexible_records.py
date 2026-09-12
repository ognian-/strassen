"""Replayable records for Plan 28's bounded flexible closing production.

The bridge search may discover that its only missing literal prerequisites are
flexible occurrences.  A count saying that the flexible lift was attempted is
not enough to check that claim independently, so this module retains the exact
reference presentation, known core, demanded residual, lift payload, and
resulting operation.  Repeated identical attempts are aggregated by an exact
multiplicity rather than copied into the artifact indefinitely.

This file intentionally does not import :mod:`plan28_bridge_records`.  Keeping
the result node structurally typed avoids a records-module import cycle when a
grammar manifest embeds these rows.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
import json
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from u3_branch import stable_digest


MAX_FLEXIBLE_LEDGER_ENTRIES = 4_096

FLEXIBLE_CLOSURE_REASONS = frozenset({
    "exact_flexible_closure",
    "nonlinear_residual_incomplete",
    "outstanding_physical_cooutputs",
    "reference_not_exact_m3",
    "support_word_not_canonical",
    "known_core_outside_support",
    "known_core_contains_flexible_term",
    "known_core_repeats_column",
    "demanded_residual_contains_nonflexible_term",
    "demanded_term_outside_support",
    "flexible_lift_inapplicable",
    "nonintegral_lift_not_bridge_representable",
    "lift_does_not_realize_demanded_terms",
    "closure_is_identity",
})


class Plan28FlexibleRecordError(ValueError):
    """A flexible-closure witness or its bounded ledger is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28FlexibleRecordError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _canonical_terms(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    rows = tuple(values)
    _require(all(type(row) is TermWitness for row in rows),
             "flexible attempt lost a literal TermWitness")
    return tuple(sorted(rows, key=lambda row: (row.term_key, row.term_sha256)))


def _canonical_json(value: Mapping[str, object]) -> str:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    )


def _node_data(node: object | None) -> Mapping[str, object] | None:
    if node is None:
        return None
    method = getattr(node, "to_data", None)
    _require(callable(method), "flexible attempt result node is not serializable")
    try:
        data = method(include_terms=True)
    except TypeError:
        data = method()
    _require(isinstance(data, Mapping),
             "flexible attempt result node has no mapping payload")
    return data


@dataclass(frozen=True, slots=True)
class FlexibleClosureAttempt:
    """One independently replayable absorption attempt or non-firing.

    ``demanded_terms`` is the exact missing exterior multiset that caused the
    attempt.  ``demanded_entries`` is derived from it and serialized as a
    convenient 729-coordinate sparse vector; it is never accepted in place of
    the literal terms.  ``lift_payload_json`` is canonical JSON for the full
    :class:`u3_flexible_lift.FlexibleLiftResult` payload.
    """

    residual_complete: bool
    lift_invoked: bool
    applicable: bool
    reason: str
    detail: str
    reference_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    support_columns: tuple[int, ...]
    known_core_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    demanded_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    outstanding_physical_cooutputs: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    lift_sha256: str | None
    lift_payload_json: str | None = field(compare=False, repr=False)
    node: object | None = field(compare=False, repr=False)
    multiplicity: int = 1
    attempt_id: str = ""

    @classmethod
    def create(
        cls, *, residual_complete: bool, lift_invoked: bool,
        applicable: bool, reason: str, detail: str,
        reference_terms: Sequence[TermWitness], support_columns: Sequence[int],
        known_core_terms: Sequence[TermWitness],
        demanded_terms: Sequence[TermWitness] = (),
        outstanding_physical_cooutputs: Sequence[TermWitness] = (),
        lift_sha256: str | None = None,
        lift_payload: Mapping[str, object] | None = None,
        node: object | None = None, multiplicity: int = 1,
    ) -> "FlexibleClosureAttempt":
        values = {
            "residual_complete": residual_complete,
            "lift_invoked": lift_invoked, "applicable": applicable,
            "reason": reason, "detail": detail,
            "reference_terms": _canonical_terms(reference_terms),
            "support_columns": tuple(support_columns),
            "known_core_terms": _canonical_terms(known_core_terms),
            "demanded_terms": _canonical_terms(demanded_terms),
            "outstanding_physical_cooutputs": _canonical_terms(
                outstanding_physical_cooutputs
            ),
            "lift_sha256": lift_sha256,
            "lift_payload_json": (
                None if lift_payload is None else _canonical_json(lift_payload)
            ),
            "node": node, "multiplicity": multiplicity,
        }
        provisional = cls(**values)  # type: ignore[arg-type]
        return cls(**values, attempt_id=stable_digest(  # type: ignore[arg-type]
            provisional._payload()
        ))

    @property
    def reference_term_ids(self) -> tuple[str, ...]:
        return tuple(sorted(row.term_sha256 for row in self.reference_terms))

    @property
    def known_core_term_ids(self) -> tuple[str, ...]:
        return tuple(sorted(row.term_sha256 for row in self.known_core_terms))

    @property
    def demanded_term_ids(self) -> tuple[str, ...]:
        return tuple(sorted(row.term_sha256 for row in self.demanded_terms))

    @property
    def outstanding_cooutput_ids(self) -> tuple[str, ...]:
        return tuple(sorted(
            row.term_sha256 for row in self.outstanding_physical_cooutputs
        ))

    @property
    def demanded_entries(self) -> tuple[tuple[int, int], ...]:
        return term_sum(self.demanded_terms)

    @property
    def lift_payload(self) -> Mapping[str, object] | None:
        if self.lift_payload_json is None:
            return None
        value = json.loads(self.lift_payload_json)
        _require(isinstance(value, Mapping),
                 "flexible lift payload is not a JSON object")
        return value

    @property
    def operation_id(self) -> str | None:
        return None if self.node is None else str(getattr(
            self.node, "operation_id", "",
        ))

    def __post_init__(self) -> None:
        lift = self.lift_payload
        node_data = _node_data(self.node)
        _require(
            type(self.residual_complete) is bool
            and type(self.lift_invoked) is bool
            and type(self.applicable) is bool
            and self.reason in FLEXIBLE_CLOSURE_REASONS
            and type(self.detail) is str and bool(self.detail)
            and self.reference_terms == _canonical_terms(self.reference_terms)
            and self.known_core_terms == _canonical_terms(self.known_core_terms)
            and self.demanded_terms == _canonical_terms(self.demanded_terms)
            and self.outstanding_physical_cooutputs
            == _canonical_terms(self.outstanding_physical_cooutputs)
            and len(self.support_columns) <= 64
            and all(type(column) is int for column in self.support_columns)
            and type(self.multiplicity) is int and self.multiplicity > 0
            and self.applicable == (self.node is not None)
            and (not self.applicable
                 or self.reason == "exact_flexible_closure")
            and (not self.lift_invoked or self.residual_complete)
            and ((self.lift_sha256 is None and lift is None)
                 or (_valid_id(self.lift_sha256) and lift is not None))
            and (not self.attempt_id
                 or self.attempt_id == stable_digest(self._payload())),
            "flexible closure attempt is malformed",
        )
        if self.node is not None:
            _require(
                getattr(self.node, "role", None) == "flexible_closure"
                and _valid_id(getattr(self.node, "node_id", None))
                and _valid_id(getattr(self.node, "operation_id", None))
                and node_data is not None,
                "applicable flexible attempt has no exact closure node",
            )
        if lift is not None:
            raw = dict(lift)
            claimed = raw.pop("lift_sha256", None)
            _require(
                claimed == self.lift_sha256 == stable_digest(raw)
                and tuple(int(value) for value in lift.get("indices", ()))
                == self.support_columns
                and tuple(int(value) for value in lift.get("known_indices", ()))
                == tuple(sorted(row.column for row in self.known_core_terms))
                and int(lift.get("equations_verified", 0)) == 729
                and bool(lift.get("factor_coefficients", ())),
                "flexible lift payload does not bind its support, core, or SHA",
            )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_flexible_closure_attempt_v2",
            "residual_complete": self.residual_complete,
            "lift_invoked": self.lift_invoked,
            "applicable": self.applicable,
            "disposition": self.reason,
            "detail": self.detail,
            "reference_terms": [row.to_data() for row in self.reference_terms],
            "reference_term_ids": list(self.reference_term_ids),
            "support_columns": list(self.support_columns),
            "known_core_terms": [row.to_data() for row in self.known_core_terms],
            "known_core_term_ids": list(self.known_core_term_ids),
            "demanded_terms": [row.to_data() for row in self.demanded_terms],
            "demanded_term_ids": list(self.demanded_term_ids),
            "demanded_entries": [list(row) for row in self.demanded_entries],
            "outstanding_physical_cooutputs": [
                row.to_data() for row in self.outstanding_physical_cooutputs
            ],
            "outstanding_cooutput_ids": list(self.outstanding_cooutput_ids),
            "lift_sha256": self.lift_sha256,
            "lift_payload": self.lift_payload,
            "result_node": _node_data(self.node),
            "multiplicity": self.multiplicity,
        }

    def to_data(self, *, include_node: bool = True) -> dict[str, object]:
        data = {**self._payload(), "attempt_id": self.attempt_id}
        if not include_node:
            data["result_node"] = None
        return data

    def with_multiplicity(self, multiplicity: int) -> "FlexibleClosureAttempt":
        return type(self).create(
            residual_complete=self.residual_complete,
            lift_invoked=self.lift_invoked, applicable=self.applicable,
            reason=self.reason, detail=self.detail,
            reference_terms=self.reference_terms,
            support_columns=self.support_columns,
            known_core_terms=self.known_core_terms,
            demanded_terms=self.demanded_terms,
            outstanding_physical_cooutputs=self.outstanding_physical_cooutputs,
            lift_sha256=self.lift_sha256, lift_payload=self.lift_payload,
            node=self.node, multiplicity=multiplicity,
        )

    def aggregation_key(self) -> str:
        return self.with_multiplicity(1).attempt_id


def aggregate_flexible_closure_attempts(
    attempts: Iterable[FlexibleClosureAttempt],
) -> tuple[FlexibleClosureAttempt, ...]:
    """Aggregate identical attempt specifications and retain exact counts."""

    rows = tuple(attempts)
    _require(all(type(row) is FlexibleClosureAttempt for row in rows),
             "flexible ledger contains a foreign record")
    representatives: dict[str, FlexibleClosureAttempt] = {}
    multiplicities: Counter[str] = Counter()
    for row in rows:
        key = row.aggregation_key()
        representatives.setdefault(key, row)
        multiplicities[key] += row.multiplicity
    _require(len(representatives) <= MAX_FLEXIBLE_LEDGER_ENTRIES,
             "flexible attempt ledger exceeds its hard entry bound")
    result = tuple(sorted((
        representatives[key].with_multiplicity(multiplicities[key])
        for key in representatives
    ), key=lambda row: row.attempt_id))
    _require(sum(row.multiplicity for row in result)
             == sum(row.multiplicity for row in rows),
             "flexible attempt aggregation lost multiplicity")
    return result


def verify_flexible_closure_attempt(row: FlexibleClosureAttempt) -> bool:
    """Independently replay one ledger row, including an admitted closure.

    This verifier deliberately rebuilds the flexible lift from the literal
    known core instead of trusting ``lift_payload``.  It also rebuilds the
    exact bridge node for a successful row.  Expected non-firings are checked
    against the same ordered mathematical preconditions, so a disposition
    cannot be relabeled after recomputing its outer digest.
    """

    try:
        if (type(row) is not FlexibleClosureAttempt or not row.attempt_id
                or row.attempt_id != stable_digest(row._payload())):
            return False

        from brent import matrix_multiplication_target
        from exact_linalg import Z
        from plan14_records import flatten_tensor_entries
        from plan28_bridge_records import BridgeNode
        from tensor_scheme import MatrixFormat, RankOneTerm
        from u3_flexible_lift import (
            FLEXIBLE_PROFILES, FlexibleLiftError, flexible_lift,
        )
        from u3_plan18_cover import witness_from_rank_one

        target = flatten_tensor_entries(matrix_multiplication_target(
            MatrixFormat(3, 3, 3), Z,
        ).tensor)
        reference = row.reference_terms
        known = row.known_core_terms
        demanded = row.demanded_terms
        columns = row.support_columns

        expected_precondition: str | None = None
        if not row.residual_complete:
            expected_precondition = "nonlinear_residual_incomplete"
        elif row.outstanding_physical_cooutputs:
            expected_precondition = "outstanding_physical_cooutputs"
        elif term_sum(reference) != target:
            expected_precondition = "reference_not_exact_m3"
        elif (columns != tuple(sorted(set(columns))) or not columns
              or not all(type(column) is int and 0 <= column < 91_125
                         for column in columns)):
            expected_precondition = "support_word_not_canonical"
        elif any(term.column not in columns for term in known):
            expected_precondition = "known_core_outside_support"
        elif len({term.column for term in known}) != len(known):
            expected_precondition = "known_core_repeats_column"
        elif any(term.profile in FLEXIBLE_PROFILES for term in known):
            expected_precondition = "known_core_contains_flexible_term"
        elif any(term.profile not in FLEXIBLE_PROFILES for term in demanded):
            expected_precondition = (
                "demanded_residual_contains_nonflexible_term"
            )
        elif any(term.column not in columns for term in demanded):
            expected_precondition = "demanded_term_outside_support"
        if expected_precondition is not None:
            return (
                row.reason == expected_precondition
                and not row.lift_invoked and not row.applicable
                and row.lift_sha256 is None and row.lift_payload is None
                and row.node is None
            )

        space = MatrixFormat(3, 3, 3).tensor_space(Z)
        known_map = {
            term.column: RankOneTerm(space, term.factors) for term in known
        }
        try:
            lifted = flexible_lift(columns, known_terms=known_map)
        except FlexibleLiftError:
            return (
                row.reason == "flexible_lift_inapplicable"
                and row.lift_invoked and not row.applicable
                and row.lift_sha256 is None and row.lift_payload is None
                and row.node is None
            )

        if (row.lift_sha256 != lifted.lift_sha256
                or row.lift_payload != lifted.to_data()):
            return False
        produced_rows = []
        for column, term in zip(
            lifted.indices, lifted.decomposition.terms, strict=True,
        ):
            factors = []
            for factor in term.factors:
                if any(Fraction(value).denominator != 1 for value in factor):
                    return (
                        row.reason
                        == "nonintegral_lift_not_bridge_representable"
                        and row.lift_invoked and not row.applicable
                        and row.node is None
                    )
                factors.append(tuple(int(Fraction(value)) for value in factor))
            produced_rows.append(witness_from_rank_one(
                column, RankOneTerm(space, tuple(factors)),
            ))
        produced = _canonical_terms(produced_rows)
        if term_sum(produced) != target:
            return False
        if Counter(demanded) - Counter(produced):
            return (
                row.reason == "lift_does_not_realize_demanded_terms"
                and row.lift_invoked and not row.applicable
                and row.node is None
            )

        left, right = Counter(reference), Counter(produced)
        common = left & right
        left.subtract(common)
        right.subtract(common)
        required = _canonical_terms(left.elements())
        output = _canonical_terms(right.elements())
        if not required or not output:
            return (
                row.reason == "closure_is_identity"
                and row.lift_invoked and not row.applicable
                and row.node is None
            )
        if (row.reason != "exact_flexible_closure" or not row.lift_invoked
                or not row.applicable or row.node is None):
            return False
        operation_id = stable_digest({
            "schema": "plan28_dynamic_flexible_closure_v1",
            "reference": [term.term_sha256 for term in reference],
            "support_columns": list(columns),
            "known_core": [term.term_sha256 for term in known],
            "lift_sha256": lifted.lift_sha256,
            "required": [term.term_sha256 for term in required],
            "produced": [term.term_sha256 for term in output],
        })
        expected_node = BridgeNode.create(
            operation_id=operation_id, role="flexible_closure",
            required_terms=required, produced_terms=output,
            resource_ids=(stable_digest((
                "plan28-flexible-closure-resource", operation_id,
            )),),
            provenance_ids=(lifted.lift_sha256,),
            physical_cooutput_terms=(), interface_width=0,
            execution_ordinal=int(getattr(row.node, "execution_ordinal")),
        )
        return row.node.to_data() == expected_node.to_data()
    except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError):
        return False


def flexible_attempt_reason_counts(
    attempts: Iterable[FlexibleClosureAttempt],
) -> tuple[tuple[str, int], ...]:
    rows = tuple(attempts)
    _require(all(type(row) is FlexibleClosureAttempt for row in rows),
             "flexible reason summary contains a foreign record")
    counts: Counter[str] = Counter()
    for row in rows:
        counts[row.reason] += row.multiplicity
    return tuple(sorted(counts.items()))


__all__ = [
    "FLEXIBLE_CLOSURE_REASONS", "MAX_FLEXIBLE_LEDGER_ENTRIES",
    "FlexibleClosureAttempt", "Plan28FlexibleRecordError",
    "aggregate_flexible_closure_attempts", "flexible_attempt_reason_counts",
    "verify_flexible_closure_attempt",
]

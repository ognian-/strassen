#!/usr/bin/env python3
"""Terminal exact flexible closure for fully typed Plan-15 chart cores.

Chart parsing stops at an exact nonlinear core.  This module deliberately
accepts only a *complete support selection*: every non-flexible column must
come with its exact rank-one coefficient point, while the remaining columns
must be genuinely flexible.  It then delegates to the permanent rational
adapter and derives the final cost from the reconstructed live word.  An
untyped partial core is reported upstream and never padded here.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable

from tensor_scheme import RankOneTerm
from u3_branch import stable_digest
from u3_flexible_lift import FlexibleLiftError, flexible_lift


MAX_FLEXIBLE_CLOSURE_QUERIES = 10_000


class Plan15AbsorptionError(ValueError):
    """A typed core or claimed terminal closure is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan15AbsorptionError(message)


@dataclass(frozen=True, slots=True)
class FixedSupportClosureRequest:
    """One complete support word with an exact point on its nonlinear core."""

    candidate_id: str
    start_weight: int
    support_indices: tuple[int, ...]
    known_indices: tuple[int, ...]
    known_terms: tuple[RankOneTerm, ...]
    goal_pairs: tuple[tuple[int, int], ...]
    expected_net_deficit: int

    def __post_init__(self) -> None:
        _require(type(self.candidate_id) is str and self.candidate_id,
                 "closure candidate ID must be nonempty")
        _require(type(self.start_weight) is int and self.start_weight >= 0,
                 "closure start weight is invalid")
        _require(
            type(self.support_indices) is tuple
            and self.support_indices == tuple(sorted(set(self.support_indices)))
            and all(type(index) is int and 0 <= index < 91_125
                    for index in self.support_indices),
            "closure support word is not a canonical distinct U3 word",
        )
        _require(
            type(self.known_indices) is tuple
            and self.known_indices == tuple(sorted(set(self.known_indices)))
            and set(self.known_indices) <= set(self.support_indices)
            and len(self.known_indices) == len(self.known_terms)
            and all(type(term) is RankOneTerm for term in self.known_terms),
            "closure known-core binding is malformed",
        )
        _require(
            type(self.goal_pairs) is tuple
            and all(type(pair) is tuple and len(pair) == 2
                    and pair[0] < pair[1] for pair in self.goal_pairs)
            and len({goal for pair in self.goal_pairs for goal in pair})
            == 2 * len(self.goal_pairs),
            "closure goal pairs are not disjoint canonical pairs",
        )
        _require(
            type(self.expected_net_deficit) is int
            and self.expected_net_deficit
            == self.start_weight - len(self.support_indices),
            "claimed closure deficit disagrees with the literal live word",
        )

    @property
    def request_sha256(self) -> str:
        return stable_digest({
            "candidate_id": self.candidate_id,
            "start_weight": self.start_weight,
            "support_indices": list(self.support_indices),
            "known_indices": list(self.known_indices),
            "known_factors": [[list(factor) for factor in term.factors]
                              for term in self.known_terms],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "expected_net_deficit": self.expected_net_deficit,
        })

    @property
    def known_term_map(self) -> dict[int, RankOneTerm]:
        return dict(zip(self.known_indices, self.known_terms))


def attempt_fixed_support_closure(
    request: FixedSupportClosureRequest,
) -> dict[str, object]:
    """Reconstruct one complete support word or return a fixed-core negative."""

    _require(type(request) is FixedSupportClosureRequest,
             "flexible closure requires a typed request")
    try:
        lift = flexible_lift(
            request.support_indices, known_terms=request.known_term_map,
        )
    except FlexibleLiftError as exc:
        return {
            "kind": "plan15_fixed_support_absorption",
            "candidate_id": request.candidate_id,
            "request_sha256": request.request_sha256,
            "status": "complete_fixed_core_negative",
            "reason": str(exc),
            "start_weight": request.start_weight,
            "final_weight": len(request.support_indices),
            "net_deficit": request.expected_net_deficit,
            "rank23_presentation": False,
            "claim_scope": "this exact core point, support word, and flexible pool",
        }

    final_weight = len(lift.indices)
    net_deficit = request.start_weight - final_weight
    _require(net_deficit == request.expected_net_deficit,
             "reconstructed word changed the literal net deficit")
    rank23 = (
        request.start_weight == 26
        and net_deficit == 3
        and final_weight == 23
        and len(request.goal_pairs) == 3
    )
    return {
        "kind": "plan15_fixed_support_absorption",
        "candidate_id": request.candidate_id,
        "request_sha256": request.request_sha256,
        "status": "exact_rational_closure",
        "start_weight": request.start_weight,
        "final_weight": final_weight,
        "net_deficit": net_deficit,
        "goal_pair_count": len(request.goal_pairs),
        "rank23_presentation": rank23,
        "equations_verified": lift.equations_verified,
        "lift_sha256": lift.lift_sha256,
        "unit_coefficients": lift.unit_coefficients,
        "claim_scope": "this reconstructed exact support word",
    }


def absorption_campaign(
    requests: Iterable[FixedSupportClosureRequest],
    *, maximum_queries: int = MAX_FLEXIBLE_CLOSURE_QUERIES,
) -> dict[str, object]:
    """Visit every supplied typed core under a deterministic finite ceiling."""

    _require(type(maximum_queries) is int
             and 0 <= maximum_queries <= MAX_FLEXIBLE_CLOSURE_QUERIES,
             "flexible-closure query cap is invalid")
    ordered = tuple(sorted(requests, key=lambda row: row.candidate_id))
    _require(all(type(row) is FixedSupportClosureRequest for row in ordered)
             and len({row.candidate_id for row in ordered}) == len(ordered),
             "closure requests are malformed or duplicated")
    visited = ordered[:maximum_queries]
    rows = tuple(attempt_fixed_support_closure(row) for row in visited)
    complete = len(visited) == len(ordered)
    frontier = None if complete else ordered[len(visited)].candidate_id
    positives = tuple(row for row in rows
                      if row["status"] == "exact_rational_closure")
    payload = {
        "kind": "plan15_absorption_campaign",
        "status": (
            "complete_no_typed_cores" if complete and not ordered
            else "complete" if complete else "unknown_query_cap"
        ),
        "supplied_typed_core_count": len(ordered),
        "queries_visited": len(visited),
        "first_unvisited_candidate_id": frontier,
        "positive_closure_count": len(positives),
        "rank23_presentation_count": sum(
            bool(row["rank23_presentation"]) for row in positives
        ),
        "rows": list(rows),
        "absence_claimed_when_no_typed_core_supplied": False,
        "global_rank_claimed": False,
    }
    payload["campaign_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=1)
def empty_absorption_control() -> dict[str, object]:
    """Permanent guard: an empty typed-core stream is not a negative result."""

    report = absorption_campaign(())
    _require(report["status"] == "complete_no_typed_cores"
             and report["positive_closure_count"] == 0
             and report["absence_claimed_when_no_typed_core_supplied"] is False,
             "empty absorption control changed")
    return report


__all__ = [
    "FixedSupportClosureRequest", "MAX_FLEXIBLE_CLOSURE_QUERIES",
    "Plan15AbsorptionError", "absorption_campaign",
    "attempt_fixed_support_closure", "empty_absorption_control",
]

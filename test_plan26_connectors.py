"""Focused complete-product checks for Plan 26 connectors."""

from __future__ import annotations

import unittest
from types import SimpleNamespace

from test_plan26_replay import CORNER, _domain, _witness
from u3_branch import stable_digest
from u3_plan23_synthesis import affine_signing_classes
from u3_plan26_connectors import (
    Plan26ConnectorError, _atomic_pair_audits,
    _first_static_service_failure, compile_connector_atlas,
)


class Plan26ConnectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.handoff, cls.shell, cls.atlas = _domain()

    def test_identity_plus_service_product_is_complete(self) -> None:
        self.assertTrue(self.atlas.complete)
        self.assertEqual(
            self.atlas.logical_row_count,
            len(self.shell.exact_toward_target) * 2,
        )
        self.assertEqual(len(self.atlas.coverage),
                         len(self.shell.exact_toward_target))

    def test_inverse_service_is_not_a_grounding_connector(self) -> None:
        self.assertTrue(self.atlas.joins)
        self.assertTrue(all(row.connector_service_id is None
                            for row in self.atlas.joins))
        self.assertGreater(sum(dict(self.atlas.exclusion_counts).values()), 0)

    def test_atomic_audit_keeps_nonmaximal_cancellation_vectors(self) -> None:
        handoff, _shell, _atlas = _domain()
        target = handoff.target_witness
        target_row, r2 = handoff.collapsed_operation.required_terms
        if target_row != target:
            r2 = target_row
        x = handoff.collapsed_operation.produced_terms[0]
        relation = SimpleNamespace(
            relation_id=stable_digest("atomic-nonmax-relation"),
            required_terms=(x,), produced_terms=(target, r2),
        )
        # The finite audit receives operations after the exact-service gate.
        # This tiny mock isolates cancellation-vector enumeration: both seams
        # can cancel, and the maximal pair is closed/ownerless while the
        # C->G-only subvector is target-preserving and demand-supplying.
        service = SimpleNamespace(
            service_id=stable_digest("atomic-nonmax-service"),
            operation=SimpleNamespace(
                required_terms=(r2,), produced_terms=(x,),
            ),
        )
        rows = _atomic_pair_audits(
            relation, service, source=(r2,), target=target, r2=r2,
        )
        self.assertEqual(len(rows), 3)
        self.assertTrue(any(row.disposition == "ready" for row in rows))
        maximal = next(row for row in rows
                       if len(row.cancellation_counter) == 2)
        self.assertEqual(maximal.disposition,
                         "atomic_ownerless_closed_component")

    def test_static_protected_service_is_reconsidered_atomically(self) -> None:
        handoff, _shell, _atlas = _domain()
        target = handoff.target_witness
        required = tuple(handoff.collapsed_operation.required_terms)
        r2 = next(row for row in required if row != target)
        x = handoff.collapsed_operation.produced_terms[0]
        protected = handoff.protected_m_witness
        occupied = {target.column, r2.column, x.column, protected.column}
        q = next(
            candidate
            for index in range(1, 64)
            for term in affine_signing_classes(index, CORNER)[0].terms
            for candidate in (_witness(term),)
            if candidate.column not in occupied
        )
        key = lambda row: (row.term_key, row.term_sha256)
        relation = SimpleNamespace(
            relation_id=stable_digest("atomic-rescued-static-relation"),
            required_terms=tuple(sorted((x, protected, q), key=key)),
            produced_terms=tuple(sorted(
                (target, r2, protected, q), key=key,
            )),
        )
        operation = SimpleNamespace(
            operation_id=stable_digest("atomic-rescued-static-operation"),
            required_terms=tuple(sorted((protected, q), key=key)),
            produced_terms=tuple(sorted((protected, q), key=key)),
        )
        service = SimpleNamespace(
            service_id=stable_digest("atomic-rescued-static-service"),
            operation=operation, provenance_ids=(),
        )
        rescued_handoff = SimpleNamespace(**{
            **handoff.__dict__, "services": (service,),
        })
        self.assertEqual(
            _first_static_service_failure(
                service,
                source=tuple(row.witness for row in
                             handoff.source_owner_bindings),
                handoff=rescued_handoff,
            ),
            "consumes_protected_m",
        )
        rows = _atomic_pair_audits(
            relation, service,
            source=tuple(row.witness for row in
                         handoff.source_owner_bindings),
            target=target, r2=r2, protected=protected,
        )
        self.assertTrue(any(row.disposition == "ready" for row in rows))
        with self.assertRaisesRegex(
            Plan26ConnectorError, "require explicit variants",
        ):
            compile_connector_atlas(
                rescued_handoff,
                SimpleNamespace(exact_toward_target=(relation,)),
            )


if __name__ == "__main__":
    unittest.main()

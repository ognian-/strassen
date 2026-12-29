import Factors

/-!
Precisely conditional use of the local dictionary. The two inputs of
realizations are propositions of the cloned solution. This file checks
the consequence, without importing their global proofs.
-/
open Matrix LocalCorrespondence LocalCorrespondence.LF WeilDeligneDictionary
noncomputable section
namespace LVII.Local

variable {x : LF} {n : ℕ} {U V : WD x n}

private theorem move_back {A B P Q : Mat n} (pq : P * Q = 1) (qp : Q * P = 1)
    (h : B * P = P * A) : A * Q = Q * B := by
  calc
    _ = Q * (P * A) * Q := by rw [← mul_assoc Q P, qp, one_mul]
    _ = _ := by rw [← h, mul_assoc Q, mul_assoc B P, pq, mul_one]

private theorem cancel {A P Q : Mat n} (qp : Q * P = 1) (eq : P * A * Q = 0) : A = 0 := by
  have h := congrArg (fun M => Q * M * P) eq
  change Q * (P * A * Q) * P = Q * 0 * P at h
  rw [← mul_assoc Q (P * A), ← mul_assoc Q P, qp, one_mul, mul_assoc A, qp, mul_one,
    mul_zero, zero_mul] at h
  exact h

private theorem flip (h : U.Iso V) : V.Iso U := by
  obtain ⟨g, n0, w⟩ := h
  exact ⟨g⁻¹,move_back g.mul_inv g.inv_mul n0,fun t => move_back g.mul_inv g.inv_mul (w t)⟩

private theorem tr_iso (h : U.Iso V) : U.tr = V.tr := by
  obtain ⟨g, -, w⟩ := h
  funext t
  change (U.ρ t).trace = (V.ρ t).trace
  have e : V.ρ t = g.val * U.ρ t * (g⁻¹).val := by rw [← w t,mul_assoc,g.mul_inv,mul_one]
  rw [e,Matrix.trace_mul_comm,← mul_assoc,g.inv_mul,one_mul]

private theorem transfer (h : U.Iso V) (r : Regular V) : Regular U := by
  obtain ⟨g, n0, w⟩ := h
  intro Z hZ c
  apply cancel (A:=Z) (P:=g.val) (Q:=(g⁻¹).val) g.inv_mul
  apply r
  · intro t
    have e := move_back g.mul_inv g.inv_mul (w t)
    rw [← mul_assoc,← mul_assoc,w t,mul_assoc g.val,hZ t,mul_smul_comm,
      smul_mul_assoc,← mul_assoc g.val,mul_assoc (g.val * Z),e,← mul_assoc]
  · have e := move_back g.mul_inv g.inv_mul n0
    symm
    rw [← mul_assoc,← mul_assoc,n0,mul_assoc g.val U.N,c.symm,← mul_assoc g.val Z,
      mul_assoc (g.val * Z) U.N,e,← mul_assoc (g.val * Z)]

theorem reg_iso (h : U.Iso V) : Regular U ↔ Regular V := ⟨transfer (flip h),transfer h⟩

private theorem unr_iff (A : WD x n) :
    A.Unr ↔ A.N = 0 ∧ ∀ t, deg t = 0 → A.ρ t = 1 := by
  unfold WD.Unr WD.inv
  refine and_congr_right fun _ => ?_
  simp only [iInf_eq_top,LinearMap.ker_eq_top]
  refine forall_congr' fun t => forall_congr' fun _ => ?_
  constructor
  · intro h
    apply sub_eq_zero.mp
    apply Matrix.toLin'.injective
    rw [map_zero]
    exact h
  · intro h
    simp [h]

private theorem flat (h : U.Iso V) (v : V.Unr) : U.Unr := by
  obtain ⟨g,n0,w⟩ := h
  obtain ⟨z,t⟩ := (unr_iff V).mp v
  apply (unr_iff U).mpr
  constructor
  · apply cancel (A:=U.N) (P:=g.val) (Q:=(g⁻¹).val) g.inv_mul
    rw [← n0, z, zero_mul, zero_mul]
  · intro a ha
    apply sub_eq_zero.mp
    apply cancel (A:=U.ρ a - 1) (P:=g.val) (Q:=(g⁻¹).val) g.inv_mul
    rw [mul_sub, ← w, t a ha, one_mul, mul_one, sub_self, zero_mul]

theorem unr_iso (h : U.Iso V) : U.Unr ↔ V.Unr := ⟨flat (flip h),flat h⟩

def fixedVector (σ : Irr x n) : Prop :=
  ∃ y : σ.V, y ≠ 0 ∧ ∀ k ∈ RamanujanSelberg.KO x.v n, σ.π k y = y

theorem realizations (correspondence : LLC) (dictionary : Checks) (x : LF) :
    ∃ (a : ArtinMapFamily) (ε : EpsilonFactorFunction) (r : Rec), IsLocalLanglandsData a ε r ∧
      ∀ b : ℂ, ∃ σ : Irr x 2, (r x 2 σ).Iso (panel x b) ∧
        (r x 2 σ).tr = (panel x 0).tr ∧ (fixedVector σ ↔ b = 0) ∧ (σ.Generic ↔ b ≠ 0) := by
  obtain ⟨Φ,hΦ⟩ := (correspondence.2.1.1 x).2.2
  obtain ⟨a,ε,r,h⟩ := correspondence.2.2.1
  obtain ⟨sat,gen⟩ := dictionary a ε r h
  refine ⟨a, ε, r, h, fun b => ?_⟩
  obtain ⟨σ,hs⟩ := h.2.2.surj x 2 (panel x b)
  exact ⟨σ,hs, (tr_iso hs).trans (sameTraces x b 0), (sat x 2 σ).1.trans
      ((unr_iso hs).trans (unramified x b)),
    (gen x 2 σ).trans ((reg_iso hs).trans (regular Φ hΦ b))⟩

#print axioms reg_iso
#print axioms unr_iso
#print axioms realizations
end LVII.Local

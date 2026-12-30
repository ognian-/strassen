import Challenge

/- Use the *type* of the public conclusion as an explicit hypothesis.
   The specification's declarations depend on admitted definitions. -/
set_option autoImplicit false
set_option maxHeartbeats 1200000
set_option backward.isDefEq.respectTransparency false
noncomputable section

open TensorProduct Matrix PadicHodge
open scoped Nat

namespace LVII.PeriodReading

open MainClauses.ArithmeticGeometry.Ring

variable {p n : ℕ} [Fact p.Prime] {K : PadicCoeffField p}
  {ρ : Γ p → GL (Fin n) (Qp p)}
  {M : Submodule (Qp p) (Fin n → Qp p ⊗[ℤ_[p]] Bst p)}

theorem supplied (pack : type_of% @Results.periodRings)
    (hr : IsRep K ρ) (hs : IsSemistable K ρ) :
    WeaklyAdmissible K ρ ∧ FullyFaithful K ρ :=
  (pack.2 p n K ρ hr).2.2.2.2 hs

theorem additive (pack : type_of% @Results.periodRings)
    (hr : IsRep K ρ) (hs : IsSemistable K ρ) (h : IsSubobject K ρ M)
    (hk : Module.finrank ℚ_[p] K = 1)
    (hu : Module.finrank ℚ_[p] (unramifiedPart K) = 1)
    (a : ℝ)
    (ha : ‖LinearMap.det (A := Qp p) (M := ↥M) ((semistableFrobenius p _ n).restrict h.phi)‖ = (p : ℝ)^(-a)) :
    (hodgeNumber (scalarExtensionInDeRham K M) : ℝ) ≤ a := by
  have H : ‖LinearMap.det (A := Qp p) (M := ↥M) ((semistableFrobenius p _ n).restrict h.phi)‖ ^
      Module.finrank ℚ_[p] K ≤ (p : ℝ) ^
      (-hodgeNumber (scalarExtensionInDeRham K M) *
        Module.finrank ℚ_[p] (unramifiedPart K) : ℤ) :=
    ((supplied pack hr hs).1 M h).1
  have hp : (1 : ℝ) < p := by exact_mod_cast (Fact.out : p.Prime).one_lt
  rw [hk, pow_one, hu, Nat.cast_one, mul_one, ha, ← Real.rpow_intCast, Int.cast_neg,
    Real.rpow_le_rpow_left_iff hp] at H
  exact neg_le_neg_iff.mp H

theorem geometric {r : Γ p → Matrix (Fin n) (Fin n) (Qp p)}
    {N : Matrix (Fin n) (Fin n) (Qp p)} {τ : Γ p}
    {b : (Fin n → Qp p) →ₗ[Qp p] Fin n → Qp p ⊗[ℤ_[p]] Bst p}
    (h : IsFontaineWeilDeligneWith K ρ r N K τ b)
    (g : Γ p) (hg : g ∈ K.fixingSubgroup) (hd : HasDegree g 0 1)
    (y : Fin n → Qp p) :
    semistableFrobenius p _ n (b y) = b (r g *ᵥ y) := by
  have hb : b y ∈ stPart K ρ τ := by rw [← h.range_eq]; exact ⟨y, rfl⟩
  have hv : b y ∈ FontaineDst K ρ := hb.1
  have fixed : diagonalAction σS ρ g (b y) = b y :=
    ((Submodule.mem_iInf _).mp ((Submodule.mem_iInf _).mp hv g) hg :
      b y ∈ LinearMap.eqLocus (diagonalAction σS ρ g) .id)
  simpa only [pow_zero, pow_one, Module.End.one_apply, fixed] using h.weil_eq g hg 0 1 hd y

#print axioms supplied
#print axioms additive
#print axioms geometric

end LVII.PeriodReading

import PeriodSlope

/- These terms are exported separately from the specification and attached
   to the checked solution declaration of Results.periodRings. -/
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

theorem reading (hr : IsRep K ρ) (hs : IsSemistable K ρ) (h : IsSubobject K ρ M)
    (hk : Module.finrank ℚ_[p] K = 1)
    (hu : Module.finrank ℚ_[p] (unramifiedPart K) = 1)
    (a : ℝ)
    (ha : ‖LinearMap.det (A := Qp p) (M := ↥M)
      ((semistableFrobenius p _ n).restrict h.phi)‖ = (p : ℝ)^(-a)) :
    (hodgeNumber (scalarExtensionInDeRham K M) : ℝ) ≤ a ∧
    (M = FontaineDst K ρ → (hodgeNumber (scalarExtensionInDeRham K M) : ℝ) = a) ∧
    FullyFaithful K ρ := by
  have H := supplied Results.periodRings hr hs
  refine ⟨additive Results.periodRings hr hs h hk hu a ha, ?_, H.2⟩
  intro whole
  have hh : ‖LinearMap.det (A := Qp p) (M := ↥M)
      ((semistableFrobenius p _ n).restrict h.phi)‖ ^
      Module.finrank ℚ_[p] K = (p : ℝ) ^
      (-hodgeNumber (scalarExtensionInDeRham K M) *
        Module.finrank ℚ_[p] (unramifiedPart K) : ℤ) := (H.1 M h).2 whole
  have hp : (1 : ℝ) < p := by exact_mod_cast (Fact.out : p.Prime).one_lt
  rw [hk, pow_one, hu, Nat.cast_one, mul_one, ha, ← Real.rpow_intCast, Int.cast_neg] at hh
  exact neg_injective (Real.strictMono_rpow_of_base_gt_one hp |>.injective <| hh.symm)

theorem crystalline (hr : IsRep K ρ) (hc : IsCrystalline K ρ) (τ : Γ p) :
    ∃ (r : Γ p → Matrix (Fin n) (Fin n) (Qp p))
      (b : (Fin n → Qp p) →ₗ[Qp p] Fin n → Qp p ⊗[ℤ_[p]] Bst p),
      IsFontaineWeilDeligneWith K ρ r 0 K τ b ∧
      (∀ g ∈ K.fixingSubgroup, HasDegree g 0 0 → r g = 1) ∧
      ∀ g ∈ K.fixingSubgroup, HasDegree g 0 1 →
        ∀ y, semistableFrobenius p _ n (b y) = b (r g *ᵥ y) := by
  have H := Results.periodRings.2 p n K ρ hr
  have hs := (H.1.crystalline.2.2.mp hc).1
  have wd := H.2.2.1
  obtain ⟨r, N, hw⟩ := wd.exists_iff.mp (H.1.semistable.2.2.mp hs).1
  have hN := ((wd.semistable r N hw).2.mp hc).2
  subst N
  have hK : IsSplitting K ρ K := by
    refine ⟨le_rfl, hr.finite, ?_, hs⟩
    intro g hg a ha
    rw [show g a = a from hg ⟨a, ha⟩]
    exact ha
  obtain ⟨b, hb⟩ := wd.choices r 0 hw K τ hK
  exact ⟨r, b, hb, (wd.semistable r 0 hw).1.mp hs, geometric hb⟩

#print axioms reading
#print axioms crystalline

end LVII.PeriodReading

import GaussianModel.ArthurParameters.Statement

/-! A sufficient support condition for the actual Lie-theoretic predicate.
The spectral hypothesis of the number-field result is a separate matter. -/

set_option autoImplicit false
noncomputable section

namespace GlnPilot.Arthur
open ArthurParameters

variable {ι L : Type} [Fintype ι] [DecidableEq ι] [LieRing L] [LieAlgebra ℂ L]
  {H : LieSubalgebra ℂ L} (b : LieAlgebra.Basis ι H)

def grade (S : Finset ι) (k : ι → ℤ) (i : ι) : ℤ :=
  ∑ j ∈ S, k j * b.A i j

theorem support (S : Finset ι) (k : ι → ℤ)
    (balanced : ∀ i ∈ S, grade b S k i = 2)
    (s : L ≃ₗ⁅ℂ⁆ L) (u : ι → ℂ)
    (eigen : ∀ i, ‖u i‖ = 1 ∧ s (b.e i) = u i • b.e i ∧
       s (b.f i) = (u i)⁻¹ • b.f i)
    (pinned : ∀ i ∈ S, u i = 1)
    (q : ℕ) (g : ι → ℂˣ)
    (hg : ∀ i, (g i : ℂ) = u i * (Real.sqrt q : ℝ) ^ grade b S k i) :
    HasArthurForm b q g := by
  let h := ∑ j ∈ S, k j • b.h j
  let e := ∑ j ∈ S, k j • b.e j
  let f := ∑ j ∈ S, b.f j
  have he (i : ι) : ⁅h, b.e i⁆ = grade b S k i • b.e i := by
    simp only [h, grade, sum_lie, zsmul_lie, b.lie_h_e, mul_smul, Finset.sum_smul]
  have hf (i : ι) : ⁅h, b.f i⁆ = -(grade b S k i • b.f i) := by
    simp only [h, grade, sum_lie, zsmul_lie, b.lie_h_f, neg_smul, smul_neg,
      mul_smul, Finset.sum_smul, Finset.sum_neg_distrib]
  refine ⟨s, u, grade b S k, h, e, f, eigen, ⟨?_, he⟩, ⟨?_, ?_, ?_⟩, ⟨?_, ?_⟩, hg⟩
  · change h ∈ H.toSubmodule
    exact Submodule.sum_mem _ (fun j _ => zsmul_mem (b.h' j).property (k j))
  · dsimp [e]
    rw [lie_sum, Finset.smul_sum]
    refine Finset.sum_congr rfl fun j hj => ?_
    rw [lie_zsmul, he, balanced j hj, ofNat_smul_eq_nsmul, smul_comm]
  · dsimp [f]
    rw [lie_sum, Finset.smul_sum, ← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun j hj => ?_
    rw [hf, balanced j hj, ofNat_smul_eq_nsmul]
  · dsimp [e,f,h]
    rw [sum_lie]
    refine Finset.sum_congr rfl fun j hj => ?_
    rw [zsmul_lie, lie_sum, Finset.sum_eq_single_of_mem j hj]
    · rw [(b.sl2 j).lie_e_f]
    · exact fun i _ hij => b.lie_e_f_ne j i (Ne.symm hij)
  · dsimp [e]
    rw [map_sum]
    refine Finset.sum_congr rfl fun i hi => ?_
    rw [map_zsmul, (eigen i).2.1, pinned i hi, one_smul]
  · dsimp [f]
    rw [map_sum]
    refine Finset.sum_congr rfl fun i hi => ?_
    rw [(eigen i).2.2, pinned i hi, inv_one, one_smul]

theorem column [IsAddTorsionFree L] (j : ι) (q : ℕ) (g : ι → ℂˣ)
    (hg : ∀ i, (g i : ℂ) = (Real.sqrt q : ℝ) ^ b.A i j) :
    HasArthurForm b q g := by
  refine support b {j} (fun _ => 1) ?_ 1 (fun _ => 1) ?_ (fun _ _ => rfl) q g ?_
  · simp [grade]
  · simp
  · simpa [grade] using hg

theorem detect {q : ℕ} (hq : 1 < q) {u v : ℂ}
    (hu : ‖u‖ = 1) (hv : ‖v‖ = 1) {r t : ℤ}
    (h : u * (Real.sqrt q : ℝ) ^ r = v * (Real.sqrt q : ℝ) ^ t) :
    r = t ∧ u = v := by
  have hq' : 1 < Real.sqrt q := by
    rw [← Real.sqrt_one, Real.sqrt_lt_sqrt_iff (by norm_num : (0 : ℝ) ≤ 1)]
    exact_mod_cast hq
  have h' := congrArg (fun z : ℂ => ‖z‖) h
  simp [hu, hv, norm_zpow, Complex.norm_real, Real.norm_of_nonneg
    (Real.sqrt_nonneg (q : ℝ))] at h'
  have ht : r = t := (zpow_right_strictMono₀ hq').injective h'
  subst r
  have nz : (Real.sqrt q : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (ne_of_gt (lt_trans zero_lt_one hq'))
  exact ⟨rfl, mul_right_cancel₀ (zpow_ne_zero _ nz) h⟩

#print axioms support
#print axioms column
#print axioms detect

end GlnPilot.Arthur

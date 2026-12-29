import GaussianModel.Foundations.PlanarCrossing.Defs

/- A local consequence of the actual definition of nearSpan in gln.
   This file is separate from the gln sources. -/
namespace LVII.OneRay

open GaussianFoundations.Seed

variable {ι : Type} {F Z : ι → ℤ} {ε : ℝ}

theorem minor_zero (near : Near ε {F} (ofInt ℝ Z))
    (small : ∀ i j, ε * (|((F i) : ℝ)| + |((F j) : ℝ)|) < 1)
    (i j : ι) : Z i * F j = Z j * F i := by
  obtain ⟨u, h, e⟩ := near
  simp only [Finset.coe_singleton, Set.image_singleton] at h
  obtain ⟨a, rfl⟩ := Submodule.mem_span_singleton.mp h
  have E (v : ι) : |(Z v : ℝ) - a * (F v : ℝ)| ≤ ε := by
    simpa only [ofInt_apply, Pi.smul_apply, smul_eq_mul] using e v
  have A : |(Z i : ℝ) * (F j : ℝ) - (Z j : ℝ) * (F i : ℝ)| < 1 := by
    calc
      _ = |((Z i : ℝ) - a * (F i : ℝ)) * (F j : ℝ) -
          ((Z j : ℝ) - a * (F j : ℝ)) * (F i : ℝ)| := by
            congr 1
            ring
      _ ≤ _ := abs_sub _ _
      _ ≤ ε * |(F j : ℝ)| + ε * |(F i : ℝ)| := by
        rw [abs_mul, abs_mul]
        exact add_le_add (mul_le_mul_of_nonneg_right (E i) (abs_nonneg _))
          (mul_le_mul_of_nonneg_right (E j) (abs_nonneg _))
      _ < 1 := by rw [← mul_add]; exact small j i
  have h' : |Z i * F j - Z j * F i| < (1 : ℤ) := by exact_mod_cast A
  obtain ⟨l,r⟩ := abs_lt.mp h'
  omega

theorem nearSpan_singleton (pos : 0 ≤ ε) (nonzero : ∃ i, F i ≠ 0)
    (small : ∀ i j, ε * (|((F i) : ℝ)| + |((F j) : ℝ)|) < 1) :
    nearSpan ℚ ε {F} = Submodule.span ℚ {ofInt ℚ F} := by
  obtain ⟨j,hj⟩ := nonzero
  apply le_antisymm
  · rw [nearSpan, Submodule.span_le]
    rintro _ ⟨Z,hZ,rfl⟩
    rw [SetLike.mem_coe, Submodule.mem_span_singleton]
    refine ⟨(Z j : ℚ) / (F j : ℚ), ?_⟩
    funext i
    have nz : (F j : ℚ) ≠ 0 := by exact_mod_cast hj
    rw [Pi.smul_apply, smul_eq_mul, ofInt_apply, ofInt_apply, div_mul_eq_mul_div, div_eq_iff nz]
    exact_mod_cast (minor_zero hZ small i j).symm
  · rw [Submodule.span_le, Set.singleton_subset_iff, SetLike.mem_coe]
    apply Submodule.subset_span
    refine ⟨F, ?_, rfl⟩
    refine ⟨ofInt ℝ F, Submodule.subset_span ?_, ?_⟩
    · exact ⟨F, by simp, rfl⟩
    · intro i
      simpa only [sub_self, abs_zero] using pos

theorem cancellation (p q x y D dot : ℝ) (nn : 0 ≤ D)
    (trace : D ≤ p*x + q*y) (length : D = x^2 + y^2 + 2*dot) :
    D^2 ≤ (p^2+q^2)*(D-2*dot) := by
  calc
    _ ≤ (p*x + q*y)^2 := pow_le_pow_left₀ nn trace 2
    _ ≤ (p^2+q^2)*(x^2+y^2) := by nlinarith [sq_nonneg (p*y-q*x)]
    _ = _ := by rw [show D-2*dot = x^2+y^2 by linarith]

#print axioms minor_zero
#print axioms nearSpan_singleton
#print axioms cancellation

end LVII.OneRay

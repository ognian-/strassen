import Local

/-! Local Euler factors with the actual inertia/monodromy restriction. -/
open Matrix LocalCorrespondence LocalCorrespondence.LF
noncomputable section
namespace LVII.Local

variable {x : LF}

theorem det_full (M : Mat 2) : detOn M ⊤ = M.det := by
  have h : ∀ a ∈ (⊤ : Submodule ℂ (Fin 2 → ℂ)), M.mulVecLin a ∈ (⊤ : Submodule ℂ (Fin 2 → ℂ)) :=
    fun _ _ => Submodule.mem_top
  rw [detOn, dite_eq_left h]
  rw [← LinearMap.det_conj _ Submodule.topEquiv]
  exact LinearMap.det_toLin' M

private def L : Submodule ℂ (Fin 2 → ℂ) := Submodule.span ℂ {![1,0]}

private theorem line (a : Fin 2 → ℂ) : a ∈ L ↔ a 1 = 0 := by
  rw [L, Submodule.mem_span_singleton]
  constructor
  · rintro ⟨c,rfl⟩
    simp
  · intro h
    refine ⟨a 0, ?_⟩
    funext j
    fin_cases j <;> simp [h]

private theorem onLine (x : LF) (b : ℂ) (hb : b ≠ 0) :
    (panel x b).inertiaInvariantsKerMonodromy = L := by
  rw [WD.inertiaInvariantsKerMonodromy, invariants, top_inf_eq]
  ext a
  rw [LinearMap.mem_ker, line]
  change upper b *ᵥ a = 0 ↔ _
  constructor
  · intro h
    have e := congrFun h 0
    simp [upper, Matrix.mulVec, dotProduct, Fin.sum_univ_two, hb] at e
    exact e
  · intro h
    funext i
    fin_cases i <;> simp [upper, Matrix.mulVec, dotProduct, Fin.sum_univ_two, h]

private theorem eulerLine (u z : ℂ) :
    detOn (1 - z • diag u) L = 1 - z*u := by
  have scale : ∀ a ∈ L, (1 - z • diag u).mulVecLin a = (1-z*u) • a := by
    intro a ha
    have h := (line a).mp ha
    funext i
    fin_cases i <;> simp [dotProduct, Fin.sum_univ_two, diag, h]
    ring
  have stable : ∀ a ∈ L, (1 - z • diag u).mulVecLin a ∈ L := by
    intro a h
    rw [scale a h]
    exact L.smul_mem _ h
  have one : Module.finrank ℂ L = 1 := by
    apply finrank_span_singleton
    intro h
    have := congrFun h 0
    simp at this
  have act : (1 - z • diag u).mulVecLin.restrict stable =
      (1-z*u) • (LinearMap.id : L →ₗ[ℂ] L) := by
    apply LinearMap.ext
    intro a
    apply Subtype.ext
    exact scale a a.property
  rw [detOn, dite_eq_left stable, act, LinearMap.det_smul, one, pow_one, LinearMap.det_id, mul_one]

theorem eulerZero (Φ : x.W) (h : deg Φ = -1) (s : ℂ) :
    (panel x 0).WeilDeligneLFactorInv Φ s =
      (1 - (x.q : ℂ)^(-s) * (x.q : ℂ)⁻¹) * (1 - (x.q : ℂ)^(-s)) := by
  have hz : (panel x 0).N = 0 := ((unramified x 0).mpr rfl).1
  have ht : (panel x 0).inertiaInvariantsKerMonodromy = ⊤ := by
    simp [WD.inertiaInvariantsKerMonodromy, invariants, hz]
  rw [WD.WeilDeligneLFactorInv, ht, geometric Φ h, det_full]
  simp [Matrix.det_fin_two, diag]

theorem eulerNonzero (Φ : x.W) (h : deg Φ = -1) (b : ℂ) (hb : b ≠ 0) (s : ℂ) :
    (panel x b).WeilDeligneLFactorInv Φ s = 1 - (x.q : ℂ)^(-s) * (x.q : ℂ)⁻¹ := by
  rw [WD.WeilDeligneLFactorInv, geometric Φ h, onLine x b hb]
  exact eulerLine _ _

theorem spot (Φ : x.W) (h : deg Φ = -1) :
    (panel x 0).WeilDeligneLFactorInv Φ 0 = 0 ∧
    (panel x 1).WeilDeligneLFactorInv Φ 0 ≠ 0 := by
  rw [eulerZero Φ h, eulerNonzero Φ h 1 one_ne_zero]
  have hx : (x.q : ℂ) ≠ 1 := by
    have hq : 1 < x.q := NumberField.HeightOneSpectrum.one_lt_absNorm x.v
    exact_mod_cast hq.ne'
  simp [hx, sub_ne_zero.mpr]

#print axioms eulerZero
#print axioms eulerNonzero
#print axioms spot
end LVII.Local

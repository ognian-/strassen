import Reciprocity.RegularWeight.PadicGroups.LocalLanglands.SatakeNormalisation

/-!
A rank-two panel against the pinned gln definitions.  The normalization input
is a geometric Frobenius of degree -1 where explicitly stated. No LLC
existence, transfer or property of automorphic representations is assumed.
-/

open Matrix LocalCorrespondence LocalCorrespondence.LF
open WeilDeligneDictionary
noncomputable section
namespace LVII.Local

variable {x : LF}

private theorem q_large (x : LF) : 1 < x.q := NumberField.HeightOneSpectrum.one_lt_absNorm x.v
private theorem q_ne (x : LF) : (x.q : ℂ) ≠ 0 :=
  Nat.cast_ne_zero.mpr (ne_of_gt (lt_trans Nat.zero_lt_one (q_large x)))

def diag (a : ℂ) : Mat 2 := !![a, 0; 0, 1]
def upper (b : ℂ) : Mat 2 := !![0, b; 0, 0]
def lower : Mat 2 := !![0, 0; 1, 0]

@[simp] private theorem diag_one : diag 1 = 1 := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [diag]

@[simp] private theorem diag_mul (a b : ℂ) : diag a * diag b = diag (a * b) := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [diag, Matrix.mul_apply, Fin.sum_univ_two]

private theorem semisimple (a : ℂ) : Module.End.IsSemisimple (diag a).mulVecLin := by
  by_cases h : a = 1
  · rw [h, diag_one, Matrix.mulVecLin_one]
    exact Module.End.isSemisimple_id
  have hc := Polynomial.isCoprime_X_sub_C_of_isUnit_sub (sub_ne_zero_of_ne h).isUnit
  apply Module.End.isSemisimple_of_squarefree_aeval_eq_zero
    (Polynomial.Separable.mul Polynomial.separable_X_sub_C Polynomial.separable_X_sub_C hc).squarefree
  rw [map_mul, map_sub, map_sub, Polynomial.aeval_X, Polynomial.aeval_C, Polynomial.aeval_C]
  apply LinearMap.ext
  intro v
  funext i
  fin_cases i <;> simp [Module.End.mul_apply, Algebra.algebraMap_eq_smul_one,
    diag, vecHead, vecTail, dotProduct, Fin.sum_univ_two]
  ring

def action (x : LF) : x.W →* Mat 2 where
  toFun w := diag (nrm 1 w)
  map_one' := by simp [nrm, show deg (1 : x.W) = 0 from rfl]
  map_mul' w w' := by
    rw [diag_mul, nrm, nrm, nrm, show deg (w*w') = deg w + deg w' from rfl]
    simp [Complex.cpow_add _ _ (q_ne x)]

def panel (x : LF) (b : ℂ) : WD x 2 where
  ρ := action x
  N := upper b
  smooth := by
    have hc : Continuous fun w : x.W => w.1.2 := continuous_snd.comp continuous_subtype_val
    exact (isOpen_discrete {d : Multiplicative ℤ | diag ((x.q : ℂ) ^ ((d.toAdd : ℂ) * 1)) = 1}).preimage hc
  nil := by
    refine ⟨2, ?_⟩
    rw [sq]
    ext i j
    fin_cases i <;> fin_cases j <;> simp [upper, Matrix.mul_apply, Fin.sum_univ_two]
  rel w := by
    change diag (nrm 1 w) * upper b = nrm 1 w • (upper b * diag (nrm 1 w))
    ext i j
    fin_cases i <;> fin_cases j <;> simp [diag,upper,Matrix.mul_apply,Fin.sum_univ_two]
  ss w := semisimple _

theorem sameTraces (x : LF) (b c : ℂ) : (panel x b).tr = (panel x c).tr := rfl

theorem invariants (x : LF) (b : ℂ) : (panel x b).inv = ⊤ := by
  unfold WD.inv
  refine iInf_eq_top.mpr fun w => iInf_eq_top.mpr fun hw => ?_
  have h : (panel x b).ρ w = 1 := by
    change diag (nrm 1 w) = _
    simp [nrm, hw]
  simp [h]

theorem unramified (x : LF) (b : ℂ) : (panel x b).Unr ↔ b = 0 := by
  rw [WD.Unr, invariants, and_iff_left rfl]
  constructor
  · intro h
    exact congrArg (fun M : Mat 2 => M 0 1) h
  · intro h
    ext i j
    fin_cases i <;> fin_cases j <;> simp [panel,upper,h]

theorem geometric (Φ : x.W) (h : deg Φ = -1) (b : ℂ) :
    (panel x b).ρ Φ = diag (x.q : ℂ)⁻¹ := by
  change diag (nrm 1 Φ) = _
  simp [nrm,h,Complex.cpow_neg]

private theorem scalar_neq (x : LF) :
    (x.q : ℂ) ≠ 1 ∧ (x.q : ℂ) * x.q ≠ 1 := by
  have h := q_large x
  have h2 : (1:ℕ) < x.q * x.q := by nlinarith
  exact ⟨by exact_mod_cast h.ne', by exact_mod_cast h2.ne'⟩

private theorem comm_lower (Z : Mat 2) (b : ℂ) (hb : b ≠ 0)
    (hN : Z * upper b = upper b * Z) : Z 1 0 = 0 := by
  have a := congrArg (fun A : Mat 2 => A 1 1) hN
  simp [upper, Matrix.mul_apply, Fin.sum_univ_two] at a
  exact a.resolve_right hb

theorem regular (Φ : x.W) (h : deg Φ = -1) (b : ℂ) :
    Regular (panel x b) ↔ b ≠ 0 := by
  constructor
  · intro hg hb
    have hh : lower = 0 := by
      apply hg
      · intro w
        have hn : nrm (-1) w * nrm 1 w = 1 := by
          unfold nrm
          rw [← Complex.cpow_add _ _ (q_ne x)]
          simp
        change diag (nrm 1 w) * lower = nrm (-1) w • (lower * diag (nrm 1 w))
        ext i j
        fin_cases i <;> fin_cases j <;>
          simp [diag,lower,Matrix.mul_apply, Fin.sum_univ_two,hn]
      · have : (panel x b).N = 0 := ((unramified x b).mpr hb).1
        rw [this, zero_mul, mul_zero]
    have := congrArg (fun A : Mat 2 => A 1 0) hh
    simp [lower] at this
  · intro hb Z hz hc
    have e := hz Φ⁻¹
    have h' : deg Φ⁻¹ = 1 := by change -deg Φ = _; simp [h]
    have h1 : (panel x b).ρ Φ⁻¹ = diag x.q := by
      change diag (nrm 1 _) = _
      simp [nrm,h']
    have h2 : nrm (-1) Φ⁻¹ = (x.q : ℂ)⁻¹ := by simp [nrm,h',Complex.cpow_neg]
    rw [h1,h2] at e
    have ew := congrArg (fun A : Mat 2 => (x.q : ℂ) • A) e
    simp only [smul_inv_smul₀ (q_ne x)] at ew
    obtain ⟨ha,hs⟩ := scalar_neq x
    have hz0 : Z 0 0 = 0 := by
      have u := congrArg (fun A : Mat 2 => A 0 0) ew
      simp only [Matrix.smul_apply, smul_eq_mul, Matrix.mul_apply, Fin.sum_univ_two] at u
      simp [diag] at u
      have eq : ((x.q : ℂ)-1)*(x.q*Z 0 0) = 0 := by linear_combination u
      exact (mul_eq_zero.mp ((mul_eq_zero.mp eq).resolve_left (sub_ne_zero.mpr ha))).resolve_left (q_ne x)
    have hz1 : Z 1 1 = 0 := by
      have u := congrArg (fun A : Mat 2 => A 1 1) ew
      simp only [Matrix.smul_apply, smul_eq_mul, Matrix.mul_apply, Fin.sum_univ_two] at u
      simp [diag] at u
      exact (mul_eq_zero.mp (show ((x.q : ℂ)-1)*Z 1 1 = 0 by linear_combination u)).resolve_left
        (sub_ne_zero.mpr ha)
    have hz2 : Z 0 1 = 0 := by
      have u := congrArg (fun A : Mat 2 => A 0 1) ew
      simp only [Matrix.smul_apply, smul_eq_mul, Matrix.mul_apply, Fin.sum_univ_two] at u
      simp [diag] at u
      exact (mul_eq_zero.mp (show ((x.q : ℂ)*x.q-1)*Z 0 1 = 0 by linear_combination u)).resolve_left
        (sub_ne_zero.mpr hs)
    have hz3 := comm_lower Z b hb hc
    ext i j
    fin_cases i <;> fin_cases j <;> simp [hz0,hz1,hz2,hz3]

#print axioms panel
#print axioms sameTraces
#print axioms invariants
#print axioms geometric
#print axioms unramified
#print axioms regular
end LVII.Local

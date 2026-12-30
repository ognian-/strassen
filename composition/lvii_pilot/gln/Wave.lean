import Mathlib.NumberTheory.LSeries.RiemannZeta
import Mathlib.Analysis.Complex.Basic
import Mathlib.Tactic.Ring

/- The hypotheses in Mathlib's ordinary RiemannHypothesis are kept verbatim.
   All sums here are finite. No assumption of simple zeros or canonical enumeration. -/
set_option autoImplicit false
noncomputable section
namespace LVII.Wave

open ComplexConjugate

abbrev ZeroAt (s : ℂ) : Prop :=
  riemannZeta s = 0 ∧ (¬ ∃ n : ℕ, s = -2 * (n + 1)) ∧ s ≠ 1

def wave (s : ℂ) (t : ℝ) : ℂ := Complex.exp ((s - 1/2) * (t : ℂ))

theorem unit (rh : _root_.RiemannHypothesis) {s : ℂ} (z : ZeroAt s) (t : ℝ) :
    ‖wave s t‖ = 1 := by
  have H := rh s z.1 z.2.1 z.2.2
  simp [wave, Complex.norm_exp, H]

theorem test_one :
    _root_.RiemannHypothesis ↔ ∀ s : ℂ, ZeroAt s → ‖wave s 1‖ = 1 := by
  refine ⟨fun h _ z => unit h z 1, ?_⟩
  intro h s a b c
  have d := h s ⟨a,b,c⟩
  simpa [wave, Complex.norm_exp, Real.exp_eq_one_iff, sub_eq_zero] using d

theorem stationary (rh : _root_.RiemannHypothesis) {s : ℂ} (z : ZeroAt s) (t u : ℝ) :
    wave s (t-u) = wave s t * conj (wave s u) := by
  have h : wave s (t-u) * wave s u = wave s t := by
    unfold wave
    rw [← Complex.exp_add, Complex.ofReal_sub]
    congr 1
    ring
  calc
    _ = wave s (t-u) * (wave s u * conj (wave s u)) := by
      rw [Complex.mul_conj', unit rh z]
      simp
    _ = _ := by rw [← mul_assoc, h]

variable {ι κ : Type}

theorem atom (rh : _root_.RiemannHypothesis) {s : ℂ} (z : ZeroAt s)
    (I : Finset ι) (t : ι → ℝ) (a : ι → ℂ) :
    (∑ i ∈ I, ∑ j ∈ I, a i * conj (a j) * wave s (t i - t j)).re =
    ‖∑ i ∈ I, a i * wave s (t i)‖ ^ 2 := by
  let f (i : ι) := a i * wave s (t i)
  have h : (∑ i ∈ I, ∑ j ∈ I, a i * conj (a j) * wave s (t i - t j)) =
      (∑ i ∈ I, f i) * conj (∑ j ∈ I, f j) := by
    rw [map_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    unfold f
    rw [stationary rh z, map_mul]
    ring
  rw [h, Complex.mul_conj', ← Complex.ofReal_pow, Complex.ofReal_re]

def kernel (J : Finset κ) (s : κ → ℂ) (m : κ → ℝ) (v : ℝ) : ℂ :=
  ∑ k ∈ J, (m k : ℂ) * wave (s k) v

theorem energy (rh : _root_.RiemannHypothesis) (J : Finset κ) (s : κ → ℂ)
    (z : ∀ k ∈ J, ZeroAt (s k)) (m : κ → ℝ)
    (I : Finset ι) (t : ι → ℝ) (a : ι → ℂ) :
    (∑ i ∈ I, ∑ j ∈ I, a i * conj (a j) * kernel J s m (t i - t j)).re =
    ∑ k ∈ J, m k * ‖∑ i ∈ I, a i * wave (s k) (t i)‖ ^ 2 := by
  unfold kernel
  simp_rw [Finset.mul_sum]
  have h (i : ι) :
      ∑ j ∈ I, ∑ k ∈ J, a i * conj (a j) * (m k * wave (s k) (t i - t j)) =
      ∑ k ∈ J, ∑ j ∈ I, a i * conj (a j) * (m k * wave (s k) (t i - t j)) :=
    Finset.sum_comm
  simp_rw [h]
  rw [Finset.sum_comm, Complex.re_sum]
  refine Finset.sum_congr rfl fun k hk => ?_
  rw [← atom rh (z k hk), ← Complex.re_ofReal_mul]
  congr 1
  simp_rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
  ring

theorem invisible (rh : _root_.RiemannHypothesis) (J : Finset κ) (s : κ → ℂ)
    (z : ∀ k ∈ J, ZeroAt (s k)) (m : κ → ℝ) (pos : ∀ k ∈ J, 0 < m k)
    (I : Finset ι) (t : ι → ℝ) (a : ι → ℂ) :
    (∑ i ∈ I, ∑ j ∈ I, a i * conj (a j) * kernel J s m (t i - t j)).re = 0 ↔
      ∀ k ∈ J, (∑ i ∈ I, a i * wave (s k) (t i)) = 0 := by
  rw [energy rh J s z, Finset.sum_eq_zero_iff_of_nonneg
      (fun k hk => mul_nonneg (pos k hk).le (sq_nonneg _))]
  exact forall_congr' fun k => forall_congr' fun hk => by simp [(pos k hk).ne']

#print axioms invisible
#print axioms test_one
#print axioms energy

end LVII.Wave

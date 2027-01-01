import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring

/-! Identity of the marked coordinates, after character decomposition.
    The kernel strips the outermost term of the finite string at a time. -/
namespace LXV
variable {K : Type*} [CommRing K]

def gram (r : K) : ℕ → ℕ → K
  | 0, n => r^n
  | m+1, 0 => r^(m+1)
  | m+1, n+1 => r^(m+n+2) + gram r m n

def tail (r : K) (m n : ℕ) : K :=
  if m ≤ n then r^(n-m) else 0

theorem lower (r : K) (m n : ℕ) :
    gram r (m+1) n - r * gram r m n = tail r (m+1) n := by
  induction m generalizing n with
  | zero =>
    cases n with
    | zero => simp [gram,tail]
    | succ n =>
      simp [gram,tail,pow_succ]
      ring
  | succ m ih =>
    cases n with
    | zero => simp [gram,tail,pow_succ,mul_comm]
    | succ n =>
      rw [gram, gram]
      have e : tail r (m+2) (n+1) = tail r (m+1) n := by
        simp [tail]
      rw [e, ← ih n]
      rw [show m+1+n+2 = m+n+2+1 by omega, pow_succ r (m+n+2)]
      ring

theorem diagonal (r : K) (m n : ℕ) :
    tail r m n - r * tail r (m+1) n = if n = m then 1 else 0 := by
  by_cases e : n = m
  · subst n
    simp [tail]
  by_cases h : m < n
  · simp only [tail,ite_eq_left (Nat.le_of_lt h),ite_eq_left (show m+1 ≤ n from h),ite_eq_right e]
    rw [show n-m = n-(m+1)+1 by omega, pow_succ, mul_comm, sub_self]
  · simp [tail, e, show ¬m ≤ n by omega, show ¬m+1 ≤ n by omega]

def readMark (r : K) (S : Finset ℕ) (h : ℕ → K) (m : ℕ) :=
  ∑ n ∈ S, gram r m n * h n

def diff (r : K) (c : ℕ → K) : ℕ → K
  | 0 => c 0
  | m+1 => c (m+1) - r * c m

theorem first (r : K) (S : Finset ℕ) (h : ℕ → K) (m : ℕ) :
    diff r (readMark r S h) m = ∑ n ∈ S, tail r m n * h n := by
  cases m with
  | zero => simp [diff,readMark,gram,tail]
  | succ m =>
    simp only [diff,readMark, Finset.mul_sum, ← Finset.sum_sub_distrib,
      ← mul_assoc, ← sub_mul, lower]

theorem recover (r : K) (S : Finset ℕ) (h : ℕ → K) {m : ℕ} (hm : m ∈ S) :
    diff r (readMark r S h) m - r * diff r (readMark r S h) (m+1) = h m := by
  simp only [first, Finset.mul_sum, ← Finset.sum_sub_distrib, ← mul_assoc,
    ← sub_mul, diagonal]
  simp [ite_mul, hm]


/-- Three labelled purchases per mark. The two explanations are allowed
    different wrong addresses, even independently at every mark. -/
def fits (r : K) (S : Finset ℕ) (h : ℕ → K) (B : ℕ)
    (log : ℕ → Fin 3 → K) : Prop :=
  ∀ i ≤ B + 1, ∃ bad : Fin 3, ∀ j, j ≠ bad → log i j = readMark r S h i

theorem protectedPanel (r : K) (S : Finset ℕ) (h g : ℕ → K) (B : ℕ)
    (bound : ∀ i ∈ S, i ≤ B) (log : ℕ → Fin 3 → K)
    (hh : fits r S h B log) (hg : fits r S g B log) :
    ∀ m ∈ S, h m = g m := by
  have eq (i : ℕ) (hi : i ≤ B + 1) :
      readMark r S h i = readMark r S g i := by
    obtain ⟨a, ha⟩ := hh i hi
    obtain ⟨b, hb⟩ := hg i hi
    have spare : ∀ x y : Fin 3, ∃ j, j ≠ x ∧ j ≠ y := by decide
    obtain ⟨j, hx, hy⟩ := spare a b
    exact (ha j hx).symm.trans (hb j hy)
  have step (i : ℕ) (hi : i ≤ B + 1) :
      diff r (readMark r S h) i = diff r (readMark r S g) i := by
    cases i with
    | zero => exact eq 0 hi
    | succ i => simp only [diff, eq (i+1) hi, eq i (by omega)]
  intro m hm
  have le := bound m hm
  rw [← recover r S h hm, ← recover r S g hm, step m (by omega),
    step (m+1) (by omega)]

#print axioms protectedPanel
end LXV

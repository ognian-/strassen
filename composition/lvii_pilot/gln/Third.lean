import Mathlib.Algebra.MonoidAlgebra.Basic
import Mathlib.Data.Rat.Cast.Order
import Mathlib.Tactic.NormNum

set_option autoImplicit false
noncomputable section

namespace LVII.Third

variable {A : Type*} [Ring A] [Algebra ℚ A]

def avg (t : A) := (1 / 3 : ℚ) • (1 + t + t ^ 2)

theorem left {t : A} (h : t ^ 3 = 1) : t * avg t = avg t := by
  have b : t * t ^ 2 = 1 := by rw [← pow_succ', h]
  rw [avg, mul_smul_comm, mul_add, mul_add, mul_one, b, ← pow_two, add_comm _ 1, add_assoc]

theorem idem {t : A} (h : t ^ 3 = 1) : IsIdempotentElem (avg t) := by
  have a := left h
  have b : t ^ 2 * avg t = avg t := by rw [pow_two, mul_assoc, a, a]
  show avg t * avg t = avg t
  calc
    _ = (1 / 3 : ℚ) • ((1 + t + t ^ 2) * avg t) := smul_mul_assoc _ _ _
    _ = _ := by
      rw [add_mul, add_mul, one_mul, a, b]
      conv_lhs =>
        arg 2
        rw [← one_smul ℚ (avg t), ← add_smul, ← add_smul]
      rw [smul_smul]
      norm_num

theorem reverse {t : A} (h : t ^ 3 = 1) : avg (t ^ 2) = avg t := by
  have b : (t ^ 2) ^ 2 = t := by
    calc
      _ = t ^ 3 * t := by rw [← pow_mul, ← pow_succ]
      _ = t := by rw [h, one_mul]
  rw [avg, b, avg, add_right_comm]

variable {M : Type*} [Monoid M]

def geometric (u : M) : MonoidAlgebra ℚ M := avg (MonoidAlgebra.of ℚ M u)

theorem geometric_idem {u : M} (h : u ^ 3 = 1) : IsIdempotentElem (geometric u) :=
  idem (by rw [← map_pow, h, map_one])

theorem geometric_reverse {u : M} (h : u ^ 3 = 1) : geometric (u ^ 2) = geometric u := by
  unfold geometric
  rw [map_pow]
  exact reverse (by rw [← map_pow, h, map_one])

#print axioms geometric_idem
#print axioms geometric_reverse

end LVII.Third

import Mathlib.LinearAlgebra.Dimension.Constructions

/-!
Two triangular passes for the marked return and linear lower bounds for lost
readings. Coordinates are in increasing symmetric-power order. The clock,
inertia projection and character identity have already been applied.
-/

namespace LXIII
variable {K : Type*} [Field K]

def lower (r prev : K) : List K → List K
  | [] => []
  | x :: xs => (x + r * prev) :: lower r (x + r * prev) xs

def undo (r prev : K) : List K → List K
  | [] => []
  | x :: xs => (x - r * prev) :: undo r x xs

theorem undo_lower (r prev : K) (xs : List K) :
    undo r prev (lower r prev xs) = xs := by
  induction xs generalizing prev with
  | nil => rfl
  | cons x xs ih => simp only [lower, undo, add_sub_cancel_right, ih]

theorem lower_undo (r prev : K) (xs : List K) :
    lower r prev (undo r prev xs) = xs := by
  induction xs generalizing prev with
  | nil => rfl
  | cons x xs ih => simp only [lower, undo, sub_add_cancel, ih]

def readMarks (r : K) (h : List K) : List K :=
  lower r 0 (lower r 0 h.reverse).reverse

def decode (r : K) (c : List K) : List K :=
  (undo r 0 (undo r 0 c).reverse).reverse

theorem recover (r : K) (h : List K) : decode r (readMarks r h) = h := by
  simp only [readMarks, decode, undo_lower, List.reverse_reverse]

theorem realize (r : K) (c : List K) : readMarks r (decode r c) = c := by
  simp only [readMarks, decode, lower_undo, List.reverse_reverse]

abbrev Vec (K : Type*) (n : ℕ) := Fin n → K

variable {t n : ℕ}

theorem named (a : Vec K t →ₗ[K] Vec K n) (ok : Function.Injective a) :
    t ≤ n := by
  simpa [Vec] using a.finrank_le_finrank_of_injective ok

/-- Only use two allowed deletions, removing the first and removing the last.
    Supply a single additional scalar to turn a difference into an injection. -/
theorem anonymous (a : Vec K t →ₗ[K] Vec K (n+1)) (inj : Function.Injective a)
    (ok : ∀ x y, (∀ i : Fin n, a x i.castSucc = a y i.succ) → x = y) :
    2*t ≤ n+1 := by
  let f : (Vec K t × Vec K t) →ₗ[K] (Vec K n × K) :=
    { toFun := fun p => (fun i => a p.1 i.castSucc - a p.2 i.succ, a p.1 0)
      map_add' := by
        intro x y
        apply Prod.ext
        · funext i
          simp [add_sub_add_comm]
        · simp
      map_smul' := by
        intro c x
        apply Prod.ext
        · funext i
          simp [mul_sub]
        · simp }
  have hf : Function.Injective f := by
    refine (injective_iff_map_eq_zero f).mpr ?_
    rintro ⟨x, y⟩ h
    have e (i : Fin n) : a x i.castSucc = a y i.succ :=
      sub_eq_zero.mp (congrFun (congrArg Prod.fst h) i)
    obtain rfl := ok x y e
    have z : a x 0 = 0 := congrArg Prod.snd h
    have hx : x = 0 := by
      apply inj
      rw [map_zero]
      funext i
      change a x i = 0
      induction i using Fin.induction with
      | zero => exact z
      | succ i ih => exact (e i).symm.trans ih
    simp [hx]
  simpa [Vec, Module.finrank_prod, two_mul] using f.finrank_le_finrank_of_injective hf

#print axioms recover
#print axioms realize
#print axioms named
#print axioms anonymous
end LXIII

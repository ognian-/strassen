import Mathlib

/-!
The actual ordered punctures of Work 65 at q = 3. Lift the puncture
at infinity with the opposite sign before taking its nilpotent part.
Integral divisibility throughout, so invertibility at 2 means odd determinant.
-/

namespace LVII.Punctures
open Matrix
abbrev M := Matrix (Fin 2) (Fin 2) ℤ

def G : M := !![3, 2; -2, -1]
def H : M := !![1, 0; -2, 1]
def J : M := !![-1, -2; 0, -1]

theorem relation : G * H * J = 1 := by decide

def A : M := G - 1
def B : M := H - 1
def C : M := -J - 1

theorem unipotent : A * A = 0 ∧ B * B = 0 ∧ C * C = 0 := by decide

def fits (m : ℤ) (N P : M) : Prop :=
  ∀ i j, m ∣ (N * P) i j - 3 * (P * N) i j

instance (m : ℤ) (N P : M) : Decidable (fits m N P) := by
  unfold fits
  infer_instance

def pair (m : ℤ) (X Y : M) : Prop :=
  ∃ P : M, ¬ 2 ∣ P.det ∧ fits m X P ∧ fits m Y P

def triple (m : ℤ) : Prop :=
  ∃ P : M, ¬ 2 ∣ P.det ∧ fits m A P ∧ fits m B P ∧ fits m C P

theorem pairs16 : pair 16 A B ∧ pair 16 A C ∧ pair 16 B C := by
  refine ⟨⟨!![1,0;2,3], ?_, by decide, by decide⟩,
          ⟨!![3,2;0,1], ?_, by decide, by decide⟩,
          ⟨!![3,0;0,1], ?_, by decide, by decide⟩⟩ <;> norm_num [det_fin_two]

theorem triple4 : triple 4 := by
  exact ⟨!![3,0;0,1], by norm_num [det_fin_two], by decide, by decide, by decide⟩

private theorem top (P : M) (d : ¬ 2 ∣ P.det) (a : 2 ∣ P 0 0) (b : 2 ∣ P 0 1) : False := by
  rw [det_fin_two] at d
  exact d (dvd_sub (dvd_mul_of_dvd_left a _) (dvd_mul_of_dvd_left b _))

theorem noTriple8 : ¬ triple 8 := by
  rintro ⟨P, d, x, y, z⟩
  have u := x 0 0
  have v := y 1 1
  have w := z 0 0
  norm_num [A, B, C, G, H, J, mul_apply, Fin.sum_univ_two] at u v w
  apply top P d <;> omega

theorem noPairs32 : ¬ pair 32 A B ∧ ¬ pair 32 A C ∧ ¬ pair 32 B C := by
  have t (P : M) (d : ¬ 2 ∣ P.det) (X Y : M) (x : fits 32 X P) (y : fits 32 Y P)
      (e : (X = A ∧ Y = B) ∨ (X = A ∧ Y = C) ∨ (X = B ∧ Y = C)) : False := by
    have r := x 0 0
    have s := x 0 1
    have u := x 1 0
    have v := x 1 1
    have a := y 0 0
    have b := y 0 1
    have c := y 1 0
    have h := y 1 1
    rcases e with (⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩) <;>
      norm_num [A, B, C, G, H, J, mul_apply, Fin.sum_univ_two] at r s u v a b c h <;>
      apply top P d <;> omega
  refine ⟨?_,?_,?_⟩ <;> rintro ⟨P,d,x,y⟩ <;> exact t P d _ _ x y (by simp)

#print axioms relation
#print axioms unipotent
#print axioms pairs16
#print axioms triple4
#print axioms noTriple8
#print axioms noPairs32
end LVII.Punctures

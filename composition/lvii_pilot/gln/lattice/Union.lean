import Support

/- A polarized set-union formula in the toric ring of the clone.
   The hypotheses describe the tested valuations and their top weights.
   No statement of the challenge is imported. -/
set_option autoImplicit false
set_option maxHeartbeats 1600000
noncomputable section

namespace LVII.Union
open Grand Grand.Chow Finset

variable {E : Type} [AddCommGroup E]

def wing (a : E) : Val E → ℝ := fun G => max (G a) 0
def joint (a b : E) := wing a ⊓ wing b

theorem wing_toric (a : E) : IsToric (wing a) := (isToric_unit a).sup .zero

theorem wing_nonneg (a : E) (G : Val E) : 0 ≤ wing a G := le_max_right _ _

theorem joint_toric (a b : E) : IsToric (joint a b) :=
  (wing_toric a).inf (wing_toric b)

theorem joint_nonneg (a b : E) (G : Val E) : 0 ≤ joint a b G :=
  le_min (wing_nonneg a G) (wing_nonneg b G)

theorem joint_vanish_left {a b : E} {G : Val E} (h : wing a G = 0) : joint a b G = 0 :=
  le_antisymm ((min_le_left _ _).trans_eq h) (joint_nonneg a b G)

theorem joint_swap (a b : E) : joint a b = joint b a := inf_comm _ _

theorem cross (a b : E) : of (wing a) * of (joint a b) = 0 := by
  rw [← of_sub_unit (wing_toric a) a]
  apply of_mul_of_eq_zero
  intro G
  rcases le_total (G a) 0 with h | h
  · exact Or.inr (joint_vanish_left (max_eq_right h))
  · left
    simp [wing,h]

theorem square (a b : E) :
    of (joint a b) * of (joint a b) = -(of (wing a) * of (wing b)) := by
  have h : (of (wing a) - of (joint a b)) * (of (wing b) - of (joint a b)) = 0 := by
    rw [← of_sub (wing_toric a) (joint_toric a b),
        ← of_sub (wing_toric b) (joint_toric a b)]
    apply of_mul_of_eq_zero
    intro G
    rcases le_total (wing a G) (wing b G) with h | h <;> simp [joint,h]
  have k : of (wing b) * of (joint a b) = 0 := by rw [joint_swap, cross]
  linear_combination h + cross a b + k

def Sees (L : Chow E →ₗ[ℝ] ℝ) (Ω : Set (Val E)) :=
  ∀ C, IsToric C → (∀ G ∈ Ω, C G = 0) → ∀ w, L (of C * w) = 0

theorem apart {L : Chow E →ₗ[ℝ] ℝ} {Ω : Set (Val E)} (s : Sees L Ω)
    {A B : Val E → ℝ} (a : IsToric A) (b : IsToric B)
    (pa : ∀ G, 0 ≤ A G) (pb : ∀ G, 0 ≤ B G)
    (dis : ∀ G ∈ Ω, A G = 0 ∨ B G = 0) : L (of A * of B) = 0 := by
  let C := A ⊓ B
  have c : IsToric C := a.inf b
  have van : ∀ G ∈ Ω, C G = 0 := by
    intro G g
    change min (A G) (B G) = 0
    rcases dis G g with h | h
    · rw [h, min_eq_left (pb G)]
    · rw [h, min_eq_right (pa G)]
  have split : (of A - of C) * (of B - of C) = 0 := by
    rw [← of_sub a c, ← of_sub b c]
    apply of_mul_of_eq_zero
    intro G
    rcases le_total (A G) (B G) with h | h <;> simp [C,h]
  calc
    _ = L ((of A - of C) * (of B - of C) + of C * (of A + of B - of C)) := by
      congr 1
      ring
    _ = 0 := by rw [map_add, split, map_zero, s C c van, zero_add]

variable {A B : Type}

def Separated (Ω : Set (Val E)) (a : A → E) : Prop :=
  ∀ i j, i ≠ j → ∀ G ∈ Ω, wing (a i) G = 0 ∨ wing (a j) G = 0

theorem axis_pair {L : Chow E →ₗ[ℝ] ℝ} {Ω : Set (Val E)} (s : Sees L Ω)
    {a : A → E} (sep : Separated Ω a) (i j : A) :
    L (of (wing (a i)) * of (wing (a j))) = 0 := by
  by_cases h : i = j
  · subst j
    rw [← sq, show of (wing (a i)) ^ 2 = 0 from of_posPart_sq (a i), map_zero]
  · exact apart s (wing_toric _) (wing_toric _) (wing_nonneg _) (wing_nonneg _) (sep i j h)

theorem axis_joint {L : Chow E →ₗ[ℝ] ℝ} {Ω : Set (Val E)} (s : Sees L Ω)
    {a : A → E} (sep : Separated Ω a) (i j : A) (b : E) :
    L (of (wing (a i)) * of (joint (a j) b)) = 0 := by
  by_cases h : i = j
  · subst j
    rw [cross, map_zero]
  apply apart s (wing_toric _) (joint_toric _ _) (wing_nonneg _) (joint_nonneg _ _)
  exact fun G g => (sep i j h G g).imp_right joint_vanish_left

structure Panel (A B E : Type) [AddCommGroup E] where
  a : A → E
  b : B → E
  L : Chow E →ₗ[ℝ] ℝ
  Ω : Set (Val E)
  weight : ℝ
  sees : Sees L Ω
  left : Separated Ω a
  right : Separated Ω b
  pair : ∀ i j, L (of (wing (a i)) * of (wing (b j))) = weight

namespace Panel
variable (P : Panel A B E)

def mark (p : A × B) : Chow E := of (joint (P.a p.1) (P.b p.2))

theorem off {p q : A × B} (h : p ≠ q) : P.L (P.mark p * P.mark q) = 0 := by
  apply apart P.sees (joint_toric _ _) (joint_toric _ _) (joint_nonneg _ _) (joint_nonneg _ _)
  intro G g
  by_cases i : p.1 = q.1
  · have j : p.2 ≠ q.2 := fun j => h (Prod.ext i j)
    rw [joint_swap, joint_swap (P.a q.1)]
    exact (P.right p.2 q.2 j G g).imp joint_vanish_left joint_vanish_left
  · exact (P.left p.1 q.1 i G g).imp joint_vanish_left joint_vanish_left

theorem on_mark (p : A × B) : P.L (P.mark p * P.mark p) = -P.weight := by
  unfold mark
  rw [square, map_neg, P.pair]

variable [Fintype A] [Fintype B]

def strip : Chow E :=
  (∑ i, of (wing (P.a i))) + ∑ j, of (wing (P.b j))

theorem strip_mark (p : A × B) : P.L (P.strip * P.mark p) = 0 := by
  have r (j : B) : P.L (of (wing (P.b j)) * P.mark p) = 0 := by
    unfold mark
    rw [joint_swap]
    exact axis_joint P.sees P.right _ _ _
  have l (i : A) : P.L (of (wing (P.a i)) * P.mark p) = 0 :=
    axis_joint P.sees P.left _ _ _
  simp [strip,add_mul,sum_mul,map_sum,l,r]

theorem strip_strip :
    P.L (P.strip * P.strip) = 2 * Fintype.card A * Fintype.card B * P.weight := by
  have rev (i : A) (j : B) :
      P.L (of (wing (P.b j)) * of (wing (P.a i))) = P.weight := by
    rw [mul_comm, P.pair]
  simp [strip, add_mul, mul_add, sum_mul, mul_sum, map_sum,
    axis_pair P.sees P.left, axis_pair P.sees P.right, P.pair, rev]
  ring

variable [DecidableEq A] [DecidableEq B]

def missing (X : Finset (A × B)) : Chow E := ∑ p ∈ Xᶜ, P.mark p

def diagram (X : Finset (A × B)) : Chow E := P.strip - P.missing X

theorem missing_missing (X Y : Finset (A × B)) :
    P.L (P.missing X * P.missing Y) = -(((X ∪ Y)ᶜ.card : ℝ) * P.weight) := by
  have one (p : A × B) : (∑ q ∈ Yᶜ, P.L (P.mark p * P.mark q)) =
      if p ∈ Yᶜ then -P.weight else 0 := by
    have e (q : A × B) : P.L (P.mark p * P.mark q) =
        if p = q then -P.weight else 0 := by
      by_cases h : p = q
      · simp [h, on_mark]
      · simp [h, off P h]
    simp_rw [e]
    simp
  unfold missing
  rw [sum_mul]
  simp only [mul_sum, map_sum, one]
  rw [← sum_filter]
  have h : Xᶜ.filter (fun p => p ∈ Yᶜ) = (X ∪ Y)ᶜ := by
    ext p
    simp
  rw [h, sum_const, nsmul_eq_mul, mul_neg]

theorem price (X Y : Finset (A × B)) :
    P.L (P.diagram X * P.diagram Y) =
      (Fintype.card A * (Fintype.card B : ℝ) + (X ∪ Y).card) * P.weight := by
  have vanish (Z : Finset (A × B)) : P.L (P.strip * P.missing Z) = 0 := by
    simp [missing, mul_sum, map_sum, strip_mark]
  unfold diagram
  rw [sub_mul, mul_sub, mul_sub, mul_comm (P.missing X) P.strip]
  simp only [map_sub, vanish, strip_strip, missing_missing]
  have e : (((X ∪ Y)ᶜ.card : ℝ) + (X ∪ Y).card) =
      Fintype.card A * (Fintype.card B : ℝ) := by
    exact_mod_cast (show (X ∪ Y)ᶜ.card + (X ∪ Y).card = Fintype.card A * Fintype.card B by
      rw [card_compl_add_card, Fintype.card_prod])
  linear_combination -P.weight * e

end Panel

#print axioms square
#print axioms apart
#print axioms Panel.price

end LVII.Union

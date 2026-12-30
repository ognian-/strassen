import Union

/- Realize the combinatorial diagram by the support of a finite exponent set.
   The two labels are already signed in Panel.a and Panel.b. -/
set_option autoImplicit false
set_option maxHeartbeats 2400000
noncomputable section

namespace LVII.Union
open Grand Grand.Chow Finset

variable {E A B : Type} [AddCommGroup E]

theorem active [Nonempty A] {a : A → E} {G : Val E} {Ω : Set (Val E)}
    (sep : Separated Ω a) (g : G ∈ Ω) :
    ∃ i, ∀ j, j ≠ i → wing (a j) G = 0 := by
  by_cases h : ∃ i, wing (a i) G ≠ 0
  · obtain ⟨i,p⟩ := h
    exact ⟨i, fun j n => (sep j i n G g).resolve_right p⟩
  · push Not at h
    exact ⟨Classical.arbitrary A, fun j _ => h j⟩

namespace Panel
variable [Fintype A] [Fintype B] [DecidableEq A] [DecidableEq B] [DecidableEq E]
variable (P : Panel A B E)

def vertices (X : Finset (A × B)) : Finset E :=
  insert 0 (univ.image P.a ∪ (univ.image P.b ∪ X.image (fun p => P.a p.1 + P.b p.2)))

omit [DecidableEq A] [DecidableEq B] in
theorem full (X : Finset (A × B)) : (P.vertices X).Nonempty := ⟨0, mem_insert_self ..⟩

def hull (X : Finset (A × B)) (G : Val E) : ℝ :=
  (P.vertices X).sup' (P.full X) G

omit [DecidableEq A] [DecidableEq B] in
theorem poly (X : Finset (A × B)) : IsPolytope (P.hull X) :=
  ⟨P.vertices X, P.full X, rfl⟩

def model (X : Finset (A × B)) : Val E → ℝ :=
  ((∑ i, wing (P.a i)) + ∑ j, wing (P.b j)) -
    ∑ p ∈ Xᶜ, joint (P.a p.1) (P.b p.2)

omit [DecidableEq E] in
theorem toric (X : Finset (A × B)) : IsToric (P.model X) :=
  ((IsToric.sum (fun _ _ => wing_toric _)).add (.sum (fun _ _ => wing_toric _))).sub
    (.sum fun _ _ => joint_toric _ _)

omit [DecidableEq E] in
theorem of_model (X : Finset (A × B)) : of (P.model X) = P.diagram X := by
  unfold model diagram strip missing mark
  have t₁ : ∀ i ∈ (univ : Finset A), IsToric (wing (P.a i)) := fun _ _ => wing_toric _
  have t₂ : ∀ j ∈ (univ : Finset B), IsToric (wing (P.b j)) := fun _ _ => wing_toric _
  have t₃ : ∀ p ∈ Xᶜ, IsToric (joint (P.a p.1) (P.b p.2)) := fun _ _ => joint_toric _ _
  rw [of_sub ((IsToric.sum t₁).add (.sum t₂)) (.sum t₃), of_add (.sum t₁) (.sum t₂),
      of_sum t₁, of_sum t₂, of_sum t₃]

omit [DecidableEq E] in
theorem model_at (X : Finset (A × B)) (G : Val E)
    (i : A) (j : B) (l : ∀ x, x ≠ i → wing (P.a x) G = 0)
    (r : ∀ y, y ≠ j → wing (P.b y) G = 0) :
    P.model X G = if (i,j) ∈ X then wing (P.a i) G + wing (P.b j) G
                  else max (wing (P.a i) G) (wing (P.b j) G) := by
  have z (p : A × B) (h : p ≠ (i,j)) : joint (P.a p.1) (P.b p.2) G = 0 := by
    by_cases q : p.1 = i
    · have n : p.2 ≠ j := fun e => h (Prod.ext q e)
      rw [joint_swap]
      exact joint_vanish_left (r _ n)
    exact joint_vanish_left (l _ q)
  have f : ∑ x, wing (P.a x) G = wing (P.a i) G :=
    sum_eq_single_of_mem i (mem_univ _) fun x _ h => l x h
  have s : ∑ y, wing (P.b y) G = wing (P.b j) G :=
    sum_eq_single_of_mem j (mem_univ _) fun y _ h => r y h
  simp only [model, Pi.sub_apply, Pi.add_apply, Finset.sum_apply, f, s]
  by_cases h : (i,j) ∈ X
  · rw [ite_eq_left h, sum_eq_zero, sub_zero]
    exact fun p m => z p (fun e => (mem_compl.mp m) (e.symm ▸ h))
  · rw [ite_eq_right h, sum_eq_single_of_mem (i,j) (mem_compl.mpr h) (fun p _ n => z p n)]
    rcases le_total (wing (P.a i) G) (wing (P.b j) G) with h | h <;> simp [joint,h]

theorem agree [Nonempty A] [Nonempty B] (X : Finset (A × B))
    (G : Val E) (g : G ∈ P.Ω) : P.hull X G = P.model X G := by
  obtain ⟨i,l⟩ := active P.left g
  obtain ⟨j,r⟩ := active P.right g
  rw [P.model_at X G i j l r]
  let u := wing (P.a i) G
  let v := wing (P.b j) G
  let L := if (i,j) ∈ X then u + v else max u v
  have nu : 0 ≤ u := wing_nonneg _ _
  have nv : 0 ≤ v := wing_nonneg _ _
  have ul : u ≤ L := by
    unfold L
    split
    · exact le_add_of_nonneg_right nv
    · exact le_max_left _ _
  have vl : v ≤ L := by
    unfold L
    split
    · exact le_add_of_nonneg_left nu
    · exact le_max_right _ _
  have aa (x) : G (P.a x) ≤ u := by
    by_cases e : x = i
    · subst x
      exact le_max_left _ _
    · exact (show G (P.a x) ≤ wing (P.a x) G from le_max_left ..).trans
        ((l x e).trans_le nu)
  have bb (y) : G (P.b y) ≤ v := by
    by_cases e : y = j
    · subst y
      exact le_max_left _ _
    · exact (show G (P.b y) ≤ wing (P.b y) G from le_max_left ..).trans
        ((r y e).trans_le nv)
  change P.hull X G = L
  apply le_antisymm
  · apply sup'_le
    intro w m
    simp only [vertices, mem_insert, mem_union, mem_image, mem_univ, true_and] at m
    rcases m with e | ⟨x, e⟩ | ⟨y, e⟩ | ⟨⟨x,y⟩,h,e⟩
    · exact e.symm ▸ (map_zero G).trans_le (nu.trans ul)
    · exact e ▸ (aa x).trans ul
    · exact e ▸ (bb y).trans vl
    subst w
    rw [map_add]
    by_cases ex : x = i
    · by_cases ey : y = j
      · subst x
        subst y
        simpa [L,h] using add_le_add (aa i) (bb j)
      · have y0 : G (P.b y) ≤ 0 := le_max_left _ _ |>.trans_eq (r y ey)
        exact (add_le_of_nonpos_right y0).trans ((aa x).trans ul)
    · have x0 : G (P.a x) ≤ 0 := le_max_left _ _ |>.trans_eq (l x ex)
      exact (add_le_of_nonpos_left x0).trans ((bb y).trans vl)
  · have m (x) (w : x ∈ P.vertices X) : G x ≤ P.hull X G := le_sup' G w
    have t : 0 ≤ P.hull X G := by simpa using m 0 (mem_insert_self ..)
    have h₁ := m (P.a i) (by simp [vertices])
    have h₂ := m (P.b j) (by simp [vertices])
    have h₃ : u ≤ P.hull X G := max_le h₁ t
    have h₄ : v ≤ P.hull X G := max_le h₂ t
    unfold L
    split
    next h =>
      have h₅ := m (P.a i + P.b j) (mem_insert_of_mem (mem_union_right _
        (mem_union_right _ (mem_image_of_mem _ h))))
      rw [map_add] at h₅
      unfold u v wing
      rcases le_total (G (P.a i)) 0 with l | l <;>
        rcases le_total (G (P.b j)) 0 with r | r <;> simp [l,r] <;> linarith
    next => exact max_le h₃ h₄

theorem read [Nonempty A] [Nonempty B] (X : Finset (A × B)) (w : Chow E) :
    P.L (of (P.hull X) * w) = P.L (P.diagram X * w) := by
  have f := P.sees _ ((P.poly X).toric.sub (P.toric X))
    (fun G g => sub_eq_zero.mpr (P.agree X G g)) w
  rw [of_sub (P.poly X).toric (P.toric X), P.of_model, sub_mul, map_sub] at f
  exact sub_eq_zero.mp f

theorem hull_union [Nonempty A] [Nonempty B] (X Y : Finset (A × B)) :
    P.L (of (P.hull X) * of (P.hull Y)) =
      (Fintype.card A * (Fintype.card B : ℝ) + (X ∪ Y).card) * P.weight := by
  rw [P.read X, mul_comm, P.read Y, mul_comm, P.price]

end Panel

#print axioms Panel.agree
#print axioms Panel.hull_union

end LVII.Union

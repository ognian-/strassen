import Challenge

/- A conditional use of the public statements. All three are explicit
   hypotheses. The geometric surface and dimension must be supplied. -/
set_option autoImplicit false
set_option maxHeartbeats 3200000
set_option backward.isDefEq.respectTransparency false
noncomputable section
namespace LVII.Jacobian

open AlgebraicGeometry Matrix
open AutomorphicRepresentation (Fam)
open MainClauses.AbelianCuspForms (AbelianVariety)
open MainClauses.ArithmeticGeometry
open MainClauses.ArithmeticGeometry.Model (Isobaric)
open MainClauses.ArithmeticGeometry.FunctorialOperations
open SectionsAndComplements.Close.FunctorialLifts
open LocalCorrespondence (ArtinMapFamily EpsilonFactorFunction Rec IsLocalLanglandsData)

variable {F : Type} [Field F] [NumberField F]
  {a : ArtinMapFamily} {ε : EpsilonFactorFunction} {R : Rec}

theorem examples (h : type_of% @Results.functoriality_all_representations) :
    MainClauses.ArithmeticGeometry.FunctorialOperations.Examples :=
  h.2.1.1.2.1.2.2.2.1

theorem enlarge {n : ℕ} {ψ : Fam F n} {u : Set ℝ}
    (h : Isobaric R ψ u) : Isobaric R ψ .univ := by
  obtain ⟨s,m,σ,x,hs,Y,hm,_,hx,hy,he⟩ := h
  exact ⟨s,m,σ,x,hs,Y,hm,fun _ => Set.mem_univ _,hx,hy,he⟩

def Package (ε : EpsilonFactorFunction) (R : Rec) (A : AbelianVariety F) : Prop :=
  ∃ (ψ : Fam F 4) (D : MainClauses.ArithmeticGeometry.Field.Factors F),
    AbelGeometry.IsEtaleModular ε R A 2 ψ D ∧ Isobaric R ψ {-1/2} ∧ Model.Algebraic ψ ∧
    ∃ (r : GL (Fin 4) ℂ →* GL (Fin 6) ℂ) (χ : Fam F 6),
      IsExteriorPower 2 r ∧ IsAlgebraic r ∧ HasDegree r 2 ∧
      IsLift r ψ χ ∧ Isobaric R χ {-1} ∧
      (∀ η, IsLift r ψ η ↔ χ.Iso η) ∧
      (∀ η, IsLift r ψ η ↔ Isobaric R η .univ ∧ IsWeakLift r ψ η)

theorem exterior (A : AbelianVariety F) (dim : topologicalKrullDim A.X.left = (2 : ℕ))
    (l : IsLocalLanglandsData a ε R)
    (hm : type_of% @Results.weights_zero_one_iff_abelian_varieties)
    (ht : type_of% @Results.functoriality_all_representations) :
    Package ε R A := by
  have ma : AbelGeometry.Modularity ε R F := (hm.2.1 a ε R l F).1.2.1
  obtain ⟨g,ψ,D,h⟩ := ma A
  have hg : g = 2 := by exact_mod_cast h.modular.dimension.symm.trans dim
  subst g
  have hψ : Isobaric R ψ {-1/2} := by simpa using h.modular.main.main.isobaric.1
  have hex : Named 4 6 2 (IsExteriorPower 2) := (examples ht 4 2).2.1
  obtain ⟨r, hr⟩ := hex.1
  obtain ⟨-, ha, hd⟩ := hex.2 6 r hr
  have lift : Lifts R F := (ht.2.2.1.1 a ε R l F).2.1
  have H := lift 4 6 r ψ ha (enlarge hψ)
  obtain ⟨χ,hχ⟩ := H.1
  have idχ : χ.Iso χ := ⟨fun _ => ⟨1,by simp,fun _ => by simp⟩,fun _ => ⟨.refl _⟩⟩
  have ok := (hχ χ).2 idχ
  have scale := ((H.2.2 χ).2 ok).2.1 (-1/2) 2 hd
  refine ⟨ψ,D,h,hψ,h.modular.main.main.isobaric.2,r,χ,hr,ha,hd,ok,?_,hχ,fun η => (H.2.2 η).1⟩
  simpa only [show ((2 : ℤ) : ℝ) * (-1/2) = -1 by norm_num] using scale.1 hψ

theorem one_choice (A : AbelianVariety F)
    (dim : topologicalKrullDim A.X.left = (2 : ℕ))
    (hw : type_of% @Results.words)
    (hm : type_of% @Results.weights_zero_one_iff_abelian_varieties)
    (ht : type_of% @Results.functoriality_all_representations) :
    ∃ a ε R, IsLocalLanglandsData a ε R ∧ Package ε R A := by
  obtain ⟨a,ε,R,l⟩ := hw.2.1.2.2.1
  exact ⟨a,ε,R,l,exterior A dim l hm ht⟩

#print axioms examples
#print axioms enlarge
#print axioms exterior
#print axioms one_choice

end LVII.Jacobian

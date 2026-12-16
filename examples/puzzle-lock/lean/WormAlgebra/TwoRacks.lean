import WormAlgebra.Regret
/-!
# Section 9: two cross racks, five worms

Rack one: A always, S for its first 30 mm, C after that. Rack two: B
always, D for its first 20 mm, S after that. Both racks travel 60 mm.
Lengths are in millimetres.
-/

namespace WormAlgebra.TwoRacks

inductive Rack | one | two
  deriving DecidableEq

inductive Worm | A | B | C | D | S
  deriving DecidableEq

def eng (p : Rack → Int) : Worm → Rack → Prop
  | .A, .one => True
  | .S, .one => p .one < 30
  | .C, .one => 30 ≤ p .one
  | .B, .two => True
  | .D, .two => p .two < 20
  | .S, .two => 20 ≤ p .two
  | _, _ => False

def design : Design Worm Rack where
  eng := eng
  inside p := ∀ r, 0 ≤ p r ∧ p r ≤ 60

/-- The racks at `a` and `b`. -/
def at_ (a b : Int) : Rack → Int
  | .one => a
  | .two => b

/-- At most two knobs turn. -/
def TwoHands (t : Worm → Int) : Prop := ∃ u v, ∀ w, w ≠ u → w ≠ v → t w = 0

/-- At most one knob turns. -/
def OneHand (t : Worm → Int) : Prop := ∃ u, ∀ w, w ≠ u → t w = 0

/-- Some rack moves. -/
def Moves (p q : Rack → Int) : Prop := p .one ≠ q .one ∨ p .two ≠ q .two

/-- The shaded cell: both racks have teeth in S. In it, every step
that moves anything turns A, S and B, three hands (Theorem 1), and
goes along the diagonal (Theorem 2). -/
theorem three_hands_in_the_shaded_cell {p q : Rack → Int} {t : Worm → Int}
    (st : Step design p q t) (h1 : low p q .one < 30) (h2 : 20 ≤ low p q .two) (mv : Moves p q) :
    t .A ≠ 0 ∧ t .S ≠ 0 ∧ t .B ≠ 0 ∧ q .one - p .one = q .two - p .two := by
  obtain ⟨_, _, _, ax⟩ := st
  have a := ax .A .one trivial
  have s1 := ax .S .one h1
  have s2 := ax .S .two h2
  have b := ax .B .two trivial
  simp only [motion, Moves] at a s1 s2 b mv
  omega

/-- The hand number is at least 2: one hand never moves anything, from
anywhere. Rack one is always in A and in S or C; rack two always in
B and in D or S. -/
theorem one_hand_moves_nothing {p q : Rack → Int} {t : Worm → Int}
    (st : Step design p q t) (one : OneHand t) : ¬ Moves p q := by
  obtain ⟨_, _, _, ax⟩ := st
  obtain ⟨u, hu⟩ := one
  have a := ax .A .one trivial
  have b := ax .B .two trivial
  intro mv
  simp only [motion, Moves] at a b mv
  by_cases h1 : low p q .one < 30 <;> by_cases h2 : low p q .two < 20
  all_goals first
    | have s := ax .S .one (by simpa [design, eng] using h1)
    | have s := ax .C .one (by simp [design, eng]; omega)
  all_goals first
    | have d := ax .D .two (by simpa [design, eng] using h2)
    | have d := ax .S .two (by simp [design, eng]; omega)
  all_goals simp only [motion] at s d
  all_goals cases u
  all_goals
    (try have := hu .A (by decide)); (try have := hu .B (by decide)); (try have := hu .C (by decide))
    (try have := hu .D (by decide)); (try have := hu .S (by decide))
    omega

/-- Two hands at a time suffice to get from `p` to `q`. -/
inductive TwoHanded : (Rack → Int) → (Rack → Int) → Prop
  | refl (p : Rack → Int) : TwoHanded p p
  | tail {p q s : Rack → Int} (t : Worm → Int) :
      TwoHanded p q → Step design q s t → TwoHands t → TwoHanded p s

/-- Rack one all the way out, two hands at a time: A with S, then A with C. -/
theorem rack_one_first (i : Nat) (hi : i ≤ 60) : TwoHanded (at_ 0 0) (at_ i 0) := by
  induction i with
  | zero => exact .refl _
  | succ i ih =>
    refine .tail (fun | .A => 1 | .S => if (i : Int) < 30 then 1 else 0
                      | .C => if (i : Int) < 30 then 0 else 1 | _ => 0) (ih (by omega)) ?_ ?_
    · refine ⟨fun r => ?_, fun r => ?_, fun r => ?_, fun w r e => ?_⟩
      · cases r <;> simp [at_] <;> omega
      · cases r <;> simp [at_] <;> omega
      · cases r <;> simp [at_] <;> omega
      · cases w <;> cases r <;> simp [design, eng, low, at_, motion] at e ⊢ <;>
          first | omega | (split <;> omega)
    · exact ⟨.A, if (i : Int) < 30 then .S else .C, fun w h1 h2 => by
        cases w <;> simp_all <;> split <;> simp_all⟩

/-- Then rack two, two hands at a time: B with D, then B with S. -/
theorem then_rack_two (j : Nat) (hj : j ≤ 60) : TwoHanded (at_ 0 0) (at_ 60 j) := by
  induction j with
  | zero => exact rack_one_first 60 (by omega)
  | succ j ih =>
    refine .tail (fun | .B => 1 | .D => if (j : Int) < 20 then 1 else 0
                      | .S => if (j : Int) < 20 then 0 else 1 | _ => 0) (ih (by omega)) ?_ ?_
    · refine ⟨fun r => ?_, fun r => ?_, fun r => ?_, fun w r e => ?_⟩
      · cases r <;> simp [at_] <;> omega
      · cases r <;> simp [at_] <;> omega
      · cases r <;> simp [at_] <;> omega
      · cases w <;> cases r <;> simp [design, eng, low, at_, motion] at e ⊢ <;>
          first | omega | (split <;> omega)
    · exact ⟨.B, if (j : Int) < 20 then .D else .S, fun w h1 h2 => by
        cases w <;> simp_all <;> split <;> simp_all⟩

/-- **The hand number is 2.** Two hands open both racks, taking rack
one out first; one hand never moves anything. -/
theorem hand_number_two :
    TwoHanded (at_ 0 0) (at_ 60 60) ∧
    ∀ p q t, Step design p q t → OneHand t → ¬ Moves p q :=
  ⟨then_rack_two 60 (by omega), fun _ _ _ st one => one_hand_moves_nothing st one⟩

end WormAlgebra.TwoRacks

/-!
# Sections 1 to 4: the axiom, Lemma 1, Theorems 1 and 2

A *mesh* says which worm has teeth of which rack in its thread, at one
moment. A *motion* says how far each worm turns and each rack slides,
both measured along the rack, so that one lead of slide is one turn.
Lengths are whole numbers of some small unit: nothing below needs
fractions, and core Lean has no real numbers.
-/

namespace WormAlgebra

/-- How far each worm turns and each rack slides, in the same unit of length. -/
structure Motion (W R : Type) where
  turn : W → Int
  slide : R → Int

/-- **The axiom.** Worms move racks; racks move nothing. A rack with
teeth in a worm's thread slides exactly as far as the worm turns. -/
def Obeys {W R : Type} (eng : W → R → Prop) (m : Motion W R) : Prop :=
  ∀ w r, eng w r → m.slide r = m.turn w

/-- One consequence of the axiom, said the other way round: a worm that
does not turn holds every rack in its thread, whatever pushes on it. -/
theorem racks_move_nothing {W R : Type} {eng : W → R → Prop} {m : Motion W R}
    (h : Obeys eng m) {w : W} {r : R} (e : eng w r) (still : m.turn w = 0) :
    m.slide r = 0 := by
  rw [h w r e, still]

/-- **Lemma 1 (the lead cancels).** Every rack in one worm's thread
moves the same way at the same rate. -/
theorem lead_cancels {W R : Type} {eng : W → R → Prop} {m : Motion W R}
    (h : Obeys eng m) {w : W} {r₁ r₂ : R} (e₁ : eng w r₁) (e₂ : eng w r₂) :
    m.slide r₁ = m.slide r₂ := by
  rw [h w r₁ e₁, h w r₂ e₂]

/-- A dot in the drawing of section 4: a worm or a rack. -/
inductive Node (W R : Type) where
  | worm (w : W)
  | rack (r : R)

/-- How far a dot moves. -/
def Node.moves {W R : Type} (m : Motion W R) : Node W R → Int
  | .worm w => m.turn w
  | .rack r => m.slide r

/-- A line in the drawing: an engagement, read either way. -/
def Line {W R : Type} (eng : W → R → Prop) : Node W R → Node W R → Prop
  | .worm w, .rack r => eng w r
  | .rack r, .worm w => eng w r
  | _, _ => False

/-- Two dots are in the same **group** when lines join them. -/
inductive SameGroup {W R : Type} (eng : W → R → Prop) : Node W R → Node W R → Prop
  | refl (a : Node W R) : SameGroup eng a a
  | tail {a b c : Node W R} : SameGroup eng a b → Line eng b c → SameGroup eng a c

theorem line_moves {W R : Type} {eng : W → R → Prop} {m : Motion W R}
    (h : Obeys eng m) : ∀ {a b : Node W R}, Line eng a b → a.moves m = b.moves m
  | .worm w, .rack r, e => (h w r e).symm
  | .rack r, .worm w, e => h w r e
  | .worm _, .worm _, e => e.elim
  | .rack _, .rack _, e => e.elim

/-- A group moves as one: every dot of it by the same amount. -/
theorem group_moves_as_one {W R : Type} {eng : W → R → Prop} {m : Motion W R}
    (h : Obeys eng m) {a b : Node W R} (g : SameGroup eng a b) : a.moves m = b.moves m := by
  induction g with
  | refl => rfl
  | tail _ l ih => rw [ih, line_moves h l]

/-- **Theorem 1 (It Takes All).** A group moves only if every worm in it
turns, all at matching rates: if anything in the group moves by `d`,
every worm in the group turns by `d`. -/
theorem it_takes_all {W R : Type} {eng : W → R → Prop} {m : Motion W R}
    (h : Obeys eng m) {a : Node W R} {w : W} (g : SameGroup eng a (.worm w)) :
    m.turn w = a.moves m :=
  (group_moves_as_one h g).symm

/-- Theorem 1, said as the paper says it last: no worm may abstain. One
worm that does not turn holds its whole group. -/
theorem no_worm_may_abstain {W R : Type} {eng : W → R → Prop} {m : Motion W R}
    (h : Obeys eng m) {w : W} {x : Node W R} (g : SameGroup eng (.worm w) x)
    (abstains : m.turn w = 0) : x.moves m = 0 := by
  rw [← group_moves_as_one h g]; exact abstains

/-- It Takes Two: one rack, two worms, both with teeth of it in their
threads. The bolt moves only if both knobs turn, and by as much as it
moves: two hands. -/
theorem it_takes_two {m : Motion Bool Unit} (h : Obeys (fun _ _ => True) m) (moves : m.slide () ≠ 0) :
    m.turn true ≠ 0 ∧ m.turn false ≠ 0 ∧ m.turn true = m.turn false := by
  have a := h true () trivial
  have b := h false () trivial
  omega

/-- **Theorem 2 (Rigid Company).** While two racks are in the same
group, the difference of their positions does not change. -/
theorem rigid_company {W R : Type} {eng : W → R → Prop} {m : Motion W R}
    (h : Obeys eng m) (pos : R → Int) {r₁ r₂ : R} (g : SameGroup eng (.rack r₁) (.rack r₂)) :
    (pos r₁ + m.slide r₁) - (pos r₂ + m.slide r₂) = pos r₁ - pos r₂ := by
  have := group_moves_as_one h g
  simp only [Node.moves] at this
  omega

end WormAlgebra

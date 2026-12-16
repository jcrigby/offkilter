import WormAlgebra.Axiom
/-!
# Sections 5 and 10: No Regrets, Nobody's Hand, No Regrets Again

Now engagement depends on where the racks are. A **step** moves each
rack by at most one unit. During a step a rack sweeps one unit of its
length, from the lower of its two places, so which teeth are in which
thread is read at the lower place: `low p q`. This is the one choice
the model makes, and it is symmetric, which is the whole of Theorem 3.

A **design** gives the engagement at each place and the places the
racks may be (their travel).
-/

namespace WormAlgebra

structure Design (W R : Type) where
  eng : (R → Int) → W → R → Prop
  inside : (R → Int) → Prop

/-- The place a step is read at: each rack at the lower of its two places. -/
def low {R : Type} (p q : R → Int) : R → Int := fun r => min (p r) (q r)

theorem low_comm {R : Type} (p q : R → Int) : low p q = low q p := by
  funext r; simp only [low]; omega

/-- The motion of a step that turns the worms by `t` and takes the racks from `p` to `q`. -/
def motion {W R : Type} (p q : R → Int) (t : W → Int) : Motion W R :=
  ⟨t, fun r => q r - p r⟩

/-- A step: every rack moves at most one unit, stays inside its travel,
and the axiom holds for the engagement the step sweeps through. -/
def Step {W R : Type} (D : Design W R) (p q : R → Int) (t : W → Int) : Prop :=
  D.inside p ∧ D.inside q ∧ (∀ r, q r - p r ≤ 1 ∧ p r - q r ≤ 1) ∧
  Obeys (D.eng (low p q)) (motion p q t)

/-- **Theorem 3 (No Regrets).** Every step can be undone by the same
hands turning the other way. -/
theorem no_regrets {W R : Type} {D : Design W R} {p q : R → Int} {t : W → Int}
    (s : Step D p q t) : Step D q p (fun w => - t w) := by
  obtain ⟨hp, hq, unit, ax⟩ := s
  refine ⟨hq, hp, fun r => ⟨(unit r).2, (unit r).1⟩, fun w r e => ?_⟩
  have := ax w r (low_comm p q ▸ e)
  simp only [motion] at this ⊢; omega

/-- Where a solver can get to, by steps. -/
inductive Reach {W R : Type} (D : Design W R) : (R → Int) → (R → Int) → Prop
  | refl (p : R → Int) : Reach D p p
  | tail {p q s : R → Int} (t : W → Int) : Reach D p q → Step D q s t → Reach D p s

theorem Reach.head {W R : Type} {D : Design W R} {p q s : R → Int} (t : W → Int)
    (st : Step D p q t) (r : Reach D q s) : Reach D p s := by
  induction r with
  | refl => exact .tail t (.refl _) st
  | tail t' _ st' ih => exact .tail t' ih st'

theorem Reach.symm {W R : Type} {D : Design W R} {p q : R → Int} (r : Reach D p q) :
    Reach D q p := by
  induction r with
  | refl => exact .refl _
  | tail t _ st ih => exact Reach.head _ (no_regrets st) ih

theorem Reach.trans {W R : Type} {D : Design W R} {p q s : R → Int}
    (a : Reach D p q) (b : Reach D q s) : Reach D p s := by
  induction b with
  | refl => exact a
  | tail t _ st ih => exact .tail t ih st

/-- Theorem 3, second sentence: a design that opens from the start
opens from anywhere a solver can get to. -/
theorem opens_from_anywhere {W R : Type} {D : Design W R} {start goal here : R → Int}
    (opens : Reach D start goal) (got : Reach D start here) : Reach D here goal :=
  got.symm.trans opens

/-! ## Section 10: knobs that push

A **switch** is a push-push knob; `clutch w = some k` says worm `w`'s
knob is switch `k`. A worm whose switch is out is turned by nobody: it
does not turn. A **button** is a switch no worm has. An **interlock**
says when a switch may be pushed; it may look at the racks and at
other switches, never at its own.
-/

/-- A state: where the racks are and which switches are in. -/
structure State (R K : Type) where
  pos : R → Int
  on : K → Bool

structure SwitchedDesign (W R K : Type) [DecidableEq K] extends Design W R where
  clutch : W → Option K
  interlock : K → State R K → Prop
  /-- No interlock reads its own switch. -/
  blind : ∀ k s b, interlock k s ↔ interlock k ⟨s.pos, fun j => if j = k then b else s.on j⟩

/-- A worm that nobody can reach does not turn. -/
def Respects {W R K : Type} (clutch : W → Option K) (on : K → Bool) (m : Motion W R) : Prop :=
  ∀ w k, clutch w = some k → on k = false → m.turn w = 0

/-- **Theorem 7 (Nobody's Hand).** A group containing a worm whose
switch is out does not move, however many hands are offered: nothing
is assumed about any other worm's turning. -/
theorem nobodys_hand {W R K : Type} {eng : W → R → Prop} {clutch : W → Option K}
    {on : K → Bool} {m : Motion W R} (h : Obeys eng m) (r : Respects clutch on m)
    {w : W} {k : K} (c : clutch w = some k) (out : on k = false)
    {x : Node W R} (g : SameGroup eng (.worm w) x) : x.moves m = 0 :=
  no_worm_may_abstain h g (r w k c out)

/-- Push switch `k`. -/
def flip {K : Type} [DecidableEq K] (on : K → Bool) (k : K) : K → Bool :=
  fun j => if j = k then !on k else on j

theorem flip_flip {K : Type} [DecidableEq K] (on : K → Bool) (k : K) : flip (flip on k) k = on := by
  funext j; by_cases h : j = k <;> simp [flip, h]

/-- A move: a step with the switches as they are, or a push. -/
inductive Move {W R K : Type} [DecidableEq K] (D : SwitchedDesign W R K) :
    State R K → State R K → Prop
  | turn {s : State R K} {q : R → Int} (t : W → Int) :
      Step D.toDesign s.pos q t → Respects D.clutch s.on (motion s.pos q t) →
      Move D s ⟨q, s.on⟩
  | push {s : State R K} (k : K) : D.interlock k s → Move D s ⟨s.pos, flip s.on k⟩

/-- **Theorem 8 (No Regrets, Again).** Every move can be taken back:
a turn by the same hands the other way, a push by pushing again. -/
theorem no_regrets_again {W R K : Type} [DecidableEq K] {D : SwitchedDesign W R K}
    {s s' : State R K} (mv : Move D s s') : Move D s' s := by
  cases mv with
  | turn t st resp =>
    refine .turn (fun w => - t w) (no_regrets st) ?_
    intro w k c out
    have := resp w k c out
    simp only [motion] at this ⊢
    omega
  | push k il =>
    -- whatever allowed the push still holds afterwards, since the interlock cannot see its own switch
    have il' : D.interlock k ⟨s.pos, flip s.on k⟩ := by
      exact (D.blind k s (!s.on k)).mp il
    have := Move.push (D := D) k il'
    simpa [flip_flip] using this

end WormAlgebra

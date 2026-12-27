import WormAlgebra.Axiom
/-!
# Section 11: plungers

A plunger is a rack the hand pushes, in mesh with a spur gear on a
worm's shaft. A spur gear drives both ways, so in the drawing of
section 4 the plunger is one more rack joined to its worm, and the
axiom's equation holds for it as for any rack in the thread: it moves
exactly as its worm turns. (Lengths are in the bolt's units, so the
gear ratio is 1; `plungers.py` has the real one, 3.6.) Nothing new is
assumed, and nothing new is needed: the results below are Theorems 1
and 2 applied to the reader's lock.

The lock: a bolt in two worms, A (`true`) and B (`false`), each turned
by its own plunger.
-/

namespace WormAlgebra.Plungers

/-- The bars: the bolt and the two plungers. -/
inductive Bar where
  | bolt
  | plungerA
  | plungerB
  deriving DecidableEq

/-- Who meshes with whom: each worm with the bolt and with its own plunger. -/
def lock : Bool → Bar → Prop
  | _, .bolt => True
  | true, .plungerA => True
  | false, .plungerB => True
  | _, _ => False

/-- The two plungers are in one group: plunger A, worm A, the bolt, worm B,
plunger B. -/
theorem plungers_in_one_group : SameGroup lock (.rack .plungerA) (.rack .plungerB) :=
  .tail (.tail (.tail (.tail (.refl _) (show Line lock (.rack .plungerA) (.worm true) from trivial))
    (show Line lock (.worm true) (.rack .bolt) from trivial))
    (show Line lock (.rack .bolt) (.worm false) from trivial))
    (show Line lock (.worm false) (.rack .plungerB) from trivial)

/-- **Theorem 9 (Level Plungers).** The two plungers stay level: whatever
one has gone in, so has the other. This is Theorem 2, with the plungers
as the two racks. -/
theorem plungers_stay_level {m : Motion Bool Bar} (h : Obeys lock m) (pos : Bar → Int) :
    (pos .plungerA + m.slide .plungerA) - (pos .plungerB + m.slide .plungerB) = pos .plungerA - pos .plungerB :=
  rigid_company h pos plungers_in_one_group

/-- A plunger pressed alone goes nowhere: if B stays out, A cannot go in,
and nor can the bolt. This is Theorem 1: plunger B's hand abstains. -/
theorem a_plunger_alone {m : Motion Bool Bar} (h : Obeys lock m) (still : m.slide .plungerB = 0) :
    m.slide .plungerA = 0 ∧ m.slide .bolt = 0 := by
  have a := h true .plungerA trivial
  have b := h true .bolt trivial
  have c := h false .bolt trivial
  have d := h false .plungerB trivial
  omega

/-- It takes two plungers: the bolt moves exactly as far as each plunger
goes in, so it moves only if both do. -/
theorem it_takes_two_plungers {m : Motion Bool Bar} (h : Obeys lock m) :
    m.slide .plungerA = m.slide .bolt ∧ m.slide .plungerB = m.slide .bolt := by
  have a := h true .plungerA trivial
  have b := h true .bolt trivial
  have c := h false .bolt trivial
  have d := h false .plungerB trivial
  omega

end WormAlgebra.Plungers

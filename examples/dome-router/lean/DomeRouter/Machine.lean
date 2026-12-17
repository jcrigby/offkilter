import DomeRouter.Linkage
/-!
# The jig's numbers: the radii, the changeover, the shims, the bit

Lengths in 0.0001 mm, so that every number in `../build.py` is whole.
Heights are above the pocket's floor; `x` runs between the uprights.
-/

namespace DomeRouter

/-- The bit's ball: 1/16 inch. -/
def ball : Int := 15875
/-- The links: hanging for the dish, standing for the face. -/
def linkConcave : Int := 584125
def linkConvex : Int := 630875
/-- The router unit, the same in both: the carriage's first pin is
30 mm to one side of the bit's axis and 100 mm above the ball. -/
def router : Pt := ⟨300000, 0, -1000000⟩

/-- The concave set-up: the links hang from the upright's top holes. -/
def concave : Linkage := ⟨⟨-300000, 0, 1665400⟩, ⟨300000, 0, 1665400⟩, router⟩
/-- The convex set-up: longer links stand on the lower holes. -/
def convex : Linkage := ⟨⟨-300000, 0, 494600⟩, ⟨300000, 0, 494600⟩, router⟩

/-- **The changeover.** The router is never moved. Only the links. -/
theorem the_router_is_never_moved : concave.k = convex.k := rfl

/-- Both centres are on the turntable's axis: 66.54 mm above the
pocket's floor for the dish, 50.54 below it for the face. -/
theorem centres_on_the_axis :
    concave.centre = ⟨0, 0, 665400⟩ ∧ convex.centre = ⟨0, 0, -505400⟩ := by decide

/-- **Concave, R 60.** The centre is above the work, so the face is the
far side of the ball: link and ball, 58.4125 and 1.5875. -/
theorem concave_sixty : linkConcave + ball = 600000 := by decide

/-- **Convex, R 61.5.** The centre is below, so the face is the near
side of the ball. -/
theorem convex_sixty_one_and_a_half : linkConvex - ball = 615000 := by decide

/-- The difference is the wood. One and a half millimetres. -/
theorem the_wood_is_one_and_a_half : (linkConvex - ball) - (linkConcave + ball) = 15000 := by decide

/-- The blank's thickness, and a shim's. -/
def blankT : Int := 80000
def shimT : Int := 20000

/-- The dish's deepest point, links upright, as a height above the
pocket's floor: the centre less the radius. `e` is how much further
the bit stands out of the collet than it should. -/
def dishLow (e : Int) : Int := concave.centre.z - e - (linkConcave + ball)
/-- The face's highest point, likewise. -/
def faceHigh (e : Int) : Int := convex.centre.z - e + (linkConvex - ball)

/-- Set right, the ball's bottom stands 6.54 mm over the pocket's
floor for the dish (the gauge's height), and the face's top 10.96. -/
theorem the_gauges : dishLow 0 = 65400 ∧ faceHigh 0 = 109600 := by decide

/-- How deep the dish is in a blank on `n` shims, from its top. -/
def dishDepth (e n : Int) : Int := n * shimT + blankT - dishLow e

/-- **One more shim each pass**, two millimetres deeper each time. -/
theorem one_more_shim (e n : Int) : dishDepth e (n + 1) = dishDepth e n + 20000 := by
  simp only [dishDepth, shimT, Int.add_mul, Int.one_mul]; omega

/-- On both shims the dish is 5.46 deep at its middle. -/
theorem dish_on_two_shims : dishDepth 0 2 = 54600 := by decide

/-- The wood left at the middle of a face, the dish cut on `n` shims and
the face on `n'`: turned over, the dish's deepest point is `dishDepth`
over the stack, and the face is cut down to `faceHigh`. -/
def wood (e n n' : Int) : Int := faceHigh e - (n' * shimT + dishDepth e n)

/-- **Both on two shims: one and a half millimetres.** -/
theorem wood_on_two_shims : wood 0 2 2 = 15000 := by decide

/-- **A bit set wrong counts twice.** It makes the dish deeper and the
face lower by as much: the wood is thinner by twice the error, so a
bit 0.75 mm too far out leaves none. This is why it is set with a
gauge, and set once. -/
theorem the_bit_counts_twice (e : Int) : wood e 2 2 = 15000 - 2 * e := by
  simp only [wood, dishDepth, faceHigh, dishLow, shimT, blankT, linkConvex, linkConcave, ball,
    centres_on_the_axis.1, centres_on_the_axis.2]
  omega

/-- And a shim counts once in each set-up: every 2 mm shim more, in
either, is 2 mm less wood. -/
theorem a_shim_counts_once (n n' : Int) : wood 0 n n' = 95000 - (n + n') * 20000 := by
  simp only [wood, dishDepth, faceHigh, dishLow, shimT, blankT, linkConvex, linkConcave, ball,
    centres_on_the_axis.1, centres_on_the_axis.2, Int.add_mul]
  omega

end DomeRouter

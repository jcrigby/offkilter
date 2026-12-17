/-!
# The only theorem in the film, and it is about squares

The blank is a square 60 mm across; the pocket 60.2. In 0.0001 mm,
half of each. A blank's place in the pocket is the offset `o` of its
middle from the turntable's axis.
-/

namespace DomeRouter

abbrev half : Int := 300000
abbrev halfPocket : Int := 301000

/-- `q` is inside the square `2h` across centred at `o`. -/
def InSquare (h : Int) (o q : Int × Int) : Prop :=
  o.1 - h ≤ q.1 ∧ q.1 ≤ o.1 + h ∧ o.2 - h ≤ q.2 ∧ q.2 ≤ o.2 + h

/-- The blank at `o` is in the pocket. -/
def Fits (o : Int × Int) : Prop := ∀ q, InSquare half o q → InSquare halfPocket (0, 0) q

/-- A blank fits wherever its middle is within 0.1 mm of the axis each
way, and only there. -/
theorem fits_iff (o : Int × Int) :
    Fits o ↔ -1000 ≤ o.1 ∧ o.1 ≤ 1000 ∧ -1000 ≤ o.2 ∧ o.2 ≤ 1000 := by
  constructor
  · intro h
    have lo := h (o.1 - half, o.2 - half)
    have hi := h (o.1 + half, o.2 + half)
    simp only [InSquare, half, halfPocket] at lo hi
    omega
  · intro b q
    simp only [InSquare, half, halfPocket]
    omega

/-- Where `q` goes when the blank is turned over about the line through
its middle, along `y`. -/
def over (o q : Int × Int) : Int × Int := (2 * o.1 - q.1, q.2)

/-- **A square fits its pocket either way up.** Turned over, a blank
fills the same square it did: it still fits, still centred. -/
theorem either_way_up (o q : Int × Int) : InSquare half o (over o q) ↔ InSquare half o q := by
  simp only [InSquare, over, half]; omega

theorem still_fits (o : Int × Int) (h : Fits o) (q : Int × Int) (hq : InSquare half o q) :
    InSquare halfPocket (0, 0) (over o q) :=
  h _ ((either_way_up o q).2 hq)

/-- So the face is concentric with the dish within 0.2 mm each way,
whichever way the blank dropped in each time. -/
theorem dish_and_face_concentric (o₁ o₂ : Int × Int) (h₁ : Fits o₁) (h₂ : Fits o₂) :
    o₁.1 - o₂.1 ≤ 2000 ∧ o₂.1 - o₁.1 ≤ 2000 ∧ o₁.2 - o₂.2 ≤ 2000 ∧ o₂.2 - o₁.2 ≤ 2000 := by
  rw [fits_iff] at h₁ h₂; omega

end DomeRouter

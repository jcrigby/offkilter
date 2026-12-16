/-!
# The parallelogram, the circle, the sphere

Points are whole numbers of some small unit: core Lean has no real
numbers, and nothing here needs them. A *linkage* is the jig's four
bars: two pivots on the upright, a carriage, and the router bolted to
it. Being a parallelogram means both links are the same vector `u`
at every moment; the swing is the choice of `u`.
-/

namespace DomeRouter

structure Pt where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq, Repr

instance : Add Pt := ⟨fun a b => ⟨a.x + b.x, a.y + b.y, a.z + b.z⟩⟩
instance : Sub Pt := ⟨fun a b => ⟨a.x - b.x, a.y - b.y, a.z - b.z⟩⟩

@[simp] theorem add_x (a b : Pt) : (a + b).x = a.x + b.x := rfl
@[simp] theorem add_y (a b : Pt) : (a + b).y = a.y + b.y := rfl
@[simp] theorem add_z (a b : Pt) : (a + b).z = a.z + b.z := rfl
@[simp] theorem sub_x (a b : Pt) : (a - b).x = a.x - b.x := rfl
@[simp] theorem sub_y (a b : Pt) : (a - b).y = a.y - b.y := rfl
@[simp] theorem sub_z (a b : Pt) : (a - b).z = a.z - b.z := rfl

theorem Pt.ext' {a b : Pt} (hx : a.x = b.x) (hy : a.y = b.y) (hz : a.z = b.z) : a = b := by
  cases a; cases b; simp_all

/-- A length squared. -/
def norm2 (v : Pt) : Int := v.x * v.x + v.y * v.y + v.z * v.z

/-- The distance from `a` to `b`, squared. -/
def dist2 (a b : Pt) : Int := norm2 (b - a)

/-- The jig: the upright's two pivots, and the router unit, as the
offset from the carriage's first pin to the centre of the bit's ball. -/
structure Linkage where
  p₁ : Pt
  p₂ : Pt
  k : Pt

/-- A point fixed to the carriage, `o` from its first pin, with both
links at `u`. -/
def Linkage.point (m : Linkage) (u o : Pt) : Pt := m.p₁ + u + o

def Linkage.pin₁ (m : Linkage) (u : Pt) : Pt := m.p₁ + u
def Linkage.pin₂ (m : Linkage) (u : Pt) : Pt := m.p₂ + u
def Linkage.ball (m : Linkage) (u : Pt) : Pt := m.point u m.k

/-- The centre of the ball's swing: where the ball would be if the
links had no length. Nothing is there. -/
def Linkage.centre (m : Linkage) : Pt := m.p₁ + m.k

/-- **The parallelogram.** The carriage's pins are always as far apart,
and the same way, as the upright's: the carriage never turns. -/
theorem never_turns (m : Linkage) (u : Pt) : m.pin₂ u - m.pin₁ u = m.p₂ - m.p₁ := by
  apply Pt.ext' <;> simp [Linkage.pin₁, Linkage.pin₂] <;> omega

/-- Nor does anything bolted to it: the line between any two points of
the carriage is the same line, however the links swing. -/
theorem carriage_translates (m : Linkage) (u v o o' : Pt) :
    m.point u o' - m.point u o = m.point v o' - m.point v o := by
  apply Pt.ext' <;> simp [Linkage.point] <;> omega

theorem point_less_centre (m : Linkage) (u o : Pt) : m.point u o - (m.p₁ + o) = u := by
  apply Pt.ext' <;> simp [Linkage.point] <;> omega

/-- **Every point of the carriage moves on a circle as long as the
links,** each about its own centre. -/
theorem on_a_circle (m : Linkage) (u o : Pt) : dist2 (m.p₁ + o) (m.point u o) = norm2 u := by
  unfold dist2; rw [point_less_centre]

/-- Including the ball of the bit, about the jig's centre. -/
theorem ball_on_circle (m : Linkage) (u : Pt) : dist2 m.centre (m.ball u) = norm2 u :=
  on_a_circle m u m.k

/-- How far `p` is from the vertical line through `c`, squared. -/
def axial (c p : Pt) : Int := (p.x - c.x) * (p.x - c.x) + (p.y - c.y) * (p.y - c.y)

theorem dist2_split (c p : Pt) : dist2 c p = axial c p + (p.z - c.z) * (p.z - c.z) := rfl

/-- A turn of the table about the vertical line through `c`: it keeps
every point's height and its distance from that line. Lean has no
sines; anything that does this will do, and a turntable does. -/
structure Turn (c : Pt) where
  f : Pt → Pt
  height : ∀ p, (f p).z = p.z
  radius : ∀ p, axial c (f p) = axial c p

theorem turn_keeps (c : Pt) (t : Turn c) (p : Pt) : dist2 c (t.f p) = dist2 c p := by
  rw [dist2_split, dist2_split, t.radius, t.height]

/-- **The ball sweeps a sphere.** With the centre on the table's axis,
the ball, wherever the links are and however the table has turned, is
as far from the centre as the links are long. The work turns with the
table; `t.f` is where the ball is on the work. -/
theorem sweeps_a_sphere (m : Linkage) (t : Turn m.centre) (u : Pt) :
    dist2 m.centre (t.f (m.ball u)) = norm2 u := by
  rw [turn_keeps, ball_on_circle]

/-- A half turn about the vertical line through the origin. -/
def halfTurn (c : Pt) (hc : c.x = 0 ∧ c.y = 0) : Turn c where
  f p := ⟨-p.x, -p.y, p.z⟩
  height _ := rfl
  radius p := by
    obtain ⟨hx, hy⟩ := hc
    simp only [axial, hx, hy, Int.sub_zero, Int.neg_mul_neg]

/-- **And only then.** A centre 0.1 mm off the axis (the unit is
0.0001 mm): the table's half turn carries the ball 0.2 mm off its
sphere's centre line, and it is no longer as far from the centre as
the links are long. -/
example : let c : Pt := ⟨1000, 0, 665400⟩
    let ball : Pt := ⟨1000, 0, 665400 - 584125⟩
    dist2 c ball = 584125 * 584125 ∧ dist2 c ⟨-ball.x, -ball.y, ball.z⟩ ≠ 584125 * 584125 := by
  decide

end DomeRouter

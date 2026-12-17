import WormAlgebra.Regret
/-!
# Section 10: the mango

A drawer on a rack with two worms, one behind each dowel. Dowel B and
dowel C are push-push switches that drive their worms; button A is a
switch with no worm. A unblocks B, and B out unblocks C. In the second
mango C also wants A pushed back out. The drawer travels 16 mm and is
in both worms all the way.
-/

namespace WormAlgebra.Mango

inductive Knob | A | B | C
  deriving DecidableEq

/-- The worms are those behind dowels B and C. -/
inductive Worm | B | C
  deriving DecidableEq

def Drawer := Unit

def drawerDesign : Design Worm Drawer where
  eng _ _ _ := True
  inside p := 0 ≤ p () ∧ p () ≤ 16

def clutch : Worm → Option Knob
  | .B => some .B
  | .C => some .C

/-- The first mango's interlocks. -/
def firstLock : Knob → State Drawer Knob → Prop
  | .A, _ => True
  | .B, s => s.on .A = true
  | .C, s => s.on .B = true

/-- The second mango's: C also wants A out. -/
def relock : Knob → State Drawer Knob → Prop
  | .A, _ => True
  | .B, s => s.on .A = true
  | .C, s => s.on .B = true ∧ s.on .A = false

def mango : SwitchedDesign Worm Drawer Knob where
  toDesign := drawerDesign
  clutch := clutch
  interlock := firstLock
  blind := by intro k s b; cases k <;> simp [firstLock]

def secondMango : SwitchedDesign Worm Drawer Knob where
  toDesign := drawerDesign
  clutch := clutch
  interlock := relock
  blind := by intro k s b; cases k <;> simp [relock]

/-- The drawer at `x`, the switches as given. -/
def st (x : Int) (a b c : Bool) : State Drawer Knob :=
  ⟨fun _ => x, fun | .A => a | .B => b | .C => c⟩

/-- A run, remembering which switches were pushed, in order. -/
inductive Run (D : SwitchedDesign Worm Drawer Knob) : State Drawer Knob → State Drawer Knob → List Knob → Prop
  | refl (s : State Drawer Knob) : Run D s s []
  | turn {s s' : State Drawer Knob} {l : List Knob} {q : Drawer → Int} (t : Worm → Int) :
      Run D s s' l → Step D.toDesign s'.pos q t → Respects D.clutch s'.on (motion s'.pos q t) →
      Run D s ⟨q, s'.on⟩ l
  | push {s s' : State Drawer Knob} {l : List Knob} (k : Knob) :
      Run D s s' l → D.interlock k s' → Run D s ⟨s'.pos, flip s'.on k⟩ (l ++ [k])

/-- A run ends where it ends, however the state is written. -/
theorem Run.to {D : SwitchedDesign Worm Drawer Knob} {s a b : State Drawer Knob} {l l' : List Knob}
    (r : Run D s a l) (h1 : a.pos = b.pos) (h2 : ∀ k, a.on k = b.on k) (h3 : l = l') : Run D s b l' := by
  cases a; cases b; simp only at h1; subst h1 h3
  have : _ = _ := funext h2; subst this; exact r

/-- The drawer moves only while both dowels are in: Theorem 7, twice. -/
theorem drawer_needs_both {s : State Drawer Knob} {q : Drawer → Int} {t : Worm → Int}
    (stp : Step drawerDesign s.pos q t) (r : Respects clutch s.on (motion s.pos q t))
    (mv : q () ≠ s.pos ()) : s.on .B = true ∧ s.on .C = true := by
  obtain ⟨_, _, _, ax⟩ := stp
  have hb := ax .B () trivial
  have hc := ax .C () trivial
  simp only [motion] at hb hc
  constructor
  · cases h : s.on .B
    · have := r .B .B rfl h; simp only [motion] at this; omega
    · rfl
  · cases h : s.on .C
    · have := r .C .C rfl h; simp only [motion] at this; omega
    · rfl

/-- Turning the two dowels together, the drawer out one millimetre. -/
theorem one_more {D : SwitchedDesign Worm Drawer Knob} (hD : D.toDesign = drawerDesign)
    (hc : D.clutch = clutch) {s : State Drawer Knob} {l : List Knob} {x : Nat} (hx : x < 16)
    (r : Run D s (st x true true true) l) : Run D s (st (x + 1) true true true) l := by
  have := Run.turn (q := fun _ => (x : Int) + 1) (fun _ => 1) r ?_ ?_
  · exact this
  · rw [hD]
    refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, fun _ => ⟨?_, ?_⟩, fun w _ _ => ?_⟩ <;> simp [st, motion] <;> omega
  · rw [hc]; intro w k _ h; cases w <;> cases k <;> simp_all [st]

theorem out_to {D : SwitchedDesign Worm Drawer Knob} (hD : D.toDesign = drawerDesign)
    (hc : D.clutch = clutch) {s : State Drawer Knob} {l : List Knob}
    (r : Run D s (st 0 true true true) l) : ∀ x : Nat, x ≤ 16 → Run D s (st x true true true) l
  | 0, _ => r
  | x + 1, h => by
    have := one_more hD hc (x := x) (by omega) (out_to hD hc r x (by omega))
    simpa using this

/-- **The first mango opens**: push A, push B, push C, turn B and C. -/
theorem mango_opens : Run mango (st 0 false false false) (st 16 true true true) [.A, .B, .C] := by
  have a := Run.push (D := mango) .A (.refl (st 0 false false false)) trivial
  have b := Run.push (D := mango) .B a (by simp [mango, firstLock, flip, st])
  have c := Run.push (D := mango) .C b (by simp [mango, firstLock, flip, st])
  have r : Run mango (st 0 false false false) (st 0 true true true) [.A, .B, .C] :=
    c.to rfl (by intro k; cases k <;> rfl) rfl
  exact out_to rfl rfl r 16 (by omega)

/-- **And only in that order**: in the first mango, wherever the drawer
has moved, A, B and C have been pushed, in that order, perhaps with
other pushes between. -/
theorem mango_order {s : State Drawer Knob} {l : List Knob}
    (r : Run mango (st 0 false false false) s l) (moved : s.pos () ≠ 0) : [.A, .B, .C].Sublist l := by
  suffices inv : (s.on .A = true → [Knob.A].Sublist l) ∧ (s.on .B = true → [Knob.A, .B].Sublist l) ∧
      (s.on .C = true → [Knob.A, .B, .C].Sublist l) ∧ (s.pos () ≠ 0 → [Knob.A, .B, .C].Sublist l) from
    inv.2.2.2 moved
  clear moved
  induction r with
  | refl => simp [st]
  | @turn s' l q t _ stp resp ih =>
    obtain ⟨ha, hb, hc, hx⟩ := ih
    refine ⟨ha, hb, hc, fun h => ?_⟩
    by_cases same : q () = s'.pos ()
    · exact hx (same ▸ h)
    · exact hc (drawer_needs_both stp resp same).2
  | @push s' l k _ il ih =>
    obtain ⟨ha, hb, hc, hx⟩ := ih
    have grow : ∀ m : List Knob, m.Sublist l → m.Sublist (l ++ [k]) :=
      fun m h => h.trans (List.sublist_append_left l [k])
    refine ⟨fun h => ?_, fun h => ?_, fun h => ?_, fun h => grow _ (hx h)⟩
    · cases k
      · exact (List.Sublist.append (List.nil_sublist l) (List.Sublist.refl [Knob.A]))
      · exact grow _ (ha (by simpa [flip] using h))
      · exact grow _ (ha (by simpa [flip] using h))
    · cases k
      · exact grow _ (hb (by simpa [flip] using h))
      · exact List.Sublist.append (ha il) (List.Sublist.refl [Knob.B])
      · exact grow _ (hb (by simpa [flip] using h))
    · cases k
      · exact grow _ (hc (by simpa [flip] using h))
      · exact grow _ (hc (by simpa [flip] using h))
      · exact List.Sublist.append (hb il) (List.Sublist.refl [Knob.C])

/-- **The second mango opens**: push A, push B, push A again, push C, turn. -/
theorem second_mango_opens :
    Run secondMango (st 0 false false false) (st 16 false true true) [.A, .B, .A, .C] := by
  have a := Run.push (D := secondMango) .A (.refl (st 0 false false false)) trivial
  have b := Run.push (D := secondMango) .B a (by simp [secondMango, relock, flip, st])
  have a' := Run.push (D := secondMango) .A b trivial
  have c := Run.push (D := secondMango) .C a' (by simp [secondMango, relock, flip, st])
  have r : Run secondMango (st 0 false false false) (st 0 false true true) [.A, .B, .A, .C] :=
    c.to rfl (by intro k; cases k <;> rfl) rfl
  have one : ∀ x : Nat, x < 16 → Run secondMango (st 0 false false false) (st x false true true) [.A, .B, .A, .C] →
      Run secondMango (st 0 false false false) (st (x + 1) false true true) [.A, .B, .A, .C] := by
    intro x hx r
    refine Run.turn (q := fun _ => (x : Int) + 1) (fun _ => 1) r ?_ ?_
    · refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, fun _ => ⟨?_, ?_⟩, fun w _ _ => ?_⟩ <;> simp [st, motion] <;> omega
    · intro w k _ h; cases w <;> cases k <;> simp_all [secondMango, clutch, st]
  have all : ∀ x : Nat, x ≤ 16 → Run secondMango (st 0 false false false) (st x false true true) [.A, .B, .A, .C] := by
    intro x hx
    induction x with
    | zero => exact r
    | succ x ih => simpa using one x (by omega) (ih (by omega))
  exact all 16 (by omega)

/-- **The hidden bit**: in the second mango, wherever the drawer has
moved, button A has been pushed at least twice. Someone who pushes it
once, as the first mango teaches, finds C dead. -/
theorem hidden_bit {s : State Drawer Knob} {l : List Knob}
    (r : Run secondMango (st 0 false false false) s l) (moved : s.pos () ≠ 0) : 2 ≤ l.count .A := by
  suffices inv : (s.on .A = true ↔ l.count .A % 2 = 1) ∧ (s.on .B = true → 1 ≤ l.count .A) ∧
      (s.on .C = true → 2 ≤ l.count .A) ∧ (s.pos () ≠ 0 → 2 ≤ l.count .A) from inv.2.2.2 moved
  clear moved
  induction r with
  | refl => simp [st]
  | @turn s' l q t _ stp resp ih =>
    obtain ⟨ha, hb, hc, hx⟩ := ih
    refine ⟨ha, hb, hc, fun h => ?_⟩
    by_cases same : q () = s'.pos ()
    · exact hx (same ▸ h)
    · exact hc (drawer_needs_both stp resp same).2
  | @push s' l k _ il ih =>
    obtain ⟨ha, hb, hc, hx⟩ := ih
    simp only [secondMango, relock] at il
    show (flip s'.on k .A = true ↔ _) ∧ (flip s'.on k .B = true → _) ∧ (flip s'.on k .C = true → _) ∧
      (s'.pos () ≠ 0 → _)
    rw [List.count_append]
    generalize l.count .A = n at *
    cases k <;> simp only [flip, List.count_singleton, reduceCtorEq, beq_self_eq_true, beq_iff_eq,
        ite_true, ite_false] at * <;>
      (cases hA : s'.on .A <;> cases hB : s'.on .B <;> cases hC : s'.on .C <;>
        simp only [hA, hB, hC, Bool.not_true, Bool.not_false] at * <;>
        refine ⟨?_, ?_, ?_, ?_⟩ <;>
        simp only [Bool.false_eq_true, true_iff, false_iff, true_implies, false_implies] at * <;>
        first | omega | simp_all)

end WormAlgebra.Mango

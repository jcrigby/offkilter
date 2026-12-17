import WormAlgebra.Regret
/-!
# Sections 6 to 8: the Area Rule, the Pitch Congruence, the Inchworm
-/

namespace WormAlgebra

/-! ## Theorem 4: the Area Rule

One rack, worms `0 … n-1`; positions from the shut end, `0, 1, 2, …`; `eng x w` says worm `w` has teeth of the
rack in its thread when the rack is at `x`. The rack opens one unit at
a time, from `x` to `x + 1`, read at `x` as every step is. -/

/-- The worms the rack is in at `x`. -/
def engagedAt {n : Nat} (eng : Nat → Fin n → Bool) (x : Nat) : List (Fin n) :=
  (List.finRange n).filter (eng x)

/-- k(x): how many worms the rack is in at `x`. -/
def k {n : Nat} (eng : Nat → Fin n → Bool) (x : Nat) : Nat := (engagedAt eng x).length

theorem sum_of_ones {α : Type} (l : List α) (f : α → Int) (h : ∀ a ∈ l, f a = 1) :
    (l.map f).sum = l.length := by
  induction l with
  | nil => simp
  | cons a l ih =>
    simp only [List.map_cons, List.sum_cons, List.length_cons]
    rw [h a (by simp), ih (fun b hb => h b (by simp [hb]))]
    omega

/-- **Theorem 4 (The Area Rule).** If the rack goes from `0` to `T` one
unit at a time, obeying the axiom (`turns i w` is how far worm `w`
turns in the step from `i`), the engaged worms turn, in total, the
sum of k(x) over the travel, in units of length: divide by the lead
for turns of knob. No sharing-out changes it, because the axiom fixes
every engaged worm's share. -/
theorem area_rule {n : Nat} (eng : Nat → Fin n → Bool) (T : Nat) (turns : Nat → Fin n → Int)
    (obeys : ∀ i, i < T → ∀ w, eng i w = true → (1 : Int) = turns i w) :
    ((List.range T).map fun i => ((engagedAt eng i).map (turns i)).sum).sum
      = ((List.range T).map fun i => (k eng i : Int)).sum := by
  congr 1
  apply List.map_congr_left
  intro i hi
  rw [List.mem_range] at hi
  apply sum_of_ones
  intro w hw
  simp only [engagedAt, List.mem_filter] at hw
  exact (obeys i hi w hw.2).symm

/-- It Takes Two: 16 mm of travel, in millimetres, in two worms all the way. -/
def itTakesTwo : Nat → Fin 2 → Bool := fun _ _ => true

/-- 32 mm of turning, which at a lead of 6.28 mm is the paper's 5.1 turns. -/
example : ((List.range 16).map fun i => (k itTakesTwo i : Int)).sum = 32 := by decide

/-! ## Theorem 5: the Pitch Congruence

A thread's spaces are `p` apart. A rack with its first tooth `c` from
its end fits a worm whose space is at `φ` when, at its position `x`,
that tooth is within the backlash `b` of some space. -/

def Fits (p b φ c x : Int) : Prop := ∃ j : Int, (x + c) - (φ + j * p) ≤ b ∧ (φ + j * p) - (x + c) ≤ b

/-- **Theorem 5 (The Pitch Congruence).** Two racks can be engaged with
the same worm only if their positions differ by a whole number of
pitches, plus a constant (`c₂ - c₁`), to within the backlash (twice
it, one for each rack). -/
theorem pitch_congruence {p b φ c₁ c₂ x₁ x₂ : Int}
    (h₁ : Fits p b φ c₁ x₁) (h₂ : Fits p b φ c₂ x₂) :
    ∃ j : Int, (x₁ - x₂) - (c₂ - c₁) - j * p ≤ 2 * b ∧ j * p - ((x₁ - x₂) - (c₂ - c₁)) ≤ 2 * b := by
  obtain ⟨j₁, a₁, b₁⟩ := h₁
  obtain ⟨j₂, a₂, b₂⟩ := h₂
  refine ⟨j₁ - j₂, ?_, ?_⟩ <;> rw [Int.sub_mul] <;> omega

/-- With no backlash, exactly: the gates are `p` apart and have no width. -/
theorem gates_without_backlash {p φ c₁ c₂ x₁ x₂ : Int}
    (h₁ : Fits p 0 φ c₁ x₁) (h₂ : Fits p 0 φ c₂ x₂) :
    ∃ j : Int, x₁ - x₂ = (c₂ - c₁) + j * p := by
  obtain ⟨j, a, b⟩ := pitch_congruence h₁ h₂
  exact ⟨j, by omega⟩

/-! ## Theorem 6: the Inchworm

One rack at `x` and `k` worms, worm `i` at `θ i`, all measured along the
rack. With backlash `b` the rack may sit anywhere within `b` of each
worm. A one-hand move turns one worm, and the rack goes wherever the
others let it. -/

structure Worms where
  x : Int
  θ : Nat → Int

def Legal (k : Nat) (b : Int) (s : Worms) : Prop := ∀ i, i < k → s.x - s.θ i ≤ b ∧ s.θ i - s.x ≤ b

def OneHand (k : Nat) (b : Int) (s s' : Worms) : Prop :=
  Legal k b s ∧ Legal k b s' ∧ ∃ i, i < k ∧ ∀ j, j < k → j ≠ i → s'.θ j = s.θ j

/-- `n` one-hand moves. -/
inductive Moves (k : Nat) (b : Int) : Nat → Worms → Worms → Prop
  | refl (s : Worms) : Moves k b 0 s s
  | tail {n : Nat} {s t u : Worms} : Moves k b n s t → OneHand k b t u → Moves k b (n + 1) s u

theorem Moves.trans {k : Nat} {b : Int} {m n : Nat} {s t u : Worms}
    (a : Moves k b m s t) (c : Moves k b n t u) : Moves k b (m + n) s u := by
  revert a
  induction c with
  | refl => intro a; exact a
  | tail _ o ih => intro a; exact .tail (ih a) o

/-- Partway through a round from `x`: the rack is at `x + b` and the
first `i` of the `k` worms have followed it (numbers from `k` up name
no worm, and are put with the rack). -/
def partway (k : Nat) (x b : Int) (i : Nat) : Worms := ⟨x + b, fun j => if j < i ∨ k ≤ j then x + b else x⟩

/-- All worms and the rack at `x`. -/
def level (x : Int) : Worms := ⟨x, fun _ => x⟩

/-- One round: turn each worm in turn as far as it goes. The first drags
the rack `b`, against the others' backlash; each other one catches up. -/
theorem round {k : Nat} {b x : Int} (hk : 0 < k) (hb : 0 ≤ b) :
    Moves k b k (level x) (level (x + b)) := by
  have first : OneHand k b (level x) (partway k x b 1) := by
    refine ⟨fun i _ => by simp [level]; omega, fun i _ => ?_, 0, hk, fun j _ hj => ?_⟩
    · simp only [partway]; split <;> omega
    · simp only [partway, level]; split <;> omega
  have rest : ∀ i, 1 ≤ i → i ≤ k → Moves k b (i - 1) (partway k x b 1) (partway k x b i) := by
    intro i h1 hi
    induction i with
    | zero => omega
    | succ i ih =>
      by_cases h0 : i = 0
      · subst h0; exact .refl _
      · have m := ih (by omega) (by omega)
        have o : OneHand k b (partway k x b i) (partway k x b (i + 1)) := by
          refine ⟨fun j _ => ?_, fun j _ => ?_, i, by omega, fun j _ hj => ?_⟩
          · simp only [partway]; split <;> omega
          · simp only [partway]; split <;> omega
          · simp only [partway]; split <;> split <;> omega
        have := Moves.tail m o
        rwa [show i - 1 + 1 = i + 1 - 1 by omega] at this
  have all := Moves.trans (Moves.tail (.refl _) first) (rest k hk (Nat.le_refl _))
  have e : partway k x b k = level (x + b) := by
    simp only [partway, level]; congr; funext j; split <;> omega
  rw [e, show 0 + 1 + (k - 1) = k by omega] at all
  exact all

/-- **Theorem 6 (The Inchworm).** With backlash `b`, one hand opens a
rack held by `k` worms: `m` stretches of `b` cost `k · m` one-hand
moves, that is k·d/b for a distance d. -/
theorem inchworm {k : Nat} {b x : Int} (hk : 0 < k) (hb : 0 ≤ b) (m : Nat) :
    Moves k b (k * m) (level x) (level (x + m * b)) := by
  induction m with
  | zero => simpa using Moves.refl (k := k) (b := b) (level x)
  | succ m ih =>
    have := Moves.trans ih (round (x := x + m * b) hk hb)
    rw [show x + m * b + b = x + (↑(m + 1) : Int) * b by push_cast; rw [Int.add_mul]; omega] at this
    simpa [Nat.mul_succ] using this

/-- Turn one knob of a rack resting in its worms, and the rack moves at
most the backlash: another worm holds it. (Two worms or more.) -/
theorem one_knob_stops {k : Nat} {b x : Int} {s' : Worms} (hk : 2 ≤ k) (o : OneHand k b (level x) s') :
    s'.x - x ≤ b ∧ x - s'.x ≤ b := by
  obtain ⟨_, l', i, hi, others⟩ := o
  have j : ∃ j, j < k ∧ j ≠ i := if h : i = 0 then ⟨1, by omega, by omega⟩ else ⟨0, by omega, by omega⟩
  obtain ⟨j, hj, ne⟩ := j
  have := others j hj ne
  have := l' j hj
  simp only [level] at *
  omega

/-- It Takes Two, in tenths of a millimetre: two worms, a backlash of 4,
16 mm of travel. Eighty one-hand moves. -/
example : Moves 2 4 80 (level 0) (level 160) := by
  simpa using inchworm (k := 2) (b := 4) (x := 0) (by decide) (by decide) 40

/-- And without backlash there is no inchworm: with two worms or more,
a one-hand move does not move the rack at all. Theorem 1 again. -/
theorem no_backlash_no_inchworm {k : Nat} {s s' : Worms} (hk : 2 ≤ k) (o : OneHand k 0 s s') :
    s'.x = s.x := by
  obtain ⟨l, l', i, hi, others⟩ := o
  have j : ∃ j, j < k ∧ j ≠ i := if h : i = 0 then ⟨1, by omega, by omega⟩ else ⟨0, by omega, by omega⟩
  obtain ⟨j, hj, ne⟩ := j
  have := others j hj ne
  have := l j hj
  have := l' j hj
  omega

end WormAlgebra

import WormAlgebra.Axiom
import WormAlgebra.Regret
import WormAlgebra.Arithmetic
import WormAlgebra.TwoRacks
import WormAlgebra.Mango
import WormAlgebra.Plungers
/-!
# §0. Notation

The paper's notation, as Lean notation, and every result again in it.
Each statement below is proved by the theorem it restates, so a
symbol that does not mean what §0 says it means fails to check.

| | |
|---|---|
| `꩜`, `⧢` | the worms and the racks of section 9 (Cham punctuation spiral; shuffle product) |
| `w ⋔ r` | worm `w` has teeth of rack `r` in its thread (pitchfork) |
| `↻w`, `⇝r`, `‖x‖` | how far a worm turns, a rack slides, a dot moves |
| `m ⫢ ⋔` | the motion keeps the axiom (vertical bar triple right turnstile) |
| `⸨x ⁓ y⸩` | `x` and `y` are in one group (double parentheses; swung dash) |
| `p ↝ q` | `q` can be reached from `p` |
| `ϖ`, `ϐ` | pitch (pomega) and backlash (curled beta) |
| `on ⏼ k` | the switches after pushing `k` (power on-off symbol: push-push) |
| `⚿k` | the interlock on `k` (squared key) |
| `◉`, `◎` | a switch in, out |
| `☝ t`, `✌ t` | at most one knob turns, at most two |
| `🥭`, `🥭′` | the mango, the second mango |
| `⫯A`, `⫯B` | the plungers of section 11 (vertical line with circle above: a button on its stem) |
-/

namespace WormAlgebra

/-- `m ⫢ eng`: the motion `m` keeps the axiom under the mesh `eng`. -/
notation:50 m:51 " ⫢ " e:51 => Obeys e m

/-- `on ⏼ k`: push switch `k`. -/
infixl:65 " ⏼ " => flip

/-- A switch in. -/
notation "◉" => true
/-- A switch out. -/
notation "◎" => false

section mesh
variable {W R : Type} {eng : W → R → Prop} {m : Motion W R}
local notation:50 w:51 " ⋔ " r:51 => eng w r
local prefix:max "↻" => Motion.turn m
local prefix:max "⇝" => Motion.slide m
local notation "‖" x "‖" => Node.moves m x
local notation "⸨" a " ⁓ " b "⸩" => SameGroup eng a b

/-- The axiom: `꩜ ⋔ ⧢ → ⇝⧢ = ↻꩜`. -/
theorem the_axiom (h : m ⫢ eng) {w : W} {r : R} : w ⋔ r → ⇝r = ↻w := h w r

/-- Racks move nothing: `꩜ ⋔ ⧢ → ↻꩜ = 0 → ⇝⧢ = 0`. -/
theorem racks_move_nothing' (h : m ⫢ eng) {w : W} {r : R} (e : w ⋔ r) : ↻w = 0 → ⇝r = 0 :=
  racks_move_nothing h e

/-- Lemma 1: `꩜ ⋔ ⧢₁ → ꩜ ⋔ ⧢₂ → ⇝⧢₁ = ⇝⧢₂`. -/
theorem lemma_1 (h : m ⫢ eng) {w : W} {r₁ r₂ : R} : w ⋔ r₁ → w ⋔ r₂ → ⇝r₁ = ⇝r₂ :=
  lead_cancels h

/-- Theorem 1: `⸨x ⁓ ꩜⸩ → ↻꩜ = ‖x‖`. -/
theorem theorem_1 (h : m ⫢ eng) {x : Node W R} {w : W} : ⸨x ⁓ .worm w⸩ → ↻w = ‖x‖ :=
  it_takes_all h

/-- Theorem 1, no abstaining: `⸨꩜ ⁓ x⸩ → ↻꩜ = 0 → ‖x‖ = 0`. -/
theorem theorem_1' (h : m ⫢ eng) {w : W} {x : Node W R} : ⸨.worm w ⁓ x⸩ → ↻w = 0 → ‖x‖ = 0 :=
  no_worm_may_abstain h

/-- Theorem 2: `⸨⧢₁ ⁓ ⧢₂⸩ → (x₁ + ⇝⧢₁) − (x₂ + ⇝⧢₂) = x₁ − x₂`. -/
theorem theorem_2 (h : m ⫢ eng) (x : R → Int) {r₁ r₂ : R} :
    ⸨.rack r₁ ⁓ .rack r₂⸩ → (x r₁ + ⇝r₁) - (x r₂ + ⇝r₂) = x r₁ - x r₂ :=
  rigid_company h x

/-- Theorem 7: `◎k`, and `k` is the clutch of a worm in `⸨꩜ ⁓ x⸩`, so `‖x‖ = 0`. -/
theorem theorem_7 {K : Type} {clutch : W → Option K} {on : K → Bool} (h : m ⫢ eng)
    (r : Respects clutch on m) {w : W} {k : K} (c : clutch w = some k) (out : on k = ◎)
    {x : Node W R} : ⸨.worm w ⁓ x⸩ → ‖x‖ = 0 :=
  nobodys_hand h r c out

end mesh

section moves
variable {W R : Type} {D : Design W R}
local infix:50 " ↝ " => Reach D

/-- Theorem 3: `p ↝ q → q ↝ p`. The arrow has no direction. -/
theorem theorem_3 {p q : R → Int} : p ↝ q → q ↝ p := Reach.symm

/-- Theorem 3, the other half: `s ↝ g → s ↝ h → h ↝ g`. -/
theorem theorem_3' {s g h : R → Int} : s ↝ g → s ↝ h → h ↝ g := opens_from_anywhere

end moves

section interlocks
variable {W R K : Type} [DecidableEq K] {D : SwitchedDesign W R K}
local notation "⚿" => SwitchedDesign.interlock D

/-- `⚿k` cannot see `k`: whether `k` may be pushed does not depend on `◉k` or `◎k`. -/
theorem interlocks_are_blind (k : K) (s : State R K) : ⚿ k s ↔ ⚿ k ⟨s.pos, s.on ⏼ k⟩ :=
  D.blind k s (!s.on k)

end interlocks

/-- Theorem 8, its heart: `on ⏼ k ⏼ k = on`. -/
theorem theorem_8 {K : Type} [DecidableEq K] (on : K → Bool) (k : K) : on ⏼ k ⏼ k = on :=
  flip_flip on k

/-- Theorem 8: every move goes back. -/
theorem theorem_8' {W R K : Type} [DecidableEq K] {D : SwitchedDesign W R K} {s s' : State R K} :
    Move D s s' → Move D s' s :=
  no_regrets_again

/-- Theorem 4: Σ↻ over the engaged worms, step by step, is Σ k(x). -/
theorem theorem_4 {n : Nat} (eng : Nat → Fin n → Bool) (T : Nat) (turns : Nat → Fin n → Int)
    (obeys : ∀ i, i < T → ∀ w, eng i w = true → (1 : Int) = turns i w) :
    ((List.range T).map fun i => ((engagedAt eng i).map (turns i)).sum).sum
      = ((List.range T).map fun i => (k eng i : Int)).sum :=
  area_rule eng T turns obeys

/-- Theorem 5: `x₁ − x₂ ≡ c₂ − c₁ (mod ϖ)`, to within `2ϐ`. -/
theorem theorem_5 {ϖ ϐ φ c₁ c₂ x₁ x₂ : Int} (h₁ : Fits ϖ ϐ φ c₁ x₁) (h₂ : Fits ϖ ϐ φ c₂ x₂) :
    ∃ j : Int, (x₁ - x₂) - (c₂ - c₁) - j * ϖ ≤ 2 * ϐ ∧ j * ϖ - ((x₁ - x₂) - (c₂ - c₁)) ≤ 2 * ϐ :=
  pitch_congruence h₁ h₂

/-- Theorem 6: `k · m` one-hand moves take a rack in `k` worms `m · ϐ`. -/
theorem theorem_6 {k : Nat} {ϐ x : Int} (hk : 0 < k) (hϐ : 0 ≤ ϐ) (m : Nat) :
    Moves k ϐ (k * m) (level x) (level (x + m * ϐ)) :=
  inchworm hk hϐ m

namespace TwoRacks

notation "꩜" => Worm
notation "⧢" => Rack
/-- `☝ t`: at most one knob turns. -/
notation "☝" t => OneHand t
/-- `✌ t`: at most two knobs turn. -/
notation "✌" t => TwoHands t

/-- Section 9: `☝` moves nothing, and `✌` opens both racks. -/
theorem section_9 :
    (∀ (p q : ⧢ → Int) (t : ꩜ → Int), Step design p q t → (☝ t) → ¬ Moves p q) ∧
    TwoHanded (at_ 0 0) (at_ 60 60) :=
  ⟨fun _ _ _ st one => one_hand_moves_nothing st one, then_rack_two 60 (by omega)⟩

end TwoRacks

namespace Mango

notation "🥭" => mango
notation "🥭′" => secondMango

/-- `🥭`: `⏼A, ⏼B, ⏼C`, and the drawer is out. -/
theorem the_mango : Run 🥭 (st 0 ◎ ◎ ◎) (st 16 ◉ ◉ ◉) [.A, .B, .C] := mango_opens

/-- `🥭`: no way in but `⏼A`, then `⏼B`, then `⏼C`. -/
theorem the_mango' {s : State Drawer Knob} {l : List Knob} :
    Run 🥭 (st 0 ◎ ◎ ◎) s l → s.pos () ≠ 0 → [.A, .B, .C].Sublist l :=
  mango_order

/-- `🥭′`: `⏼A, ⏼B, ⏼A, ⏼C`, and the drawer is out with `A` at `◎`. -/
theorem the_second_mango : Run 🥭′ (st 0 ◎ ◎ ◎) (st 16 ◎ ◉ ◉) [.A, .B, .A, .C] :=
  second_mango_opens

/-- `🥭′`: the hidden bit. -/
theorem the_second_mango' {s : State Drawer Knob} {l : List Knob} :
    Run 🥭′ (st 0 ◎ ◎ ◎) s l → s.pos () ≠ 0 → 2 ≤ l.count .A :=
  hidden_bit

end Mango

namespace Plungers
variable {m : Motion Bool Bar}
local prefix:max "⇝" => Motion.slide m
local notation "⫯A" => Bar.plungerA
local notation "⫯B" => Bar.plungerB
local notation "⧢" => Bar.bolt

/-- Theorem 9: `⇝⫯A = ⇝⫯B`, the plungers level, here from the start. -/
theorem theorem_9 (h : m ⫢ lock) : ⇝⫯A = ⇝⫯B := by
  have := plungers_stay_level h (fun _ => 0)
  omega

/-- One plunger alone: `⇝⫯B = 0 → ⇝⫯A = 0 ∧ ⇝⧢ = 0`. -/
theorem theorem_9' (h : m ⫢ lock) : ⇝⫯B = 0 → ⇝⫯A = 0 ∧ ⇝⧢ = 0 := a_plunger_alone h

end Plungers

end WormAlgebra

# Worm Algebra, in Lean

The paper (`../worm-algebra.md`) said again in Lean 4, with a proof of
every result in it that is mathematics. Appendix A of the paper has the
table from statements to names, and the four choices the model makes.

| file | what it proves |
|---|---|
| `WormAlgebra/Axiom.lean` | the axiom, Lemma 1, Theorems 1 and 2, It Takes Two |
| `WormAlgebra/Regret.lean` | Theorem 3 over positions; switches and interlocks; Theorems 7 and 8 |
| `WormAlgebra/Arithmetic.lean` | Theorems 4, 5 and 6, with It Takes Two's numbers |
| `WormAlgebra/TwoRacks.lean` | section 9: three hands in the shaded cell, hand number 2 |
| `WormAlgebra/Mango.lean` | both mangoes: they open, the order is forced, the hidden bit |
| `WormAlgebra/Plungers.lean` | section 11: the reader's two plungers stay level (Theorem 9), and one alone moves nothing |
| `WormAlgebra/Notation.lean` | the paper's §0: ꩜ ⧢ ⋔ ↻ ⇝ ⫢ ⸨⁓⸩ ↝ ϖ ϐ ⏼ ◉ ◎ ⚿ ☝ ✌ 🥭 🥭′ ⫯ as Lean notation, and every result restated in them |
| `Check.lean` | prints the axioms each headline result rests on |

Core Lean only, no Mathlib, so nothing to download but the toolchain,
which `lean-toolchain` pins (4.37.0):

```sh
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
cd examples/puzzle-lock/lean
lake build                 # two seconds
lake env lean Check.lean   # propext, Classical.choice, Quot.sound; never sorryAx
```

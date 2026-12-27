"""The notation of the paper's §0, shown in the film as each idea is
named: shot -> [(cue, symbols, gloss)], where cue counts the shot's
subtitles from 0 (a sentence each, or half of a long one), so a label
arrives with the sentence that names its idea and stays to the end of
the shot. `flat.py chips` draws each label once, in the film's fonts;
`make.py cut` lays them over the frames, top left, one under another,
or where PLACE puts them on a drawing that fills the top left.
"""

# shot -> (x, y, "down" or "across"): where the first label goes and
# which way the rest follow, chosen by looking at each drawing's
# empty space. Every other shot: (28, 24, "down").
PLACE = {
    9: (28, 592, "across"),       # under the legend, above the subtitles
    14: (28, 96, "across"),       # between the title and the chart
    19: (840, 250, "down"),       # right of the square
    20: (840, 250, "down"),
    21: (840, 250, "down"),
    23: (28, 100, "down"),        # under the title
}


NOTATION = {
    2: [(0, "꩜", "a worm"),
        (1, "⧢", "a rack"),
        (1, "꩜ ⋔ ⧢", "teeth in the thread")],
    3: [(0, "↻꩜", "the worm turns"),
        (0, "⇝⧢", "the rack slides"),
        (1, "λ = 6.28 mm", "the lead")],
    4: [(0, "↻꩜ = 0 ⟹ ⇝⧢ = 0", "the rack holds")],
    5: [(1, "꩜ ⋔ ⧢ ⟹ ⇝⧢ = ↻꩜", "the axiom")],
    6: [(0, "꩜₁ ⋔ ⧢ ⋔ ꩜₂", "one rack, two worms")],
    7: [(1, "ϐ = 0.4 mm", "the backlash")],
    8: [(0, "✌", "two hands")],
    9: [(2, "⸨x ⁓ y⸩", "one group"),
        (3, "⸨x ⁓ ꩜⸩ ⟹ ↻꩜ = ‖x‖", "Theorem 1")],
    10: [(0, "✌", "the hands it needs")],
    11: [(1, "p ↝ q ⟹ q ↝ p", "Theorem 3")],
    12: [(1, "ϐ > 0 ⟹ ☝", "Theorem 6")],
    13: [(0, "2 · 16 / 0.4 = 80", "k · d / ϐ")],
    14: [(1, "Σ↻ = (1/λ) ∫ k(x) dx", "Theorem 4"),
         (2, "2 · 16 / 6.28 ≈ 5.1", "turns")],
    15: [(1, "⧢₁, ⧢₂", "two racks"),
         (2, "⧢₁ ⋔ ꩜S ⋔ ⧢₂", "S touches both")],
    16: [(1, "꩜ ⋔ ⧢₁, ⧢₂ ⟹ ⇝⧢₁ = ⇝⧢₂", "Lemma 1")],
    17: [(0, "⸨A ⁓ S ⁓ B⸩", "one group"),
         (1, "☝✌", "three hands")],
    18: [(1, "ϖ", "the pitch"),
         (2, "x₁ − x₂ ≡ c (mod ϖ)", "Theorem 5")],
    19: [(2, "⇝⧢₁ = ⇝⧢₂, ☝✌", "the shaded cell")],
    20: [(0, "✌", "the hand number")],
    21: [(0, "☝✌", "and a friend")],
    22: [(0, "s ⏼ k", "a push"),
         (2, "◉ in,  ◎ out", "a switch")],
    23: [(1, "◎k, ⸨꩜ₖ ⁓ x⸩ ⟹ ‖x‖ = 0", "Theorem 7")],
    24: [(0, "⚿k", "an interlock"),
         (1, "🥭", "the mango"),
         (7, "🥭′", "the second mango")],
    25: [(1, "s ⏼ k ⏼ k = s", "Theorem 8"),
         (2, "⚿k cannot see ◉k", "why")],
    35: [(6, "⫯", "a plunger")],
    36: [(1, "⸨⫯A ⁓ ꩜A⸩", "a plunger is a rack"),
         (3, "↻꩜B = 0 ⟹ ⇝⫯A = 0", "Theorem 1")],
    37: [(0, "✌", "two hands"),
         (1, "⇝⫯A = ⇝⫯B", "Theorem 9: ✓ Lean, 69 lines more"),
         (2, "⸨⫯A ⁓ ⫯B⸩", "one group")],
}

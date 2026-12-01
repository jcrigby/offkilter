# Puzzle gauge

A go/no-go gauge for sorting the pieces of a 28 × 36 jigsaw (52 × 75 cm)
by orientation. Measured corner to corner, every piece edge is either
under 19 mm (a left or right side, 52 ÷ 28 = 18.57 mm pitch) or over
20 mm (a top or bottom, 75 ÷ 36 = 20.83 mm pitch).

The plate is 80 × 45 × 3 mm and prints flat. The notch on the bottom long
side is 20 mm wide, the one on the right short side 19 mm, both 15 mm
deep. Offer one edge of a piece to a notch so its two corners must pass:

| enters 19 | enters 20 | the edge is |
|---|---|---|
| yes | yes | short: a left or right side |
| no | no | long: a top or bottom |
| no | yes | in between: test the adjacent edge |

`python3 examples/puzzle-gauge/gauge.py` writes `out/puzzle-gauge.stl`.
It is a one-off written straight to STL, not a document built through
`ok-mcp`, so it has no `.okpart` and no regression test.

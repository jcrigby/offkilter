# Finding the shades

How to learn what colour a given mix of pigment and Cement All cures
to, with as few chips as will do it. It goes with test 1 of
[TEST-PLAN.md](TEST-PLAN.md). Nothing here has been done; the numbers
marked *guess* are there to be replaced by the first evening's chips.

## The method: a stock of colour in water

Pigment is stirred into water ahead of time at a known strength. To
cast, a small batch of cement is mixed with that liquid in place of
plain water and used at once.

What that fixes: the cement always gets the same weight of liquid, so
the stock's strength alone sets the dose.

    dose (pigment as % of the cement's weight)
        = stock strength (g pigment per 100 g water) x water-to-cement ratio

With water at 20 % of the cement's weight (*check the bag*: that is
my memory of the middle of the maker's range for Cement All, and the
paste may want less):

| dose wanted | pigment per 100 g of water |
|-------------|----------------------------|
| 0.5 % | 2.5 g |
| 1 % | 5 g |
| 2 % | 10 g |
| 4 % | 20 g |
| 8 % | 40 g |

What it costs:

- Mineral pigments sink. A stock has to be shaken hard and drawn
  while still moving, every time, or the first batch is pale and the
  last dark. Test A is there to find out how bad this is.
- A strong stock is a slurry, not a liquid: 40 g in 100 g of water
  pours, much more does not. A stiff paste that wants less water
  lowers the top dose a stock can reach.
- Weigh the stock, do not measure it by volume: a strong one is
  heavier than water. The table's 100 g of water with 40 g of pigment
  is 140 g of stock for 500 g of cement.

## What to expect before any chip: it is not a straight line

Colour does not go up in step with pigment. The first half per cent
does more than the last four, and past some dose more pigment changes
nothing but the strength of the cement. So the doses to try are a
ladder that doubles, not one that climbs evenly.

A *guess* at the shape, to plan with, for an iron oxide in a grey
cement (the share of the pigment's full colour reached, taking half
strength at about 1.5 %):

| dose | 0.25 % | 0.5 % | 1 % | 2 % | 4 % | 8 % |
|------|--------|-------|-----|-----|-----|-----|
| of full colour | 14 % | 25 % | 40 % | 57 % | 73 % | 84 % |

What follows from that shape, if it is anything like right:

- 2 % to 4 % is where most of the colour is bought. Above 8 % is not
  worth a chip; many makers give 10 % as the most a cement takes.
- Even steps of shade need doubling steps of dose. Five chips at
  0.5, 1, 2, 4 and 8 % cover a pigment; five at 2, 4, 6, 8 and 10 %
  would show almost nothing.
- Carbon black is several times stronger than an oxide: its ladder is
  0.125 to 2 %.
- The cement's own grey is in every shade. No dose gives a clean
  bright colour in a grey cement: yellows go olive, reds go brick. A
  little white (titanium dioxide) lifts them and is a ladder of its
  own.
- Wet is darker than dry, and sealed is nearer wet than dry. Judge
  only cured, sealed chips.
- More water makes a paler chip at the same dose. Keep the water the
  same for every chip, or the ladder measures the water.

## The chips

The grooved coupon from the test plan is the chip tray: each of its
cells is one chip, a dozen or more to a pour, already fenced apart.
Number the cells on the print so the numbers cast into the back.

- A batch of 10 g of cement and 2 g of stock for each chip, on a
  scale that reads 0.01 g. Smaller batches are cheaper but the
  weighing error becomes the experiment.
- Same stir time, same wait, same cure, same sealer for all.
- One cell of every tray is plain cement, no pigment: the reference
  that says whether two trays can be compared.
- Photograph each tray square on, in shade or under one lamp, with a
  white card and a grey card in the picture, at one day, after the
  week in water, and sealed. The cards let two photographs be
  compared; without them they cannot be.

## The tests, in order

### A. Does a stock stay mixed

One stock at 20 g per 100 g. Shake, draw 2 g at once, at 1 minute, at
5 minutes and at an hour without shaking again; cast four chips.

Changes: if the four differ, stocks are shaken before every draw, or
a drop of dish soap or a thicker stock is tried, or pigment is weighed
dry each time and the stock idea dropped.

### B. One ladder for each pigment

One strong stock per pigment (40 g per 100 g of water), then thinned
by halves with water: half of it plus its own weight of water is the
4 % stock, half of that the 2 %, and so on. One weighing of pigment
gives the whole ladder.

Five chips a pigment: 0.5, 1, 2, 4, 8 %. Five pigments and black on
its lower ladder is 30 chips, two or three trays, one evening.

Changes: this is the map. From the photographs, read where each
pigment stops getting stronger (its top useful dose) and which doses
give the shades wanted. Replace the *guess* table above with what was
seen.

### C. The white question

The 2 % chip of each pigment again, with white at 2 % and 5 %.

Changes: whether the colours are made on a whitened base. If they
are, B's useful doses shift and its two best doses are worth
repeating with white.

### D. Mixed colours, only the ones wanted

Do not cast a grid of every pair. Pick the three or four colours the
ball needs that no single pigment gave, guess each from B's chips as
a blend of two stocks by weight, and cast the guess with one chip
either side of it (more of one stock, more of the other).

Changes: the recipes. A mix of two pigments lands between them and a
little darker and duller than either, so start lighter than looks
right.

### E. The recipe card

For each colour chosen: the stock (pigment and grams per 100 g of
water, or the two stocks and their shares), the grams of stock per
10 g of cement, and its chip glued to the card. Cast the chosen five
once more, all in one tray, to see them side by side before a piece
is made.

## What the photographs can become

Once B's chips exist, their photographs can be turned into numbers
(the colour of each chip against the cards) and a curve fitted to
each pigment, which would predict a mix before it is cast and redraw
`patches.py`'s pictures in the colours actually reached. That is a
script to write when there are chips to feed it.

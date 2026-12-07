# A foot-powered veneer saw

Preliminary: nothing is bought or built, and the blade's numbers are
guesses. A Japanese pull saw blade stretched in a wooden sash that
slides up and down between two posts. A treadle pulls it down and a
bungee lifts it back, the way the spring pole lathe on The Woodwright's
Shop turns its work, with the blade where the lathe has the work. Its
job is slicing 1/16 in veneer off boards up to 4 in wide, slowly and
with a kerf a third of a bandsaw's.

```sh
cargo build --release -p ok-mcp
python3 examples/veneer-saw/build.py        # the document, pictures and numbers
cargo test -p ok-render --test veneer_saw   # what CI runs
```

![The saw at the bottom of its stroke](out/iso.png)

## How it cuts

- **The teeth point down.** The leg makes the cutting stroke and the
  bungee only lifts the blade, so the cut presses the board onto the
  table. The blade is in tension both ways and is never pushed, which is
  what a thin pull saw plate needs.
- **The blade is in a sash.** A rope at each end would let it twist. The
  sash is two 1 in stiles and two rails; an eye bolt down through the
  top rail stretches the blade far tighter than a spring could. Each
  stile runs against a post between two keeper strips, in a guide under
  the table and another above the board.
- **The stroke is longer than the board is wide**: 6 in for a 4 in
  board. Every tooth leaves the wood on each stroke and drops its
  sawdust, and the 300 mm of teeth reach 0.9 in past the board at each
  end of the stroke.
- **The fence sets the veneer.** The board stands on edge against a
  fence whose face is 1/16 in from the kerf, and ends just past the
  teeth. Plane the board's face, saw a slice, plane again: every sheet
  then has one finished face to glue down.
- **The treadle is hinged far back**, as a pole lathe's is, so the foot
  travels 8.1 in for the blade's 6. It lands on the front sleeper at the
  bottom of the stroke.

![A board 6 in into the cut](out/cut.png)

The side views are cut through the blade: the bottom of the stroke, and
the top.

![Bottom of the stroke](out/side.png)
![Top of the stroke](out/side_top.png)

## Measure these first

| What | In the model | How to check |
|------|--------------|--------------|
| Toothed length of the blade | 300 mm (11.81 in) | Measure the blade bought. The sash opening is 13 in for it: table and clearances 3 in, board 4, stroke 6 |
| Blade plate and kerf | 0.5 mm and 0.6 mm | Calipers on the plate; saw a test kerf and measure it. The fence face is kerf / 2 + 1/16 from the blade's middle |
| Blade width, teeth to back | 2.4 in | The table's slot is this plus 0.4 in |
| How the blade's ends are held | a slot in each rail | Replaceable blades have a tang or holes for their handle; the rails' slots and pins follow the blade bought |
| Bungee | 23 in long at the top of the stroke, 29 at the bottom | It must lift the sash and blade, about 2 lb, with a few pounds to spare at 23 in. Try cords until the return is quick and the foot is not fighting it |
| Table height | 36 in | Stand at the bench you like to saw at |

## Parts

| Part | Size, in | What it does |
|------|----------|--------------|
| Posts, 2 | 2x4 x 67 | Stand on the floor rails; the sash runs between them |
| Top beam | 2x4 x 11-1/8 | Ties the posts; an eye bolt in it holds the bungee |
| Floor rails, 2 | 2x4 x 49, on edge | Carry the posts and the treadle's hinge rod |
| Sleepers, 2 | 2x4 x 24, flat | Keep it from tipping sideways; the front one stops the treadle |
| Aprons, 2, and front legs, 2 | 2x4 x 28 and x 30-1/4 | Hold the table to the posts' outer faces |
| Table | 3/4 plywood, 20 x 28 | Opening each side for a stile and post, slot for the blade |
| Fence | 3/4 plywood, 4-1/2 tall x 14-3/8 | An L clamped to the table |
| Guide strips, 8 | 3/4 x 3/4 x 6 maple | Two per guide, front and back of a stile |
| Sash | 1 x 1 maple stiles 24 long, rails 6 x 1-1/2 | Holds and tensions the blade; the horns past each rail stay in the guides |
| Treadle | 1x6 x 42-3/4, with a 1-1/2 block | Hinged on a 1/2 in rod through the floor rails |
| Blade | 300 mm rip, replaceable | A kataba rip blade, or a ryoba's rip edge |

Not drawn: the screws and bolts, braces from the posts to the floor
rails (a 6 ft post on a 1-1/2 in rail needs them), the two eye bolts,
and a weight on a cord over a pulley to feed the board at a steady
pressure, which is worth adding once the saw cuts.

## Where the numbers came from

The 4 in board and the 1/16 in veneer are what the saw is for. The
blade's sizes are typical of a 300 mm replaceable rip blade and are
guesses until one is measured. The lumber is nominal 2x4 at 1.5 x 3.5.
Everything else is derived in `build.py`: the sash opening from the
board, the stroke and the clearances; the treadle's 12 degree swing from
the stroke and the rope's 28.8 in arm.

The test slides the sash to 0, 2, 4 and 6 in and checks at each that the
teeth reach at least 1/2 in past the board both ways, that the rails
clear the table and the board, that the stiles fill all eight guide
strips, and that nothing interferes; it swings the treadle through its
12 degrees and checks it stays off the floor; and it checks the fence's
face is a veneer from the kerf.

# A veneer plane

Preliminary: nothing is built, and the blade's numbers are guesses. An
upside-down plane, or a cheese slicer for boards. A pull saw blade lies
flat on two steel shims on a flat board, teeth toward you. The gap under
the blade is the veneer. You slide the stock side to side along the
teeth by hand and ease it into them: what will be the veneer passes
under the blade and the rest of the stock over it. It is sawing by hand
with the stock moving and the saw still.

It came after the foot-powered saw (`examples/veneer-saw`) and is far
less to build: a board, a blade, two shims, two straps and a bolt. Try
this first.

```sh
cargo build --release -p ok-mcp
python3 examples/veneer-plane/build.py        # the document, pictures and numbers
cargo test -p ok-render --test veneer_plane   # what CI runs
```

![The stock part way through the cut](out/iso.png)

![The bed with the blade on its shims](out/bare.png)

## How it cuts

- **The shims are the thickness.** The plate lies on two pieces of
  1/16 in steel shim stock, one under each end, so a sheet of veneer
  slides under it from end to end. The teeth are set a little below the
  plate, so the veneer comes off thinner than the shim by half of what
  the kerf is wider than the plate: 1.54 mm from a 1.59 mm shim, with
  the kerf and plate guessed here.
- **The stock is the only thing that moves.** It slides on the bed,
  5-1/2 in side to side for a 4 in board, so every tooth leaves the wood
  each stroke and drops its dust. The free teeth pass the stock by
  16.7 mm at each end of the stroke.
- **You push into the teeth, not down.** A plane needs weight on it; a
  saw is fed sideways. Behind the teeth the stock rides on the veneer
  and the plate, which fill all but 0.1 mm of the gap under it, so it
  has nowhere to sag. Wax the plate.
- **The carrier is the handle.** A board on top of the stock with a
  cleat down each side, which take the stroke, and one behind, which
  pushes. Its handle is over the part of the stock that is not yet cut,
  so leaning on it does not pinch the blade.
- **The blade is pulled taut by one bolt.** See the next section.

![Across the teeth: bed, veneer, the plate in its kerf, the stock](out/kerf.png)

## Does the blade need pulling?

Yes, a little, for two reasons.

With both ends held, every stroke pushes one half of the plate along its
length, and half a millimetre of steel buckles under almost nothing
unless it is already in tension. The pull has only to be more than the
cut's force, a few tens of newtons.

A plate this thin also hangs under its own weight between the shims. By
the sums in `build.py`, with the plate's width guessed at 100 mm:

| Pull on the tip | The plate hangs, in its middle |
|-----------------|-------------------------------|
| none | 0.28 mm, a sixth of the veneer |
| 100 N, pliers while the screws are tightened | 0.16 mm |
| 300 N | 0.08 mm |
| 1000 N, an M8 bolt done up firmly | 0.03 mm |

So the tang's shim and strap are screwed to the bed, and the tip's are
bolted only to each other, pinching the plate, and slide on the bed when
a bolt through a cleat pulls them. For a first try, pull the tip with
pliers while the screws go in; that is enough to find out whether it
cuts.

## Measure these first

| What | In the model | How to check |
|------|--------------|--------------|
| Toothed length | 300 mm, of which 25 under the tip's strap | Measure the blade. Stock width + stroke + 1 in must fit between the shims |
| Plate and kerf | 0.5 mm and 0.6 mm | Calipers on the plate; saw a kerf by hand and measure it. The veneer is the shim less half their difference |
| Plate width | 100 mm | A ryoba is wide and wider at its tip. The straps and shims are this plus 20 mm |
| Tang | 80 x 30 mm | The strap sits over it; a screw in its notch takes the pull |
| Shim stock | 1/16 in steel | Measure it: this is the veneer. Other thicknesses are other veneers |
| The bed | flat | A straightedge along and across. The gap is only as even as the board |

The same bed takes a shorter blade by moving one shim and its strap in.
With less than 11 in of free teeth, narrow the stock or shorten the
stroke.

## Parts

| Part | Size | What it does |
|------|------|--------------|
| Bed | two layers of 3/4 plywood, 600 x 540 mm | What the stock slides on and the blade is pulled against |
| Shims, 2 | 1/16 in steel, 47.5 x 120 mm | Under each end of the blade: the gap |
| Straps, 2 | 12 mm steel bar, 47.5 x 120 mm | Over each end; screws each side of the plate, not through it |
| Cleat | 25 x 60 x 25 mm hardwood | Screwed to the bed; the bolt pulls against it |
| Tension bolt | M8 x 100 | Threaded into the tip's strap, a nut outside the cleat |
| Carrier | 1/2 plywood, 3/4 cleats, a handle | Holds the stock and keeps hands above and behind the teeth |
| Blade | 300 mm ryoba (Suizan, ordered) | The rip edge faces you; the crosscut edge is at the back, unused and exposed |

Not drawn: the screws, the notch screw in the tang, washers.

## Using it

Saw until the carrier's back cleat is a blade's width from the teeth,
then either stop and break the veneer off, losing that much stock, or
turn the stock end for end and cut in from the other end to meet the
first kerf. Plane the stock's sawn face before the next slice and every
sheet has one finished side.

The teeth are fixed and face you, and they stand bare each side of the
stock. Keep both hands on the carrier.

## Where the numbers came from

The 4 in stock and the 1/16 in veneer are what it is for. The blade's
two lengths are Suizan's; its thickness, kerf, width and tang are
guesses until it is measured. The stroke is the treadle saw's. The sag
is a plate built in at both ends under its own weight, combined with a
cable under the pull.

The test places the stock at the middle and both ends of its stroke and
checks nothing meets and the free teeth pass it; slides a sheet as thick
as the shims right through under the blade; measures the veneer left
under the kerf; checks the handle is in front of the teeth; and checks
the sag falls as the pull rises.

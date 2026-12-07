# A foot-powered veneer saw

Preliminary: nothing is built. The blade is ordered (7 December 2026): a
Suizan 12 in (300 mm) ryoba replacement blade, whose rip edge is the
one the saw uses. It has not arrived, so the blade's numbers below are
still guesses. A Japanese pull saw blade stretched in a wooden sash that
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
- **The stroke is longer than the board is wide**: 5-1/2 in for a 4 in
  board. Every tooth leaves the wood on each stroke and drops its
  sawdust, and the 300 mm of teeth reach 1.2 in past the board at each
  end of the stroke.
- **The fence sets the veneer.** The board stands on edge against a
  fence whose face is 1/16 in from the kerf, and ends just past the
  teeth. Plane the board's face, saw a slice, plane again: every sheet
  then has one finished face to glue down.
- **Two blocks under the table end the upstroke.** The bottom rail
  meets them when the sash has risen its 5-1/2 in, so the bungee can be
  strong enough to return the blade briskly without carrying it on.
- **The treadle is hinged far back**, as a pole lathe's is, so the foot
  travels 7.4 in for the blade's 5-1/2. It lands on the front sleeper at the
  bottom of the stroke.

![A board 6 in into the cut](out/cut.png)

The side views are cut through the blade: the bottom of the stroke, and
the top.

![Bottom of the stroke](out/side.png)
![Top of the stroke](out/side_top.png)

## Measure these first

| What | In the model | How to check |
|------|--------------|--------------|
| Toothed length of the blade | 300 mm (11.81 in) | Measure the blade bought. The sash opening is 12-1/2 in for it: table and clearances 3 in, board 4, stroke 5-1/2. Suizan publishes 300 mm of blade in 380 overall, so the tang is about 80 mm, longer than the 1-1/2 in rail and the gap above it: it will stand about an inch below the bottom rail, where the rope ties on. If the teeth run to the tip, the top clamp covers the last of them, which is why the stroke is 5-1/2 in and not 6: 4 in of board, the stroke and 1/2 in of reach each end need 10-1/2 in of teeth left free, so the clamp may take 1-1/4 in |
| Blade plate and kerf | 0.5 mm and 0.6 mm | Calipers on the plate; saw a test kerf and measure it. The fence face is kerf / 2 + 1/16 from the blade's middle |
| Blade width, teeth to back | 2.4 in | A ryoba is wider than this and widens toward its tip: measure it at both ends of the teeth. The table's slot is the width plus 0.4 in, and the rip edge, not the plate's middle, is set plumb |
| How the blade's ends are held | a slot in each rail | The ryoba has a notched tang and a plain tip. The tang goes in the bottom rail, since a pull saw cuts toward its tang and the cut is the downstroke, held by a bolt bearing in a notch; the tip has no hole and wants a clamp in the top rail, two plates and bolts squeezing the plate |
| Bungee | 23-1/2 in long at the top of the stroke, 29 at the bottom | It must lift the sash and blade, about 2 lb, with a few pounds to spare at 23-1/2 in. Try cords until the return is quick and the foot is not fighting it |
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
| Stop blocks, 2 | 3/4 x 3/4 x 1-1/2 maple | Under the table each side of the blade; the bottom rail meets them at the top of the stroke |
| Guide strips, 8 | 3/4 x 3/4 x 6 maple | Two per guide, front and back of a stile |
| Sash | 1 x 1 maple stiles 23-1/2 long, rails 6 x 1-1/2 | Holds and tensions the blade; the horns past each rail stay in the guides |
| Treadle | 1x6 x 42-3/4, with a 1-1/2 block | Hinged on a 1/2 in rod through the floor rails |
| Blade | 300 mm ryoba, replaceable (Suizan, ordered) | The rip edge cuts; the crosscut edge at the back is not used and is exposed where it passes through the table |

Not drawn: the screws and bolts, braces from the posts to the floor
rails (a 6 ft post on a 1-1/2 in rail needs them), the two eye bolts,
and a weight on a cord over a pulley to feed the board at a steady
pressure, which is worth adding once the saw cuts.

## Building it

Nobody has built this yet, so the order below is read off the model,
not off a bench. Heights are from the floor unless a step says
otherwise, and sizes are rounded to a sixteenth; `build.py` has them
exactly.

1. **Buy the blade and measure it** against the table above. If the
   toothed length, the plate, the kerf or the width differ, change them
   at the top of `build.py`, run it again and build from the new
   numbers: the sash opening and the fence follow the blade.
2. **Cut the parts** in the parts table.
3. **Drill the floor rails for the hinge rod**, the two clamped together
   so the holes line up: 17/32 in, 5 in from the back end and 1-1/2 in
   up from the bottom edge.
4. **Make the base.** Lay the two sleepers flat, 42 in apart, and
   stand the floor rails on edge across them, 8-1/8 in between their
   inner faces and centred on the sleepers, ends flush with the
   sleepers' outer edges. Screw down through the rails.
5. **Put the guide strips on the posts** while the posts are still on
   the bench. Each post gets four on the 3-1/2 in face that will look
   inward: a front and a back strip 1-1/8 in apart, centred on the
   face, from 24 to 30 in above the post's foot and again from 36 to
   42 in. Glue the back strips; only screw the front ones, so they can
   be shimmed or taken off.
6. **Stand the posts on the floor rails**, faces flush with the rails'
   faces, each post's front face 13-7/16 in back from the rail's front
   end. Fasten them and brace them to the rails (the braces are not
   drawn). Check the inner faces are 8-1/8 in apart top and bottom.
7. **Hang the table frame.** Bolt an apron to each post's outer face,
   its top 35-1/4 in from the floor and level, its front end flush with
   the front of the floor rail. Stand a front leg under each apron's
   front end on the front sleeper.
8. **Cut the table's openings.** On the plywood's centre line, a slot
   for the blade 1/8 in wide and 2-13/16 long, starting 13-3/4 in from
   the front edge. Each side of it, an opening for a stile and its
   post, 2-3/4 in wide and 3-3/4 front to back, its inner edge 2-7/8 in
   from the centre line and its front edge 13-3/8 in from the table's.
   Glue the two stop blocks to the underside, long way across the
   table, from 1 to 2-1/2 in each side of the centre line and from
   14-13/16 to 15-9/16 in back from the front edge: over the middle of
   the bottom rail.
9. **Make the sash's parts.** Saw a 1/16 in slot across the middle of
   each rail, half way through its height, for the blade's ends: in the
   top edge of the bottom rail and the bottom edge of the top rail.
   Drill the top rail 9/32 in down its middle to meet its slot, for the
   tension bolt. Change these to suit how the blade bought is held.
10. **Glue the sash up through the table.** The bottom rail runs under
    the table and the top rail over it, so the finished sash cannot be
    put through the openings afterwards. Pass both stiles through the
    table's openings, then glue the rails between them 12-1/2 in apart,
    leaving a 4 in horn beyond each rail, with the table loose between
    the rails. Glue it flat and square: a twisted sash binds.
11. **Lower the table and the sash over the posts together**, each
    stile between its front and back strips, and screw the table to the
    aprons. Slide the sash through its whole 5-1/2 in by hand. It should
    drop under its own weight; wax the stiles and shim the front strips
    until it does.
12. **Put the top beam on the posts** and an eye bolt down through its
    middle for the bungee.
13. **Make and hang the treadle.** Glue the 1-1/2 in block across the
    top of the board's back end and drill it 17/32 in through its
    middle, across the board. Put the rod through one floor rail, the
    block and the other rail. The treadle is 5-1/2 in wide in an
    8-1/8 in gap, so it needs a spacer or a collar on the rod each side
    (not drawn) to stay under the blade.
14. **Fit the blade**, teeth down and toward the front, down through
    the table's slot, its ends in the rails' slots. Tighten the tension
    bolt until the plate rings when plucked and does not bow when
    pushed sideways with a finger.
15. **Tie the rope** from the bottom rail to the treadle, 25-1/4 in
    between knots, so that the treadle lands on the front sleeper when
    the bottom rail's top is 6-1/4 in under the table.
16. **Hook the bungee** from the beam's eye to the top rail and tune it
    as the table above says. It should bring the bottom rail up onto
    the stop blocks every stroke without a bang; glue leather to the
    blocks if it knocks.
17. **Set the fence and make a test cut.** Clamp the fence with its
    face 1/16 in plus half the kerf from the middle of the blade, its
    end just past the teeth. Saw a slice off a scrap, measure it at
    both edges and both ends, and move the fence until it is even.

## Where the numbers came from

The 4 in board and the 1/16 in veneer are what the saw is for. The
blade's sizes are typical of a 300 mm replaceable rip blade and are
guesses until one is measured. The lumber is nominal 2x4 at 1.5 x 3.5.
Everything else is derived in `build.py`: the sash opening from the
board, the stroke and the clearances; the treadle's 11 degree swing from
the stroke and the rope's 28.8 in arm.

The test slides the sash to 0, 2, 4 and 5-1/2 in and checks at each that the
teeth reach at least 1/2 in past the board both ways, that the rails
clear the table and the board, that the stiles fill all eight guide
strips, and that nothing interferes; it checks the bottom rail meets
both stop blocks at 5-1/2 in and would be inside them a quarter inch on;
it swings the treadle through its 11 degrees and checks it stays off
the floor; and it checks the fence's
face is a veneer from the kerf.

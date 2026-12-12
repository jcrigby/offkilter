# Puzzle lock: four worms, four racks, one carriage

The last stage of a gear puzzle that does not exist yet. The puzzle is
to be a train of odd-shaped gears on axles that slide in and out; this
is what the train works on in the end. A carriage has a rack at each
corner and each rack sits in a worm. Nothing here has been made.

    cargo build --release -p ok-mcp
    python3 examples/puzzle-lock/build.py
    cargo test -p ok-render --test puzzle_lock

![shut](out/shut.png)

![from above](out/above.png)

## Why it takes all four

- **A worm drives its rack; the rack cannot drive the worm.** The
  thread climbs at 7.1°, and plastic on plastic does not start to
  slide until about 11° (a friction of 0.2, the low end of what is
  published for PETG on itself).
- **So a worm that is not being turned holds its corner.** The other
  three cannot carry the carriage past it: it would have to rack, and
  the racks on the other side stop that.
- **All four turning the same way at the same rate** carry the
  carriage 6.28 mm a turn, 20 mm from shut to open in 3.2 turns.
- The worms never leave their racks. Whether a worm is driven is
  decided further up the train, which is the part still to design.

The build tries these on the solids rather than taking them from the
arithmetic. It puts a worm and its rack in a tab and asks the kernel
what volume they share:

| | tried at | shared |
|---|---|---|
| worm and rack in step | five places along the travel, each of the four worms | nothing |
| worm turned, carriage still | 30°, 90°, 180° | 32, 208, 341 mm³ |
| carriage pushed, worm still | 0.5, 1.5, 3.1 mm | 29, 201, 377 mm³ |

One of each is kept in the document and the regression test asks the
kernel again.

## Measure these first

| what | in the model | how to check |
|---|---|---|
| backlash, rack tooth to worm space | 0.4 mm | print a worm and the carriage, turn by hand: it should run without binding or rattling |
| friction, PETG on PETG | 0.2 | with the worms in, push the carriage: it must not move |
| cradle slot over the 6 mm shaft | 6.3 mm | the worm should spin freely and not wobble |
| end play, thread to cradle | 0.3 mm a side | the worm should not walk along its axis under load |

## Parts

| part | size | what it does |
|---|---|---|
| worm, four alike (`out/worm.stl`) | thread 20 mm across and 30 long, module 2, one start, right-handed; 6 mm shaft; a 12-tooth module 1.5 gear on the outer end; 11 g | turns in two cradles and carries its rack; the gear is where the train will come in |
| carriage (`out/carriage.stl`) | 124 x 38 x 17 mm and the racks, 102 g | seven teeth to a rack, leaning 7.1° as the thread does; a slot down the middle |
| base (`out/base.stl`) | 164 x 92 x 4 mm, 113 g | a pad the carriage runs on, eight open cradles, two holes for the screws |
| M4 shoulder screws, two, bought | | through the slot into the base: they hold the carriage down and stop it at each end of its travel |

## What is not drawn

- Anything that holds the worms down in their open cradles: the box's
  lid, when there is a box.
- The door the carriage lets fall, and the train that turns the worms.

## Where the numbers came from

- Module 2 and a 16 mm pitch diameter: teeth big enough to print and
  to see, and a lead angle well under the friction angle.
- The rack's teeth are straight and lean by the lead angle, which is
  how the thread runs where it faces the rack. A worm falls away from
  a straight tooth either side of that line, so the face is 10 mm on
  a 16 mm worm.
- The worm and the racks are the kernel's `add_worm`, which this
  example was the reason for: the rack is drawn from its worm's
  numbers, on the same plane, so the two are in mesh by construction
  and the checks above are checks of the kernel.

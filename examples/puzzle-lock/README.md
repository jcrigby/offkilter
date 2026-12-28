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

## Zones: racks with teeth in some places and none in others

The theory, written up as an article with its tongue in its cheek and
its theorems in earnest: [Worm Algebra](worm-algebra.md).
Its theorems are proved in Lean 4 in [`lean/`](lean/README.md), core
Lean only: `cd lean && lake build` checks them all in two seconds.

`zones.py` is the arithmetic for designs that go further: a rack with
several faces (a cross, seen from its end), each with toothed and bare
stretches, and worms that may touch more than one rack. It needs no
kernel and draws nothing.

    python3 examples/puzzle-lock/zones.py

- A worm with teeth in its thread ties that rack to itself. A worm
  facing a bare stretch does nothing.
- Racks and worms joined through engaged teeth form a group. A group
  has one way to move and every worm in it must turn: the number of
  worms is the number of hands.
- If the signs round a loop of racks and worms disagree, the group
  cannot move. A rack with no worm engaged is loose.
- A move runs until a zone's end reaches a thread's end or a rack
  reaches a stop. The search finds the way through that needs the
  fewest hands at once, then the fewest moves.

What it finds for the worked designs (`out/zones.json`):

| design | opens | hands | moves |
|---|---|---|---|
| one cross rack, four worms, handing over | yes | 2 | A+B, then B+C, then C+D |
| the same with C arriving 4 mm late | yes | 2 | A+B, B alone for 4 mm, B+C, C+D |
| two racks and a worm S between them | yes | 2, or 3 in the wrong order | A+S and A+C take rack one out, then B+D and B+S take rack two |
| two shared worms that take the racks opposite ways | no | | jammed from the start |
| the mango: a drawer on two worms whose dowels are push-pushes, a hidden button that unblocks the first and the first out unblocking the second | yes | 2 | push A, push B, push C, then B+C |
| the same, with the second dowel also needing the button pushed back off | yes | 2 | push A, push B, push A again, push C, then B+C |
| a rack that, halfway out, frees the pin that is another worm's clutch | yes | 1 | A to halfway, push P, then B |
| two plungers: each a rack the hand pushes, turning a worm through spur gears; both worms in one bolt | yes | 2 | A and B in together, level all the way |
| the same drawn as its own mirror image, with two worms of one hand | no | | each plunger asks the bolt to go the other way |
| the same with worms steep enough to be driven backwards | yes | 1 | A in, and B goes in with it |

**Switches and interlocks.** A knob can be on a push-push spindle, a
switch: it drives its worm only while the switch is on, and a worm
whose switch is off holds its rack as firmly as one nobody turns. A
switch with no worm is a plain button that only holds state. A push
is a move of one hand. An interlock on a switch is the conditions that
must hold for it to be pushed: another switch on or off, or a rack
between two places (it was in the way). Interlocks do not spoil
reversibility: a push changes only its own switch and an interlock
does not read its own switch, so whatever allowed a push allows the
push back. The script checks that every move from every position it
reaches can be taken back, for every design: 146 moves, all
reversible.

**Plungers.** A worm may be turned by a plunger instead of a knob: a
rack the hand pushes, in mesh with a spur gear on the worm's shaft. A
spur gear drives both ways, so the plunger is one more rack in the
worm's group and moves exactly as the worm turns; the hand on it is
the worm's. Two plungers whose worms share a bolt therefore go in
together or not at all, and stay level the whole way (a reader's
design; section 11 of the paper). `plungers.py` draws it in the
kernel: each plunger drives a compound gear (12 teeth on the plunger,
30 on a 12-tooth pinion on the worm's shaft), so 22.6 mm of push
turns each worm once and slides the bolt 6.28 mm. Plunger A rides
over its gear and plunger B under its own, because the two halves
are alike under a half-turn, not a mirror: both worms are
right-handed. The build tries every mesh on the solids at three
places along the stroke (nothing shared), then one plunger pressed
alone and the mirrored drawing (a worm in the bolt each time), and
writes `out/plungers.okpart`, `plungers_out.png`, `plungers_in.png`,
`plungers_above.png` and `plungers.json`.

What it leaves out, all of which a real one has:

- **Free knobs give themselves away.** A worm facing a bare stretch
  spins with no resistance, so a solver can feel which knobs are in
  play. The arithmetic does not model feel.
- **Coming into teeth.** A worm has to be at the right angle when a
  toothed stretch reaches it, or the first tooth meets the thread
  end-on. The zone's ends want a lead-in.
- **Backlash.** One hand going from knob to knob a backlash at a time
  does what the hands count says needs several.

`phase.py` asks the kernel the one question the arithmetic cannot
answer by counting: when can two racks be in one worm? Only when
their positions differ by a whole number of pitches, within the
backlash (`out/phase.json`). So a rack reaching a worm that already
holds another gets in only at certain places.

`CHEAP-PARTS.md` is a survey of what these mechanisms could be built
from if the round parts are bought (stock worm and wheel sets, screws
and nuts, one-way clutches, touch latches) and only flat plates are
made, with the day's prices and what must be tried first.

`video/` is an eight-minute narrated film of the article,
from It Takes Two to the mango, the Lean proofs and the reader's plungers: `script.md` is the shot list, `parts.py`
exports the parts, `scene.py` renders the mechanism shots in Blender
and `flat.py` the drawings, and `make.py` speaks the narration with
Piper and cuts the film with ffmpeg. The frames and the film are not
committed; the scripts regenerate them.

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

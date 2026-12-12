# It Takes Two

A bolt that two knobs must draw together. The bolt has one rack down
its side and two worms on that rack, each with a knob at an opposite
end of the puzzle. Nothing here has been made.

    cargo build --release -p ok-mcp
    python3 examples/it-takes-two/build.py
    cargo test -p ok-render --test it_takes_two

![shut](out/shut.png)

![open](out/open.png)

## Why it takes two

- **A worm drives the rack; the rack cannot drive a worm.** The
  thread climbs at 7.1°, and plastic on plastic does not start to
  slide until about 11° (a friction of 0.2, the low end of what is
  published for PETG on itself).
- **So the knob that is left alone holds the bolt.** Turning one knob
  takes up the backlash, 0.4 mm, and stops.
- **It takes two knobs, not two hands at once.** Reasoned from the
  geometry, not modelled or tried: turn one knob to its stop, turn
  the other as far, and the first is free for another 0.4 mm. About
  forty such steps open it with one hand. Less backlash makes that
  slower and never impossible.
- **Both knobs turned together, at the same rate,** draw the bolt
  6.28 mm a turn: 16 mm, two and a half turns, and the tongue is out
  of the keeper.
- **The knobs are 144 mm apart**, one at each end, so it is two hands
  or two people.
- **They turn opposite ways as each turner sees it.** Both worms are
  right-handed and on one line, so they turn the same way about that
  line. Seen from its own end, one knob goes clockwise and the other
  anticlockwise. A left-handed worm at one end would make both
  clockwise; as drawn, the disagreement is part of the puzzle.

The build tries this on the solids, asking the kernel what volume a
worm and the bolt's rack share:

| | tried at | shared |
|---|---|---|
| both worms in step with the bolt | five places along the travel, both worms | nothing |
| one knob turned, the bolt carried by it: the turned worm | 0.5, 1.5, 3.1 mm, either knob | nothing |
| the same: the other worm | 0.5, 1.5, 3.1 mm | 23 to 26, 161 to 174, 306 mm³ |

The first of each is kept in the document and the regression test
asks the kernel again.

## Measure these first

| what | in the model | how to check |
|---|---|---|
| backlash, rack tooth to worm space | 0.4 mm | turn one knob: the bolt should move a hair and stop dead |
| friction, PETG on PETG | 0.2 | push the bolt by hand: neither knob may turn |
| cradle slot over the 6 mm shaft | 6.3 mm | the worms should spin freely and not wobble |
| the keeper's hole round the tongue | 0.4 mm a side | the tongue should enter without being steered |

## Parts

| part | size | what it does |
|---|---|---|
| worm, two alike (`out/worm.stl`) | thread 20 mm across and 26 long, module 2, one start, right-handed; 6 mm shaft; a 28.5 mm knob, 13 g | one at each end, knob outward |
| bolt (`out/bolt.stl`) | 116 x 16 x 20 mm, a rack down one side and a 24 x 6 mm tongue at one end, 46 g | slides 16 mm; a slot down the middle for the screws |
| base (`out/base.stl`) | 182 x 62 x 4 mm, 82 g | a pad the bolt runs on, four open cradles, two screw holes |
| keeper (`out/keeper.stl`) | a 4 mm plate with a slot for the tongue, open below | stands in for the staple on a lid or a drawer front: it lifts off when the tongue is out |
| M4 shoulder screws, two, bought | | through the bolt's slot into the base: they hold it down and stop it at each end |

## What is not drawn

- The box. The keeper is a stand-in for whatever the bolt locks.
- Anything that holds the worms down in their open cradles: the lid.
- Anything that undoes part-way progress, which is what it would
  take to make the two knobs need turning at the same moment.

## Where the numbers came from

The worm and rack are the puzzle lock's (`../puzzle-lock`), drawn with
the kernel's `add_worm`. The rack is one feature, long enough to lie
under both worms at both ends of the travel.

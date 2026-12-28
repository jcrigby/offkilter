# MFT routing template and pin plugs

A printed template for finishing the dog holes of an MFT top to 20 mm
with a router, and plugs that pin it to pilot holes for the first
placement. The bench and its grid are in `examples/mft/README.md`; the
snap-together rule that came first is `examples/mft-rule`.

```sh
cargo build --release -p ok-mcp
python3 examples/mft-template/build.py        # the document, the STL, pictures, numbers
cargo test -p ok-render --test mft_template   # what CI runs
```

![the print: the template with four plugs in its windows](out/print.png)

**Set aside, 27 December 2026.** The one print of it stopped at layer
33 of 50 when the printer's SD card failed (issue #185). The owner
chose an MDF template with printed bushings instead:
`examples/mft-bushings`. Nothing below has been tested.

## How it is used

The owner's plan, 26 December 2026:

1. Lay the grid out with a rule and drill a pilot at each hole.
2. Bore each hole to 5/8 in, from the bottom first and then from the
   top, so neither face tears out.
3. Lay the template over the holes and run a 1/2 in bearing-guided
   flush trim bit round each template hole. The bearing rides on the
   template; the cutter, the same diameter, leaves a 20 mm hole.
4. Move the template along on dogs through its holes into finished
   holes, and repeat.

**The outer rows** are not on the 96 pitch: on the top they sit 32 mm
from the edge and 64 from the row inside them
(`examples/mft/README.md`, section 1). So the template has four lines
of holes each way, at 0, 32, 96 and 192. The lines at 0, 96 and 192
are the field. The line at 32 is the outer row's: with dogs through
the 96 and 192 lines into the top's first two field rows, the 32 line
stands over the outer row, and the 0 line is over the top's edge.
Turn the template round for the opposite side. The hole where the two
32 lines cross does the four corner holes.

![the template from above](out/template_top.png)

**The first placement** has no finished holes to sit on. A plug drops
into a template hole and has a 3/8 in bore on its centre; a 3/8 pin
through the plug into a 3/8 pilot hole in the work fixes that template
hole over that pilot. Two plugs fix the template. So leave two holes
as 3/8 pilots, a pitch or two apart, bore the rest to 5/8, pin the
template to the two pilots and rout the others it covers. Then move
the template onto finished holes with dogs, bore the two pilots out
and rout them like the rest.

## Things to get right

- **Bearing in the template, cutter below it.** Set the depth so the
  bearing runs inside the 8 mm of template and the flutes start at its
  underside. Flutes turning inside a printed hole will cut or melt it.
- **Rout a test hole in scrap first** and try a dog in it. The
  template's holes are drawn 20.1 because printed holes come out a
  little small; if the dog is tight or loose, change `BORE` and print
  again before touching the top.
- **Hold the template down.** Pins and dogs locate it; they do not
  stop it lifting. Clamp it or use double-sided tape.
- **Light passes.** The print is PLA with two walls round each hole.
  That is enough to guide a bearing taking off 2 mm, not to lean on.
- **The edge notches** mark every line of holes, for setting the
  template to pencil lines instead of pins.

## Measure these first

Nothing here has been printed or cut.

| What | In the model | How to check |
|---|---|---|
| Template hole | 20.1 | Rout a hole in scrap through it; a dog should slide in without shake. Change `BORE`. |
| Plug in a template hole | 19.9 body | Should push in by hand without wobble. Change `PLUG`. |
| Pin bore | 9.7 for a 9.525 pin | The 3/8 pin (a bolt, a dowel pin, a drill's shank) should slide. Change `PIN`. |
| Hole spacing | 96 | A rule across the template's holes, same edge to same edge. The rule segments measured 96 on this printer. |
| Bearing height on the bit | about 5 | Must be under the 8 mm of plate, with room to set the depth. Change `T`. |
| Bit's cut length | 1 in assumed | Has to reach through the top below the template. |

## Parts

| Part | Size | What it does |
|---|---|---|
| Template, printed | 228 x 228 x 8 | Sixteen 20.1 holes on lines at 0, 32, 96 and 192 each way, four windows, a notch in the edge on every line |
| Plug, printed, 4 | 26 flange, 19.9 x 8 body, 9.7 bore | Centres a 3/8 pin in a template hole; two in use, two spare |

`out/plate.stl` is all five on one plate: the plugs stand flange down
in the template's windows.

## Where the numbers came from

- 96 mm and 20 mm: the MFT grid; 64 and 32 for the outer rows: the
  Paulk plans, as on the owner's full-size pattern. 3 x 3: the most a 256 mm bed holds.
  228 square: a 240 plate failed to slice (the printer reserves a
  corner of the bed), so the margin past the outer holes is 8 mm.
- 5/8 rough bore, 1/2 in bit, 3/8 pilots and pins: the owner's tools
  and plan.
- 20.1, 19.9 and 9.7: allowances for printed holes and bodies, guessed
  from the rule segments' print. Not tested.

# MFT template bushings: 1 in to 20 mm and to 1/2 in

Two small printed bushings for a shop-made MDF template: nine 1 in
holes, laid out by hand and bored with a Forstner bit. One bushing
reduces a hole to 20 mm for the router; the other reduces it to 1/2 in
to hold a dowelling jig's steel guide bushing for drilling 3/8 in
pilot holes. They replace the printed template of
`examples/mft-template`: its first print died at layer 33 on a failing
SD card, and the owner decided not to print large things for this. The
bench is in `examples/mft/README.md`.

```sh
cargo build --release -p ok-mcp
python3 examples/mft-bushings/build.py        # the document, the STL, pictures, numbers
cargo test -p ok-render --test mft_bushings   # what CI runs
```

![both bushings](out/bushings.png)

![in section](out/bushings_section.png)

## Parts

`out/bushings.stl` holds one of each, as they print.

| Part | Size | What it does |
|---|---|---|
| Router bushing | 25.4 outside, 20.1 bore, 12 tall, no flange | A 1/2 in bearing-guided bit runs round its bore and leaves a 20 mm hole |
| Drill bushing | 25.4 body 12 long, 12.8 bore, 32 x 2 flange | Holds a 1/2 in steel drill guide over the centre of a template hole |

## How they are used

- **Drill bushing:** drop it in a template hole, flange up, slide the
  steel guide into it and drill the 3/8 in pilot.
- **Router bushing:** drop it in the hole. It has no flange, so the
  router's base slides over it, and it rests on the work under the
  template. It is 12 tall, so in 1/2 in MDF it sits just under the
  surface; in 3/4 in MDF it sits at the bottom, where the bearing of a
  top-bearing bit runs. Set the depth so the bearing, not the flutes,
  is inside it.

## What limits the accuracy

- **The MDF holes set the spacing,** not the bushings. A bushing only
  centres on the hole it is in.
- **Slop adds straight to the error.** A bushing that slides freely in
  its hole can sit off centre by half the clearance, and so can the
  steel guide in the drill bushing. Snug is better than easy.
- **A Forstner bit's hole is not exactly 1 in,** and MDF swells. If the
  bushings are loose or will not go in, change `OD` and print again; a
  wrap of tape cures a loose one meanwhile.
- **Put the router bushing in bed side up.** The first printed layer
  spreads a little and narrows the bore at that end.

## Measure these first

Nothing here has been printed.

| What | In the model | How to check |
|---|---|---|
| Template hole | 25.4 | Calipers across a bored hole in the MDF. Change `OD`. |
| Router bushing's bore | 20.1 | Rout a hole in scrap through it and try a dog. Change `DOG`. |
| Drill bushing's bore | 12.8 for a 12.7 guide | The steel guide should push in by hand. Tight: run a 1/2 in drill through it. Loose: lower `GUIDE`. |
| MDF thickness | 1/2 in or more | Under 12 mm the router bushing stands proud. Change `H`. |
| Steel guide | 1/2 in outside, 3/8 in bore | Calipers. |

## Where the numbers came from

- 1 in, 1/2 in, 3/8 in and the MDF template: the owner's tools and
  plan, 27 December 2026.
- 20.1 and 12.8: 0.1 over, for what a printed hole loses. A guess
  carried over from `examples/mft-template`; not tested.

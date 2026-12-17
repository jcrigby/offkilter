# The dome router, in Lean

Appendix A of the film (`../video`, shots 17 to 22): what the film
says about the jig, said again in Lean 4 and proved. Lengths are whole
numbers of 0.0001 mm, so every number in `../build.py` is whole and
core Lean, which has no real numbers, needs no fractions.

| the film says | in Lean | file |
|---|---|---|
| the parallelogram: the router does not tilt | `never_turns`, `carriage_translates` | `Linkage.lean` |
| every point of the carriage moves on a circle as long as the links | `on_a_circle`, `ball_on_circle` | `Linkage.lean` |
| turn the table as well, and the ball sweeps a sphere | `Turn`, `sweeps_a_sphere` | `Linkage.lean` |
| and only with the centre on the axis: 0.1 mm off, a half turn takes the ball off it | an `example` | `Linkage.lean` |
| the router is never moved, only the links; both centres on the axis | `the_router_is_never_moved`, `centres_on_the_axis` | `Machine.lean` |
| concave R 60, convex R 61.5, the wood 1.5 | `concave_sixty`, `convex_sixty_one_and_a_half`, `the_wood_is_one_and_a_half` | `Machine.lean` |
| one more shim each pass, 2 mm deeper; the dish 5.46 deep on two | `one_more_shim`, `dish_on_two_shims` | `Machine.lean` |
| both cuts on two shims leave 1.5 mm of wood | `wood_on_two_shims`, `a_shim_counts_once` | `Machine.lean` |
| a bit set wrong counts twice (the film had not said this) | `the_bit_counts_twice`, `the_gauges` | `Machine.lean` |
| a square fits its pocket either way up | `fits_iff`, `either_way_up`, `still_fits` | `Square.lean` |
| so the face is concentric with the dish within 0.2 mm | `dish_and_face_concentric` | `Square.lean` |

Core Lean only, no Mathlib, so nothing to download but the toolchain,
which `lean-toolchain` pins (4.37.0, as `examples/puzzle-lock/lean`):

```sh
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
cd examples/dome-router/lean
lake build                 # a second
lake env lean Check.lean   # propext, Classical.choice, Quot.sound, or none; never sorryAx
```

## What the model decides, and what it leaves out

1. **A turntable is anything that keeps heights and distances from its
   axis** (`Turn`). Lean has no sines, and the proof needs none: it
   uses only that a turn is an isometry about the axis.
2. **Being a parallelogram is a definition**: both links are the same
   vector `u`. Four bars of these lengths can also cross (the
   antiparallelogram); the jig is assembled as a parallelogram, and
   the theorems are about the jig as built.
3. **The cut surface is the ball's far side** (concave) or near side
   (convex), so the radii are the link plus or minus the ball. That a
   ball sweeping a sphere of centres cuts a sphere one ball radius
   further or nearer is the envelope argument of `../README.md`; it is
   not proved here.
4. **The stop is not proved.** That the ball stays 1.3 mm inside the
   pocket's walls at 25.5 degrees and meets them past 26 needs sines.
   `crates/ok-render/tests/dome_router.rs` measures it on the solids
   instead.

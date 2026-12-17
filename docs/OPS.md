# Driving offkilter with ops

Every edit to an offkilter document is one JSON op. The browser sends
them over its WebSocket; scripts and agents send the same ops to
`POST /api/docs/<id>/ops` (or through the `ok-mcp` server, which wraps
them in tools). This is the reference for writing them.

Units are millimetres and degrees. Ids are integers the kernel hands out
in op results; a `report` lists every feature, entity, constraint, face
and instance with the id or reference that names it.

## Workflow

1. Create a document (`POST /api/docs`, or the MCP `create_document`
   tool). It has one part studio tab with id 1.
2. Add a sketch on a plane, draw in it, then extrude it.
3. Read the report: it lists the bodies with every face's `reference`
   (`{feature, local, part}`), so later features (a sketch on a face,
   a hole, a fillet on an edge between two faces, a shell) can name
   what they act on. Faces are named by the feature that made them, so
   the references survive edits upstream.
4. Keep going: holes, fillets, patterns, more sketches on faces. Check
   `errors` in the report after each step; a failing op names its index
   and leaves the earlier ops applied.
5. Look at it: `GET /api/docs/<id>/screenshot?view=iso` (or the MCP
   `screenshot` tool) renders the tab to a PNG; `view=top|front|right|iso`
   or `x,y,z`, `section=z:10` cuts it open.
6. Export STL or STEP, or open the document in the browser (the server
   relays every op live to whoever has it open).

## Op envelopes

An op on a part studio tab is wrapped as

```json
{ "type": "studio", "tab": 1, "op": { ...studio op... } }
```

an op on an assembly tab as `{ "type": "assembly", "tab": 2, "op": {...} }`,
and a sketch op as a studio op:

```json
{ "type": "studio", "tab": 1,
  "op": { "type": "sketch", "id": 3, "op": { "type": "add_circle", "center": { "x": 0, "y": 0 }, "radius": 5 } } }
```

The MCP `apply` tool wraps bare studio, sketch and assembly ops for you.
Document-level ops need no envelope: `add_part_studio {name}`,
`add_assembly {name}`, `rename_tab {tab, name}`, `delete_tab {tab}`,
`rename_document {name}`.

Op results carry the ids of what was made: a studio op's result has
`studio.feature` (the new feature's id), `studio.entities` (new sketch
entity ids, in the order the op names them) and `studio.constraint`; an
assembly op's result has `instance` or `mate`.

## Common shapes

- `Vec2`: `{ "x": 0, "y": 0 }`; `Vec3` adds `z`.
- `PlaneRef`: `{ "type": "standard", "base": "top" | "front" | "right", "offset": 0 }`,
  `{ "type": "face", "face": FaceRef, "offset": 0 }` (a planar face of a body), or
  `{ "type": "rotated", "base": "top", "axis": "x" | "y" | "z", "angle": 30, "offset": 0 }`.
  Top is the XY plane (normal +Z), Front is XZ (normal −Y), Right is YZ (normal +X).
  `offset` moves the plane along its normal, so a front sketch at offset `o` lies
  at world y = −o. The sketch frames (sketch x right, sketch y up, in the plane):

  | plane | the plane at `offset` o | sketch x | sketch y | normal |
  |-------|-------------------------|----------|----------|--------|
  | `top` | z = o | +X | +Y | +Z |
  | `front` | y = −o | +X | +Z | −Y |
  | `right` | x = o | +Y | +Z | +X |

  A sketch point (u, v) is at world `origin + u·x + v·y`; the sketch's y axis
  (the line u = 0, what `add_revolve`'s `y_axis` turns about) is the world line
  {x = 0, y = −o} on a front sketch and {x = o, y = 0} on a right one, vertical
  in both; so a revolve-cut about a vertical axis at world (x₀, y₀) is drawn on
  `front` at offset −y₀ about a construction line at u = x₀ (or on `right` at
  offset x₀ about u = y₀), the profile's heights being sketch y = world z.
  `rotated` turns the base plane's whole frame about the world `axis` through the
  origin by `angle` degrees, right-handed (counter-clockwise seen from the axis's
  positive end), then applies `offset` along the turned normal: `top` about `x` by θ
  keeps sketch x = +X and has sketch y = (0, cos θ, sin θ), normal (0, −sin θ, cos θ);
  `top` about `x` by −90 is a vertical plane facing +Y (sketch x = +X, sketch y =
  −Z), the front plane's mirror. A `face` plane's frame is canonical (the report's `sketches[].plane` gives it):
  origin at the world origin's projection onto the face, sketch y = normal × X
  (normal × Y when the normal is within about 25° of X), sketch x completing a
  right-handed frame; for the six axis-aligned faces that is x, y = (+X, +Y) at
  normal +Z, (+X, −Y) at −Z, (+X, +Z) at −Y, (+X, −Z) at +Y, (+Y, +Z) at +X and
  (+Y, −Z) at −X: a face plane that looks the way a standard plane does has that
  plane's frame. `examples/okmcp.py`'s `Part.plane_point(sketch, world_point)`
  converts a world point into any sketch's coordinates from the report's frame.
- `FaceRef`: `{ "feature": 2, "local": 1, "part": 0, "near": [...] }`, copied from a
  report. `local` 0 and 1 of an extrude are its start and end caps; the sides follow.
  `part` numbers the pieces when a later feature splits a face, and `near` (hashes of
  the neighbouring pieces' origins, filled in by the report) lets the reference find
  its piece again if an edit reorders them; both may be left out when writing a
  reference by hand, meaning the first piece.
- `EdgeRef`: `{ "a": FaceRef, "b": FaceRef }`, the edge where two faces meet. One facet
  of a cylinder names the whole cylinder, so `{a: top, b: cylinder}` is the whole rim.
- `ExtrudeDirection`: `"normal"`, `"reverse"`, `"symmetric"`.
- `ExtrudeEnd`: `{ "type": "blind" }`, `{ "type": "through_all" }`, `{ "type": "up_to_face", "face": FaceRef }`.
- `ProfileSelection`: `{ "type": "all" }`, `{ "type": "largest" }`, `{ "type": "indices", "indices": [0] }`
  (regions of the sketch, largest first, as the report's `regions` counts them).
- `BodyOp`: `"new"` (a new body), `"add"` (union into existing bodies), `"remove"` (cut), `"intersect"`.

## Studio ops

Feature ops (each returns the new feature's id; `name` may be null):

| op | fields |
|----|--------|
| `add_sketch` | `plane: PlaneRef, name` |
| `add_extrude` | `sketch, depth, direction?, end?, profiles?, op?, name` |
| `add_revolve` | `sketch, axis: {type: "x_axis"|"y_axis"} or {type: "line", line}, angle? (360), profiles?, op?, name` |
| `add_hole` | `sketch` (its points are the hole centres), `diameter, depth?, through_all?, direction?, counterbore?: {diameter, depth}, countersink?: {diameter, angle?} (90° by default), name` |
| `add_blend` | `kind: "fillet"|"chamfer", edges: EdgeRef[], size, name` |
| `add_shell` | `thickness, faces?: FaceRef[]` (faces to leave open), `name` |
| `add_sweep` | `sketch` (profile), `path` (a sketch holding the path), `profiles?, op?, name` |
| `add_loft` | `sketch, sketch_b, op?, name` |
| `add_boolean` | `op: "union"|"subtract"|"intersect", targets: [feature ids], tools: [feature ids], keep_tools?, name` |
| `add_mirror` | `plane: PlaneRef, op?: "add"|"new", features?: [ids], bodies?: [indices], name` |
| `add_pattern` | `kind: {type: "linear", axis, spacing} or {type: "circular", axis, angle}, count, op?, features?, bodies?, name` |
| `add_move_face` | `faces: FaceRef[], distance` (negative pushes in), `name` |
| `add_draft` | `faces: FaceRef[], neutral: PlaneRef, angle, name` |
| `add_split` | `plane: PlaneRef, bodies?, name` |
| `add_mesh` | `vertices: Vec3[], triangles: [[i,j,k]...], name` |
| `add_puzzle` | `plane: PlaneRef, cols, rows, pitch, thickness, gap? (0), bit? (6.35, the pin router bit), lock? (20°, how far tab necks lean in), grain?: "x"|"y", web? (0: height of the alignment web filling the gaps), seed?, jitter? (mm the interior corners wander), fixture? (0: pocket depth of a printable tray holding every piece), groove? (0: groove depth of the printable pattern plate, the gap lattice cut into a slab for a pilot the size of the gap to follow while a bit that size cuts every piece from one board, the kerf being the gap; the board's thickness and a little), show?: "design"|"light"|"dark"|"pattern" (the assembled design; one colour's pieces laid out for cutting from its board with each row `spread` further along, so the corners of pieces that meet diagonally in the design stay clear of the bit, exported as DXF for the templates; or the pattern plate alone, exported as STL to print), spread? (0: one bit diameter, the least that works), light?: {name, density}, dark?: {name, density} (each colour's wood, g/cm³: the pieces carry it as their material, so the parts list names the species and the masses follow), name`. A jigsaw puzzle: one body per piece, `Piece col,row light|dark` by checkerboard parity, plus `Alignment web` when `web` and a gap are set and `Printing fixture` when `fixture` is; the `pattern` layout is the one `Pattern plate` body (the grooves in a slab 10 mm wider than the board all round on a 3 mm floor, with a reference hole the size of the gap 5 mm inside the slab's front-left corner, outside the board, for setting the blank's fence on a duplicator), which needs `groove` and a gap. Every outline is lines and tangent arcs; the feature refuses (with every rule named) what the bit cannot cut: socket openings and concave radii under the bit, necks too thin (thinner still across the grain), tabs too near a corner or too tall, cells not convex. |
| `add_spectre` | `plane: PlaneRef, width, height` (the board, mm), `edge` (the tile's edge length), `thickness, gap? (0), curve?: "cubic"|"arc"|"ogee"|"hex"|"ellipse" (Kaplan's cubic; a circular arc of one radius, `(1/4 + bulge²) / (2 bulge)` edges, kinder to a router bit; an ogee, an S of two such arcs on every edge, radius `(1/16 + bulge²) / (2 bulge)`, that one ogee bit cuts, `bulge` at most 0.25; or half a hexagon on every edge, out then in, three straight pieces of half an edge at 60° standing √3/4 edge off it, which puts every corner of the tile on the triangular lattice of half-edge triangles, so the tile is a bundle of sawn triangular sticks and nothing is routed; `bulge` is ignored and `bit` must be 0, since its corners are sharp; or half an ellipse on every edge, out then in, as wide as the edge and `bulge` deep (0.4 is 0.8 of a semicircle, over 0 and at most 0.5), square to the edge at its ends like a semicircle but shallower so the tile's necks stay wide, and leaning, its crest 1.2/10.56 of the edge off the middle, back on a bump and forward on a dent, so a bump and the dent it meets are one curve and a mirrored tile fits nothing: a strictly one-handed tile, for milling round one solid stick with a ball-nose bit, `bit` its diameter), bulge? (0.6: how far the curve stands off the straight edge, as a fraction of it, the cubic's control offset or the arc's sagitta; 0 is the straight-sided tile; 0.2071 is the quarter circle, 0.2673 five sixteenths of one), bit? (0: diameter of the router bit each piece is cut with; the tile's four inside corners are filleted to its radius and the convex corners meeting them, at vertices of two tiles, rounded to match, so the pieces still nest; a curve tighter than the bit's radius is refused with both numbers), shift?: Vec2 (slides the tiling under the board, mm; zero centres the patch), angle? (0: turns the tiling under the board, degrees anticlockwise about the patch's centre, before the shift), scrap? (100: pieces smaller than this area, mm², the slivers the board's edge cuts off outer tiles, are left to the resin), web? (0: height of the alignment web filling the gaps), groove? (0: groove depth of the printable pattern plate, as for a puzzle), show?: "design"|"pattern"|"sample"|"template" (the top; the pattern plate; the template, a slab with a pocket per piece `groove` deep and the gaps standing between the pockets as ridges, with the board's rectangle scribed faintly across the pocket floors and the ridge tops as the trim line, for laying out tiles made one at a time at their exact spacing before they are taped and glued down, `Template`; or one whole tile as the pieces are cut, eroded by half the gap and filleted to the bit, at the board's centre, 3 mm thick whatever the board is, with the prism glue lines engraved 0.6 wide and 0.5 deep in its top: `Sample piece`, to print and try), scheme?: "mystics"|"one"|"two_random"|"two_turn"|"three_random"|"four_map"|"mix"|"profiles"|"prisms" (how the pieces get their woods: the mystic pairs dark and the rest light; all light; light or dark, or light, dark or the third, at random; light or dark by the tile's turn, which makes one of each mystic pair dark; four woods with no two neighbours alike, spread evenly, or with the light wood favoured and the fourth rare; by rip profile; by prism shape), seed? (0: the random schemes' draw), light?: {name, density}, dark?: {name, density}, third?: {name, density}, fourth?: {name, density}, rips?: [[Vec2, Vec2], ...] (cuts across the straight tile, in tile units, each along a 30° line, that split every piece into the strip profiles they make, for a top glued up from ripped stock; only with the bulge at 0; the `profiles` scheme then colours by profile, the kit's largest first), whole? (false: keep every tile the board reaches whole instead of clipping it at the board's edge, for a glue-up trimmed to the board afterwards; the bodies then sit in the whole tiles' box, the board inside it, and a PDF of the tab draws the board on the top view as the trim line), prisms?: [[Vec2, Vec2], ...] (glue lines across the straight tile, in tile units, vertex 0 at the origin and vertex 1 at [1, 0], each strictly inside the tile, that split every tile into the convex prisms a tile stick is glued up from before it is sliced into pieces; a piece is then `prism` j of its tile, and the bodies carry a `shade`: the pieces of one tile are rendered in one colour, and the prisms within it told apart by thin stripes at the prism's own angle, `180° × j / n`; a PDF of the tab fills each piece in its tile's gray with the same stripes in white; the MCP `spectre_prisms` tool finds the fewest cuts that satisfy the curve), name`. A puzzle top from the Spectre, the curved aperiodic monotile: the shallowest substitution patch that covers the board is laid under it, and every tile the board reaches becomes a body, `Piece n light|dark`, eroded by half the gap (reflex corners rounded as a bit would) and clipped to the board's edges (a tile the edge cuts in two is two pieces, one under `scrap` is none); under the default scheme the pairs that stand in for a ninth supertile, the mystics, are the dark pieces, since on this tiling no two woods can alternate; the pieces are named `Piece n light|dark|third|fourth` by their wood's slot. Plus `Alignment web` (the connected lattice of gaps, `web` high; a gap the board's edge closes off inside one piece's concavity is left to the resin) when `web` and a gap are set; or, as the `pattern` layout, the one `Pattern plate` body as for `add_puzzle`, every gap region a groove, those pockets included. Outlines are polylines at the facet angle, no finer than 10°. Refused with the reason: a gap over a quarter of the edge, a curve outside 0 to 1, a board no patch up to depth 5 covers. |
| `add_gear` | `plane: PlaneRef, center? (0,0), module, teeth, pressure_angle? (20), width, direction?, bore? (0), rim? (0), angle? (0), backlash? (0), shift? (0), fillet? (0), cone? (0), op?, name`. An involute spur gear as a body, straight from its numbers: external, the teeth round a disc with `bore` through it, or internal when `rim` (the ring's outer diameter) is given, the teeth pointing in. Standard full-depth teeth, the profile extruded `width` from the plane with the first tooth's centreline `angle` degrees from the plane's x axis; `backlash` thins each tooth at the pitch circle by that much (a printed pair wants 0.1 to 0.3 between them); `fillet` rounds every root corner with an arc of that radius (0.38 modules is the rack standard, and a printed gear is much stronger for it; an internal gear's spaces are narrow at the root and take about 0.15), and `shift` is an external gear's profile shift in modules (+0.3 takes a 12-tooth pinion at 20°; a shifted pair mates at the working centre distance, `module × (teeth₁ + teeth₂) / 2 × cos α / cos α'` with `inv α' = inv α + 2 (x₁ + x₂) tan α / (teeth₁ + teeth₂)`). Pitch diameter is `module × teeth`: mate two external gears at half the sum of their pitch diameters, a pinion in a ring at half the difference, and turn a gear with an even tooth count by `180 / teeth` so a space faces its mate's tooth. Refused with the rule named: fewer teeth than the pressure angle and shift allow without undercut (17 at 20°, 12 at 25°, 32 at 14.5°; the message says the shift that would do), a fillet over half a module or too big for the space, an internal gear with so few teeth its tips fall inside the base circle (34 at 20°), a bore or rim leaving less than a module under or outside the teeth. With `cone`, the pitch cone half-angle in degrees, it is a straight bevel gear instead: the apex at `center`, the teeth `module × teeth / (2 sin cone)` out along the plane's normal (`direction` reverse for the other way; no symmetric), `width` the face width along the cone (a third of that cone distance at most), the first tooth's centreline `angle` from the plane's x axis seen down the axis. For shafts at 90° the two cone angles are `atan(teeth₁ / teeth₂)` and its complement, and the gears mesh with their apexes at one point on perpendicular planes, one turned by half its pitch so a space faces the other's tooth. The teeth are drawn on the back cone as a spur gear of `teeth / cos cone` virtual teeth (Tredgold), which is what the undercut rule counts, and ruled to the apex; each flank is one face, the tips and roots lie on cones, and the bore is a cylinder. No rim, shift or fillet. |
| `add_worm` | `plane: PlaneRef, center? (0,0), module, starts? (1), diameter, pressure_angle? (20), length, direction?, left? (false), angle? (0), bore? (0), rack?: {start? (0), length, face, back, backlash? (0), side? (0)}, op?, name`. A worm as a body, straight from its numbers: a screw whose flanks are straight in a section through its axis (what a lathe tool set on centre cuts), the axis along the plane's normal through `center`, `length` of thread out from the plane (`direction` reverse for back from it, symmetric for half each way). `module` is axial: a thread every `π × module` along the axis, `starts` of them, so the lead is `starts × π × module`; `diameter` is the pitch diameter, the tips one module outside it and the roots 1.25 inside; the lead angle is `atan(lead / (π × diameter))`, and a worm holds its load (cannot be driven backwards) while that is under the friction angle, about 11° for plastic on plastic. `angle` is where the middle of a thread crosses the plane, degrees from the plane's x axis counter-clockwise seen from the normal's end: turning the worm is changing it. Each flank is one ruled face, the tips and roots lie on cylinders, the ends are flat. With `rack` the feature draws the rack that runs in that worm and not the worm: on the side `side` degrees round from the plane's x axis, from `start` along the normal for `length`, its teeth straight, leaning by the lead angle as the thread does where it faces them, `face` wide, thinner than the worm's spaces by `backlash` (a printed pair wants 0.3 to 0.4), with `back` of material behind their roots; its ends lean as its teeth do. A worm and a rack given the same plane, centre, module, starts, diameter, pressure angle, hand and angle are in mesh as drawn. A right-handed worm turned by θ carries its rack `lead × θ / 360` back along the normal: draw the carried rack with `angle` θ and `start` less by that. A straight tooth meets the thread along a line, so the face is limited to the worm's root diameter. Refused with the rule named: a pitch diameter leaving the root under a module in radius, a pressure angle outside 5° to 30°, a bore leaving less than a module under the thread, backlash that leaves the rack's teeth no tip, a face wider than the worm's root. Parameters `module`, `starts`, `diameter`, `pressure_angle`, `length`, `angle` and `bore` can be set and driven by variables like any feature's. See `examples/puzzle-lock/`. |
| `add_variable` | `name, expression` (then `#name` works in any expression) |

Every `add_*` has a `set_*` twin taking `id` plus the fields to change
(`set_extrude {id, depth}`, `set_blend {id, size}`, `set_hole {id, diameter}`,
`set_gear {id, teeth}`, …).
A puzzle also takes `set_puzzle_tab {id, edge, out?, size?, width?, shift?}` for one
tab (edges are numbered horizontal first, `(row - 1) * cols + col` for the edge
above piece `col,row` counting from 0, then vertical, `h + (col - 1) * rows + row`
for the edge right of it; `out` bulges towards the higher piece) and
`set_puzzle_corner {id, node, offset: Vec2}` for one interior corner (row by
row, `(row - 1) * (cols - 1) + (col - 1)`). Changing `cols`, `rows`, `seed` or
`jitter` through `set_puzzle` reseeds every tab and corner unless `tabs` and
`corners` are passed too; `light: null` or `dark: null` clears that wood.
`set_spectre` takes any of `add_spectre`'s fields, `light: null`, `dark: null`, `third: null` or `fourth: null`, and `rips` or `prisms` as the whole list (empty to clear)
clearing that wood.
Other studio ops: `rename_feature {id, name}`, `set_suppressed {id, suppressed}`,
`delete_feature {id}`, `move_feature {id, index}`, `set_binding {id, field, expression}`
(bind an expression such as `"#width / 2"` to a numeric field: `"depth"`, `"size"`,
`"diameter"`, `"constraint.<id>"` for a sketch dimension), `rename_part {source, name}`,
`set_part_material {source, material: {name, density}}` (g/cm³), `set_settings {facet_angle}`.

## Sketch ops

Wrapped as `{ "type": "sketch", "id": <sketch feature id>, "op": ... }`.
Sketch coordinates are in the sketch plane (x right, y up). Drawing ops
return the new entity ids in `studio.entities`:

| op | fields | entities returned |
|----|--------|-------------------|
| `add_point` | `pos` | point |
| `add_line` | `a, b` | line, start point, end point |
| `add_rectangle` | `a, b` (opposite corners) | the 4 lines (bottom, right, top, left); their endpoints are listed in the report |
| `add_circle` | `center, radius` | circle, centre point |
| `add_arc` | `center, start, end` (counter-clockwise) | arc, centre, start, end |
| `add_polygon` | `center, vertex, sides` | lines and points |
| `add_slot` | `a, b, width` | lines, arcs and points |
| `add_spline` | `points: Vec2[]` | spline, its points |

Editing: `remove_entity {id}`, `move_point {id, pos}`, `set_construction {id, construction}`,
`trim {entity, at}`, `offset {entities, distance}`, `mirror {entities, axis: <line id>}`,
`fillet {a, b, radius}` and `chamfer {a, b, distance}` (two lines meeting at a point), `pattern_linear {entities, count, step}`,
`pattern_circular {entities, count, center, angle}`, `project {source: {type: "face", face} | {type: "edge", edge}}`
(body geometry into the sketch).

Constraints: `add_constraint {constraint}` where the constraint is one of
`coincident {a, b}` (points), `fixed {point}`, `horizontal {line}`, `vertical {line}`,
`length {line, value}`, `distance {a, b, value}`, `horizontal_distance {a, b, value}`,
`vertical_distance {a, b, value}`, `radius {entity, value}`, `diameter {entity, value}`,
`equal {a, b}`, `parallel {a, b}`, `perpendicular {a, b}`, `angle {a, b, value}`,
`point_on_line {point, line}`, `point_on_circle {point, entity}`, `midpoint {point, line}`,
`tangent {line, entity}`, `symmetric {a, b, line}`. Then `set_constraint_value {id, value}`
and `remove_constraint {id}`. A rectangle's corners are already tied together; a
shape drawn from lines needs `coincident` constraints between the shared endpoints
to close (the report's `solve.dof` says how many degrees of freedom remain and
`regions` how many closed areas the sketch has).

## Assembly ops

Wrapped as `{ "type": "assembly", "tab": <assembly tab id>, "op": ... }`:
`add_instance {studio: <tab id>, body: <index>, name, fixed?, placement?: {position, rotation}}`,
`set_instance {id, name?, fixed?, placement?}`, `remove_instance {id}`,
`add_mate {kind: "fastened"|"revolute"|"slider"|"cylindrical"|"planar"|"ball", a: Connector, b: Connector, offset?, angle?, flip?, name}`,
`set_mate {...}`, `remove_mate {id}`. A `Connector` is `{ "instance": <id>, "face": FaceRef }`, optionally with
`"anchor": {type: "edge", other: FaceRef}` or `{type: "vertex", others: [FaceRef, FaceRef]}`.
Instances of a studio's bodies are placed by their mates from fixed instances.
`add_instance` with `studio` naming an assembly tab inserts that assembly as a
sub-assembly: one rigid group of its placed bodies (`body` is ignored). A
connector on a sub-assembly instance adds `"sub": <instance id inside the
sub-assembly>` to say which of its parts holds the face (the sub-assembly's
own report lists them); without it the first body that has the face is taken.

A connector is a frame on its face: on a planar face the origin is the face's
centroid and z its normal; on a cylindrical face the origin is the middle of the
face projected onto the axis and z the axis (the report's `cylinders` give the
axis and a reference, its `faces` the centroid). x and y are canonical for z:
with `hint` = X unless |z.x| ≥ 0.9, then Y, `y = z × hint` normalised and
`x = y × z`. A mate puts the moving side's frame on the placed side's: z axes
opposed (aligned with `flip`), the moving x turned by `angle` degrees about z
from the placed x, and the origin `offset` along the placed side's z. To
reproduce a known pose, place both instances there first (their `placement`
stays as the initial guess), take both frames in world coordinates, and read
`flip` from the sign of the z dot product, `offset` from the origin difference
along z and `angle` from the x axes. The assembly report gives every resolved
instance's pose as `placed: {position, rotation}` (the same shape as a placement).

## Example: a plate with a boss, a hole and rounded corners

```json
[
  { "type": "add_sketch", "plane": { "type": "standard", "base": "top", "offset": 0 }, "name": "Base" },
  { "type": "sketch", "id": 1, "op": { "type": "add_rectangle", "a": { "x": 0, "y": 0 }, "b": { "x": 60, "y": 40 } } },
  { "type": "add_extrude", "sketch": 1, "depth": 8, "name": "Plate" },
  { "type": "add_sketch", "plane": { "type": "face", "face": { "feature": 2, "local": 1, "part": 0 }, "offset": 0 }, "name": "Boss sketch" },
  { "type": "sketch", "id": 3, "op": { "type": "add_circle", "center": { "x": 30, "y": 20 }, "radius": 10 } },
  { "type": "add_extrude", "sketch": 3, "depth": 6, "op": "add", "name": "Boss" },
  { "type": "add_sketch", "plane": { "type": "face", "face": { "feature": 2, "local": 1, "part": 0 }, "offset": 0 }, "name": "Hole centres" },
  { "type": "sketch", "id": 5, "op": { "type": "add_point", "pos": { "x": 30, "y": 20 } } },
  { "type": "add_hole", "sketch": 5, "diameter": 6, "through_all": true, "name": "Hole" }
]
```

After these, read the report: the plate's vertical edges are the pairs of
side faces of feature 2 (`local` 2 to 5), so a fillet of the corners is
`add_blend {kind: "fillet", size: 4, edges: [{a: {feature: 2, local: 2}, b: {feature: 2, local: 3}}, ...]}`.

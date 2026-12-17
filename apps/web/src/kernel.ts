// Typed wrapper around the WebAssembly kernel. All document edits are
// `DocOp` values (see crates/ok-model/src/document.rs) sent as JSON: an
// `Op` on a part studio tab, an `AssemblyOp` on an assembly tab, or a
// tab-level change.

import init, { Doc, measure_photo, measuring_sheet_pdf, parse_step, version as kernelVersion } from "./wasm/ok_wasm.js";

export type Vec2 = { x: number; y: number };
export type Vec3 = { x: number; y: number; z: number };
export type StandardPlane = "top" | "front" | "right";
/** A face of a body, by the feature that made it and its local face index. */
/** A face by its originating feature and local index, plus which piece when later features split that face (numbered by position). */
/** A face by the feature and local index that made it, the piece number among faces sharing that origin, and hashes of the neighbouring pieces' origins (copied from the summary so the reference follows its piece when pieces reorder). */
export type FaceRef = { feature: number; local: number; part?: number; near?: number[] };
export type PlaneRef =
  | { type: "standard"; base: StandardPlane; offset: number }
  | { type: "face"; face: FaceRef; offset: number }
  /** A standard plane turned `angle` degrees about a world axis through the origin, then offset. */
  | { type: "rotated"; base: StandardPlane; axis: Axis; angle: number; offset: number };
export type ExtrudeEnd = { type: "blind" } | { type: "through_all" } | { type: "up_to_face"; face: FaceRef };
export type ExtrudeDirection = "normal" | "reverse" | "symmetric";
export type BodyOp = "new" | "add" | "remove" | "intersect";
/** The rack of a worm feature: from `start` along the plane's normal for `length`, teeth `face` wide with `back` behind their roots, thinner than the worm's spaces by `backlash`, on the side `side` degrees round from the plane's x axis. */
export type WormRack = { start: number; length: number; face: number; back: number; backlash: number; side: number };
export type ProfileSelection = { type: "all" } | { type: "largest" } | { type: "indices"; indices: number[] };

export type Constraint =
  | { type: "coincident"; a: number; b: number }
  | { type: "fixed"; point: number }
  | { type: "horizontal"; line: number }
  | { type: "vertical"; line: number }
  | { type: "distance"; a: number; b: number; value: number }
  | { type: "horizontal_distance"; a: number; b: number; value: number }
  | { type: "vertical_distance"; a: number; b: number; value: number }
  | { type: "length"; line: number; value: number }
  | { type: "radius"; entity: number; value: number }
  | { type: "diameter"; entity: number; value: number }
  | { type: "equal"; a: number; b: number }
  | { type: "parallel"; a: number; b: number }
  | { type: "perpendicular"; a: number; b: number }
  | { type: "angle"; a: number; b: number; value: number }
  | { type: "point_on_line"; point: number; line: number }
  | { type: "point_on_spline"; point: number; spline: number }
  | { type: "point_on_circle"; point: number; entity: number }
  | { type: "midpoint"; point: number; line: number }
  | { type: "tangent"; line: number; entity: number }
  | { type: "symmetric"; a: number; b: number; line: number }
  | { type: "rotated"; a: number; b: number; center: number; value: number };

export type Entity =
  | { type: "point"; pos: Vec2 }
  | { type: "line"; start: number; end: number }
  | { type: "circle"; center: number; radius: number }
  | { type: "arc"; center: number; start: number; end: number }
  | { type: "spline"; points: number[] };

export type SketchData = {
  entities: ({ id: number } & Entity)[];
  constraints: ({ id: number } & Constraint)[];
  /** Ids of construction entities (absent when none). */
  construction?: number[];
  /** Ids of entities projected from body geometry (absent when none). */
  projected?: number[];
};

/** Body geometry mirrored into a sketch ("Use"). */
export type ProjectionSource = { type: "edge"; edge: EdgeRef } | { type: "face"; face: FaceRef };
export type Projection = { source: ProjectionSource; block: number; entities: number[] };

export type RevolveAxis = { type: "x_axis" } | { type: "y_axis" } | { type: "line"; line: number };
/** An edge of a body, named by the two faces that meet there. */
export type EdgeRef = { a: FaceRef; b: FaceRef };
export type BlendKind = "fillet" | "chamfer";
export type CopyOp = "add" | "new";
export type Axis = "x" | "y" | "z";
export type PatternKind = { type: "linear"; axis: Axis; spacing: number } | { type: "circular"; axis: Axis; angle: number };
export type FeatureKind =
  | { type: "sketch"; plane: PlaneRef; sketch: SketchData; projections?: Projection[] }
  | { type: "extrude"; sketch: number; profiles: ProfileSelection; depth: number; direction: ExtrudeDirection; end: ExtrudeEnd; op: BodyOp }
  | { type: "revolve"; sketch: number; profiles: ProfileSelection; axis: RevolveAxis; angle: number; op: BodyOp }
  | { type: "blend"; kind: BlendKind; edges: EdgeRef[]; size: number }
  | { type: "mirror"; plane: PlaneRef; op: CopyOp; features?: number[]; bodies?: number[] }
  | { type: "pattern"; kind: PatternKind; count: number; op: CopyOp; features?: number[]; bodies?: number[] }
  | { type: "variable"; name: string; expression: string }
  | { type: "hole"; sketch: number; diameter: number; depth: number; through_all: boolean; direction: ExtrudeDirection; counterbore: Counterbore | null; countersink: Countersink | null }
  | { type: "sweep"; sketch: number; profiles: ProfileSelection; path: number; op: BodyOp }
  | { type: "loft"; sketch: number; sketch_b: number; op: BodyOp }
  | { type: "boolean"; op: BooleanOp; targets: number[]; tools: number[]; keep_tools: boolean }
  | { type: "shell"; thickness: number; faces: FaceRef[] }
  | { type: "move_face"; faces: FaceRef[]; distance: number }
  | { type: "draft"; faces: FaceRef[]; neutral: PlaneRef; angle: number }
  | { type: "mesh"; vertices: Vec3[]; triangles: [number, number, number][] }
  | { type: "split"; plane: PlaneRef; bodies?: number[] }
  | { type: "puzzle"; plane: PlaneRef; cols: number; rows: number; pitch: number; thickness: number; gap: number; bit: number; lock: number; grain: Grain; web: number; seed: number; jitter: number; fixture: number; /** Groove depth of the printable pattern plate (the gap lattice as grooves); 0 for none. */ groove: number; show: PuzzleLayout; spread: number; light?: Material; dark?: Material; tabs: PuzzleTab[]; corners: Vec2[] }
  /** A Spectre puzzle: the curved aperiodic monotile under a board of `width` by `height`, tiles of edge `edge`, every tile the board reaches a piece eroded by half the `gap`; `bulge` is how far each edge's curve stands off the straight edge (0.6 is Kaplan's), `shift` slides the tiling under the board, the mystic pairs are the `dark` pieces. */
  | { type: "spectre"; plane: PlaneRef; width: number; height: number; edge: number; thickness: number; gap: number; /** The edge curve: Kaplan's cubic, or a circular arc. */ curve: SpectreCurve; bulge: number; /** Router bit diameter: inside corners filleted to its radius and their mates rounded to match; 0 for sharp. */ bit: number; shift: Vec2; /** Turns the tiling under the board, degrees anticlockwise about the patch's centre. */ angle: number; /** Pieces smaller than this area, mm², are left to the resin. */ scrap: number; web: number; /** Groove depth of the printable pattern plate; 0 for none. */ groove: number; show: SpectreLayout; /** How the pieces get their woods. */ scheme: SpectreScheme; /** Seed of the random schemes. */ seed: number; light?: Material; dark?: Material; third?: Material; fourth?: Material; /** Cuts across the straight tile, tile units, each along a 30° line, splitting every piece into strip profiles; only with the bulge at 0. */ rips?: [Vec2, Vec2][]; /** Keep every tile the board reaches whole, for a glue-up trimmed to the board after: the bodies then sit in the whole tiles' box with the board inside it. */ whole: boolean; /** Prism cuts across the tile (tile units) that split every piece into the convex prisms a tile stick is glued up from. */ prisms?: [Vec2, Vec2][] }
  /** A worm (a screw with straight flanks in a section through its axis) along the plane's normal, or with `rack` the straight rack that runs in it, drawn from the same plane and angle. `module` is axial, `diameter` the pitch diameter, `angle` where the middle of a thread crosses the plane. */
  | { type: "worm"; plane: PlaneRef; center: Vec2; module: number; starts: number; diameter: number; pressure_angle: number; length: number; direction: ExtrudeDirection; left: boolean; angle: number; bore: number; rack: WormRack | null; op: BodyOp }
  /** An involute spur gear: external with a `bore`, or internal (teeth inside a ring of outer diameter `rim`) when `rim` is set; `angle` turns the first tooth's centreline from the plane's x axis, `backlash` thins the teeth at the pitch circle, `shift` is the profile shift in modules (external only), `fillet` the root fillet radius. */
  | { type: "gear"; plane: PlaneRef; center: Vec2; module: number; teeth: number; pressure_angle: number; width: number; direction: ExtrudeDirection; bore: number; rim: number; angle: number; backlash: number; shift: number; fillet: number; /** Pitch cone half-angle in degrees of a bevel gear; 0 for a spur gear. */ cone: number; op: BodyOp };
/** What a puzzle regenerates: the assembled design, or one colour's pieces laid out for its board with the rows spread a bit apart. */
export type PuzzleLayout = "design" | "light" | "dark" | "pattern";
/** What a Spectre puzzle regenerates: the assembled design, one whole tile as a sample to print, or the printable pattern plate alone. */
export type SpectreLayout = "design" | "sample" | "pattern" | "template";
/** The shape of a Spectre edge's curve: Kaplan's cubic, a circular arc, an S of two arcs (one ogee bit cuts every edge), or half a hexagon (the tile on the triangular lattice, sawn from triangular sticks). */
export type SpectreCurve = "cubic" | "arc" | "ogee" | "hex" | "ellipse";
/** How a Spectre top's pieces get their woods: the mystic pairs dark; all light; two or three at random; two by the tile's turn; four with no two neighbours alike, spread evenly or the light wood favoured; by strip profile; by prism shape. */
export type SpectreScheme = "mystics" | "one" | "two_random" | "two_turn" | "three_random" | "four_map" | "mix" | "profiles" | "prisms";
/** One interlocking tab: `out` bulges towards the higher-index piece; `size` scales the tab, `width` the neck, `shift` places it along the edge (0..1). */
export type PuzzleTab = { out: boolean; size: number; width: number; shift: number };
export type Grain = "x" | "y";
/** A line or an arc of a puzzle piece's outline (`ccw`: the arc runs counter-clockwise from `start` to `end`). */
export type PuzzleSeg = { type: "line"; a: Vec2; b: Vec2 } | { type: "arc"; center: Vec2; radius: number; start: Vec2; end: Vec2; ccw: boolean };
/** The plan of a puzzle: outlines (the gap taken off), each tab's head centre and direction in edge order, each movable corner in node order, and the rules the design breaks. */
export type PuzzlePlan = { pieces: { col: number; row: number; light: boolean; outline: PuzzleSeg[] }[]; width: number; height: number; tab_heads: { at: Vec2; out: boolean }[]; nodes: Vec2[]; problems: string[]; notes: string[] };
/** A Spectre feature laid flat: every piece's outline in board millimetres with its tile, mystic flag and wood slot; the patch's depth and tile count; the curve's tightest radius (mm) against the bit; piece counts per wood slot; the smallest piece's area. */
export type SpectrePlan = { width: number; height: number; /** The board's rectangle in the plan's frame, x0, y0, x1, y1: the whole frame unless the tiles are kept whole. */ board: [number, number, number, number]; depth: number; tiles: number; edge: number; bit: number; /** Null for the straight tile. */ tightest: number | null; pieces: { tile: number; mystic: boolean; wood: number; area: number; outline: Vec2[] }[]; counts: number[]; smallest: number };
/** What the saw thinks of a strip profile: how each face is cut (through rip, rabbet, dado, or not at all), the worst of them, the blade tilt it needs, its thinnest width, its area and corner angles. */
export type RipSaw = { convex: boolean; faces: { deg: number; kind: "through" | "rabbet" | "dado" | "no"; tilt: number }[]; face_dirs: number[]; worst: "through" | "rabbet" | "dado" | "no"; why: string; max_tilt: number; rabbets: number; dados: number; width: number; area: number; angles: number[] };
/** The straight Spectre ripped: the tile and its corner angles, the 30° grid's lines and points, the pieces the cuts make with their profile index and saw reading, and the kit of distinct profiles (largest first) with their counts. */
export type SpectreRips = { tile: Vec2[]; angles: number[]; lines: { p: Vec2; d: Vec2; deg: number }[]; nodes: Vec2[]; pieces: { outline: Vec2[]; profile: number; saw: RipSaw }[]; kit: { outline: Vec2[]; count: number; pieces: number[]; saw: RipSaw }[] };
/** A decomposition the rip search found: its cuts, piece count, worst face kind (0 through, 1 rabbet, 2 dado), rabbet and dado counts, thinnest piece (edges), blade tilt, the pieces' shares of the tile (percent, largest first) and distinct profiles. */
export type RipFound = { cuts: [Vec2, Vec2][]; pieces: number; worst: number; rabbets: number; dados: number; minw: number; tilt: number; shares: number[]; kinds: number };
export type RipSearch = { kit: RipFound[]; through: RipFound[]; rabbet: RipFound[] };
/** A face of a prism: its length in edge units, what it is once the curves are on (a bump bulging out, a flute bulging in, a whole S, or a glue face at a cut), and whether a bit makes it in one pass (the whole tile edge or exactly half an S). */
export type PrismFace = { len: number; kind: "bump" | "flute" | "ogee" | "glue"; whole: boolean };
/** One convex prism of the tile: its straight and curved outlines (tile units), faces, interior angles, convexity, the shoulder rule, split curves, area and congruence class. */
export type Prism = { outline: Vec2[]; curved: Vec2[]; faces: PrismFace[]; corners: number[]; convex: boolean; shoulders: boolean; bump_split: boolean; flute_split: boolean; area: number; shape: number };
/** The tile as convex prisms: the tile and the grid points cuts snap to, the 30° lines, and the decomposition the cuts make: the prisms, the prisms of each shape class, the arc's end angle `theta`, the widest corner a bump may end at (`limit`, 180 - theta), the arc radius in edge units, and whether every prism is convex, within the rule and without a split bump. */
export type SpectrePrisms = { tile: Vec2[]; grid: Vec2[]; lines: { p: Vec2; d: Vec2; deg: number }[]; decomposition: { cuts: [Vec2, Vec2][]; prisms: Prism[]; shapes: number[][]; theta: number; limit: number; radius: number; clean: boolean } };
export type BooleanOp = "union" | "subtract" | "intersect";
export type Counterbore = { diameter: number; depth: number };
/** A conical entry: its diameter at the face and its included angle in degrees (90 for metric flat heads). */
export type Countersink = { diameter: number; angle: number };

export type FeatureSummary = {
  id: number;
  name: string;
  suppressed: boolean;
  kind: FeatureKind;
  error: string | null;
  /** Expressions bound to numeric fields, by field name. */
  bindings: Record<string, string>;
  /** Evaluated value of a variable feature. */
  value: number | null;
  /** Bodies a boolean feature can pick from, as [source feature, name]. */
  candidates?: [number, string][];
};
export type FaceInfo = { origin: FaceRef; surface: "plane" | "cylinder"; normal: Vec3 };
/** A cylindrical surface of a body: axis line, radius, extent along the axis, and whether it is a hole or a boss. */
export type CylinderInfo = { surface: number; origin: Vec3; axis: Vec3; radius: number; t0: number; t1: number; hole: boolean };
/** A part material: name and density in g/cm³. */
export type Material = { name: string; density: number };
export type BodySummary = {
  name: string;
  source: number;
  vertices: number;
  triangles: number;
  face_count: number;
  faces: FaceInfo[];
  cylinders: CylinderInfo[];
  bounds: [Vec3, Vec3] | null;
  volume: number;
  area: number;
  centroid: Vec3 | null;
  /** Assigned material, if any. */
  material?: Material;
  /** Mass in grams from the material's density, if one is assigned. */
  mass?: number;
};
export type SolveResult = {
  status: "fully_constrained" | "under_constrained" | "inconsistent";
  iterations: number;
  max_residual: number;
  dof: number;
  equations: number;
  parameters: number;
};
export type SketchCurve = { entity: number; kind: string; construction: boolean; projected: boolean; points: Vec3[] };
export type PlaneFrame = { origin: Vec3; x_axis: Vec3; y_axis: Vec3; normal: Vec3 };
/** Segments of a drawing view in view millimetres (x right, y up). */
/** A piece of an ellipse in view coordinates: `center + major·cos t + minor·sin t`, `minor` being `major` turned a quarter turn counter-clockwise and scaled by `ratio`, for `t` from `start` to `end` (radians, at most a full turn). */
export type ViewArc = { center: Vec2; major: Vec2; ratio: number; start: number; end: number };
export type ViewLines = { visible: [Vec2, Vec2][]; hidden: [Vec2, Vec2][]; /** Circle and ellipse edges seen obliquely, as arcs rather than chords. */ visible_arcs?: ViewArc[]; hidden_arcs?: ViewArc[] };
/** A section view: what is left after the cut, plus the cut faces' outlines (closed polygons) for hatching. */
export type SectionLines = ViewLines & { cut: Vec2[][] };
/** One frame of a range-of-motion strip: the assembly at a position, with the interference check's findings when it ran. */
export type MotionFrame = { lines: ViewLines; overlaps: { a: number; b: number; volume: number }[]; failed: [number, number][] } | { error: string };
export type Loop = { points: Vec2[] };
export type SketchResult = { plane: PlaneFrame; solve: SolveResult; profiles: { outer: Loop; holes: Loop[] }[]; curves: SketchCurve[] };
export type Settings = { facet_angle: number };
export type TabKind = "part_studio" | "assembly";
/** A dimension placed on a drawing of a tab: two points of a named view (view coordinates, mm) and the side its line sits on. */
export type DrawingDimension = { view: string; a: Vec2; b: Vec2; offset: number };
export type TabSummary = { id: number; name: string; kind: TabKind; drawing: DrawingDimension[] };

// ---- assemblies
export type Placement = { position: Vec3; rotation: Vec3 };
export type MateKind = "fastened" | "revolute" | "slider" | "cylindrical" | "planar" | "ball";
/** A face of an instance's body, used as a mate connector. */
/** Where a connector sits on its face: the face, the edge shared with `other`, or the corner shared with both `others`. */
export type Anchor = { type: "face" } | { type: "edge"; other: FaceRef } | { type: "vertex"; others: [FaceRef, FaceRef] };
/** `sub` names the instance inside a sub-assembly instance that holds the face. */
export type Connector = { instance: number; sub?: number; face: FaceRef; anchor?: Anchor };
export type Transform = { m: number[][]; t: Vec3 };
export type InstanceSummary = {
  id: number;
  name: string;
  studio: number;
  body: number;
  fixed: boolean;
  placement: Placement;
  /** Indices into `bodies` of the instance's placed bodies (empty if unresolved). */
  body_indices: number[];
  /** For a sub-assembly instance, the instance inside it behind each entry of `body_indices` (null for a part's body). */
  members: (number | null)[];
  transform: Transform | null;
  error: string | null;
};
export type MateSummary = {
  id: number;
  name: string;
  kind: MateKind;
  a: Connector;
  b: Connector;
  offset: number;
  angle: number;
  flip: boolean;
  error: string | null;
  frame_a: PlaneFrame | null;
  frame_b: PlaneFrame | null;
};

export type Summary = {
  /** Document name. */
  name: string;
  tabs: TabSummary[];
  /** The regenerated tab. */
  tab: number;
  kind: TabKind;
  tab_name: string;
  features: FeatureSummary[];
  bodies: BodySummary[];
  sketches: Record<string, SketchResult>;
  variables: Record<string, number>;
  settings: Settings;
  instances: InstanceSummary[];
  mates: MateSummary[];
};

export type SketchOp =
  | { type: "add_point"; pos: Vec2 }
  | { type: "add_line"; a: Vec2; b: Vec2 }
  | { type: "add_rectangle"; a: Vec2; b: Vec2 }
  | { type: "add_circle"; center: Vec2; radius: number }
  | { type: "add_polygon"; center: Vec2; vertex: Vec2; sides: number }
  | { type: "add_slot"; a: Vec2; b: Vec2; width: number }
  | { type: "add_arc"; center: Vec2; start: Vec2; end: Vec2 }
  | { type: "add_spline"; points: Vec2[] }
  | { type: "add_constraint"; constraint: Constraint }
  | { type: "remove_constraint"; id: number }
  | { type: "remove_entity"; id: number }
  | { type: "set_constraint_value"; id: number; value: number }
  | { type: "move_point"; id: number; pos: Vec2 }
  | { type: "set_construction"; id: number; construction: boolean }
  | { type: "trim"; entity: number; at: Vec2 }
  | { type: "offset"; entities: number[]; distance: number }
  | { type: "mirror"; entities: number[]; axis: number }
  | { type: "fillet"; a: number; b: number; radius: number }
  | { type: "chamfer"; a: number; b: number; distance: number }
  | { type: "pattern_linear"; entities: number[]; count: number; step: Vec2 }
  | { type: "pattern_circular"; entities: number[]; count: number; center: Vec2; angle: number }
  | { type: "project"; source: ProjectionSource }
  | { type: "remove_projection"; index: number }
  | { type: "restore"; [key: string]: unknown };

export type Op =
  | { type: "add_sketch"; plane: PlaneRef; name: string | null }
  | { type: "add_extrude"; sketch: number; depth: number; direction?: ExtrudeDirection; end?: ExtrudeEnd; profiles?: ProfileSelection; op?: BodyOp; name: string | null }
  | { type: "set_extrude"; id: number; depth?: number | null; direction?: ExtrudeDirection | null; end?: ExtrudeEnd | null; profiles?: ProfileSelection | null; op?: BodyOp | null }
  | { type: "add_revolve"; sketch: number; axis: RevolveAxis; angle?: number; profiles?: ProfileSelection; op?: BodyOp; name: string | null }
  | { type: "set_revolve"; id: number; axis?: RevolveAxis | null; angle?: number | null; profiles?: ProfileSelection | null; op?: BodyOp | null }
  | { type: "add_blend"; kind: BlendKind; edges: EdgeRef[]; size: number; name: string | null }
  | { type: "set_blend"; id: number; edges?: EdgeRef[] | null; size?: number | null }
  | { type: "add_mirror"; plane: PlaneRef; op?: CopyOp; features?: number[]; bodies?: number[]; name: string | null }
  | { type: "set_mirror"; id: number; plane?: PlaneRef | null; op?: CopyOp | null; features?: number[] | null; bodies?: number[] | null }
  | { type: "add_pattern"; kind: PatternKind; count: number; op?: CopyOp; features?: number[]; bodies?: number[]; name: string | null }
  | { type: "set_pattern"; id: number; kind?: PatternKind | null; count?: number | null; op?: CopyOp | null; features?: number[] | null; bodies?: number[] | null }
  | { type: "add_variable"; name: string; expression: string }
  | { type: "set_variable"; id: number; name?: string | null; expression?: string | null }
  | { type: "set_binding"; id: number; field: string; expression: string | null }
  | { type: "add_hole"; sketch: number; diameter: number; depth?: number; through_all?: boolean; direction?: ExtrudeDirection; counterbore?: Counterbore | null; countersink?: Countersink | null; name: string | null }
  | { type: "add_puzzle"; plane: PlaneRef; cols: number; rows: number; pitch: number; thickness: number; gap?: number; bit?: number; lock?: number; grain?: Grain; web?: number; seed?: number; jitter?: number; fixture?: number; groove?: number; show?: PuzzleLayout; spread?: number; light?: Material; dark?: Material; name: string | null }
  | { type: "set_puzzle"; id: number; cols?: number; rows?: number; pitch?: number; thickness?: number; gap?: number; bit?: number; lock?: number; grain?: Grain; web?: number; seed?: number; jitter?: number; fixture?: number; groove?: number; show?: PuzzleLayout; spread?: number; light?: Material | null; dark?: Material | null; tabs?: PuzzleTab[]; corners?: Vec2[] }
  | { type: "set_puzzle_tab"; id: number; edge: number; out?: boolean; size?: number; width?: number; shift?: number }
  | { type: "set_puzzle_corner"; id: number; node: number; offset: Vec2 }
  | { type: "add_spectre"; plane: PlaneRef; width: number; height: number; edge: number; thickness: number; gap?: number; curve?: SpectreCurve; bulge?: number; bit?: number; shift?: Vec2; angle?: number; scrap?: number; web?: number; groove?: number; show?: SpectreLayout; scheme?: SpectreScheme; seed?: number; light?: Material; dark?: Material; third?: Material; fourth?: Material; rips?: [Vec2, Vec2][]; whole?: boolean; prisms?: [Vec2, Vec2][]; name: string | null }
  | { type: "set_spectre"; id: number; plane?: PlaneRef; width?: number; height?: number; edge?: number; thickness?: number; gap?: number; curve?: SpectreCurve; bulge?: number; bit?: number; shift?: Vec2; angle?: number; scrap?: number; web?: number; groove?: number; show?: SpectreLayout; scheme?: SpectreScheme; seed?: number; light?: Material | null; dark?: Material | null; third?: Material | null; fourth?: Material | null; rips?: [Vec2, Vec2][]; whole?: boolean; prisms?: [Vec2, Vec2][] }
  | { type: "add_gear"; plane: PlaneRef; center?: Vec2; module: number; teeth: number; pressure_angle?: number; width: number; direction?: ExtrudeDirection; bore?: number; rim?: number; angle?: number; backlash?: number; shift?: number; fillet?: number; cone?: number; op?: BodyOp; name: string | null }
  | { type: "add_worm"; plane: PlaneRef; center?: Vec2; module: number; starts?: number; diameter: number; pressure_angle?: number; length: number; direction?: ExtrudeDirection; left?: boolean; angle?: number; bore?: number; rack?: WormRack | null; op?: BodyOp; name: string | null }
  | { type: "set_gear"; id: number; plane?: PlaneRef | null; center?: Vec2 | null; module?: number | null; teeth?: number | null; pressure_angle?: number | null; width?: number | null; direction?: ExtrudeDirection | null; bore?: number | null; rim?: number | null; angle?: number | null; backlash?: number | null; shift?: number | null; fillet?: number | null; cone?: number | null; op?: BodyOp | null }
  | { type: "set_hole"; id: number; diameter?: number | null; depth?: number | null; through_all?: boolean | null; direction?: ExtrudeDirection | null; counterbore?: Counterbore | null; countersink?: Countersink | null }
  | { type: "add_sweep"; sketch: number; path: number; profiles?: ProfileSelection; op?: BodyOp; name: string | null }
  | { type: "set_sweep"; id: number; path?: number | null; profiles?: ProfileSelection | null; op?: BodyOp | null }
  | { type: "add_loft"; sketch: number; sketch_b: number; op?: BodyOp; name: string | null }
  | { type: "set_loft"; id: number; sketch_b?: number | null; op?: BodyOp | null }
  | { type: "add_boolean"; op: BooleanOp; targets: number[]; tools: number[]; keep_tools?: boolean; name: string | null }
  | { type: "set_boolean"; id: number; op?: BooleanOp | null; targets?: number[] | null; tools?: number[] | null; keep_tools?: boolean | null }
  | { type: "add_shell"; thickness: number; faces?: FaceRef[]; name: string | null }
  | { type: "set_shell"; id: number; thickness?: number | null; faces?: FaceRef[] | null }
  | { type: "add_move_face"; faces?: FaceRef[]; distance: number; name: string | null }
  | { type: "set_move_face"; id: number; faces?: FaceRef[] | null; distance?: number | null }
  | { type: "add_draft"; faces?: FaceRef[]; neutral: PlaneRef; angle: number; name: string | null }
  | { type: "set_draft"; id: number; faces?: FaceRef[] | null; neutral?: PlaneRef | null; angle?: number | null }
  | { type: "add_mesh"; vertices: Vec3[]; triangles: [number, number, number][]; name: string | null }
  | { type: "add_split"; plane: PlaneRef; bodies?: number[]; name: string | null }
  | { type: "set_split"; id: number; plane?: PlaneRef | null; bodies?: number[] | null }
  | { type: "set_settings"; facet_angle: number }
  | { type: "replace_document"; json: string }
  /** Inverse ops (undo) carry saved state; the client never builds these itself. */
  | { type: "insert_feature"; index: number; feature: unknown }
  | { type: "set_sketch_plane"; id: number; plane: PlaneRef }
  | { type: "rename_feature"; id: number; name: string }
  | { type: "set_suppressed"; id: number; suppressed: boolean }
  | { type: "delete_feature"; id: number }
  | { type: "move_feature"; id: number; index: number }
  | { type: "sketch"; id: number; op: SketchOp }
  | { type: "rename_studio"; name: string }
  | { type: "rename_part"; source: number; name: string | null }
  | { type: "set_part_material"; source: number; material: Material | null };

/** Ops that undo an applied op come back with its result (see `inverse`). */
export type OpResult = { feature: number | null; entities: number[]; constraint: number | null; inverse?: Op[] };

export type AssemblyOp =
  | { type: "add_instance"; studio: number; body: number; name: string | null; fixed?: boolean; placement?: Placement }
  | { type: "remove_instance"; id: number }
  | { type: "set_instance"; id: number; name?: string | null; fixed?: boolean | null; placement?: Placement | null }
  | { type: "add_mate"; kind?: MateKind; a: Connector; b: Connector; offset?: number; angle?: number; flip?: boolean; name: string | null }
  | { type: "set_mate"; id: number; name?: string | null; kind?: MateKind | null; a?: Connector | null; b?: Connector | null; offset?: number | null; angle?: number | null; flip?: boolean | null }
  | { type: "remove_mate"; id: number }
  | { type: "restore"; instances: unknown[]; mates: unknown[] };

/** An edit to the document: a studio op on a tab, an assembly op, or a tab change. */
export type DocOp =
  | { type: "add_part_studio"; name: string | null }
  | { type: "add_assembly"; name: string | null }
  | { type: "rename_tab"; tab: number; name: string }
  | { type: "delete_tab"; tab: number }
  | { type: "insert_tab"; index: number; tab: unknown }
  | { type: "rename_document"; name: string }
  | { type: "set_drawing_dimensions"; tab: number; dims: DrawingDimension[] }
  | { type: "studio"; tab: number; op: Op }
  | { type: "assembly"; tab: number; op: AssemblyOp }
  | { type: "replace_document"; json: string };

export type DocOpResult = { tab: number | null; instance: number | null; mate: number | null; studio?: OpResult; inverse?: DocOp[] };

export type RigidTransform = { m: [[number, number, number], [number, number, number], [number, number, number]]; t: Vec3 };
export type BodyMesh = { positions: Float32Array; normals: Float32Array; indices: Uint32Array; edges: Float32Array; edgeFaces: Uint32Array; faceIds: Uint32Array; faceSurfaces: Uint32Array };

export class Kernel {
  private studio: Doc;

  private constructor(studio: Doc) {
    this.studio = studio;
  }

  static async load(): Promise<typeof Kernel> {
    await init();
    return Kernel;
  }

  static empty(): Kernel {
    return new Kernel(new Doc());
  }

  static demo(): Kernel {
    return new Kernel(Doc.demo());
  }

  static fromJson(json: string): Kernel {
    return new Kernel(Doc.from_json(json));
  }

  static version(): string {
    return kernelVersion();
  }

  /** The current tab's bodies as a STEP (AP214) file: planar faces, bodies named. */
  exportStep(): string {
    return this.studio.export_step();
  }

  toJson(): string {
    return this.studio.to_json();
  }

  /** Applies a document op; `base` makes new ids start there (collaborative id ranges). */
  apply(op: DocOp, base: number | null = null): DocOpResult {
    return JSON.parse(this.studio.apply(JSON.stringify(op), base ?? undefined)) as DocOpResult;
  }

  /** The first part studio tab, if any. */
  firstStudio(): number | null {
    return this.studio.first_studio() ?? null;
  }

  /** World connector frame of a face on an instance of the last regenerated assembly tab. */
  connectorFrame(c: Connector): PlaneFrame | null {
    return JSON.parse(this.studio.connector_frame(JSON.stringify(c))) as PlaneFrame | null;
  }

  /**
   * One frame of a mate animation: per shown body, the rigid transform (row-major 3x3 `m`, translation `t`)
   * from where it is to where it would be with the mate at `angle` and `offset`; null when the frame cannot be resolved.
   */
  matePreview(tab: number, mate: number, angle: number, offset: number): (RigidTransform | null)[] | null {
    return JSON.parse(this.studio.mate_preview(tab, mate, angle, offset)) as (RigidTransform | null)[] | null;
  }

  /** Overlapping instance pairs of the last regenerated assembly tab. */
  interferences(): { overlaps: { a: number; b: number; volume: number }[]; failed: [number, number][] } {
    return JSON.parse(this.studio.interferences()) as { overlaps: { a: number; b: number; volume: number }[]; failed: [number, number][] };
  }

  /** Section of the current tab's bodies: material on the plane's normal side removed, the rest seen along `dir`. */
  drawingSection(dir: Vec3, up: Vec3, origin: Vec3, normal: Vec3): SectionLines {
    const v = (p: Vec3) => [p.x, p.y, p.z];
    const r = JSON.parse(this.studio.drawing_section(JSON.stringify({ dir: v(dir), up: v(up), origin: v(origin), normal: v(normal) }))) as SectionLines & { error?: string };
    if (r.error) throw new Error(r.error);
    return r;
  }

  /** The exact length of a body's edge between two of its faces (along its circle or ellipse where it lies on one), or null. */
  edgeLength(body: number, faces: [number, number]): number | null {
    const l = this.studio.edge_length(body, faces[0], faces[1]);
    return l >= 0 ? l : null;
  }

  /** The plan of a puzzle feature of the current tab, drawable even when its rules fail; null if the feature is not a puzzle. */
  puzzlePlan(tab: number, feature: number): PuzzlePlan | null {
    const r = JSON.parse(this.studio.puzzle_plan(tab, feature)) as PuzzlePlan & { error?: string };
    return r.error ? null : r;
  }

  /** The straight Spectre ripped by these cuts (see `SpectreRips`); throws on a cut off the grid. */
  spectreRips(cuts: [Vec2, Vec2][]): SpectreRips {
    const r = JSON.parse(this.studio.spectre_rips(JSON.stringify(cuts))) as SpectreRips & { error?: string };
    if (r.error) throw new Error(r.error);
    return r;
  }

  /** The rip search's decompositions, ranked three ways; the first call takes a few seconds. */
  spectreRipsSearch(): RipSearch {
    return JSON.parse(this.studio.spectre_rips_search()) as RipSearch;
  }

  /** The tile as convex prisms under these cuts (see `SpectrePrisms`); throws on a cut outside the tile. */
  spectrePrisms(curve: SpectreCurve, bulge: number, cuts: [Vec2, Vec2][]): SpectrePrisms {
    const r = JSON.parse(this.studio.spectre_prisms(curve, bulge, JSON.stringify(cuts))) as SpectrePrisms & { error?: string };
    if (r.error) throw new Error(r.error);
    return r;
  }

  /** The fewest convex prisms for this curve: the cuts to set, or throws when no arrangement satisfies the rule. */
  spectrePrismsSearch(curve: SpectreCurve, bulge: number): [Vec2, Vec2][] {
    const r = JSON.parse(this.studio.spectre_prisms_search(curve, bulge)) as { cuts: [Vec2, Vec2][]; error?: string };
    if (r.error) throw new Error(r.error);
    return r.cuts;
  }

  /** A Spectre feature's plan (see `SpectrePlan`), or null when it cannot be laid. */
  spectrePlan(tab: number, feature: number): SpectrePlan | null {
    const r = JSON.parse(this.studio.spectre_plan(tab, feature)) as SpectrePlan & { error?: string };
    return r.error ? null : r;
  }

  /** The assembly tab resolved at each position (its mates set to `[id, angle, offset]`) and projected like `drawingView`; with `check`, the interference check runs at each position. */
  rangeOfMotion(tab: number, dir: Vec3, up: Vec3, positions: [number, number, number][][], check: boolean): MotionFrame[] {
    const spec = { dir: [dir.x, dir.y, dir.z], up: [up.x, up.y, up.z], positions: positions.map((mates) => ({ mates })), check };
    const r = JSON.parse(this.studio.range_of_motion(tab, JSON.stringify(spec))) as MotionFrame[] | { error: string };
    if (!Array.isArray(r)) throw new Error(r.error);
    return r;
  }

  /** A range-of-motion sheet as a PDF, laid out by the kernel: `view` of the assembly at each labelled position. */
  motionPdf(tab: number, opts: { view: string; positions: { label: string; mates: [number, number, number][] }[]; sheet?: string; title?: string; note?: string }): Uint8Array {
    return this.studio.motion_pdf(tab, JSON.stringify(opts));
  }

  /** A shop drawing sheet of a tab as a PDF, laid out by the kernel: standard views, dimensions, callouts, balloons and a parts list. */
  /** `window` is "x0,y0,z0,x1,y1,z1" in millimetres: a detail window every view is clipped to and framed by. */
  drawingPdf(tab: number, opts: { views?: string[]; sheet?: string; parts?: boolean; title?: string; note?: string; hidden?: boolean; explode?: number; window?: string; /** A forced drawing scale: 1 for a template to print at 100 %; refused when the views do not fit the sheet. */ scale?: number }): Uint8Array {
    return this.studio.drawing_pdf(tab, JSON.stringify(opts));
  }

  /** Orthographic projection of the current tab's bodies with hidden lines removed; `offsets` slides each body first (the viewer's explode). */
  drawingView(dir: Vec3, up: Vec3, offsets?: Vec3[]): ViewLines {
    const spec: { dir: number[]; up: number[]; offsets?: number[][] } = { dir: [dir.x, dir.y, dir.z], up: [up.x, up.y, up.z] };
    if (offsets) spec.offsets = offsets.map((o) => [o.x, o.y, o.z]);
    const r = JSON.parse(this.studio.drawing_view(JSON.stringify(spec))) as ViewLines & { error?: string };
    if (r.error) throw new Error(r.error);
    return r;
  }

  /** Names of the bodies a part studio tab produces. */
  studioBodies(tab: number): string[] {
    return JSON.parse(this.studio.studio_bodies(tab)) as string[];
  }

  /** Structural hash (hex) for replica consistency checks. */
  structuralHash(): string {
    return this.studio.structural_hash();
  }

  /** Regenerates a tab (the first part studio when `tab` is null); with `rollback`, a studio reflects the state after that many features. */
  regenerate(tab: number | null = null, rollback: number | null = null): Summary {
    return JSON.parse(this.studio.regenerate(tab ?? undefined, rollback ?? undefined)) as Summary;
  }

  bodyMeshes(): BodyMesh[] {
    const out: BodyMesh[] = [];
    for (let i = 0; i < this.studio.body_count(); i++) {
      out.push({
        positions: this.studio.body_positions(i),
        normals: this.studio.body_normals(i),
        indices: this.studio.body_indices(i),
        edges: this.studio.body_edges(i),
        edgeFaces: this.studio.body_edge_faces(i),
        faceIds: this.studio.body_face_ids(i),
        faceSurfaces: this.studio.body_face_surfaces(i),
      });
    }
    return out;
  }

  dispose(): void {
    this.studio.free();
  }
}

/** Reads a STEP file (text) into mesh bodies for `add_mesh`; planes and cylinders come in faceted, other surfaces are refused by name. */
/** An edge fitted to a run of a part's outline: a straight run, an arc (counter-clockwise from start to end when `ccw`), or the one circle a round part is. */
export type PhotoEdge = { type: "line"; a: [number, number]; b: [number, number] } | { type: "arc"; centre: [number, number]; radius: number; start: [number, number]; end: [number, number]; ccw: boolean } | { type: "circle"; centre: [number, number]; radius: number };
/** A part found on the measuring sheet, in its millimetres: x right, y up from the origin mark. */
export type PhotoPart = { /** x0, y0, x1, y1. */ bbox: [number, number, number, number]; area: number; centroid: [number, number]; /** Diameter of the circle with the silhouette's area: the size, if round. */ diameter: number; /** 1 for a disc, less for anything else. */ circularity: number; outline: [number, number][]; /** The outline as fitted edges meeting at shared vertices; empty when nothing fits. */ edges: PhotoEdge[]; holes: { centre: [number, number]; diameter: number; circularity: number; area: number }[] };
/** What `measurePhoto` found: the MCP `measure_photo` tool's reading, with the squared-up picture as a base64 PNG. */
export type PhotoMeasurement = {
  sheet: string | null;
  sheet_read: boolean;
  rule: { ticks: number; length: number; px_per_mm: number; edge: string } | null;
  calibration: { reference: string; measured: number; nominal: number; factor: number } | null;
  mm_per_pixel: number;
  residual: number;
  /** The resolution the file claims (a scanner writes it, a phone does not). */
  dpi: number | null;
  /** What looks wrong: a print stretched one way, or the file's dpi disagreeing with the rule or the marks. */
  warnings: string[];
  parts: PhotoPart[];
  picture: string;
  picture_scale: number;
  picture_origin: [number, number];
};

/** Measures a photograph (JPEG or PNG) of parts on the printed measuring sheet; `sheet` is the fallback size, `reference` a thing of known size on it (rule, quarter, bars 10, disc 24.26). */
export function measurePhoto(bytes: Uint8Array, opts: { sheet?: string; reference?: string } = {}): PhotoMeasurement {
  return JSON.parse(measure_photo(bytes, JSON.stringify(opts))) as PhotoMeasurement;
}

/** The printable measuring sheet (A4, A3, A2, Letter, Tabloid) as a PDF. */
export function measuringSheetPdf(size: string): Uint8Array {
  return measuring_sheet_pdf(size);
}

export function parseStep(text: string): { name: string; vertices: Vec3[]; triangles: [number, number, number][] }[] {
  return JSON.parse(parse_step(text));
}

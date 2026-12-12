use ok_math::{Plane, Vec2, Vec3};
pub use ok_sketch::jigsaw::{Grain, Tab as PuzzleTab};
pub use ok_sketch::spectre::Curve as SpectreCurve;
pub use ok_sketch::spectre::Scheme as SpectreScheme;
use ok_sketch::{EntityId, Sketch};
use serde::{Deserialize, Serialize};

/// Stable identifier of a feature within a part studio.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize)]
pub struct FeatureId(pub u32);

/// A feature id reads back from a number, or from the string a JSON
/// object key has to be: the part names and materials a studio keeps
/// are maps keyed by feature id, written as `{"7": "lid"}`.
impl<'de> Deserialize<'de> for FeatureId {
    fn deserialize<D: serde::Deserializer<'de>>(d: D) -> Result<FeatureId, D::Error> {
        struct V;
        impl serde::de::Visitor<'_> for V {
            type Value = FeatureId;
            fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                f.write_str("a feature id, a number or a string of digits")
            }
            fn visit_u64<E: serde::de::Error>(self, v: u64) -> Result<FeatureId, E> {
                u32::try_from(v)
                    .map(FeatureId)
                    .map_err(|_| E::custom(format!("feature id {v} is out of range")))
            }
            fn visit_i64<E: serde::de::Error>(self, v: i64) -> Result<FeatureId, E> {
                u32::try_from(v)
                    .map(FeatureId)
                    .map_err(|_| E::custom(format!("feature id {v} is out of range")))
            }
            fn visit_str<E: serde::de::Error>(self, v: &str) -> Result<FeatureId, E> {
                v.parse()
                    .map(FeatureId)
                    .map_err(|_| E::custom(format!("feature id {v:?} is not a number")))
            }
        }
        d.deserialize_any(V)
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum StandardPlane {
    /// XY plane, normal +Z.
    Top,
    /// XZ plane, normal -Y.
    Front,
    /// YZ plane, normal +X.
    Right,
}

impl StandardPlane {
    pub fn plane(self) -> Plane {
        match self {
            StandardPlane::Top => Plane::XY,
            StandardPlane::Front => Plane::XZ,
            StandardPlane::Right => Plane::YZ,
        }
    }
}

/// A reference to a face of a body, by the feature that created the face
/// and that feature's local face index. Survives regeneration as long as
/// the originating feature still produces the face.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub struct FaceRef {
    pub feature: FeatureId,
    pub local: u32,
    /// Which piece, when later features split the originating face into
    /// several (a slot across a top face leaves two with one origin):
    /// pieces are numbered by position (see `Solid::face_parts`). Absent
    /// means piece 0.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub part: Option<u32>,
    /// Hashes of the origins of the faces next to the piece when the
    /// reference was made (up to `NEAR`, the smallest, sorted), so the
    /// piece is found again by its neighbours when an edit reorders the
    /// pieces by position; all zero when unknown, and then `part` decides.
    #[serde(default, skip_serializing_if = "no_near")]
    pub near: [u32; NEAR],
}

/// How many neighbour hashes a reference keeps.
pub const NEAR: usize = 8;

pub fn no_near(near: &[u32; NEAR]) -> bool {
    near.iter().all(|h| *h == 0)
}

/// A hash of a face origin for the neighbour lists of references; never
/// zero, which marks an empty slot.
pub fn origin_hash(feature: u32, local: u32) -> u32 {
    let h = feature.wrapping_mul(0x9E37_79B1) ^ local.wrapping_mul(0x85EB_CA77).rotate_left(13);
    let h = h ^ (h >> 15);
    if h == 0 {
        1
    } else {
        h
    }
}

/// The neighbour list a reference keeps for the given origin hashes: the
/// `NEAR` smallest distinct ones, sorted, zero-padded.
pub fn near_of(hashes: impl IntoIterator<Item = u32>) -> [u32; NEAR] {
    let mut v: Vec<u32> = hashes.into_iter().filter(|h| *h != 0).collect();
    v.sort_unstable();
    v.dedup();
    v.truncate(NEAR);
    let mut out = [0; NEAR];
    out[..v.len()].copy_from_slice(&v);
    out
}

impl FaceRef {
    pub fn new(feature: FeatureId, local: u32) -> FaceRef {
        FaceRef {
            feature,
            local,
            part: None,
            near: [0; NEAR],
        }
    }

    pub fn has_near(&self) -> bool {
        !no_near(&self.near)
    }

    pub fn matches(&self, origin: &ok_brep::FaceOrigin) -> bool {
        origin.feature == self.feature.0 && origin.local == self.local
    }

    /// `matches`, also requiring the face's piece number (piece 0 when none is named).
    pub fn matches_part(&self, origin: &ok_brep::FaceOrigin, part: u32) -> bool {
        self.matches(origin) && self.part.unwrap_or(0) == part
    }
}

/// A sketch plane: a standard plane or a planar face of a body, offset
/// along its normal.
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum PlaneRef {
    Standard {
        base: StandardPlane,
        #[serde(default)]
        offset: f64,
    },
    Face {
        face: FaceRef,
        #[serde(default)]
        offset: f64,
    },
    /// A standard plane turned `angle` degrees about a world axis through
    /// the origin, then offset along its new normal: an angled datum.
    Rotated {
        base: StandardPlane,
        axis: Axis,
        angle: f64,
        #[serde(default)]
        offset: f64,
    },
}

impl PlaneRef {
    pub fn standard(base: StandardPlane) -> Self {
        PlaneRef::Standard { base, offset: 0.0 }
    }

    pub fn offset(&self) -> f64 {
        match self {
            PlaneRef::Standard { offset, .. }
            | PlaneRef::Face { offset, .. }
            | PlaneRef::Rotated { offset, .. } => *offset,
        }
    }

    pub fn with_offset(self, offset: f64) -> Self {
        match self {
            PlaneRef::Standard { base, .. } => PlaneRef::Standard { base, offset },
            PlaneRef::Face { face, .. } => PlaneRef::Face { face, offset },
            PlaneRef::Rotated {
                base, axis, angle, ..
            } => PlaneRef::Rotated {
                base,
                axis,
                angle,
                offset,
            },
        }
    }

    /// The angle of a rotated plane, if it is one.
    pub fn angle(&self) -> Option<f64> {
        match self {
            PlaneRef::Rotated { angle, .. } => Some(*angle),
            _ => None,
        }
    }

    /// A rotated plane with a new angle; other kinds are returned unchanged.
    pub fn with_angle(self, new_angle: f64) -> Self {
        match self {
            PlaneRef::Rotated {
                base, axis, offset, ..
            } => PlaneRef::Rotated {
                base,
                axis,
                angle: new_angle,
                offset,
            },
            other => other,
        }
    }
}

/// The plane of a rotated reference: the standard plane turned about the
/// world axis, then offset along its normal.
pub fn rotated_plane(base: StandardPlane, axis: Axis, angle: f64, offset: f64) -> Plane {
    let p = base.plane();
    let t = ok_brep::Transform::rotation(ok_math::Vec3::ZERO, axis.vector(), angle.to_radians());
    Plane {
        origin: t.apply_point(p.origin),
        x_axis: t.apply_vector(p.x_axis),
        y_axis: t.apply_vector(p.y_axis),
        normal: t.apply_vector(p.normal),
    }
    .offset(offset)
}

/// A canonical sketch frame on a face plane: origin at the projection of
/// the world origin onto the plane, axes chosen from the normal alone, so
/// the frame is stable across regenerations that keep the plane.
pub fn canonical_frame(plane: &Plane) -> Plane {
    let n = plane.normal;
    let origin = n * n.dot(plane.origin);
    Plane::from_origin_normal(origin, n).unwrap_or(*plane)
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SketchFeature {
    pub plane: PlaneRef,
    pub sketch: Sketch,
    /// Body geometry projected into this sketch ("Use"); rebuilt on every
    /// regeneration from the bodies that exist before the sketch.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub projections: Vec<Projection>,
}

impl SketchFeature {
    pub fn new(plane: PlaneRef) -> SketchFeature {
        SketchFeature {
            plane,
            sketch: Sketch::new(),
            projections: Vec::new(),
        }
    }
}

/// Entity ids reserved for each projection; its geometry may not need more.
pub const PROJECTION_BLOCK: u32 = 192;

/// What a projection copies into the sketch.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum ProjectionSource {
    /// One edge (all of its display segments), by the faces meeting there.
    Edge { edge: EdgeRef },
    /// The boundary of a face.
    Face { face: FaceRef },
}

/// Body geometry mirrored into a sketch. The sketch entities are fixed for
/// the solver and follow the model when it changes.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Projection {
    pub source: ProjectionSource,
    /// First id of the reserved entity block; the entities are `block + k`.
    pub block: EntityId,
    /// The sketch entities currently built for this projection.
    #[serde(default)]
    pub entities: Vec<EntityId>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ExtrudeDirection {
    /// Along the sketch plane normal.
    #[default]
    Normal,
    /// Against the sketch plane normal.
    Reverse,
    /// Half the depth each way.
    Symmetric,
}

/// How a feature's result combines with existing bodies. `Add`, `Remove`
/// and `Intersect` act on every existing body the tool volume touches.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum BodyOp {
    /// Create a new body.
    #[default]
    New,
    /// Union with the bodies it touches (or a new body if none).
    Add,
    /// Subtract from the bodies it touches.
    Remove,
    /// Keep only the overlap with the bodies it touches.
    Intersect,
}

#[derive(Debug, Clone, PartialEq, Default, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum ProfileSelection {
    /// Every closed region of the sketch.
    #[default]
    All,
    /// Only the region with the largest area (the typical "outer" region).
    Largest,
    /// Regions by index, in area-descending order.
    Indices { indices: Vec<usize> },
}

/// Where an extrusion stops.
#[derive(Debug, Clone, Copy, PartialEq, Default, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum ExtrudeEnd {
    /// A fixed depth.
    #[default]
    Blind,
    /// Past every existing body in the extrude direction.
    ThroughAll,
    /// To the plane of a planar face.
    UpToFace { face: FaceRef },
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ExtrudeFeature {
    pub sketch: FeatureId,
    pub profiles: ProfileSelection,
    /// Depth for a blind extrusion; ignored for other end conditions.
    pub depth: f64,
    pub direction: ExtrudeDirection,
    #[serde(default)]
    pub end: ExtrudeEnd,
    pub op: BodyOp,
}

/// The axis a revolve turns about, in the sketch's own coordinates.
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum RevolveAxis {
    /// The sketch's horizontal axis through its origin.
    XAxis,
    /// The sketch's vertical axis through its origin.
    YAxis,
    /// A line entity of the sketch.
    Line { line: ok_sketch::EntityId },
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct RevolveFeature {
    pub sketch: FeatureId,
    pub profiles: ProfileSelection,
    pub axis: RevolveAxis,
    /// Angle in degrees; positive is a right-hand turn about the axis.
    pub angle: f64,
    pub op: BodyOp,
}

/// An edge of a body, named by the two faces that meet there.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub struct EdgeRef {
    pub a: FaceRef,
    pub b: FaceRef,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum BlendKind {
    Fillet,
    Chamfer,
}

/// A fillet (rounded) or chamfer (flat) blend along edges.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct BlendFeature {
    pub kind: BlendKind,
    pub edges: Vec<EdgeRef>,
    /// Fillet radius or chamfer distance.
    pub size: f64,
}

/// How copies made by a mirror or pattern combine with the originals.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum CopyOp {
    /// Union each copy into the body it was made from.
    #[default]
    Add,
    /// Keep copies as separate bodies.
    New,
}

/// Mirrors every body across a plane, or, when `features` is set, replays
/// those features' tool volumes mirrored (a feature mirror).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct MirrorFeature {
    pub plane: PlaneRef,
    #[serde(default)]
    pub op: CopyOp,
    /// Solid features whose tools are copied instead of whole bodies;
    /// empty copies every body.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub features: Vec<FeatureId>,
    /// Bodies (by creating feature) to copy when `features` is empty;
    /// empty copies every body.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub bodies: Vec<FeatureId>,
}

/// A world axis direction.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Axis {
    X,
    Y,
    Z,
}

impl Axis {
    pub fn vector(self) -> ok_math::Vec3 {
        match self {
            Axis::X => ok_math::Vec3::X,
            Axis::Y => ok_math::Vec3::Y,
            Axis::Z => ok_math::Vec3::Z,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum PatternKind {
    /// Copies spaced along a world axis.
    Linear { axis: Axis, spacing: f64 },
    /// Copies rotated about a world axis through the origin, spread over `angle` degrees.
    Circular { axis: Axis, angle: f64 },
}

/// Repeats every body `count` times (the original included), or, when
/// `features` is set, replays those features' tool volumes at each step.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct PatternFeature {
    pub kind: PatternKind,
    pub count: u32,
    #[serde(default)]
    pub op: CopyOp,
    /// Solid features whose tools are copied instead of whole bodies;
    /// empty copies every body.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub features: Vec<FeatureId>,
    /// Bodies (by creating feature) to copy when `features` is empty;
    /// empty copies every body.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub bodies: Vec<FeatureId>,
}

/// A drilled hole at every standalone point of a sketch.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct HoleFeature {
    pub sketch: FeatureId,
    pub diameter: f64,
    /// Depth from the sketch plane; ignored when `through_all`.
    pub depth: f64,
    #[serde(default)]
    pub through_all: bool,
    /// Drilling direction relative to the sketch normal.
    #[serde(default = "reverse")]
    pub direction: ExtrudeDirection,
    /// Optional counterbore: a wider, shallower cylinder from the plane.
    #[serde(default)]
    pub counterbore: Option<Counterbore>,
    /// Optional countersink: a cone from `diameter` at the plane
    /// narrowing to the hole at its included `angle`.
    #[serde(default)]
    pub countersink: Option<Countersink>,
}

fn reverse() -> ExtrudeDirection {
    ExtrudeDirection::Reverse
}

#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct Counterbore {
    pub diameter: f64,
    pub depth: f64,
}

#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct Countersink {
    /// Diameter at the surface.
    pub diameter: f64,
    /// Included angle of the cone in degrees (90 for most screws).
    #[serde(default = "ninety")]
    pub angle: f64,
}

fn ninety() -> f64 {
    90.0
}

/// Sweeps a profile region along the open chain of curves in another sketch.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SweepFeature {
    pub sketch: FeatureId,
    pub profiles: ProfileSelection,
    /// Sketch whose (non-construction) lines and arcs form the path.
    pub path: FeatureId,
    pub op: BodyOp,
}

/// Lofts between the largest region of two sketches.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct LoftFeature {
    pub sketch: FeatureId,
    pub sketch_b: FeatureId,
    pub op: BodyOp,
}

/// Hollows bodies to a uniform wall thickness. `faces` are removed so the
/// cavity is reachable (a face on a curved surface opens the whole
/// surface); with none, every body gets a closed void. When faces are
/// given only the bodies holding them are shelled.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ShellFeature {
    pub thickness: f64,
    #[serde(default)]
    pub faces: Vec<FaceRef>,
}

/// Splits bodies by a plane into two bodies each: the part against the
/// plane's normal keeps the body's name, the other becomes a new part.
/// With `bodies` empty every body the plane crosses is split.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SplitFeature {
    pub plane: PlaneRef,
    /// Bodies (by creating feature) to split; empty splits every body.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub bodies: Vec<FeatureId>,
}

/// A body imported as a triangle mesh (an STL file, say). The triangles
/// must close a volume; coplanar neighbours are merged into one face
/// when the solid is built, so a boxy mesh becomes a boxy body.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct MeshFeature {
    pub vertices: Vec<Vec3>,
    /// Vertex indices, counter-clockwise seen from outside.
    pub triangles: Vec<[u32; 3]>,
}

/// Moves planar faces along their normals (a direct edit: push or pull).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct MoveFaceFeature {
    pub faces: Vec<FaceRef>,
    /// Along the face normal; negative pushes into the body.
    pub distance: f64,
}

/// Tilts planar faces about the line where each meets a neutral plane, so
/// the body tapers towards the neutral plane's normal (the pull direction).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct DraftFeature {
    pub faces: Vec<FaceRef>,
    pub neutral: PlaneRef,
    /// Degrees; negative tapers the other way.
    pub angle: f64,
}

/// How a boolean feature combines its target bodies with its tool bodies.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum BooleanOp {
    /// One body from all targets and tools.
    Union,
    /// Each target minus every tool.
    Subtract,
    /// Each target intersected with every tool.
    Intersect,
}

/// Combines existing bodies. Bodies are named by the feature that created
/// them (`Body::source`), so the reference follows the body through later
/// edits of its defining features.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct BooleanFeature {
    pub op: BooleanOp,
    pub targets: Vec<FeatureId>,
    pub tools: Vec<FeatureId>,
    /// Leave the tool bodies in place instead of consuming them.
    #[serde(default)]
    pub keep_tools: bool,
}

/// A named value later features can use in expressions as `#name`.
/// A jigsaw puzzle: a grid of interlocking pieces on a plane, one body
/// per piece (light and dark by checkerboard parity, meant to be cut
/// from one board each), plus an alignment web filling the gaps. See
/// `ok_sketch::jigsaw` for the geometry and the pin router rules.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct PuzzleFeature {
    pub plane: PlaneRef,
    pub cols: u32,
    pub rows: u32,
    /// Nominal piece size (grid spacing), mm.
    pub pitch: f64,
    pub thickness: f64,
    /// Gap between pieces, mm: zero for a tight fit, wider for a resin fill.
    #[serde(default)]
    pub gap: f64,
    /// Pin router bit diameter, mm.
    #[serde(default = "quarter_inch")]
    pub bit: f64,
    /// How far the tab necks lean in under the head, degrees.
    #[serde(default = "twenty")]
    pub lock: f64,
    #[serde(default)]
    pub grain: Grain,
    /// Height of the alignment web body in the gaps; zero for none.
    #[serde(default)]
    pub web: f64,
    /// Seeds the tab directions and corner jitter.
    #[serde(default)]
    pub seed: u64,
    /// How far interior corners wander from the grid, mm.
    #[serde(default)]
    pub jitter: f64,
    /// What regenerates: the design, or one colour's pieces laid out for
    /// cutting from its board, rows spread a bit diameter apart so the
    /// corners of pieces that meet diagonally in the design stay clear
    /// of the bit.
    #[serde(default)]
    pub show: PuzzleLayout,
    /// Depth of the pockets of a printable fixture body that holds every
    /// piece for the glue-up; zero for none.
    #[serde(default)]
    pub fixture: f64,
    /// Depth of the grooves of a printable pattern plate: the gap
    /// lattice cut that deep into a slab, for a pilot the size of the
    /// gap to ride in while a bit of the same size cuts the pieces apart
    /// from one board (the kerf is the gap); zero for none.
    #[serde(default)]
    pub groove: f64,
    /// How much further along each row of a fabrication layout sits
    /// than the last, mm; zero for one bit diameter, the least that
    /// keeps the bit off the corners of pieces that meet diagonally.
    #[serde(default)]
    pub spread: f64,
    /// The light pieces' wood, for the parts list and the masses.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub light: Option<crate::Material>,
    /// The dark pieces' wood.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub dark: Option<crate::Material>,
    /// One per interior edge (see `ok_sketch::jigsaw` for the order).
    pub tabs: Vec<PuzzleTab>,
    /// One offset per interior node.
    pub corners: Vec<Vec2>,
}

fn quarter_inch() -> f64 {
    6.35
}

/// A Spectre puzzle: a patch of the curved aperiodic monotile under a
/// rectangular board, one body per piece (the tiles the board reaches,
/// eroded by half the gap and clipped to the board's edges), the
/// mystic pairs dark and the rest light, plus an alignment web in the
/// gaps; or the printable pattern plate. See `ok_sketch::spectre`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SpectreFeature {
    pub plane: PlaneRef,
    /// The board, mm.
    pub width: f64,
    pub height: f64,
    /// The tile's edge length, mm.
    pub edge: f64,
    pub thickness: f64,
    /// Gap between pieces, mm: zero for a tight fit, wider for a resin fill.
    #[serde(default)]
    pub gap: f64,
    /// The shape of each edge's curve: Kaplan's cubic, or a circular arc.
    #[serde(default)]
    pub curve: SpectreCurve,
    /// How far each edge's curve stands off the straight edge, as a
    /// fraction of it: the cubic's control offset (Kaplan's 0.6) or the
    /// arc's sagitta; zero for the straight-sided tile.
    #[serde(default = "kaplan_bulge")]
    pub bulge: f64,
    /// Diameter of the router bit each piece is cut with, mm: the four
    /// inside corners are filleted to its radius and the convex corners
    /// meeting them rounded to match; zero for sharp corners.
    #[serde(default)]
    pub bit: f64,
    /// Slides the tiling under the board, mm (zero centres the patch).
    #[serde(default)]
    pub shift: Vec2,
    /// Turns the tiling under the board, degrees anticlockwise about
    /// the patch's centre, before the shift.
    #[serde(default)]
    pub angle: f64,
    /// Pieces smaller than this area, mm², are left to the resin.
    #[serde(default = "default_scrap")]
    pub scrap: f64,
    /// Height of the alignment web body in the gaps; zero for none.
    #[serde(default)]
    pub web: f64,
    /// Depth of the grooves of the printable pattern plate; zero for none.
    #[serde(default)]
    pub groove: f64,
    #[serde(default)]
    pub show: SpectreLayout,
    /// How the pieces get their woods.
    #[serde(default)]
    pub scheme: SpectreScheme,
    /// Seed of the random schemes.
    #[serde(default)]
    pub seed: u32,
    /// The light pieces' wood.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub light: Option<crate::Material>,
    /// The dark pieces' wood (the mystic pairs', under that scheme).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub dark: Option<crate::Material>,
    /// The third and fourth woods, for the schemes that draw them.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub third: Option<crate::Material>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub fourth: Option<crate::Material>,
    /// Rips: cuts across the straight tile (tile units, each along a
    /// 30° line) that split every piece into strip profiles, for a top
    /// glued up from ripped stock; only with the bulge at 0.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub rips: Vec<[Vec2; 2]>,
    /// Keep every tile the board reaches whole, for a glue-up trimmed
    /// to the board afterwards; the bodies then sit in the box of the
    /// whole tiles, with the board inside it.
    #[serde(default)]
    pub whole: bool,
    /// Prism cuts across the tile (tile units) that split every piece
    /// into the convex prisms a tile stick is glued up from.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub prisms: Vec<[Vec2; 2]>,
}

fn kaplan_bulge() -> f64 {
    ok_sketch::spectre::KAPLAN_BULGE
}

/// A sliver under a square centimetre is resin, not a piece.
pub fn default_scrap() -> f64 {
    100.0
}

impl SpectreFeature {
    pub fn params(&self) -> ok_sketch::spectre::Params {
        ok_sketch::spectre::Params {
            width: self.width,
            height: self.height,
            edge: self.edge,
            gap: self.gap,
            curve: self.curve,
            bulge: self.bulge,
            bit: self.bit,
            shift: self.shift,
            angle: self.angle,
            scrap: self.scrap,
            scheme: self.scheme,
            seed: self.seed,
            rips: self.rips.clone(),
            whole: self.whole,
            prisms: self.prisms.clone(),
        }
    }

    /// The pieces as the design layout lays them, in the feature's plane:
    /// what regenerates into the bodies, piece `k` being body `k`.
    pub fn patch(
        &self,
        opts: &ok_sketch::ProfileOptions,
    ) -> Result<ok_sketch::spectre::Patch, String> {
        ok_sketch::spectre::build(&self.params(), opts.arc_segment_angle)
    }

    /// The rectangle a glue-up of whole tiles is trimmed to: the board,
    /// in the feature's plane, where the design layout puts it; none
    /// unless the tiles are kept whole in that layout.
    pub fn trim(&self, opts: &ok_sketch::ProfileOptions) -> Option<(Vec2, Vec2)> {
        if !self.whole || self.show != SpectreLayout::Design {
            return None;
        }
        self.patch(opts).ok().map(|p| p.board)
    }

    /// The wood of a slot the scheme hands out: light, dark, third, fourth.
    pub fn wood(&self, slot: u8) -> Option<crate::Material> {
        match slot {
            0 => self.light.clone(),
            1 => self.dark.clone(),
            2 => self.third.clone(),
            _ => self.fourth.clone(),
        }
    }
}

/// The names the wood slots give the pieces.
pub const SPECTRE_WOOD_NAMES: [&str; 4] = ["light", "dark", "third", "fourth"];

/// Which layout of a Spectre puzzle regenerates.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, Default)]
#[serde(rename_all = "snake_case")]
pub enum SpectreLayout {
    /// The assembled top: every piece and the web.
    #[default]
    Design,
    /// One whole tile as the pieces are cut, eroded by half the gap and
    /// filleted to the bit, at the board's centre: a sample to print.
    Sample,
    /// The printable pattern plate alone: the gaps as grooves `groove`
    /// deep in a slab, for cutting the top from one board with a pilot
    /// and a bit the size of the gap.
    Pattern,
    /// The printable template alone: a pocket per piece, `groove` deep
    /// in a slab, the gaps standing between them as ridges, for laying
    /// out tiles made one at a time at their exact spacing before they
    /// are taped and glued down.
    Template,
}

/// Which layout of a puzzle regenerates.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, Default)]
#[serde(rename_all = "snake_case")]
pub enum PuzzleLayout {
    /// The assembled top: every piece, the web and the fixture.
    #[default]
    Design,
    /// The light pieces on their board, rows spread a bit apart.
    Light,
    /// The dark pieces on their board, rows spread a bit apart.
    Dark,
    /// The printable pattern plate alone: the gap lattice as grooves
    /// `groove` deep in a slab, for cutting the gapped top from one
    /// board with a pilot and a bit the size of the gap.
    Pattern,
}

fn twenty() -> f64 {
    20.0
}

impl PuzzleFeature {
    /// Fresh tabs and corners from the seed, for the current grid.
    pub fn reseed(&mut self) {
        self.tabs = ok_sketch::jigsaw::seed_tabs(self.cols, self.rows, self.seed);
        self.corners =
            ok_sketch::jigsaw::seed_corners(self.cols, self.rows, self.jitter, self.seed);
    }

    pub fn params(&self) -> ok_sketch::jigsaw::Params {
        ok_sketch::jigsaw::Params {
            cols: self.cols,
            rows: self.rows,
            pitch: self.pitch,
            gap: self.gap,
            bit: self.bit,
            lock: self.lock,
            grain: self.grain,
            tabs: self.tabs.clone(),
            corners: self.corners.clone(),
        }
    }
}

/// An involute spur gear built straight from its numbers, no sketch:
/// external (teeth round a disc, a bore through it) when `rim` is zero,
/// internal (teeth inside a ring of that outer diameter) otherwise. The
/// teeth and the rules are `ok_sketch::gear`; the body is the profile
/// extruded `width` from the plane, its faces numbered as an extrude's.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct GearFeature {
    pub plane: PlaneRef,
    /// Centre on the plane.
    #[serde(default)]
    pub center: Vec2,
    pub module: f64,
    pub teeth: u32,
    /// Degrees; 20 unless said otherwise.
    #[serde(default = "twenty")]
    pub pressure_angle: f64,
    /// Face width, the extrusion depth.
    pub width: f64,
    #[serde(default)]
    pub direction: ExtrudeDirection,
    /// Bore diameter of an external gear; zero for none.
    #[serde(default)]
    pub bore: f64,
    /// Outer diameter of an internal gear; zero for an external one.
    #[serde(default)]
    pub rim: f64,
    /// Degrees from the plane's x axis to the first tooth's centreline.
    #[serde(default)]
    pub angle: f64,
    /// Taken off the tooth thickness at the pitch circle, mm.
    #[serde(default)]
    pub backlash: f64,
    /// Profile shift of an external gear, in modules.
    #[serde(default)]
    pub shift: f64,
    /// Root fillet radius, mm; zero for sharp corners.
    #[serde(default)]
    pub fillet: f64,
    /// Pitch cone half-angle in degrees for a straight bevel gear
    /// (`atan(teeth / mate's teeth)` for shafts at 90°); zero for a spur
    /// gear. The apex sits at `center` on the plane and the teeth
    /// `module × teeth / (2 sin cone)` along the normal, `width` being
    /// the face width along the cone.
    #[serde(default)]
    pub cone: f64,
    #[serde(default)]
    pub op: BodyOp,
}

/// A worm built straight from its numbers, or the straight rack that
/// runs in that worm when `rack` is given: a screw with straight
/// flanks in a section through its axis (`ok_brep::worm`), its axis
/// along the plane's normal through `center`, `length` of thread out
/// from the plane (or back from it, or half each way). The rack is
/// drawn from the same plane, centre and angle, so a worm and a rack
/// with the same numbers are in mesh as drawn.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct WormFeature {
    pub plane: PlaneRef,
    /// Where the axis crosses the plane.
    #[serde(default)]
    pub center: Vec2,
    /// Axial module: a thread every `π × module` along the axis.
    pub module: f64,
    /// Threads; the lead is `starts` pitches. One unless said otherwise.
    #[serde(default = "one_start")]
    pub starts: u32,
    /// Pitch diameter.
    pub diameter: f64,
    /// Degrees, of the flanks in a section through the axis; 20 unless
    /// said otherwise.
    #[serde(default = "twenty")]
    pub pressure_angle: f64,
    /// Threaded length along the axis.
    pub length: f64,
    #[serde(default)]
    pub direction: ExtrudeDirection,
    /// Left-handed when set.
    #[serde(default)]
    pub left: bool,
    /// Degrees from the plane's x axis to the middle of a thread where
    /// the thread crosses the plane, counter-clockwise seen from the
    /// normal's end. Turning the worm is changing this.
    #[serde(default)]
    pub angle: f64,
    /// Bore diameter; zero for none.
    #[serde(default)]
    pub bore: f64,
    /// Draw the rack that runs in this worm, not the worm.
    #[serde(default)]
    pub rack: Option<WormRack>,
    #[serde(default)]
    pub op: BodyOp,
}

/// The rack of a `WormFeature`: straight teeth leaning by the lead
/// angle, on one side of the worm's axis.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct WormRack {
    /// Where it starts, along the normal from the plane.
    #[serde(default)]
    pub start: f64,
    pub length: f64,
    /// Face width, across the worm.
    pub face: f64,
    /// Material behind the teeth's roots.
    pub back: f64,
    /// How much thinner a tooth is than the worm's space, mm.
    #[serde(default)]
    pub backlash: f64,
    /// Degrees round the axis from the plane's x axis to the side the
    /// rack is on.
    #[serde(default)]
    pub side: f64,
}

fn one_start() -> u32 {
    1
}

impl WormFeature {
    pub fn params(&self) -> ok_brep::WormParams {
        ok_brep::WormParams {
            module: self.module,
            starts: self.starts,
            diameter: self.diameter,
            pressure_angle: self.pressure_angle,
            left: self.left,
            angle: self.angle,
        }
    }
}

impl GearFeature {
    pub fn params(&self) -> ok_sketch::gear::Params {
        ok_sketch::gear::Params {
            module: self.module,
            teeth: self.teeth,
            pressure_angle: self.pressure_angle,
            center: self.center,
            angle: self.angle,
            bore: self.bore,
            rim: self.rim,
            backlash: self.backlash,
            shift: self.shift,
            fillet: self.fillet,
        }
    }
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct VariableFeature {
    pub name: String,
    pub expression: String,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum FeatureKind {
    Sketch(SketchFeature),
    Extrude(ExtrudeFeature),
    Revolve(RevolveFeature),
    Blend(BlendFeature),
    Mirror(MirrorFeature),
    Pattern(PatternFeature),
    Variable(VariableFeature),
    Hole(HoleFeature),
    Sweep(SweepFeature),
    Loft(LoftFeature),
    Boolean(BooleanFeature),
    Shell(ShellFeature),
    MoveFace(MoveFaceFeature),
    Draft(DraftFeature),
    Mesh(MeshFeature),
    Split(SplitFeature),
    Puzzle(PuzzleFeature),
    Gear(GearFeature),
    Worm(WormFeature),
    Spectre(SpectreFeature),
}

impl FeatureKind {
    pub fn display_kind(&self) -> &'static str {
        match self {
            FeatureKind::Sketch(_) => "Sketch",
            FeatureKind::Extrude(_) => "Extrude",
            FeatureKind::Revolve(_) => "Revolve",
            FeatureKind::Blend(b) => match b.kind {
                BlendKind::Fillet => "Fillet",
                BlendKind::Chamfer => "Chamfer",
            },
            FeatureKind::Mirror(_) => "Mirror",
            FeatureKind::Pattern(_) => "Pattern",
            FeatureKind::Variable(_) => "Variable",
            FeatureKind::Hole(_) => "Hole",
            FeatureKind::Sweep(_) => "Sweep",
            FeatureKind::Loft(_) => "Loft",
            FeatureKind::Boolean(b) => match b.op {
                BooleanOp::Union => "Union",
                BooleanOp::Subtract => "Subtract",
                BooleanOp::Intersect => "Intersect",
            },
            FeatureKind::Shell(_) => "Shell",
            FeatureKind::MoveFace(_) => "Move face",
            FeatureKind::Draft(_) => "Draft",
            FeatureKind::Mesh(_) => "Mesh",
            FeatureKind::Puzzle(_) => "Puzzle",
            FeatureKind::Gear(_) => "Gear",
            FeatureKind::Worm(w) => {
                if w.rack.is_some() {
                    "Worm rack"
                } else {
                    "Worm"
                }
            }
            FeatureKind::Spectre(_) => "Spectre",
            FeatureKind::Split(_) => "Split",
        }
    }

    /// Numeric fields that accept expression bindings, by name.
    pub fn bindable_fields(&self) -> Vec<String> {
        match self {
            FeatureKind::Sketch(s) => {
                let mut v = vec!["plane.offset".to_string()];
                if s.plane.angle().is_some() {
                    v.push("plane.angle".to_string());
                }
                v.extend(
                    s.sketch
                        .constraints()
                        .filter(|(_, c)| c.value().is_some())
                        .map(|(id, _)| format!("constraint.{}", id.0)),
                );
                v
            }
            FeatureKind::Extrude(_) => vec!["depth".into()],
            FeatureKind::Revolve(_) => vec!["angle".into()],
            FeatureKind::Blend(_) => vec!["size".into()],
            FeatureKind::Mirror(_) => vec!["plane.offset".into()],
            FeatureKind::Pattern(p) => match p.kind {
                PatternKind::Linear { .. } => vec!["spacing".into(), "count".into()],
                PatternKind::Circular { .. } => vec!["angle".into(), "count".into()],
            },
            FeatureKind::Variable(_) => vec![],
            FeatureKind::Sweep(_)
            | FeatureKind::Loft(_)
            | FeatureKind::Boolean(_)
            | FeatureKind::Mesh(_) => vec![],
            FeatureKind::Split(_) => vec!["plane.offset".into()],
            FeatureKind::Shell(_) => vec!["thickness".into()],
            FeatureKind::MoveFace(_) => vec!["distance".into()],
            FeatureKind::Draft(_) => vec!["angle".into(), "plane.offset".into()],
            FeatureKind::Puzzle(_) => vec![
                "pitch".into(),
                "thickness".into(),
                "gap".into(),
                "bit".into(),
                "spread".into(),
            ],
            FeatureKind::Spectre(_) => vec![
                "width".into(),
                "height".into(),
                "edge".into(),
                "thickness".into(),
                "gap".into(),
                "bulge".into(),
                "bit".into(),
                "angle".into(),
                "scrap".into(),
                "web".into(),
                "groove".into(),
            ],
            FeatureKind::Worm(_) => vec![
                "module".into(),
                "starts".into(),
                "diameter".into(),
                "pressure_angle".into(),
                "length".into(),
                "angle".into(),
                "bore".into(),
            ],
            FeatureKind::Gear(_) => vec![
                "module".into(),
                "teeth".into(),
                "pressure_angle".into(),
                "width".into(),
                "bore".into(),
                "rim".into(),
                "angle".into(),
                "backlash".into(),
                "shift".into(),
                "fillet".into(),
                "cone".into(),
            ],
            FeatureKind::Hole(_) => vec![
                "diameter".into(),
                "depth".into(),
                "cbore_diameter".into(),
                "cbore_depth".into(),
            ],
        }
    }

    /// Writes an evaluated binding into the named numeric field.
    /// Current value of a bindable numeric field (see `set_field`).
    pub fn field(&self, field: &str) -> Option<f64> {
        match (self, field) {
            (FeatureKind::Sketch(s), "plane.offset") => Some(s.plane.offset()),
            (FeatureKind::Sketch(s), "plane.angle") => s.plane.angle(),
            (FeatureKind::Sketch(s), f) if f.starts_with("constraint.") => {
                let id: u32 = f["constraint.".len()..].parse().ok()?;
                s.sketch
                    .constraint(ok_sketch::ConstraintId(id))
                    .and_then(|c| c.value())
            }
            (FeatureKind::Extrude(e), "depth") => Some(e.depth),
            (FeatureKind::Revolve(r), "angle") => Some(r.angle),
            (FeatureKind::Blend(b), "size") => Some(b.size),
            (FeatureKind::Shell(sh), "thickness") => Some(sh.thickness),
            (FeatureKind::MoveFace(m), "distance") => Some(m.distance),
            (FeatureKind::Draft(d), "angle") => Some(d.angle),
            (FeatureKind::Draft(d), "plane.offset") => Some(d.neutral.offset()),
            (FeatureKind::Mirror(m), "plane.offset") => Some(m.plane.offset()),
            (FeatureKind::Split(sp), "plane.offset") => Some(sp.plane.offset()),
            (FeatureKind::Pattern(p), "count") => Some(p.count as f64),
            (FeatureKind::Pattern(p), "spacing") => match &p.kind {
                PatternKind::Linear { spacing, .. } => Some(*spacing),
                _ => None,
            },
            (FeatureKind::Pattern(p), "angle") => match &p.kind {
                PatternKind::Circular { angle, .. } => Some(*angle),
                _ => None,
            },
            (FeatureKind::Hole(h), "diameter") => Some(h.diameter),
            (FeatureKind::Hole(h), "depth") => Some(h.depth),
            (FeatureKind::Hole(h), "cbore_diameter") => h.counterbore.map(|c| c.diameter),
            (FeatureKind::Hole(h), "cbore_depth") => h.counterbore.map(|c| c.depth),
            (FeatureKind::Puzzle(p), "pitch") => Some(p.pitch),
            (FeatureKind::Puzzle(p), "thickness") => Some(p.thickness),
            (FeatureKind::Puzzle(p), "gap") => Some(p.gap),
            (FeatureKind::Puzzle(p), "bit") => Some(p.bit),
            (FeatureKind::Puzzle(p), "spread") => Some(p.spread),
            (FeatureKind::Spectre(s), "width") => Some(s.width),
            (FeatureKind::Spectre(s), "height") => Some(s.height),
            (FeatureKind::Spectre(s), "edge") => Some(s.edge),
            (FeatureKind::Spectre(s), "thickness") => Some(s.thickness),
            (FeatureKind::Spectre(s), "gap") => Some(s.gap),
            (FeatureKind::Spectre(s), "bulge") => Some(s.bulge),
            (FeatureKind::Spectre(s), "scrap") => Some(s.scrap),
            (FeatureKind::Spectre(s), "bit") => Some(s.bit),
            (FeatureKind::Spectre(s), "angle") => Some(s.angle),
            (FeatureKind::Spectre(s), "web") => Some(s.web),
            (FeatureKind::Spectre(s), "groove") => Some(s.groove),
            (FeatureKind::Worm(w), "module") => Some(w.module),
            (FeatureKind::Worm(w), "starts") => Some(w.starts as f64),
            (FeatureKind::Worm(w), "diameter") => Some(w.diameter),
            (FeatureKind::Worm(w), "pressure_angle") => Some(w.pressure_angle),
            (FeatureKind::Worm(w), "length") => Some(w.length),
            (FeatureKind::Worm(w), "angle") => Some(w.angle),
            (FeatureKind::Worm(w), "bore") => Some(w.bore),
            (FeatureKind::Gear(g), "module") => Some(g.module),
            (FeatureKind::Gear(g), "teeth") => Some(g.teeth as f64),
            (FeatureKind::Gear(g), "pressure_angle") => Some(g.pressure_angle),
            (FeatureKind::Gear(g), "width") => Some(g.width),
            (FeatureKind::Gear(g), "bore") => Some(g.bore),
            (FeatureKind::Gear(g), "rim") => Some(g.rim),
            (FeatureKind::Gear(g), "angle") => Some(g.angle),
            (FeatureKind::Gear(g), "backlash") => Some(g.backlash),
            (FeatureKind::Gear(g), "shift") => Some(g.shift),
            (FeatureKind::Gear(g), "fillet") => Some(g.fillet),
            (FeatureKind::Gear(g), "cone") => Some(g.cone),
            _ => None,
        }
    }

    pub fn set_field(&mut self, field: &str, value: f64) -> Result<(), String> {
        match (self, field) {
            (FeatureKind::Sketch(s), "plane.offset") => {
                s.plane = s.plane.with_offset(value);
                Ok(())
            }
            (FeatureKind::Sketch(s), "plane.angle") if s.plane.angle().is_some() => {
                s.plane = s.plane.with_angle(value);
                Ok(())
            }
            (FeatureKind::Sketch(s), f) if f.starts_with("constraint.") => {
                let id: u32 = f["constraint.".len()..]
                    .parse()
                    .map_err(|_| format!("bad field {f}"))?;
                if s.sketch
                    .set_constraint_value(ok_sketch::ConstraintId(id), value)
                {
                    Ok(())
                } else {
                    Err(format!("constraint {id} has no value"))
                }
            }
            (FeatureKind::Extrude(e), "depth") => {
                e.depth = value;
                Ok(())
            }
            (FeatureKind::Revolve(r), "angle") => {
                r.angle = value;
                Ok(())
            }
            (FeatureKind::Blend(b), "size") => {
                b.size = value;
                Ok(())
            }
            (FeatureKind::Shell(sh), "thickness") => {
                sh.thickness = value;
                Ok(())
            }
            (FeatureKind::MoveFace(m), "distance") => {
                m.distance = value;
                Ok(())
            }
            (FeatureKind::Draft(d), "angle") => {
                d.angle = value;
                Ok(())
            }
            (FeatureKind::Draft(d), "plane.offset") => {
                d.neutral = d.neutral.with_offset(value);
                Ok(())
            }
            (FeatureKind::Mirror(m), "plane.offset") => {
                m.plane = m.plane.with_offset(value);
                Ok(())
            }
            (FeatureKind::Split(m), "plane.offset") => {
                m.plane = m.plane.with_offset(value);
                Ok(())
            }
            (FeatureKind::Pattern(p), "count") => {
                p.count = value.round().max(0.0) as u32;
                Ok(())
            }
            (FeatureKind::Pattern(p), "spacing") => match &mut p.kind {
                PatternKind::Linear { spacing, .. } => {
                    *spacing = value;
                    Ok(())
                }
                _ => Err("spacing applies to linear patterns".into()),
            },
            (FeatureKind::Pattern(p), "angle") => match &mut p.kind {
                PatternKind::Circular { angle, .. } => {
                    *angle = value;
                    Ok(())
                }
                _ => Err("angle applies to circular patterns".into()),
            },
            (FeatureKind::Puzzle(p), "pitch") => {
                p.pitch = value;
                Ok(())
            }
            (FeatureKind::Puzzle(p), "thickness") => {
                p.thickness = value;
                Ok(())
            }
            (FeatureKind::Puzzle(p), "gap") => {
                p.gap = value;
                Ok(())
            }
            (FeatureKind::Puzzle(p), "bit") => {
                p.bit = value;
                Ok(())
            }
            (FeatureKind::Puzzle(p), "spread") => {
                p.spread = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "width") => {
                s.width = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "height") => {
                s.height = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "edge") => {
                s.edge = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "thickness") => {
                s.thickness = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "gap") => {
                s.gap = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "bulge") => {
                s.bulge = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "scrap") => {
                s.scrap = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "bit") => {
                s.bit = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "angle") => {
                s.angle = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "web") => {
                s.web = value;
                Ok(())
            }
            (FeatureKind::Spectre(s), "groove") => {
                s.groove = value;
                Ok(())
            }
            (FeatureKind::Worm(w), "module") => {
                w.module = value;
                Ok(())
            }
            (FeatureKind::Worm(w), "starts") => {
                w.starts = value.round().max(0.0) as u32;
                Ok(())
            }
            (FeatureKind::Worm(w), "diameter") => {
                w.diameter = value;
                Ok(())
            }
            (FeatureKind::Worm(w), "pressure_angle") => {
                w.pressure_angle = value;
                Ok(())
            }
            (FeatureKind::Worm(w), "length") => {
                w.length = value;
                Ok(())
            }
            (FeatureKind::Worm(w), "angle") => {
                w.angle = value;
                Ok(())
            }
            (FeatureKind::Worm(w), "bore") => {
                w.bore = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "module") => {
                g.module = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "teeth") => {
                g.teeth = value.round().max(0.0) as u32;
                Ok(())
            }
            (FeatureKind::Gear(g), "pressure_angle") => {
                g.pressure_angle = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "width") => {
                g.width = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "bore") => {
                g.bore = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "rim") => {
                g.rim = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "angle") => {
                g.angle = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "backlash") => {
                g.backlash = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "shift") => {
                g.shift = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "fillet") => {
                g.fillet = value;
                Ok(())
            }
            (FeatureKind::Gear(g), "cone") => {
                g.cone = value;
                Ok(())
            }
            (FeatureKind::Hole(h), "diameter") => {
                h.diameter = value;
                Ok(())
            }
            (FeatureKind::Hole(h), "depth") => {
                h.depth = value;
                Ok(())
            }
            (FeatureKind::Hole(h), "cbore_diameter") => {
                let mut cb = h.counterbore.unwrap_or(Counterbore {
                    diameter: value,
                    depth: 1.0,
                });
                cb.diameter = value;
                h.counterbore = Some(cb);
                Ok(())
            }
            (FeatureKind::Hole(h), "cbore_depth") => {
                let mut cb = h.counterbore.unwrap_or(Counterbore {
                    diameter: h.diameter * 2.0,
                    depth: value,
                });
                cb.depth = value;
                h.counterbore = Some(cb);
                Ok(())
            }
            (FeatureKind::Hole(h), "csink_diameter") => {
                let mut cs = h.countersink.unwrap_or(Countersink {
                    diameter: value,
                    angle: 90.0,
                });
                cs.diameter = value;
                h.countersink = Some(cs);
                Ok(())
            }
            (FeatureKind::Hole(h), "csink_angle") => {
                let mut cs = h.countersink.unwrap_or(Countersink {
                    diameter: h.diameter * 2.0,
                    angle: value,
                });
                cs.angle = value;
                h.countersink = Some(cs);
                Ok(())
            }
            (_, f) => Err(format!("no bindable field '{f}'")),
        }
    }

    /// The sketch a solid feature is built from, if any.
    pub fn source_sketch(&self) -> Option<FeatureId> {
        match self {
            FeatureKind::Sketch(_) => None,
            FeatureKind::Extrude(e) => Some(e.sketch),
            FeatureKind::Revolve(r) => Some(r.sketch),
            FeatureKind::Hole(h) => Some(h.sketch),
            FeatureKind::Sweep(sw) => Some(sw.sketch),
            FeatureKind::Loft(l) => Some(l.sketch),
            FeatureKind::Blend(_)
            | FeatureKind::Mirror(_)
            | FeatureKind::Pattern(_)
            | FeatureKind::Variable(_)
            | FeatureKind::Boolean(_)
            | FeatureKind::Shell(_)
            | FeatureKind::MoveFace(_)
            | FeatureKind::Draft(_)
            | FeatureKind::Mesh(_)
            | FeatureKind::Split(_)
            | FeatureKind::Puzzle(_)
            | FeatureKind::Gear(_)
            | FeatureKind::Worm(_)
            | FeatureKind::Spectre(_) => None,
        }
    }
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Feature {
    pub id: FeatureId,
    pub name: String,
    #[serde(default)]
    pub suppressed: bool,
    pub kind: FeatureKind,
    /// Expressions bound to numeric fields (see `FeatureKind::bindable_fields`),
    /// evaluated at regeneration and written into the fields.
    #[serde(default, skip_serializing_if = "std::collections::BTreeMap::is_empty")]
    pub bindings: std::collections::BTreeMap<String, String>,
}

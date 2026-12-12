//! Boundary representation solids.
//!
//! A [`Solid`] is a closed, oriented set of planar polygonal faces sharing
//! vertices. Curved surfaces (cylinders from extruded arcs) are represented
//! by many planar facets that all reference the same analytic [`Surface`],
//! so they shade smoothly, select as one face, and can be replaced by exact
//! geometry later without changing the topology model.
//!
//! Faces are stored as loops of vertex indices: loop 0 is the outer boundary,
//! counter-clockwise when viewed from the face normal; later loops are holes,
//! clockwise. Edges are implicit (consecutive loop vertices) and every edge
//! of a valid solid is shared by exactly two faces in opposite directions.

mod bevel;
mod blend;
mod boolean;
mod corner;
mod drawing;
mod duplicate;
mod extrude;
mod fasthash;
mod loft;
mod revolve;
mod section;
mod shell;
mod sweep;
mod tessellate;
mod transform;
mod worm;

pub use bevel::bevel_gear;
pub use blend::{blend_edges, BlendKind};
pub use boolean::{boolean, BoolOp};
pub use drawing::{
    project_view, section_view, split, split_tagged, view_dxf, SectionLines, View, ViewArc,
    ViewLines,
};
pub use duplicate::{
    check as duplicate_check, Bit, BitShape, DuplicateReport, HeightField, RESIDUAL_TOLERANCE,
};
pub mod clip2d;
pub mod exact;
pub use extrude::extrude;
pub use loft::loft;
pub use revolve::revolve;
pub use shell::{draft_faces, move_faces, shell};
pub use sweep::{sweep, sweep_closed};
pub use tessellate::{display_edges, tessellate, tessellate_with_faces, DisplayEdge};
pub use transform::Transform;
pub use worm::{worm, worm_rack, WormDims, WormParams};

use crate::fasthash::HashMap;
use ok_math::{Plane, Vec3};
use serde::{Deserialize, Serialize};

#[derive(Debug, thiserror::Error)]
pub enum BrepError {
    #[error("result is not a closed solid: {0}")]
    NonManifold(String),
    #[error("cross-section of solid is not closed ({0})")]
    OpenSection(String),
    #[error("{0}")]
    Degenerate(String),
}

/// Analytic surface a face lies on.
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum Surface {
    Plane {
        normal: Vec3,
        offset: f64,
    },
    /// Infinite cylinder about the line through `origin` along unit `axis`.
    Cylinder {
        origin: Vec3,
        axis: Vec3,
        radius: f64,
    },
    /// A cone about the line through `apex` along unit `axis`: the point
    /// `t` along the axis from the apex (`t ≥ 0`) carries a circle of
    /// radius `t·tan(half_angle)`.
    Cone {
        apex: Vec3,
        axis: Vec3,
        half_angle: f64,
    },
    /// A torus: the circle of radius `minor` at distance `major` from the
    /// line through `origin` along unit `axis`, swept about it.
    Torus {
        origin: Vec3,
        axis: Vec3,
        major: f64,
        minor: f64,
    },
    Sphere {
        center: Vec3,
        radius: f64,
    },
    /// A surface of revolution about the line through `origin` along unit
    /// `axis` without a simpler form (a revolved spline); facets sharing
    /// it are shaded with averaged normals.
    Revolved {
        origin: Vec3,
        axis: Vec3,
    },
    /// A ruled or swept surface without a simple analytic form; facets
    /// sharing it are shaded with averaged normals.
    Ruled,
}

impl Surface {
    /// Whether facets on this surface should shade smoothly.
    pub fn is_smooth(&self) -> bool {
        !matches!(self, Surface::Plane { .. })
    }
}

/// Where a face came from, for persistent naming across regenerations.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub struct FaceOrigin {
    pub feature: u32,
    pub local: u32,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Face {
    /// Right-handed frame on the face; `normal` points out of the solid.
    pub plane: Plane,
    /// Vertex loops; `loops[0]` is the outer boundary.
    pub loops: Vec<Vec<u32>>,
    pub surface: usize,
    pub origin: FaceOrigin,
}

/// A polygon in 3D used to build solids: loops of positions plus metadata.
#[derive(Debug, Clone)]
pub struct Polygon {
    pub plane: Plane,
    pub loops: Vec<Vec<Vec3>>,
    pub surface: usize,
    pub origin: FaceOrigin,
}

#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
pub struct Solid {
    pub vertices: Vec<Vec3>,
    pub faces: Vec<Face>,
    pub surfaces: Vec<Surface>,
}

/// Undirected edge key.
pub type EdgeKey = (u32, u32);

pub fn edge_key(a: u32, b: u32) -> EdgeKey {
    if a < b {
        (a, b)
    } else {
        (b, a)
    }
}

/// Positional tolerance used when merging vertices; scaled by model size.
pub fn merge_tolerance(diag: f64) -> f64 {
    (diag * 1e-9).max(1e-6)
}

impl Solid {
    pub fn is_empty(&self) -> bool {
        self.faces.is_empty()
    }

    pub fn bounds(&self) -> Option<(Vec3, Vec3)> {
        bounds_of(self.vertices.iter().copied())
    }

    /// Iterates every directed edge as `(from, to, face index)`.
    pub fn directed_edges(&self) -> impl Iterator<Item = (u32, u32, usize)> + '_ {
        self.faces.iter().enumerate().flat_map(|(fi, f)| {
            f.loops.iter().flat_map(move |l| {
                let n = l.len();
                (0..n).map(move |i| (l[i], l[(i + 1) % n], fi))
            })
        })
    }

    /// Map from undirected edge to the faces using it.
    pub fn edge_faces(&self) -> HashMap<EdgeKey, Vec<usize>> {
        let mut m: HashMap<EdgeKey, Vec<usize>> = HashMap::default();
        for (a, b, f) in self.directed_edges() {
            m.entry(edge_key(a, b)).or_default().push(f);
        }
        m
    }

    /// Checks that the faces form a closed surface: every edge is used an
    /// even number of times with balanced orientation. Normally that is
    /// exactly twice; lumps that touch along an edge share it four times.
    pub fn validate(&self) -> Result<(), BrepError> {
        let mut dir: HashMap<EdgeKey, (i32, usize)> = HashMap::default();
        for (a, b, _) in self.directed_edges() {
            if a == b {
                return Err(BrepError::NonManifold(format!(
                    "degenerate edge at vertex {a}"
                )));
            }
            let e = dir.entry(edge_key(a, b)).or_insert((0, 0));
            e.0 += if a < b { 1 } else { -1 };
            e.1 += 1;
        }
        let mut bad = 0;
        let mut example = None;
        for (k, (sum, count)) in &dir {
            if *count % 2 != 0 || *sum != 0 {
                bad += 1;
                if example.is_none() {
                    example = Some((*k, *count, *sum));
                }
            }
        }
        if bad > 0 {
            let (k, count, sum) = example.unwrap();
            return Err(BrepError::NonManifold(format!(
                "{bad} bad edge(s); e.g. edge {:?} used {count} time(s), orientation sum {sum}, from {:?} to {:?}, faces {:?}",
                k,
                self.vertices[k.0 as usize],
                self.vertices[k.1 as usize],
                self.directed_edges().filter(|(a, b, _)| edge_key(*a, *b) == k).map(|(a, b, f)| (a, b, self.faces[f].origin, self.faces[f].plane.normal)).collect::<Vec<_>>()
            )));
        }
        for f in &self.faces {
            if f.loops.is_empty() || f.loops[0].len() < 3 {
                return Err(BrepError::NonManifold(
                    "face with fewer than three vertices".into(),
                ));
            }
        }
        Ok(())
    }

    /// Signed volume by the divergence theorem (positive for outward normals).
    pub fn volume(&self) -> f64 {
        let mesh = tessellate(self);
        mesh.signed_volume()
    }

    /// Whether `p` is inside the solid, by the winding number: the solid
    /// angle every face subtends at `p`, summed over the fans of its loops
    /// (signed, so holes and non-convex loops come out right), is 4π for a
    /// point inside a closed shell and 0 outside; a point in a cavity gets
    /// 0 from the cavity's inverted shell cancelling the outer one. Points
    /// on the surface are undefined.
    pub fn contains(&self, p: Vec3) -> bool {
        let mut total = 0.0;
        for f in &self.faces {
            for l in &f.loops {
                let a = self.vertices[l[0] as usize] - p;
                for i in 1..l.len() - 1 {
                    let b = self.vertices[l[i] as usize] - p;
                    let c = self.vertices[l[i + 1] as usize] - p;
                    total += solid_angle(a, b, c);
                }
            }
        }
        total > 2.0 * std::f64::consts::PI
    }

    /// Drops vertices no face uses, renumbering the rest.
    pub fn remove_unused_vertices(&mut self) {
        let mut used = vec![false; self.vertices.len()];
        for f in &self.faces {
            for &v in f.loops.iter().flatten() {
                used[v as usize] = true;
            }
        }
        if used.iter().all(|u| *u) {
            return;
        }
        let mut map = vec![u32::MAX; self.vertices.len()];
        let mut kept = Vec::with_capacity(self.vertices.len());
        for (i, &u) in used.iter().enumerate() {
            if u {
                map[i] = kept.len() as u32;
                kept.push(self.vertices[i]);
            }
        }
        self.vertices = kept;
        for f in &mut self.faces {
            for l in &mut f.loops {
                for v in l.iter_mut() {
                    *v = map[*v as usize];
                }
            }
        }
    }

    /// Total surface area.
    pub fn surface_area(&self) -> f64 {
        let mesh = tessellate(self);
        let p = |i: u32| {
            let i = i as usize * 3;
            Vec3::new(
                mesh.positions[i] as f64,
                mesh.positions[i + 1] as f64,
                mesh.positions[i + 2] as f64,
            )
        };
        mesh.indices
            .chunks_exact(3)
            .map(|t| (p(t[1]) - p(t[0])).cross(p(t[2]) - p(t[0])).length() * 0.5)
            .sum()
    }

    /// Centre of mass assuming uniform density, or `None` for an empty solid.
    pub fn centroid(&self) -> Option<Vec3> {
        let mesh = tessellate(self);
        let p = |i: u32| {
            let i = i as usize * 3;
            Vec3::new(
                mesh.positions[i] as f64,
                mesh.positions[i + 1] as f64,
                mesh.positions[i + 2] as f64,
            )
        };
        let mut volume = 0.0;
        let mut sum = Vec3::ZERO;
        for t in mesh.indices.chunks_exact(3) {
            let (a, b, c) = (p(t[0]), p(t[1]), p(t[2]));
            let v = a.dot(b.cross(c)) / 6.0;
            volume += v;
            sum += (a + b + c) * (v / 4.0);
        }
        (volume.abs() > 1e-12).then(|| sum / volume)
    }

    /// Builds a solid from polygons, merging coincident vertices, inserting
    /// vertices that lie on edges of other polygons (T-junctions), dropping
    /// degenerate loops, and validating closure.
    pub fn from_polygons(polys: Vec<Polygon>, surfaces: Vec<Surface>) -> Result<Solid, BrepError> {
        let all = polys.iter().flat_map(|p| p.loops.iter().flatten().copied());
        let Some((min, max)) = bounds_of(all) else {
            return Ok(Solid::default());
        };
        let tol = merge_tolerance((max - min).length());
        Self::from_polygons_with_tolerance(polys, surfaces, tol)
    }

    /// `from_polygons` with an explicit vertex-merge tolerance, for callers
    /// (the booleans) whose fragments were built at a known tolerance.
    pub fn from_polygons_with_tolerance(
        polys: Vec<Polygon>,
        surfaces: Vec<Surface>,
        tol: f64,
    ) -> Result<Solid, BrepError> {
        Self::assemble(polys, surfaces, tol, None, None)
    }

    /// `from_polygons_with_tolerance` for polygons that are known to be
    /// consistent outside `region` (a box): only edges reaching into the
    /// region are checked for T-junctions. The booleans use it with the
    /// overlap of the two operands' boxes, since fragments outside it are
    /// whole faces of a valid input.
    pub fn from_polygons_within(
        polys: Vec<Polygon>,
        surfaces: Vec<Surface>,
        tol: f64,
        region: (Vec3, Vec3),
    ) -> Result<Solid, BrepError> {
        Self::assemble(polys, surfaces, tol, None, Some(region))
    }

    /// `from_polygons_with_tolerance` that also closes small holes in the
    /// result: rings of unmatched edges no larger than `max_gap` across are
    /// filled with a fan of triangles. Offsetting uses this where the faces
    /// around a corner legitimately disagree by a little.
    pub fn from_polygons_closing_gaps(
        polys: Vec<Polygon>,
        surfaces: Vec<Surface>,
        tol: f64,
        max_gap: f64,
    ) -> Result<Solid, BrepError> {
        Self::assemble(polys, surfaces, tol, Some(max_gap), None)
    }

    fn assemble(
        polys: Vec<Polygon>,
        surfaces: Vec<Surface>,
        tol: f64,
        max_gap: Option<f64>,
        region: Option<(Vec3, Vec3)>,
    ) -> Result<Solid, BrepError> {
        let mut merger = VertexMerger::new(tol);
        let mut faces = Vec::new();
        for p in polys {
            faces.extend(merger.weld(&p));
        }
        let solid = Solid {
            vertices: merger.points,
            faces,
            surfaces,
        };
        Self::finish(solid, tol, max_gap, region)
    }

    /// Builds a solid from faces that already share a vertex array (the
    /// faces a boolean left untouched) plus polygons welded into it by
    /// `merger` (the fragments it made), then repairs and validates as
    /// [`from_polygons_within`](Self::from_polygons_within) does. Vertices
    /// nothing uses are dropped.
    pub(crate) fn assemble_incremental(
        merger: VertexMerger,
        faces: Vec<Face>,
        surfaces: Vec<Surface>,
        tol: f64,
        region: (Vec3, Vec3),
    ) -> Result<Solid, BrepError> {
        let solid = Solid {
            vertices: merger.points,
            faces,
            surfaces,
        };
        let mut solid = Self::finish(solid, tol, None, Some(region))?;
        solid.remove_unused_vertices();
        Ok(solid)
    }

    /// The repair passes every assembled solid goes through, then
    /// validation.
    fn finish(
        mut solid: Solid,
        tol: f64,
        max_gap: Option<f64>,
        region: Option<(Vec3, Vec3)>,
    ) -> Result<Solid, BrepError> {
        // Splitting an edge at a T-junction can expose a short edge or an
        // open vertex, and merging vertices can create a new T-junction,
        // so alternate until stable (two rounds in practice).
        for _ in 0..4 {
            solid.repair_t_junctions(tol, region);
            let mut changed = solid.collapse_short_edges(tol * 10.0);
            changed |= solid.stitch_open_vertices(tol * 10.0);
            if !changed {
                break;
            }
        }
        if let Some(max_gap) = max_gap {
            if solid.close_small_gaps(max_gap) {
                solid.repair_t_junctions(tol, region);
            }
        }
        solid.split_nonplanar_faces(tol);
        solid.remove_spikes(tol);
        solid.remove_degenerate_faces();
        solid.compact_surfaces();
        solid.validate()?;
        Ok(solid)
    }

    /// Fills rings of unmatched edges no larger than `max_gap` across with
    /// fan triangles from the ring's centroid. Returns whether any were added.
    fn close_small_gaps(&mut self, max_gap: f64) -> bool {
        // Directed edges the faces still owe: the reverse of each unmatched one.
        let mut sum: HashMap<EdgeKey, (i32, usize)> = HashMap::default();
        for (a, b, f) in self.directed_edges() {
            let e = sum.entry(edge_key(a, b)).or_insert((0, f));
            e.0 += if a < b { 1 } else { -1 };
        }
        let mut owed: HashMap<u32, Vec<(u32, usize)>> = HashMap::default();
        for ((a, b), (s, f)) in &sum {
            match s.signum() {
                1 => owed.entry(*b).or_default().push((*a, *f)), // a->b present once more: owe b->a
                -1 => owed.entry(*a).or_default().push((*b, *f)),
                _ => {}
            }
        }
        if owed.is_empty() {
            return false;
        }
        let mut added = false;
        while let Some((&start, _)) = owed.iter().next() {
            // Walk head to tail until the ring closes.
            let mut ring = vec![start];
            let mut origin = None;
            let mut cur = start;
            loop {
                let Some(list) = owed.get_mut(&cur) else {
                    break;
                };
                let Some((next, f)) = list.pop() else {
                    owed.remove(&cur);
                    break;
                };
                if list.is_empty() {
                    owed.remove(&cur);
                }
                origin.get_or_insert(self.faces[f].origin);
                if next == start {
                    break;
                }
                ring.push(next);
                cur = next;
            }
            if ring.len() < 3 || ring.last() == Some(&start) {
                continue;
            }
            let pts: Vec<Vec3> = ring.iter().map(|&v| self.vertices[v as usize]).collect();
            let Some((min, max)) = bounds_of(pts.iter().copied()) else {
                continue;
            };
            if (max - min).length() > max_gap {
                continue;
            }
            let centre = pts.iter().fold(Vec3::ZERO, |a, &p| a + p) / pts.len() as f64;
            let c = self.vertices.len() as u32;
            self.vertices.push(centre);
            for k in 0..ring.len() {
                let (a, b) = (ring[k], ring[(k + 1) % ring.len()]);
                let (pa, pb) = (self.vertices[a as usize], self.vertices[b as usize]);
                let Some(normal) = (pa - centre).cross(pb - centre).normalized() else {
                    continue;
                };
                let Some(plane) = Plane::from_origin_normal(centre, normal) else {
                    continue;
                };
                self.surfaces.push(Surface::Plane {
                    normal,
                    offset: normal.dot(centre),
                });
                self.faces.push(Face {
                    plane,
                    loops: vec![vec![c, a, b]],
                    surface: self.surfaces.len() - 1,
                    origin: origin.unwrap_or(FaceOrigin {
                        feature: 0,
                        local: 0,
                    }),
                });
                added = true;
            }
        }
        added
    }

    /// Merges the endpoints of every edge shorter than `thr`. Grazing
    /// intersections leave the faces around a corner disagreeing by a sliver
    /// a few tolerances across; collapsing those edges brings the corner
    /// back to one vertex.
    fn collapse_short_edges(&mut self, thr: f64) -> bool {
        let mut pairs = Vec::new();
        for f in &self.faces {
            for l in &f.loops {
                for i in 0..l.len() {
                    let (a, b) = (l[i], l[(i + 1) % l.len()]);
                    if self.vertices[a as usize].distance(self.vertices[b as usize]) < thr {
                        pairs.push((a, b));
                    }
                }
            }
        }
        self.merge_vertex_pairs(&pairs, thr)
    }

    /// Merges vertices on open (unmatched) edges that lie within `thr` of
    /// each other: two faces that should share a corner but disagree on it
    /// by slightly more than the merge tolerance.
    fn stitch_open_vertices(&mut self, thr: f64) -> bool {
        let mut dir: HashMap<EdgeKey, (i32, usize)> = HashMap::default();
        for (a, b, _) in self.directed_edges() {
            let e = dir.entry(edge_key(a, b)).or_insert((0, 0));
            e.0 += if a < b { 1 } else { -1 };
            e.1 += 1;
        }
        let mut open: Vec<u32> = dir
            .iter()
            .filter(|(_, (sum, count))| *count % 2 != 0 || *sum != 0)
            .flat_map(|((a, b), _)| [*a, *b])
            .collect();
        open.sort_unstable();
        open.dedup();
        if open.len() < 2 {
            return false;
        }
        let mut pairs = Vec::new();
        for (i, &a) in open.iter().enumerate() {
            for &b in &open[i + 1..] {
                if self.vertices[a as usize].distance(self.vertices[b as usize]) < thr {
                    pairs.push((a, b));
                }
            }
        }
        self.merge_vertex_pairs(&pairs, thr)
    }

    /// Unifies the given vertex pairs (union-find), rewriting every loop.
    /// Clusters stay within `thr` of their representative so chains of
    /// close vertices never collapse into one point. Returns whether
    /// anything changed.
    fn merge_vertex_pairs(&mut self, pairs: &[(u32, u32)], thr: f64) -> bool {
        if pairs.is_empty() {
            return false;
        }
        let n = self.vertices.len();
        let mut parent: Vec<u32> = (0..n as u32).collect();
        fn find(parent: &mut [u32], mut i: u32) -> u32 {
            while parent[i as usize] != i {
                parent[i as usize] = parent[parent[i as usize] as usize];
                i = parent[i as usize];
            }
            i
        }
        let mut merged = false;
        for &(a, b) in pairs {
            let (ra, rb) = (find(&mut parent, a), find(&mut parent, b));
            if ra == rb {
                continue;
            }
            if self.vertices[ra as usize].distance(self.vertices[rb as usize]) < thr {
                parent[rb as usize] = ra;
                merged = true;
            }
        }
        if !merged {
            return false;
        }
        for f in &mut self.faces {
            for l in &mut f.loops {
                for v in l.iter_mut() {
                    *v = find(&mut parent, *v);
                }
                l.dedup();
                while l.len() > 1 && l.first() == l.last() {
                    l.pop();
                }
            }
            f.loops.retain(|l| l.len() >= 3);
        }
        self.faces.retain(|f| !f.loops.is_empty());
        true
    }

    /// Splits any face whose vertices stray from its plane by more than
    /// `tol` into triangles, each exactly planar, keeping the surface tag
    /// and origin. Stitching open vertices and collapsing short edges may
    /// move a vertex by several times the merge tolerance, which can leave
    /// a face non-planar by that much; later booleans section such a face
    /// by its plane and would get points off its true edges.
    pub(crate) fn split_nonplanar_faces(&mut self, tol: f64) {
        let mut out: Vec<Face> = Vec::with_capacity(self.faces.len());
        for f in std::mem::take(&mut self.faces) {
            let pts: Vec<Vec3> = f.loops[0]
                .iter()
                .map(|&v| self.vertices[v as usize])
                .collect();
            let Some(n) = revolve::newell_normal(&pts).normalized() else {
                out.push(f);
                continue;
            };
            let centroid = pts.iter().fold(Vec3::ZERO, |a, &p| a + p) * (1.0 / pts.len() as f64);
            let off = f
                .loops
                .iter()
                .flatten()
                .map(|&v| n.dot(self.vertices[v as usize] - centroid).abs())
                .fold(0.0, f64::max);
            if off <= tol {
                out.push(f);
                continue;
            }
            // Triangulate in the best-fit plane; every triangle is planar.
            let x = (f.plane.x_axis - n * f.plane.x_axis.dot(n))
                .normalized()
                .unwrap_or_else(|| {
                    let seed = if n.x.abs() < 0.9 { Vec3::X } else { Vec3::Y };
                    n.cross(seed).normalized().unwrap_or(Vec3::X)
                });
            let frame = ok_math::Plane {
                origin: centroid,
                x_axis: x,
                y_axis: n.cross(x),
                normal: n,
            };
            let mut flat: Vec<f64> = Vec::new();
            let mut holes: Vec<usize> = Vec::new();
            let mut ids: Vec<u32> = Vec::new();
            for (li, l) in f.loops.iter().enumerate() {
                if li > 0 {
                    holes.push(flat.len() / 2);
                }
                for &v in l {
                    let q = frame.to_plane(self.vertices[v as usize]);
                    flat.extend([q.x, q.y]);
                    ids.push(v);
                }
            }
            let tris = earcutr::earcut(&flat, &holes, 2).unwrap_or_default();
            if tris.len() < 3 {
                out.push(f);
                continue;
            }
            let pts2: Vec<[f64; 2]> = flat.chunks(2).map(|c| [c[0], c[1]]).collect();
            let mut tris: Vec<[usize; 3]> = tris.chunks(3).map(|t| [t[0], t[1], t[2]]).collect();
            delaunay_flips(&mut tris, &pts2);
            let mut any = false;
            for t in &tris {
                let (a, b, c) = (ids[t[0]], ids[t[1]], ids[t[2]]);
                let (pa, pb, pc) = (
                    self.vertices[a as usize],
                    self.vertices[b as usize],
                    self.vertices[c as usize],
                );
                let Some(tn) = (pb - pa).cross(pc - pa).normalized() else {
                    continue;
                };

                // Earcut winds with the frame; keep the outward sense of the face.
                let (loop_, tn) = if tn.dot(n) >= 0.0 {
                    (vec![a, b, c], tn)
                } else {
                    (vec![a, c, b], -tn)
                };
                let tx = (pb - pa).normalized().unwrap_or(x);
                out.push(Face {
                    plane: ok_math::Plane {
                        origin: pa,
                        x_axis: tx,
                        y_axis: tn.cross(tx),
                        normal: tn,
                    },
                    loops: vec![loop_],
                    surface: f.surface,
                    origin: f.origin,
                });
                any = true;
            }
            if !any {
                out.push(f);
            }
        }
        self.faces = out;
    }

    /// Piece numbers for faces that share an origin: later features can
    /// split an originating face into several (a slot across a top face
    /// leaves two). Faces with one origin are grouped by edge connectivity
    /// (so the facets of one cylinder are one piece), the groups are
    /// ordered by their area-weighted centroids (x, then y, then z) and
    /// numbered from 0; a face with an origin of its own is piece 0.
    /// Deterministic for a given shape.
    pub fn face_parts(&self) -> Vec<u32> {
        let mut parts = vec![0u32; self.faces.len()];
        let mut by_origin: HashMap<FaceOrigin, Vec<usize>> = HashMap::default();
        for (i, f) in self.faces.iter().enumerate() {
            by_origin.entry(f.origin).or_default().push(i);
        }
        let diag = self
            .bounds()
            .map(|(lo, hi)| (hi - lo).length())
            .unwrap_or(1.0)
            .max(1e-9);
        let tol = diag * 1e-6;
        let n = self.faces.len();
        let mut parent: Vec<usize> = (0..n).collect();
        fn find(parent: &mut [usize], mut i: usize) -> usize {
            while parent[i] != i {
                parent[i] = parent[parent[i]];
                i = parent[i];
            }
            i
        }
        // Faces of one origin that share an edge are one piece.
        for (_, faces) in self.edge_faces() {
            for w in faces.windows(2) {
                if self.faces[w[0]].origin == self.faces[w[1]].origin {
                    let (a, b) = (find(&mut parent, w[0]), find(&mut parent, w[1]));
                    parent[a] = b;
                }
            }
        }
        for faces in by_origin.values() {
            if faces.len() < 2 {
                continue;
            }
            let mut groups: Vec<(usize, Vec3, f64, Vec<usize>)> = Vec::new();
            for &i in faces {
                let root = find(&mut parent, i);
                let f = &self.faces[i];
                let pts: Vec<Vec3> = f.loops[0]
                    .iter()
                    .map(|&v| self.vertices[v as usize])
                    .collect();
                let area = revolve::newell_normal(&pts).length() / 2.0;
                let c =
                    pts.iter().fold(Vec3::ZERO, |a, &p| a + p) * (1.0 / pts.len().max(1) as f64);
                match groups.iter_mut().find(|g| g.0 == root) {
                    Some(g) => {
                        g.1 += c * area;
                        g.2 += area;
                        g.3.push(i);
                    }
                    None => groups.push((root, c * area, area, vec![i])),
                }
            }
            if groups.len() < 2 {
                continue;
            }
            let key = |g: &(usize, Vec3, f64, Vec<usize>)| {
                if g.2 > 0.0 {
                    g.1 * (1.0 / g.2)
                } else {
                    g.1
                }
            };
            groups.sort_by(|a, b| {
                let (ka, kb) = (key(a), key(b));
                let cmp = |x: f64, y: f64| {
                    if (x - y).abs() <= tol {
                        std::cmp::Ordering::Equal
                    } else {
                        x.partial_cmp(&y).unwrap_or(std::cmp::Ordering::Equal)
                    }
                };
                cmp(ka.x, kb.x).then(cmp(ka.y, kb.y)).then(cmp(ka.z, kb.z))
            });
            for (k, g) in groups.iter().enumerate() {
                for &i in &g.3 {
                    parts[i] = k as u32;
                }
            }
        }
        parts
    }

    /// Inserts any vertex lying strictly inside an edge into that edge.
    /// With `region`, only edges whose box reaches into it (grown by the
    /// tolerance) are examined.
    fn repair_t_junctions(&mut self, tol: f64, region: Option<(Vec3, Vec3)>) {
        let grid = PointGrid::new(&self.vertices, tol);
        let verts = self.vertices.clone();
        let region =
            region.map(|(lo, hi)| (lo - Vec3::new(tol, tol, tol), hi + Vec3::new(tol, tol, tol)));
        for f in &mut self.faces {
            for l in &mut f.loops {
                let mut out: Vec<u32> = Vec::with_capacity(l.len());
                let n = l.len();
                for i in 0..n {
                    let a = l[i];
                    let b = l[(i + 1) % n];
                    out.push(a);
                    let (pa, pb) = (verts[a as usize], verts[b as usize]);
                    if let Some((lo, hi)) = region {
                        let outside = pa.x.max(pb.x) < lo.x
                            || pa.x.min(pb.x) > hi.x
                            || pa.y.max(pb.y) < lo.y
                            || pa.y.min(pb.y) > hi.y
                            || pa.z.max(pb.z) < lo.z
                            || pa.z.min(pb.z) > hi.z;
                        if outside {
                            continue;
                        }
                    }
                    let d = pb - pa;
                    let len2 = d.length_squared();
                    if len2 == 0.0 {
                        continue;
                    }
                    let mut on_edge: Vec<(f64, u32)> = Vec::new();
                    let tol2 = tol * tol;
                    let (lo, hi) = (
                        Vec3::new(
                            pa.x.min(pb.x) - tol,
                            pa.y.min(pb.y) - tol,
                            pa.z.min(pb.z) - tol,
                        ),
                        Vec3::new(
                            pa.x.max(pb.x) + tol,
                            pa.y.max(pb.y) + tol,
                            pa.z.max(pb.z) + tol,
                        ),
                    );
                    for c in grid.candidates_near_segment(pa, pb) {
                        if c == a || c == b {
                            continue;
                        }
                        let pc = verts[c as usize];
                        if pc.x < lo.x
                            || pc.x > hi.x
                            || pc.y < lo.y
                            || pc.y > hi.y
                            || pc.z < lo.z
                            || pc.z > hi.z
                        {
                            continue;
                        }
                        let t = (pc - pa).dot(d) / len2;
                        if t <= 0.0 || t >= 1.0 {
                            continue;
                        }
                        if (pc - (pa + d * t)).length_squared() <= tol2 {
                            on_edge.push((t, c));
                        }
                    }
                    on_edge.sort_by(|x, y| x.0.partial_cmp(&y.0).unwrap());
                    for (_, c) in on_edge {
                        if out.last() != Some(&c) {
                            out.push(c);
                        }
                    }
                }
                out.dedup();
                while out.len() > 1 && out.first() == out.last() {
                    out.pop();
                }
                *l = out;
            }
        }
    }

    /// Removes zero-width excursions from loops: a vertex `b` between `a` and
    /// `c` where the path doubles back along itself (`c` on segment `a-b` or
    /// `a` on segment `b-c`). These arise when a clipped fragment carries a
    /// hairline sliver whose vertices merged with the main boundary.
    pub(crate) fn remove_spikes(&mut self, tol: f64) {
        let verts = &self.vertices;
        let on_segment = |p: Vec3, a: Vec3, b: Vec3| -> bool {
            let d = b - a;
            let len2 = d.length_squared();
            if len2 == 0.0 {
                return p.distance(a) <= tol;
            }
            let t = (p - a).dot(d) / len2;
            if !(-1e-9..=1.0 + 1e-9).contains(&t) {
                return false;
            }
            (p - (a + d * t)).length() <= tol
        };
        for f in &mut self.faces {
            for l in &mut f.loops {
                loop {
                    let n = l.len();
                    if n < 3 {
                        break;
                    }
                    let mut removed = false;
                    for i in 0..n {
                        let (a, b, c) = (l[(i + n - 1) % n], l[i], l[(i + 1) % n]);
                        let (pa, pb, pc) =
                            (verts[a as usize], verts[b as usize], verts[c as usize]);
                        let spike = a == c
                            || b == a
                            || b == c
                            || on_segment(pc, pa, pb)
                            || on_segment(pa, pb, pc);
                        if spike {
                            l.remove(i);
                            removed = true;
                            break;
                        }
                    }
                    if !removed {
                        break;
                    }
                }
            }
        }
    }

    pub(crate) fn remove_degenerate_faces(&mut self) {
        let verts = &self.vertices;
        self.faces.retain(|f| {
            let l = &f.loops[0];
            if l.len() < 3 {
                return false;
            }
            // Area via Newell's method.
            let mut n = Vec3::ZERO;
            for i in 0..l.len() {
                let a = verts[l[i] as usize];
                let b = verts[l[(i + 1) % l.len()] as usize];
                n += a.cross(b);
            }
            n.length() > 1e-14
        });
        for f in &mut self.faces {
            f.loops.retain(|l| l.len() >= 3);
        }
    }

    /// Merges planar faces that lie in the same plane (same normal) and
    /// share an edge, as booleans between flush bodies leave behind. The
    /// merged face keeps the surface and origin of its largest member.
    /// Vertices on the merged boundary that were T-junction splits stay in
    /// place so neighbouring faces remain matched.
    pub fn merge_coplanar_faces(&mut self) {
        let n = self.faces.len();
        if n == 0 {
            return;
        }
        let planar = |f: &Face| matches!(self.surfaces.get(f.surface), Some(Surface::Plane { .. }));
        // Union-find over faces joined by a shared edge with matching planes.
        let mut parent: Vec<usize> = (0..n).collect();
        fn find(p: &mut [usize], i: usize) -> usize {
            let mut r = i;
            while p[r] != r {
                r = p[r];
            }
            let mut c = i;
            while p[c] != r {
                let nx = p[c];
                p[c] = r;
                c = nx;
            }
            r
        }
        let coplanar = |a: &Face, b: &Face| -> bool {
            a.plane.normal.dot(b.plane.normal) > 1.0 - 1e-9
                && (a.plane.normal.dot(b.plane.origin - a.plane.origin)).abs() <= 1e-6
        };
        for (_, faces) in self.edge_faces() {
            if faces.len() != 2 {
                continue;
            }
            let (fa, fb) = (&self.faces[faces[0]], &self.faces[faces[1]]);
            if planar(fa) && planar(fb) && coplanar(fa, fb) {
                let (ra, rb) = (find(&mut parent, faces[0]), find(&mut parent, faces[1]));
                if ra != rb {
                    parent[ra] = rb;
                }
            }
        }
        let mut groups: HashMap<usize, Vec<usize>> = HashMap::default();
        for i in 0..n {
            let r = find(&mut parent, i);
            groups.entry(r).or_default().push(i);
        }
        if groups.values().all(|g| g.len() == 1) {
            return;
        }
        let mut new_faces: Vec<Face> = Vec::new();
        let mut merged_any = false;
        let mut sorted_groups: Vec<Vec<usize>> = groups.into_values().collect();
        sorted_groups.sort_by_key(|g| g[0]);
        for group in sorted_groups {
            if group.len() == 1 {
                new_faces.push(self.faces[group[0]].clone());
                continue;
            }
            // Directed edges of all member loops; internal shared edges
            // appear in both directions and cancel out.
            let mut directed: HashMap<(u32, u32), u32> = HashMap::default();
            for &fi in &group {
                for l in &self.faces[fi].loops {
                    for i in 0..l.len() {
                        let (a, b) = (l[i], l[(i + 1) % l.len()]);
                        *directed.entry((a, b)).or_insert(0) += 1;
                    }
                }
            }
            let mut boundary: HashMap<u32, Vec<u32>> = HashMap::default();
            for (&(a, b), &count) in &directed {
                let reverse = directed.get(&(b, a)).copied().unwrap_or(0);
                if count > reverse {
                    for _ in 0..(count - reverse) {
                        boundary.entry(a).or_default().push(b);
                    }
                }
            }
            // Chain into loops. At vertices with several outgoing edges
            // (a boundary touching itself) any consistent choice keeps the
            // loop closed; area sign then classifies outer vs hole.
            let mut loops: Vec<Vec<u32>> = Vec::new();
            while let Some((&start, _)) = boundary.iter().find(|(_, v)| !v.is_empty()) {
                let mut l = vec![start];
                let mut cur = start;
                loop {
                    let Some(next) = boundary.get_mut(&cur).and_then(|v| v.pop()) else {
                        break;
                    };
                    if next == start {
                        break;
                    }
                    l.push(next);
                    cur = next;
                    if l.len() > directed.len() + 1 {
                        break;
                    }
                }
                if l.len() >= 3 {
                    loops.push(l);
                }
            }
            let largest = *group
                .iter()
                .max_by(|&&a, &&b| {
                    self.face_area(a)
                        .partial_cmp(&self.face_area(b))
                        .unwrap_or(std::cmp::Ordering::Equal)
                })
                .unwrap();
            let template = &self.faces[largest];
            let area_of = |l: &Vec<u32>| -> f64 {
                let pts: Vec<ok_math::Vec2> = l
                    .iter()
                    .map(|&v| template.plane.to_plane(self.vertices[v as usize]))
                    .collect();
                ok_sketch::signed_area(&pts)
            };
            let mut outers: Vec<Vec<u32>> = Vec::new();
            let mut holes: Vec<Vec<u32>> = Vec::new();
            for l in loops {
                if area_of(&l) > 0.0 {
                    outers.push(l);
                } else {
                    holes.push(l);
                }
            }
            if outers.len() != 1 {
                // Unexpected topology (should not happen for edge-connected
                // coplanar faces); keep the originals untouched.
                for &fi in &group {
                    new_faces.push(self.faces[fi].clone());
                }
                continue;
            }
            let mut face_loops = vec![outers.remove(0)];
            face_loops.extend(holes);
            new_faces.push(Face {
                plane: template.plane,
                loops: face_loops,
                surface: template.surface,
                origin: template.origin,
            });
            merged_any = true;
        }
        if merged_any {
            self.faces = new_faces;
        }
    }

    fn face_area(&self, fi: usize) -> f64 {
        let f = &self.faces[fi];
        let l = &f.loops[0];
        let pts: Vec<ok_math::Vec2> = l
            .iter()
            .map(|&v| f.plane.to_plane(self.vertices[v as usize]))
            .collect();
        ok_sketch::signed_area(&pts).abs()
    }

    /// Drops unreferenced surfaces and renumbers.
    pub fn compact_surfaces(&mut self) {
        let mut map: HashMap<usize, usize> = HashMap::default();
        let mut surfaces = Vec::new();
        for f in &mut self.faces {
            let s = f.surface;
            let id = *map.entry(s).or_insert_with(|| {
                surfaces.push(self.surfaces[s]);
                surfaces.len() - 1
            });
            f.surface = id;
        }
        self.surfaces = surfaces;
    }

    /// Returns the same solid with all faces turned inside out.
    pub fn flipped(&self) -> Solid {
        let mut s = self.clone();
        for f in &mut s.faces {
            f.plane = flip_plane(&f.plane);
            for l in &mut f.loops {
                l.reverse();
            }
        }
        s
    }

    /// Concatenates two solids without any geometric interaction.
    pub fn merged(&self, other: &Solid) -> Solid {
        let mut s = self.clone();
        let voff = s.vertices.len() as u32;
        let soff = s.surfaces.len();
        s.vertices.extend_from_slice(&other.vertices);
        s.surfaces.extend_from_slice(&other.surfaces);
        for f in &other.faces {
            s.faces.push(Face {
                plane: f.plane,
                loops: f
                    .loops
                    .iter()
                    .map(|l| l.iter().map(|v| v + voff).collect())
                    .collect(),
                surface: f.surface + soff,
                origin: f.origin,
            });
        }
        s
    }

    /// Converts faces back to standalone polygons (used by booleans).
    pub fn polygons(&self) -> Vec<Polygon> {
        self.faces
            .iter()
            .map(|f| Polygon {
                plane: f.plane,
                loops: f
                    .loops
                    .iter()
                    .map(|l| l.iter().map(|&v| self.vertices[v as usize]).collect())
                    .collect(),
                surface: f.surface,
                origin: f.origin,
            })
            .collect()
    }

    /// Splits the solid into separate lumps: its connected shells, with
    /// every void (an inverted shell, negative volume) kept inside the
    /// smallest lump that encloses it, so a hollow box stays one lump.
    /// Largest first.
    pub fn shells(&self) -> Vec<Solid> {
        let n = self.faces.len();
        let mut parent: Vec<usize> = (0..n).collect();
        fn find(p: &mut [usize], i: usize) -> usize {
            let mut r = i;
            while p[r] != r {
                r = p[r];
            }
            let mut c = i;
            while p[c] != r {
                let nx = p[c];
                p[c] = r;
                c = nx;
            }
            r
        }
        for (_, faces) in self.edge_faces() {
            for w in faces.windows(2) {
                let (a, b) = (find(&mut parent, w[0]), find(&mut parent, w[1]));
                if a != b {
                    parent[a] = b;
                }
            }
        }
        if (0..n).all(|i| find(&mut parent, i) == find(&mut parent, 0)) {
            return vec![self.clone()];
        }
        let mut groups: HashMap<usize, Vec<Polygon>> = HashMap::default();
        let polys = self.polygons();
        for (i, p) in polys.into_iter().enumerate() {
            groups.entry(find(&mut parent, i)).or_default().push(p);
        }
        let shells: Vec<(Solid, f64)> = groups
            .into_values()
            .filter_map(|polys| Solid::from_polygons(polys, self.surfaces.clone()).ok())
            .map(|s| {
                let v = s.volume();
                (s, v)
            })
            .collect();
        type Shells = Vec<(Solid, f64)>;
        let (mut lumps, voids): (Shells, Shells) = shells.into_iter().partition(|(_, v)| *v > 0.0);
        for (void, v) in voids {
            let probe = void.vertices[0];
            let host = lumps
                .iter()
                .enumerate()
                .filter(|(_, (l, _))| l.contains(probe))
                .min_by(|a, b| {
                    a.1 .1
                        .partial_cmp(&b.1 .1)
                        .unwrap_or(std::cmp::Ordering::Equal)
                })
                .map(|(i, _)| i);
            match host {
                Some(i) => {
                    lumps[i].0 = lumps[i].0.merged(&void);
                    lumps[i].1 += v;
                }
                // A void with no lump round it is not a void; keep it
                // rather than lose geometry.
                None => lumps.push((void, v)),
            }
        }
        lumps.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
        lumps.into_iter().map(|(s, _)| s).collect()
    }
}

/// Signed solid angle of the triangle `a b c` seen from the origin
/// (Van Oosterom and Strackee).
fn solid_angle(a: Vec3, b: Vec3, c: Vec3) -> f64 {
    let (la, lb, lc) = (a.length(), b.length(), c.length());
    let num = a.dot(b.cross(c));
    let den = la * lb * lc + a.dot(b) * lc + b.dot(c) * la + c.dot(a) * lb;
    2.0 * num.atan2(den)
}

pub(crate) fn flip_plane(p: &Plane) -> Plane {
    Plane {
        origin: p.origin,
        x_axis: p.y_axis,
        y_axis: p.x_axis,
        normal: -p.normal,
    }
}

pub(crate) fn bounds_of(points: impl Iterator<Item = Vec3>) -> Option<(Vec3, Vec3)> {
    let mut min = Vec3::new(f64::INFINITY, f64::INFINITY, f64::INFINITY);
    let mut max = -min;
    let mut any = false;
    for p in points {
        any = true;
        min = Vec3::new(min.x.min(p.x), min.y.min(p.y), min.z.min(p.z));
        max = Vec3::new(max.x.max(p.x), max.y.max(p.y), max.z.max(p.z));
    }
    any.then_some((min, max))
}

pub(crate) fn bounds_overlap(a: (Vec3, Vec3), b: (Vec3, Vec3), tol: f64) -> bool {
    a.0.x <= b.1.x + tol
        && b.0.x <= a.1.x + tol
        && a.0.y <= b.1.y + tol
        && b.0.y <= a.1.y + tol
        && a.0.z <= b.1.z + tol
        && b.0.z <= a.1.z + tol
}

/// Vertices bucketed into a dense grid of cells, for finding the points
/// near a segment without testing every vertex.
struct PointGrid {
    cell: f64,
    lo: Vec3,
    dims: [i64; 3],
    /// Vertex indices per cell, laid out x-major.
    cells: Vec<Vec<u32>>,
    all: usize,
}

impl PointGrid {
    /// Cells are sized to the model (about 1/32 of its extent, never
    /// below 64 tolerances) so a query along an edge touches a bounded
    /// number of cells however long the edge is; the grid is dense, so a
    /// cell lookup is index arithmetic.
    fn new(points: &[Vec3], tol: f64) -> Self {
        let (lo, hi) = bounds_of(points.iter().copied()).unwrap_or((Vec3::ZERO, Vec3::ZERO));
        let extent = (hi - lo).length();
        let cell = (tol * 64.0).max(extent / 32.0).max(1e-3);
        let dim = |a: f64, b: f64| (((b - a) / cell).floor() as i64 + 1).max(1);
        let dims = [dim(lo.x, hi.x), dim(lo.y, hi.y), dim(lo.z, hi.z)];
        let mut g = PointGrid {
            cell,
            lo,
            dims,
            cells: vec![Vec::new(); (dims[0] * dims[1] * dims[2]) as usize],
            all: points.len(),
        };
        for (i, p) in points.iter().enumerate() {
            let k = g.key(*p);
            if let Some(slot) = g.index(k) {
                g.cells[slot].push(i as u32);
            }
        }
        g
    }

    fn key(&self, p: Vec3) -> (i64, i64, i64) {
        (
            ((p.x - self.lo.x) / self.cell).floor() as i64,
            ((p.y - self.lo.y) / self.cell).floor() as i64,
            ((p.z - self.lo.z) / self.cell).floor() as i64,
        )
    }

    fn index(&self, k: (i64, i64, i64)) -> Option<usize> {
        if k.0 < 0
            || k.1 < 0
            || k.2 < 0
            || k.0 >= self.dims[0]
            || k.1 >= self.dims[1]
            || k.2 >= self.dims[2]
        {
            return None;
        }
        Some(((k.0 * self.dims[1] + k.1) * self.dims[2] + k.2) as usize)
    }

    /// Points in the cells the segment passes through, with a one-cell
    /// margin, so every point within a cell width of the segment is
    /// included (and some further away, which callers filter).
    fn candidates_near_segment(&self, a: Vec3, b: Vec3) -> Vec<u32> {
        if self.cells.len() <= 8 {
            return (0..self.all as u32).collect();
        }
        let steps = ((b - a).length() / self.cell).ceil().max(1.0) as usize;
        let mut out = Vec::new();
        let mut last: Option<(i64, i64, i64)> = None;
        for i in 0..=steps {
            let p = a + (b - a) * (i as f64 / steps as f64);
            let k = self.key(p);
            if last == Some(k) {
                continue;
            }
            for dx in -1..=1 {
                for dy in -1..=1 {
                    for dz in -1..=1 {
                        let key = (k.0 + dx, k.1 + dy, k.2 + dz);
                        // Cells already gathered from the previous sample are skipped.
                        if let Some(l) = last {
                            if (key.0 - l.0).abs() <= 1
                                && (key.1 - l.1).abs() <= 1
                                && (key.2 - l.2).abs() <= 1
                            {
                                continue;
                            }
                        }
                        if let Some(slot) = self.index(key) {
                            out.extend_from_slice(&self.cells[slot]);
                        }
                    }
                }
            }
            last = Some(k);
        }
        out
    }
}

/// Merges points within a tolerance, keeping the first representative.
pub(crate) struct VertexMerger {
    tol: f64,
    cell: f64,
    pub(crate) points: Vec<Vec3>,
    cells: HashMap<(i64, i64, i64), Vec<u32>>,
}

impl VertexMerger {
    fn new(tol: f64) -> Self {
        Self {
            tol,
            cell: tol * 4.0,
            points: Vec::new(),
            cells: HashMap::default(),
        }
    }

    /// A merger over an existing vertex array in which only the `seeds`
    /// can be matched: new points near any other vertex stay distinct,
    /// which is right when those vertices are known to be far from
    /// anything being welded.
    pub(crate) fn seeded(points: Vec<Vec3>, seeds: impl Iterator<Item = u32>, tol: f64) -> Self {
        let mut m = Self {
            tol,
            cell: tol * 4.0,
            points,
            cells: HashMap::default(),
        };
        for id in seeds {
            let k = m.key(m.points[id as usize]);
            let ids = m.cells.entry(k).or_default();
            if !ids.contains(&id) {
                ids.push(id);
            }
        }
        m
    }

    /// Welds a polygon's corners into the vertex array and returns it as a
    /// face, or nothing when every loop collapses below three corners.
    pub(crate) fn weld(&mut self, p: &Polygon) -> Option<Face> {
        let mut loops = Vec::new();
        for l in &p.loops {
            let mut ids: Vec<u32> = Vec::with_capacity(l.len());
            for &v in l {
                let id = self.insert(v);
                if ids.last() != Some(&id) {
                    ids.push(id);
                }
            }
            while ids.len() > 1 && ids.first() == ids.last() {
                ids.pop();
            }
            if ids.len() >= 3 {
                loops.push(ids);
            }
        }
        if loops.is_empty() {
            return None;
        }
        Some(Face {
            plane: p.plane,
            loops,
            surface: p.surface,
            origin: p.origin,
        })
    }

    fn key(&self, p: Vec3) -> (i64, i64, i64) {
        (
            (p.x / self.cell).floor() as i64,
            (p.y / self.cell).floor() as i64,
            (p.z / self.cell).floor() as i64,
        )
    }

    fn insert(&mut self, p: Vec3) -> u32 {
        let k = self.key(p);
        for dx in -1..=1 {
            for dy in -1..=1 {
                for dz in -1..=1 {
                    if let Some(ids) = self.cells.get(&(k.0 + dx, k.1 + dy, k.2 + dz)) {
                        for &id in ids {
                            if self.points[id as usize].distance(p) <= self.tol {
                                return id;
                            }
                        }
                    }
                }
            }
        }
        let id = self.points.len() as u32;
        self.points.push(p);
        self.cells.entry(k).or_default().push(id);
        id
    }
}

/// Lawson flips on a triangulation of a polygon (index triples into
/// `pts`): every interior edge whose two triangles form a convex quad is
/// flipped while the opposite vertex lies inside the other's circumcircle,
/// until none does. Earcut leaves slivers made of three consecutive
/// vertices along a nearly straight boundary, whose planes are nowhere
/// near the surface and which a later boolean removes as spikes, tearing
/// the mesh; the Delaunay triangulation fans such vertices to a far one
/// instead.
fn delaunay_flips(tris: &mut [[usize; 3]], pts: &[[f64; 2]]) {
    let orient = |a: usize, b: usize, c: usize| -> f64 {
        let (p, q, r) = (pts[a], pts[b], pts[c]);
        (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    };
    // Counter-clockwise everywhere first.
    for t in tris.iter_mut() {
        if orient(t[0], t[1], t[2]) < 0.0 {
            t.swap(1, 2);
        }
    }
    let in_circle = |a: usize, b: usize, c: usize, d: usize| -> bool {
        let (pa, pb, pc, pd) = (pts[a], pts[b], pts[c], pts[d]);
        let (ax, ay) = (pa[0] - pd[0], pa[1] - pd[1]);
        let (bx, by) = (pb[0] - pd[0], pb[1] - pd[1]);
        let (cx, cy) = (pc[0] - pd[0], pc[1] - pd[1]);
        let det = (ax * ax + ay * ay) * (bx * cy - cx * by)
            - (bx * bx + by * by) * (ax * cy - cx * ay)
            + (cx * cx + cy * cy) * (ax * by - bx * ay);
        det > 0.0
    };
    for _ in 0..64 {
        let mut edges: HashMap<(usize, usize), Vec<usize>> = HashMap::default();
        for (ti, t) in tris.iter().enumerate() {
            for k in 0..3 {
                let (a, b) = (t[k], t[(k + 1) % 3]);
                edges.entry((a.min(b), a.max(b))).or_default().push(ti);
            }
        }
        let mut flipped = false;
        let mut done: Vec<bool> = vec![false; tris.len()];
        for (&(a, b), owners) in &edges {
            let [t1, t2] = owners[..] else {
                continue;
            };
            if done[t1] || done[t2] {
                continue;
            }
            let p = tris[t1]
                .iter()
                .copied()
                .find(|&v| v != a && v != b)
                .unwrap();
            let q = tris[t2]
                .iter()
                .copied()
                .find(|&v| v != a && v != b)
                .unwrap();
            // With p on the left of a -> b (so a, b, p and b, a, q wind
            // counter-clockwise), the new diagonal p-q must cross a-b: a
            // and b on opposite sides of it, q not on p's side of a-b
            // (one of them may lie on it, a sliver of no area).
            let (a, b) =
                if orient(a, b, p) > 0.0 || (orient(a, b, p) == 0.0 && orient(a, b, q) < 0.0) {
                    (a, b)
                } else {
                    (b, a)
                };
            let (op, oq) = (orient(a, b, p), orient(a, b, q));
            if oq > 0.0 || (op == 0.0 && oq == 0.0) {
                continue;
            }
            if orient(p, q, a) * orient(p, q, b) >= 0.0 {
                continue;
            }
            // A sliver (its apex within a billionth of its base) always
            // goes; otherwise the Delaunay test decides.
            let sliver = |a: usize, b: usize, p: usize| {
                let (pa, pb, pp) = (pts[a], pts[b], pts[p]);
                let base = ((pb[0] - pa[0]).powi(2) + (pb[1] - pa[1]).powi(2)).sqrt();
                let side = ((pp[0] - pa[0]).powi(2) + (pp[1] - pa[1]).powi(2)).sqrt();
                orient(a, b, p).abs() <= 1e-9 * base * side
            };
            if !sliver(a, b, p) && !sliver(a, b, q) && !in_circle(a, b, p, q) {
                continue;
            }
            tris[t1] = [a, q, p];
            tris[t2] = [q, b, p];
            done[t1] = true;
            done[t2] = true;
            flipped = true;
        }
        if !flipped {
            break;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn faces_split_by_a_cut_are_numbered_by_position() {
        use ok_sketch::{ProfileOptions, Sketch};
        let block = |x0: f64, x1: f64, y0: f64, y1: f64, z0: f64, z1: f64, id: u32| {
            let mut s = Sketch::new();
            s.add_rectangle(ok_math::Vec2::new(x0, y0), ok_math::Vec2::new(x1, y1));
            let p = s.profiles(&ProfileOptions::default()).remove(0);
            extrude(&p, &ok_math::Plane::XY, z0, z1, id).unwrap()
        };
        let body = block(0.0, 30.0, 0.0, 10.0, 0.0, 5.0, 1);
        assert!(body.face_parts().iter().all(|&p| p == 0));
        // A slot across the block at x = 10..12 splits the top and both long sides.
        let slot = block(10.0, 12.0, -1.0, 11.0, 2.0, 6.0, 2);
        let cut = boolean(&body, &slot, BoolOp::Difference).unwrap();
        let parts = cut.face_parts();
        let top: Vec<(u32, f64)> = cut
            .faces
            .iter()
            .enumerate()
            .filter(|(_, f)| {
                f.origin
                    == FaceOrigin {
                        feature: 1,
                        local: 1,
                    }
            })
            .map(|(i, f)| {
                let x = f.loops[0]
                    .iter()
                    .map(|&v| cut.vertices[v as usize].x)
                    .sum::<f64>()
                    / f.loops[0].len() as f64;
                (parts[i], x)
            })
            .collect();
        assert_eq!(top.len(), 2, "{top:?}");
        let left = top.iter().find(|(p, _)| *p == 0).unwrap();
        let right = top.iter().find(|(p, _)| *p == 1).unwrap();
        assert!(left.1 < 10.0 && right.1 > 12.0, "{top:?}");
    }

    #[test]
    fn a_face_bent_by_more_than_tolerance_is_split_into_planar_triangles() {
        // A unit box whose top far corner is raised by 5e-3: the top is
        // non-planar by well over the merge tolerance.
        let lift = 5e-3;
        let p = |x: f64, y: f64, z: f64| Vec3::new(x, y, z);
        let quad = |pts: [Vec3; 4], normal: Vec3, local: u32| {
            let x = (pts[1] - pts[0]).normalized().unwrap();
            Polygon {
                plane: ok_math::Plane {
                    origin: pts[0],
                    x_axis: x,
                    y_axis: normal.cross(x),
                    normal,
                },
                loops: vec![pts.to_vec()],
                surface: local as usize,
                origin: FaceOrigin { feature: 1, local },
            }
        };
        let (nx, ny, nz) = (p(1.0, 0.0, 0.0), p(0.0, 1.0, 0.0), p(0.0, 0.0, 1.0));
        let polys = vec![
            quad(
                [
                    p(0.0, 0.0, 0.0),
                    p(0.0, 1.0, 0.0),
                    p(1.0, 1.0, 0.0),
                    p(1.0, 0.0, 0.0),
                ],
                -nz,
                0,
            ),
            quad(
                [
                    p(0.0, 0.0, 1.0),
                    p(1.0, 0.0, 1.0),
                    p(1.0, 1.0, 1.0 + lift),
                    p(0.0, 1.0, 1.0),
                ],
                nz,
                1,
            ),
            quad(
                [
                    p(0.0, 0.0, 0.0),
                    p(1.0, 0.0, 0.0),
                    p(1.0, 0.0, 1.0),
                    p(0.0, 0.0, 1.0),
                ],
                -ny,
                2,
            ),
            quad(
                [
                    p(1.0, 0.0, 0.0),
                    p(1.0, 1.0, 0.0),
                    p(1.0, 1.0, 1.0 + lift),
                    p(1.0, 0.0, 1.0),
                ],
                nx,
                3,
            ),
            quad(
                [
                    p(1.0, 1.0, 0.0),
                    p(0.0, 1.0, 0.0),
                    p(0.0, 1.0, 1.0),
                    p(1.0, 1.0, 1.0 + lift),
                ],
                ny,
                4,
            ),
            quad(
                [
                    p(0.0, 1.0, 0.0),
                    p(0.0, 0.0, 0.0),
                    p(0.0, 0.0, 1.0),
                    p(0.0, 1.0, 1.0),
                ],
                -nx,
                5,
            ),
        ];
        let surfaces: Vec<Surface> = polys
            .iter()
            .map(|q| Surface::Plane {
                normal: q.plane.normal,
                offset: q.plane.normal.dot(q.plane.origin),
            })
            .collect();
        let s = Solid::from_polygons(polys, surfaces).unwrap();
        s.validate().unwrap();
        // The bent top became two triangles; the five flat quads stay (the
        // raised corner keeps the x = 1 and y = 1 sides planar).
        assert_eq!(s.faces.len(), 7);
        assert_eq!(s.faces.iter().filter(|f| f.origin.local == 1).count(), 2);
        let tol = merge_tolerance(3f64.sqrt());
        for f in &s.faces {
            for &v in &f.loops[0] {
                let d = f
                    .plane
                    .normal
                    .dot(s.vertices[v as usize] - f.plane.origin)
                    .abs();
                assert!(d <= tol, "face still bent by {d}");
            }
        }
        let v = s.volume();
        assert!(v > 1.0 && v < 1.0 + lift, "volume {v}");
    }
}

//! A worm as a solid, and the straight rack that runs in it.
//!
//! The worm is a screw with straight flanks in a section through its
//! axis (a ZA worm, what a lathe tool set on centre cuts): the tooth
//! outline of one pitch, a tip land, a flank, a root land and a flank,
//! is swept round the axis and along it by the lead. Every facet edge
//! lies on the outline or on a helix, so the flanks are the ruled
//! helicoids they should be, the tips and roots lie on cylinders, and
//! the two ends are cut square.
//!
//! The rack is a prism: the outline of the worm's spaces in the section
//! that faces it, thinner by the backlash, drawn out along the
//! direction the thread runs there. Its teeth are straight and lean by
//! the lead angle; a worm falls away from a straight tooth either side
//! of the line of centres, so the rack bears along a line, as a worm
//! and wheel made this way do.

use crate::{BrepError, FaceOrigin, Polygon, Solid, Surface};
use ok_math::{Plane, Vec3};
use std::f64::consts::PI;

/// Dedendum in modules (addendum is one module), as the spur gears have.
pub const DEDENDUM: f64 = 1.25;

/// What shapes a worm's thread, and so the rack that fits it.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct WormParams {
    /// Axial module: the pitch along the axis is `π × module`.
    pub module: f64,
    /// Threads; the lead is `starts` pitches.
    pub starts: u32,
    /// Pitch diameter.
    pub diameter: f64,
    /// Degrees, of the flanks in a section through the axis.
    pub pressure_angle: f64,
    /// Left-handed when set.
    pub left: bool,
    /// Degrees from the x axis to the middle of a thread at the origin.
    pub angle: f64,
}

/// The lengths a worm's numbers come to.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct WormDims {
    pub pitch: f64,
    pub lead: f64,
    pub pitch_radius: f64,
    pub tip_radius: f64,
    pub root_radius: f64,
    /// Degrees, at the pitch cylinder.
    pub lead_angle: f64,
    /// Half the tip land and half the thread at its root, along the axis.
    tip_half: f64,
    root_half: f64,
}

impl WormParams {
    /// The dimensions, or the rule the numbers break.
    pub fn dims(&self) -> Result<WormDims, BrepError> {
        let bad = |m: String| Err(BrepError::Degenerate(m));
        if !(self.module.is_finite() && self.module > ok_math::tol::LINEAR) {
            return bad("module must be positive".into());
        }
        if self.starts == 0 {
            return bad("a worm has at least one start".into());
        }
        if !(self.pressure_angle.is_finite()
            && self.pressure_angle >= 5.0
            && self.pressure_angle <= 30.0)
        {
            return bad(format!(
                "pressure angle {} is outside 5° to 30°: beyond it the thread has no root land left",
                self.pressure_angle
            ));
        }
        let pitch = PI * self.module;
        let lead = pitch * self.starts as f64;
        let pitch_radius = self.diameter / 2.0;
        let root_radius = pitch_radius - DEDENDUM * self.module;
        if !(self.diameter.is_finite() && root_radius >= self.module) {
            return bad(format!(
                "pitch diameter {} leaves a root under a module in radius: it wants {} at least",
                self.diameter,
                2.0 * (1.0 + DEDENDUM) * self.module
            ));
        }
        let tan = self.pressure_angle.to_radians().tan();
        Ok(WormDims {
            pitch,
            lead,
            pitch_radius,
            tip_radius: pitch_radius + self.module,
            root_radius,
            lead_angle: (lead / (2.0 * PI * pitch_radius)).atan().to_degrees(),
            tip_half: pitch / 4.0 - self.module * tan,
            root_half: pitch / 4.0 + DEDENDUM * self.module * tan,
        })
    }

    fn hand(&self) -> f64 {
        if self.left {
            -1.0
        } else {
            1.0
        }
    }
}

fn plane_of(v: &[Vec3]) -> Option<Plane> {
    let normal = (v[1] - v[0])
        .cross(v[2] - v[0])
        .normalized()
        .or_else(|| (v[1] - v[0]).cross(v[v.len() - 1] - v[0]).normalized())?;
    let x = (v[1] - v[0]).normalized()?;
    Some(Plane {
        origin: v[0],
        x_axis: x,
        y_axis: normal.cross(x),
        normal,
    })
}

/// Drops repeated points and returns the loop if it still has an area.
fn tidy(pts: Vec<Vec3>) -> Option<Vec<Vec3>> {
    let mut v: Vec<Vec3> = Vec::with_capacity(pts.len());
    for p in pts {
        if v.last().is_none_or(|q| (*q - p).length() > 1e-9) {
            v.push(p);
        }
    }
    if v.len() > 1 && (v[0] - v[v.len() - 1]).length() <= 1e-9 {
        v.pop();
    }
    (v.len() >= 3).then_some(v)
}

/// The worm of `params`, its axis from `origin` along `axis` (unit) for
/// `length`, angles measured from `x_axis` (unit, square to the axis)
/// counter-clockwise seen from the axis's far end, with a bore of
/// diameter `bore` (0 for none). `seg` is the facet angle in radians.
#[allow(clippy::too_many_arguments)]
pub fn worm(
    params: &WormParams,
    length: f64,
    bore: f64,
    origin: Vec3,
    axis: Vec3,
    x_axis: Vec3,
    seg: f64,
    feature: u32,
) -> Result<Solid, BrepError> {
    let d = params.dims()?;
    if !(length.is_finite() && length > ok_math::tol::LINEAR) {
        return Err(BrepError::Degenerate("length must be positive".into()));
    }
    if bore < 0.0 || !bore.is_finite() {
        return Err(BrepError::Degenerate("bore cannot be negative".into()));
    }
    if bore > 0.0 && bore / 2.0 + params.module > d.root_radius {
        return Err(BrepError::Degenerate(format!(
            "bore {bore} leaves less than a module under the thread (root diameter {:.2})",
            2.0 * d.root_radius
        )));
    }
    let y_axis = axis.cross(x_axis);
    let hand = params.hand();
    let around = ((2.0 * PI / seg).round() as i64).max(12);
    let phase = params.angle.to_radians();
    // The outline of one pitch along the axis, from the middle of a
    // thread: where its four corners are and how far out.
    let corner = |k: i64| -> (f64, f64) {
        let (turn, c) = (k.div_euclid(4), k.rem_euclid(4));
        let (u, r) = match c {
            0 => (-d.tip_half, d.tip_radius),
            1 => (d.tip_half, d.tip_radius),
            2 => (d.root_half, d.root_radius),
            _ => (d.pitch - d.root_half, d.root_radius),
        };
        (u + turn as f64 * d.pitch, r)
    };
    // Corner `k` of the outline, `j` facets round. A whole turn on is
    // the same point as a lead's worth of corners along.
    let per_lead = 4 * params.starts as i64;
    let point = |k: i64, j: i64| -> (Vec3, f64) {
        let (k, j) = (
            k + hand as i64 * per_lead * j.div_euclid(around),
            j.rem_euclid(around),
        );
        let (u, r) = corner(k);
        let a = 2.0 * PI * j as f64 / around as f64;
        let z = u + hand * d.lead * j as f64 / around as f64;
        let (s, c) = (a + phase).sin_cos();
        (origin + x_axis * (r * c) + y_axis * (r * s) + axis * z, z)
    };
    let mut surfaces = vec![
        Surface::Cylinder {
            origin,
            axis,
            radius: d.tip_radius,
        },
        Surface::Cylinder {
            origin,
            axis,
            radius: d.root_radius,
        },
    ];
    // A ruled surface to each flank of each thread.
    let flanks = surfaces.len();
    for _ in 0..2 * params.starts {
        surfaces.push(Surface::Ruled);
    }
    let surface_of = |k: i64| -> usize {
        // The strip from corner k to k + 1, followed round the helix: the
        // thread it belongs to is the same all the way.
        match k.rem_euclid(4) {
            0 => 0,
            2 => 1,
            c => {
                let thread = k.div_euclid(4).rem_euclid(params.starts as i64) as usize;
                flanks + 2 * thread + usize::from(c == 3)
            }
        }
    };
    // Cut a facet to the worm's length. A point where an edge crosses an
    // end is found from the edge's two ends in a fixed order, so the two
    // facets that share the edge get the same point to the last bit.
    let cut = |a: (Vec3, f64), b: (Vec3, f64), at: f64| -> (Vec3, f64) {
        let (a, b) = if a.1 <= b.1 { (a, b) } else { (b, a) };
        let t = (at - a.1) / (b.1 - a.1);
        let p = a.0 + (b.0 - a.0) * t;
        (p - axis * ((p - origin).dot(axis) - at), at)
    };
    let clip = |poly: Vec<(Vec3, f64)>, at: f64, keep_above: bool| -> Vec<(Vec3, f64)> {
        let inside = |p: &(Vec3, f64)| if keep_above { p.1 >= at } else { p.1 <= at };
        let mut out = Vec::with_capacity(poly.len() + 1);
        for i in 0..poly.len() {
            let (p, q) = (poly[i], poly[(i + 1) % poly.len()]);
            match (inside(&p), inside(&q)) {
                (true, true) => out.push(q),
                (true, false) => out.push(cut(p, q, at)),
                (false, true) => {
                    out.push(cut(p, q, at));
                    out.push(q);
                }
                (false, false) => {}
            }
        }
        out
    };
    let mut polys: Vec<Polygon> = Vec::new();
    let mut ends: [Vec<Vec3>; 2] = [Vec::new(), Vec::new()];
    // Corners far enough either way to cover the length at every facet
    // round: a lead beyond each end, and the pitch a corner sits in.
    let reach = (d.lead + d.pitch) / d.pitch;
    let k_lo = (4.0 * (-reach).floor()) as i64 - 4;
    let k_hi = (4.0 * (length / d.pitch + reach).ceil()) as i64 + 4;
    for k in k_lo..k_hi {
        let surface = surface_of(k);
        for j in 0..around {
            let (a, b, c, e) = (
                point(k, j),
                point(k + 1, j),
                point(k + 1, j + 1),
                point(k, j + 1),
            );
            let (lo, hi) = [a.1, b.1, c.1, e.1]
                .iter()
                .fold((f64::MAX, f64::MIN), |(l, h), &z| (l.min(z), h.max(z)));
            if hi <= 0.0 || lo >= length {
                continue;
            }
            // A tip or a root land between two facets round is flat: its
            // two long edges are parallel to the axis. A flank's are not,
            // so it is two triangles, split the same way on a
            // left-handed worm as on its mirror image.
            let pieces: Vec<Vec<(Vec3, f64)>> = if surface < flanks {
                vec![vec![a, e, c, b]]
            } else if params.left {
                vec![vec![a, e, b], vec![e, c, b]]
            } else {
                vec![vec![a, e, c], vec![a, c, b]]
            };
            for mut piece in pieces {
                if lo < 0.0 {
                    piece = clip(piece, 0.0, true);
                }
                if hi > length {
                    piece = clip(piece, length, false);
                }
                for (end, at) in [(0, 0.0), (1, length)] {
                    for i in 0..piece.len() {
                        let (p, q) = (piece[i], piece[(i + 1) % piece.len()]);
                        if p.1 == at && q.1 == at && (p.0 - q.0).length() > 1e-9 {
                            ends[end].push(p.0);
                            ends[end].push(q.0);
                        }
                    }
                }
                let Some(v) = tidy(piece.into_iter().map(|p| p.0).collect()) else {
                    continue;
                };
                let Some(plane) = plane_of(&v) else {
                    continue;
                };
                polys.push(Polygon {
                    plane,
                    loops: vec![v],
                    surface,
                    origin: FaceOrigin {
                        feature,
                        local: surface as u32,
                    },
                });
            }
        }
    }
    // The ends: what the cut left, in order round the axis (the outline
    // of a screw cut square is seen whole from its axis), with the bore.
    let bore_ring = |z: f64| -> Vec<Vec3> {
        (0..around)
            .map(|i| {
                let a = 2.0 * PI * i as f64 / around as f64;
                origin
                    + x_axis * (bore / 2.0 * a.cos())
                    + y_axis * (bore / 2.0 * a.sin())
                    + axis * z
            })
            .collect()
    };
    let mut local = surfaces.len() as u32;
    for (end, z) in [(0usize, 0.0), (1, length)] {
        let centre = origin + axis * z;
        let mut ring: Vec<(f64, Vec3)> = ends[end]
            .iter()
            .map(|&p| {
                let v = p - centre;
                (v.dot(y_axis).atan2(v.dot(x_axis)), p)
            })
            .collect();
        ring.sort_by(|a, b| a.0.total_cmp(&b.0));
        let mut outline: Vec<Vec3> = ring.into_iter().map(|(_, p)| p).collect();
        if end == 0 {
            outline.reverse();
        }
        let Some(outline) = tidy(outline) else {
            return Err(BrepError::Degenerate(
                "the worm's end has no outline".into(),
            ));
        };
        let normal = if end == 0 { -axis } else { axis };
        let x = (outline[1] - outline[0]).normalized().unwrap();
        let mut loops = vec![outline];
        if bore > 0.0 {
            let mut hole = bore_ring(z);
            if end == 1 {
                hole.reverse();
            }
            loops.push(hole);
        }
        surfaces.push(Surface::Plane {
            normal,
            offset: normal.dot(centre),
        });
        polys.push(Polygon {
            plane: Plane {
                origin: loops[0][0],
                x_axis: x,
                y_axis: normal.cross(x),
                normal,
            },
            loops,
            surface: surfaces.len() - 1,
            origin: FaceOrigin { feature, local },
        });
        local += 1;
    }
    if bore > 0.0 {
        surfaces.push(Surface::Cylinder {
            origin,
            axis,
            radius: bore / 2.0,
        });
        let (near, far) = (bore_ring(0.0), bore_ring(length));
        let n = near.len();
        for i in 0..n {
            let v = vec![near[i], far[i], far[(i + 1) % n], near[(i + 1) % n]];
            let plane = plane_of(&v).unwrap();
            polys.push(Polygon {
                plane,
                loops: vec![v],
                surface: surfaces.len() - 1,
                origin: FaceOrigin { feature, local },
            });
        }
    }
    Solid::from_polygons(polys, surfaces)
}

/// The rack that runs in the worm of `params` drawn from the same
/// `origin`, `axis` and `x_axis`: on the side `side` degrees round from
/// the x axis, from `start` along the axis for `length`, its teeth
/// `face` wide and thinner than the worm's spaces by `backlash`, with
/// `back` of material behind their roots. Its ends lean as its teeth do.
#[allow(clippy::too_many_arguments)]
pub fn worm_rack(
    params: &WormParams,
    start: f64,
    length: f64,
    face: f64,
    back: f64,
    backlash: f64,
    side: f64,
    origin: Vec3,
    axis: Vec3,
    x_axis: Vec3,
    feature: u32,
) -> Result<Solid, BrepError> {
    let d = params.dims()?;
    let positive = |v: f64, what: &str| -> Result<(), BrepError> {
        if v.is_finite() && v > ok_math::tol::LINEAR {
            Ok(())
        } else {
            Err(BrepError::Degenerate(format!("{what} must be positive")))
        }
    };
    positive(length, "the rack's length")?;
    positive(face, "the rack's face width")?;
    positive(back, "the rack's back")?;
    if !start.is_finite() {
        return Err(BrepError::Degenerate(
            "the rack's start must be a number".into(),
        ));
    }
    let tan = params.pressure_angle.to_radians().tan();
    // A tooth's half width at its tip, where it is narrowest.
    let tip_half = d.pitch / 4.0 - params.module * tan - backlash / 2.0;
    if !(backlash.is_finite() && backlash >= 0.0 && tip_half > 0.05 * params.module) {
        return Err(BrepError::Degenerate(format!(
            "backlash {backlash} leaves the rack's teeth no tip: {:.2} at most",
            2.0 * (d.pitch / 4.0 - params.module * tan - 0.05 * params.module)
        )));
    }
    if face > 2.0 * d.root_radius {
        return Err(BrepError::Degenerate(format!(
            "face width {face} is wider than the worm's root ({:.2}): a straight tooth has left the thread long before",
            2.0 * d.root_radius
        )));
    }
    let root_half = d.pitch / 4.0 + DEDENDUM * params.module * tan - backlash / 2.0;
    let y_axis = axis.cross(x_axis);
    let hand = params.hand();
    let (s, c) = side.to_radians().sin_cos();
    let out = x_axis * c + y_axis * s;
    let across = y_axis * c - x_axis * s;
    // How the thread runs where it faces the rack: along the axis by
    // this much for each unit across.
    let lean = hand * d.lead / (2.0 * PI * d.pitch_radius);
    // The middle of a thread on that side, so of a space of the rack.
    let space = hand * d.lead * (side - params.angle).to_radians() / (2.0 * PI);
    let (tip, root) = (
        d.pitch_radius - params.module,
        d.pitch_radius + DEDENDUM * params.module,
    );
    // The rack's surface from the axis at `z` along it: a tooth's tip
    // near the middle of a tooth, a root in a space, a flank between.
    let height = |z: f64| -> f64 {
        let u = (z - space).rem_euclid(d.pitch) - d.pitch / 2.0;
        let t = ((u.abs() - tip_half) / (root_half - tip_half)).clamp(0.0, 1.0);
        tip + (root - tip) * t
    };
    let (z0, z1) = (start, start + length);
    let mut outline: Vec<(f64, f64)> = vec![(z0, root + back), (z0, height(z0))];
    let first = ((z0 - space) / d.pitch).floor() as i64 - 1;
    let last = ((z1 - space) / d.pitch).ceil() as i64 + 1;
    for i in first..=last {
        let middle = space + (i as f64 + 0.5) * d.pitch;
        for (u, h) in [
            (-root_half, root),
            (-tip_half, tip),
            (tip_half, tip),
            (root_half, root),
        ] {
            let z = middle + u;
            if z > z0 + 1e-9 && z < z1 - 1e-9 {
                outline.push((z, h));
            }
        }
    }
    outline.push((z1, height(z1)));
    outline.push((z1, root + back));
    let at = |(z, h): (f64, f64), t: f64| origin + axis * (z + lean * t) + out * h + across * t;
    let (near, far) = (-face / 2.0, face / 2.0);
    let mut polys: Vec<Polygon> = Vec::new();
    let mut surfaces: Vec<Surface> = Vec::new();
    let mut push = |v: Vec<Vec3>| -> Result<(), BrepError> {
        let Some(v) = tidy(v) else {
            return Ok(());
        };
        let Some(plane) = plane_of(&v) else {
            return Ok(());
        };
        surfaces.push(Surface::Plane {
            normal: plane.normal,
            offset: plane.normal.dot(plane.origin),
        });
        polys.push(Polygon {
            plane,
            loops: vec![v],
            surface: surfaces.len() - 1,
            origin: FaceOrigin {
                feature,
                local: surfaces.len() as u32 - 1,
            },
        });
        Ok(())
    };
    // The outline runs back, teeth, back: counter-clockwise seen from
    // the far side, so that end as drawn and the near one reversed.
    let n = outline.len();
    push(outline.iter().map(|&p| at(p, far)).collect())?;
    push(outline.iter().rev().map(|&p| at(p, near)).collect())?;
    for i in 0..n {
        let (p, q) = (outline[i], outline[(i + 1) % n]);
        push(vec![at(p, near), at(q, near), at(q, far), at(p, far)])?;
    }
    Solid::from_polygons(polys, surfaces)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn params() -> WormParams {
        WormParams {
            module: 2.0,
            starts: 1,
            diameter: 16.0,
            pressure_angle: 20.0,
            left: false,
            angle: 0.0,
        }
    }

    fn a_worm(p: &WormParams, length: f64, bore: f64) -> Solid {
        worm(p, length, bore, Vec3::ZERO, Vec3::Z, Vec3::X, 0.1, 1).unwrap()
    }

    /// The area of a worm's cross-section: the mean of r² over a pitch,
    /// by π, the facets taking their chord's share off it.
    fn section(p: &WormParams, around: f64) -> f64 {
        let d = p.dims().unwrap();
        let (rt, rr) = (d.tip_radius, d.root_radius);
        let flank = d.root_half - d.tip_half;
        let mean = (2.0 * d.tip_half * rt * rt
            + (d.pitch - 2.0 * d.root_half) * rr * rr
            + 2.0 * flank * (rt * rt + rt * rr + rr * rr) / 3.0)
            / d.pitch;
        PI * mean * (2.0 * PI / around).sin() / (2.0 * PI / around)
    }

    #[test]
    fn the_worm_is_a_screw_of_the_right_size() {
        let p = params();
        let d = p.dims().unwrap();
        assert!((d.pitch - 2.0 * PI).abs() < 1e-12 && (d.lead - d.pitch).abs() < 1e-12);
        assert!((d.lead_angle - (d.lead / (PI * 16.0)).atan().to_degrees()).abs() < 1e-12);
        let w = a_worm(&p, 30.0, 0.0);
        let (lo, hi) = w.bounds().unwrap();
        assert!(
            lo.z.abs() < 1e-9 && (hi.z - 30.0).abs() < 1e-9,
            "{lo:?} {hi:?}"
        );
        assert!((hi.x - 10.0).abs() < 1e-6 && (lo.y + 10.0).abs() < 0.02);
        let around = (2.0 * PI / 0.1_f64).round();
        let want = 30.0 * section(&p, around);
        let v = w.volume();
        assert!((v - want).abs() < 0.002 * want, "volume {v}, want {want}");
        // Tip and root cylinders, two flanks, two ends.
        let count = |f: fn(&Surface) -> bool| w.surfaces.iter().filter(|s| f(s)).count();
        assert_eq!(count(|s| matches!(s, Surface::Ruled)), 2);
        assert_eq!(count(|s| matches!(s, Surface::Cylinder { .. })), 2);
        assert_eq!(count(|s| matches!(s, Surface::Plane { .. })), 2);
        // Bored, it loses the bore and gains a cylinder; two starts and a
        // length that is no whole number of anything still close.
        let bored = a_worm(&p, 30.0, 6.0);
        assert!((v - bored.volume() - 30.0 * section_of_bore(6.0, around)).abs() < 0.5);
        let two = WormParams {
            starts: 2,
            left: true,
            angle: 37.0,
            ..p
        };
        let w2 = a_worm(&two, 17.3, 0.0);
        let want2 = 17.3 * section(&two, around);
        assert!(
            (w2.volume() - want2).abs() < 0.005 * want2,
            "{}",
            w2.volume()
        );
        assert_eq!(
            w2.surfaces
                .iter()
                .filter(|s| matches!(s, Surface::Ruled))
                .count(),
            4
        );
    }

    fn section_of_bore(bore: f64, around: f64) -> f64 {
        around / 2.0 * (bore / 2.0).powi(2) * (2.0 * PI / around).sin()
    }

    fn shared(a: &Solid, b: &Solid) -> f64 {
        crate::boolean(a, b, crate::BoolOp::Intersection)
            .map(|s| s.volume().abs())
            .unwrap_or(f64::NAN)
    }

    #[test]
    fn the_rack_runs_in_the_worm_and_nowhere_else() {
        let p = params();
        let d = p.dims().unwrap();
        let rack = |start: f64, angle: f64, side: f64| {
            let q = WormParams { angle, ..p };
            worm_rack(
                &q,
                start,
                40.0,
                10.0,
                3.0,
                0.4,
                side,
                Vec3::ZERO,
                Vec3::Z,
                Vec3::X,
                2,
            )
            .unwrap()
        };
        let r = rack(-5.0, 0.0, 0.0);
        // Seven whole pitches less the spaces: a prism, so its volume is
        // its outline's area by the face width.
        let (lo, hi) = r.bounds().unwrap();
        assert!((lo.x - (d.pitch_radius - 2.0)).abs() < 1e-9, "{lo:?}");
        assert!((hi.x - (d.pitch_radius + 2.5 + 3.0)).abs() < 1e-9, "{hi:?}");
        assert!((hi.y - 5.0).abs() < 1e-9 && (lo.y + 5.0).abs() < 1e-9);
        // In step: the worm as drawn, and turned with the rack carried
        // a lead for each turn, on either side of the worm.
        for side in [0.0, 180.0, 70.0] {
            for turn in [0.0, 100.0, 215.0] {
                let w = a_worm(&WormParams { angle: turn, ..p }, 30.0, 0.0);
                // A right-handed worm turned this way carries its rack
                // back along the axis, a lead a turn; the rack's teeth
                // are where the worm's angle puts them, so this is the
                // same rack moved.
                let carried = -d.lead * turn / 360.0;
                let moved = rack(-5.0 + carried, turn, side);
                let v = shared(&w, &moved);
                assert!(v < 1e-6, "side {side} turn {turn}: shares {v}");
            }
        }
        // The worm turned and the rack left behind, or the rack pushed
        // and the worm still: they collide.
        let w = a_worm(&WormParams { angle: 90.0, ..p }, 30.0, 0.0);
        let v = shared(&w, &r);
        assert!(v > 100.0, "turned alone shares only {v}");
        let w = a_worm(&p, 30.0, 0.0);
        let pushed = worm_rack(
            &WormParams {
                angle: -360.0 * 1.5 / d.lead,
                ..p
            },
            -5.0,
            40.0,
            10.0,
            3.0,
            0.4,
            0.0,
            Vec3::ZERO,
            Vec3::Z,
            Vec3::X,
            2,
        )
        .unwrap();
        let v = shared(&w, &pushed);
        assert!(v > 100.0, "pushed alone shares only {v}");
        // A left-handed pair meshes too, leaning the other way.
        let left = WormParams { left: true, ..p };
        let wl = a_worm(&left, 30.0, 0.0);
        let rl = worm_rack(
            &left,
            -5.0,
            40.0,
            10.0,
            3.0,
            0.4,
            0.0,
            Vec3::ZERO,
            Vec3::Z,
            Vec3::X,
            2,
        )
        .unwrap();
        assert!(shared(&wl, &rl) < 1e-6);
        assert!(
            shared(&wl, &r) > 1.0,
            "a right-handed rack fits a left-handed worm"
        );
    }

    #[test]
    fn the_rules() {
        let p = params();
        let err = |r: Result<Solid, BrepError>| r.unwrap_err().to_string();
        let thin = WormParams { diameter: 8.0, ..p };
        assert!(
            err(worm(&thin, 10.0, 0.0, Vec3::ZERO, Vec3::Z, Vec3::X, 0.2, 1))
                .contains("root under a module")
        );
        let steep = WormParams {
            pressure_angle: 35.0,
            ..p
        };
        assert!(err(worm(
            &steep,
            10.0,
            0.0,
            Vec3::ZERO,
            Vec3::Z,
            Vec3::X,
            0.2,
            1
        ))
        .contains("pressure angle"));
        assert!(
            err(worm(&p, 10.0, 9.0, Vec3::ZERO, Vec3::Z, Vec3::X, 0.2, 1))
                .contains("less than a module")
        );
        assert!(err(worm_rack(
            &p,
            0.0,
            20.0,
            10.0,
            3.0,
            2.0,
            0.0,
            Vec3::ZERO,
            Vec3::Z,
            Vec3::X,
            1
        ))
        .contains("no tip"));
        assert!(err(worm_rack(
            &p,
            0.0,
            20.0,
            14.0,
            3.0,
            0.2,
            0.0,
            Vec3::ZERO,
            Vec3::Z,
            Vec3::X,
            1
        ))
        .contains("wider than the worm's root"));
    }
}

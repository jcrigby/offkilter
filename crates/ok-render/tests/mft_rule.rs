//! The snap-together MFT layout rule (examples/mft-rule): one segment
//! regenerates as a single closed prism of its outline, its marking
//! holes on the centreline one pitch apart and half a pitch from the
//! socket's face and from the shoulders, a smaller gauge hole beside
//! each; two segments one step apart
//! put four holes of each kind in line at one pitch, meet at the shoulders, and
//! share only the two slivers where the barbs, drawn straight, overlap
//! the catches by the preload; and the STL lies flat on the bed.

use ok_brep::{BoolOp, Solid, Surface};
use ok_math::{Plane, Vec2, Vec3};
use ok_model::{Document, TabId};
use ok_sketch::{Loop, Profile};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/mft-rule")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/mft_rule.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    serde_json::from_str(&std::fs::read_to_string(dir().join("out/mft_rule.json")).unwrap())
        .unwrap()
}

fn tab_named(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn slab(lo: Vec3, hi: Vec3) -> Solid {
    let p = Profile {
        outer: Loop::polygon(vec![
            Vec2::new(lo.x, lo.y),
            Vec2::new(hi.x, lo.y),
            Vec2::new(hi.x, hi.y),
            Vec2::new(lo.x, hi.y),
        ]),
        holes: Vec::new(),
    };
    ok_brep::extrude(&p, &Plane::XY, lo.z, hi.z, 1).unwrap()
}

fn common(a: &Solid, b: &Solid) -> f64 {
    ok_brep::boolean(a, b, BoolOp::Intersection)
        .map(|s| s.volume().abs())
        .unwrap_or(0.0)
}

/// Where the vertical cylinders of radius `r` stand, as (x, y), sorted
/// along x.
fn bores(s: &Solid, r: f64) -> Vec<(f64, f64)> {
    let mut at: Vec<(f64, f64)> = s
        .surfaces
        .iter()
        .filter_map(|sf| match sf {
            Surface::Cylinder {
                origin,
                axis,
                radius,
            } if (radius - r).abs() < 1e-6 && axis.normalized().unwrap().z.abs() > 0.999 => {
                Some((origin.x, origin.y))
            }
            _ => None,
        })
        .collect();
    at.sort_by(|a, b| a.partial_cmp(b).unwrap());
    at.dedup_by(|a, b| (a.0 - b.0).abs() < 1e-6 && (a.1 - b.1).abs() < 1e-6);
    at
}

#[test]
fn a_segment_is_one_prism_with_its_holes_half_a_pitch_from_both_joint_faces() {
    let (mut doc, n) = (load(), numbers());
    let f = |k: &str| n[k].as_f64().unwrap();
    let r = doc
        .regenerate_studio(tab_named(&doc, "segment"), None)
        .unwrap();
    assert!(
        r.statuses.iter().all(|s| s.error.is_none()),
        "{:?}",
        r.statuses
    );
    assert_eq!(r.bodies.len(), 1, "one piece to print");
    let seg = &r.bodies[0].solid;
    seg.validate().unwrap();
    let (pitch, w, t) = (f("pitch"), f("w"), f("t"));
    let (x0, x1) = (f("x0"), f("x1"));
    let (lo, hi) = seg.bounds().unwrap();
    println!(
        "segment: x {:.3}..{:.3}, y {:.1}..{:.1}, z {:.1}..{:.1}",
        lo.x, hi.x, lo.y, hi.y, lo.z, hi.z
    );
    assert!((lo.x - x0).abs() < 1e-6 && (hi.x - (x1 + f("prong_l"))).abs() < 1e-6);
    assert!((lo.y + w / 2.0).abs() < 1e-6 && (hi.y - w / 2.0).abs() < 1e-6);
    assert!(lo.z.abs() < 1e-6 && (hi.z - t).abs() < 1e-6);
    assert!(hi.x - lo.x < 250.0, "fits a 256 mm bed along x");
    // The holes: on the centreline, a pitch apart, the first half a
    // pitch from the socket's face and the last half a pitch (less the
    // trim) from the shoulders.
    let holes = bores(seg, f("hole") / 2.0);
    println!("holes at {holes:?}");
    assert_eq!(holes.len(), n["holes"].as_u64().unwrap() as usize);
    for (i, (x, y)) in holes.iter().enumerate() {
        assert!((x - i as f64 * pitch).abs() < 1e-6 && y.abs() < 1e-6);
    }
    assert!((holes[0].0 - x0 - pitch / 2.0).abs() < 1e-6);
    // A smaller gauge hole beside each, the same step along the rule.
    let gauges = bores(seg, f("gauge") / 2.0);
    println!("gauge holes at {gauges:?}");
    assert_eq!(gauges.len(), holes.len());
    assert!(f("gauge") < f("hole"));
    for (g, h) in gauges.iter().zip(&holes) {
        assert!((g.0 - h.0 - f("gauge_x")).abs() < 1e-6 && g.1.abs() < 1e-6);
    }
    assert!((x1 + f("trim") - holes.last().unwrap().0 - pitch / 2.0).abs() < 1e-6);
    // The outline's area times the thickness, less the holes and
    // their countersinks: a prism, nothing overhanging.
    let v = seg.volume();
    let prism = f("area") * t;
    println!("volume {v:.1} mm3, the outline's prism {prism:.1}");
    assert!(v < prism && v > prism - 60.0, "{v} against {prism}");
    assert!(seg.surfaces.iter().all(|sf| match sf {
        Surface::Plane { normal, .. } => normal.z.abs() < 1e-6 || normal.z.abs() > 0.999,
        _ => true,
    }));
    // The shoulders: the bar is whole across its width just behind
    // x1, and only the two prongs stand past it.
    let z = (0.0, t);
    let behind = common(
        seg,
        &slab(
            Vec3::new(x1 - 1.0, -w, z.0 - 1.0),
            Vec3::new(x1, w, z.1 + 1.0),
        ),
    );
    let past = f("relief");
    let prongs = common(
        seg,
        &slab(
            Vec3::new(x1 + past, -w, z.0 - 1.0),
            Vec3::new(x1 + past + 1.0, w, z.1 + 1.0),
        ),
    );
    println!("behind the shoulders {behind:.2} mm3, past them {prongs:.2}");
    assert!((behind - w * t).abs() < 1e-6);
    assert!((prongs - 2.0 * f("prong_h") * t).abs() < 1e-6);
    // The socket: the mouth takes the prongs' roots with the fit each
    // side, and is deep enough for the tips.
    let mouth = common(
        seg,
        &slab(
            Vec3::new(x0 + past + 1.0, -w, z.0 - 1.0),
            Vec3::new(x0 + past + 2.0, w, z.1 + 1.0),
        ),
    );
    assert!((mouth - (w - 2.0 * f("mouth")) * t).abs() < 1e-6, "{mouth}");
    assert!((f("mouth") - f("prong_y") - f("fit")).abs() < 1e-9);
    assert!(f("depth") > f("prong_l") && f("chamber") > f("prong_y") + f("barb"));
    assert!(
        f("chamber") < w / 2.0 - 3.0,
        "3 mm of wall beside the socket"
    );
}

#[test]
fn two_segments_snapped_put_four_holes_at_one_pitch_and_share_only_the_preload() {
    let (mut doc, n) = (load(), numbers());
    let f = |k: &str| n[k].as_f64().unwrap();
    let r = doc.regenerate_assembly(tab_named(&doc, "snapped")).unwrap();
    assert!(r.instance_errors.is_empty() && r.mate_errors.is_empty());
    assert_eq!(r.bodies.len(), 2);
    let (a, b) = (&r.bodies[0].solid, &r.bodies[1].solid);
    let (pitch, t) = (f("pitch"), f("t"));
    let mut holes = bores(a, f("hole") / 2.0);
    holes.extend(bores(b, f("hole") / 2.0));
    println!("holes at {holes:?}");
    assert_eq!(holes.len(), 4);
    for (i, (x, y)) in holes.iter().enumerate() {
        assert!((x - i as f64 * pitch).abs() < 1e-6 && y.abs() < 1e-6);
    }
    // The gauge holes carry the same pitch across the joint.
    let mut gauges = bores(a, f("gauge") / 2.0);
    gauges.extend(bores(b, f("gauge") / 2.0));
    assert_eq!(gauges.len(), 4);
    for (i, (x, y)) in gauges.iter().enumerate() {
        assert!((x - f("gauge_x") - i as f64 * pitch).abs() < 1e-6 && y.abs() < 1e-6);
    }
    // The second segment's socket face is on the first one's
    // shoulders: with no trim, half a pitch past its last hole.
    let (blo, _) = b.bounds().unwrap();
    assert!((blo.x - (f("x1") + f("trim"))).abs() < 1e-6);
    assert!((blo.x - f("segment") - f("x0")).abs() < 1e-6);
    // What the two share: a sliver at each barb, the preload wide
    // along the barb's back face, where the mouth's wall stands.
    let shared = common(a, b);
    let sliver =
        f("seated") * f("hold").to_radians().tan() * (f("prong_y") + f("barb") - f("mouth")) * t;
    println!("shared {shared:.3} mm3, two slivers {:.3}", 2.0 * sliver);
    assert!((shared - 2.0 * sliver).abs() < 0.02 * sliver, "{shared}");
    // The snap as a cantilever, from the script: the prong survives
    // going in, and is still pushing when home.
    let snap = &n["snap"];
    let strain = snap["strain_entering"].as_f64().unwrap();
    let preload = snap["preload_n_per_prong"].as_f64().unwrap();
    println!(
        "strain entering {:.2} %, preload {preload:.2} N a prong",
        strain * 100.0
    );
    assert!(strain < 0.02 && preload > 0.5);
}

#[test]
fn the_stl_lies_flat_on_the_bed() {
    let n = numbers();
    let bytes = std::fs::read(dir().join("out/segment.stl")).unwrap();
    let tris = u32::from_le_bytes(bytes[80..84].try_into().unwrap()) as usize;
    assert_eq!(bytes.len(), 84 + 50 * tris);
    let (mut zlo, mut zhi) = (f64::INFINITY, f64::NEG_INFINITY);
    for tri in 0..tris {
        let rec = &bytes[84 + 50 * tri..84 + 50 * tri + 48];
        for v in 0..3 {
            let at = 12 + 12 * v + 8;
            let z = f32::from_le_bytes(rec[at..at + 4].try_into().unwrap()) as f64;
            zlo = zlo.min(z);
            zhi = zhi.max(z);
        }
    }
    println!("stl: {tris} triangles, z {zlo:.3}..{zhi:.3}");
    assert!(zlo.abs() < 1e-3 && (zhi - n["t"].as_f64().unwrap()).abs() < 1e-3);
}

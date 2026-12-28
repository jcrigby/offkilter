//! The MFT template bushings (examples/mft-bushings): each regenerates
//! as one closed body, 1 in across where it sits in the template's
//! hole; the router bushing a plain ring with a bore just over 20 mm
//! and no flange for a router's base to catch on; the drill bushing
//! flanged, with a bore just over 1/2 in on its axis; both the same
//! depth into the template; and the print stands them apart on the
//! bed.

use ok_brep::{BoolOp, Solid, Surface};
use ok_model::{Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/mft-bushings")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/mft_bushings.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    serde_json::from_str(&std::fs::read_to_string(dir().join("out/mft_bushings.json")).unwrap())
        .unwrap()
}

fn tab_named(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn one_body(doc: &mut Document, tab: &str) -> Solid {
    let r = doc.regenerate_studio(tab_named(doc, tab), None).unwrap();
    assert!(
        r.statuses.iter().all(|s| s.error.is_none()),
        "{:?}",
        r.statuses
    );
    assert_eq!(r.bodies.len(), 1, "one body in {tab}");
    let body = r.bodies[0].solid.clone();
    body.validate().unwrap();
    body
}

/// Whether the solid has a vertical cylinder of diameter `d` on the
/// axis through (x, 0).
fn has_bore(s: &Solid, d: f64, x: f64) -> bool {
    s.surfaces.iter().any(|sf| match sf {
        Surface::Cylinder {
            origin,
            axis,
            radius,
        } => {
            (radius - d / 2.0).abs() < 1e-6
                && axis.normalized().unwrap().z.abs() > 0.999
                && (origin.x - x).abs() < 1e-6
                && origin.y.abs() < 1e-6
        }
        _ => false,
    })
}

fn ring(outer: f64, inner: f64, h: f64) -> f64 {
    std::f64::consts::PI * (outer * outer - inner * inner) / 4.0 * h
}

#[test]
fn the_router_bushing_is_a_plain_ring_from_one_inch_to_just_over_twenty() {
    let (mut doc, n) = (load(), numbers());
    let f = |k: &str| n[k].as_f64().unwrap();
    let b = one_body(&mut doc, "router bushing");
    let (lo, hi) = b.bounds().unwrap();
    assert!((f("od") - 25.4).abs() < 1e-9);
    assert!((hi.x - lo.x - f("od")).abs() < 1e-3 && (hi.y - lo.y - f("od")).abs() < 1e-3);
    assert!(lo.z.abs() < 1e-6 && (hi.z - f("h")).abs() < 1e-6);
    assert!(has_bore(&b, f("od"), 0.0) && has_bore(&b, f("dog"), 0.0));
    assert!(f("dog") >= 20.0 && f("dog") <= 20.3);
    // No flange: nothing wider than the template's hole, so the whole
    // of it is the ring, and the router's base passes over.
    let (v, want) = (b.volume(), ring(f("od"), f("dog"), f("h")));
    println!(
        "router bushing: {v:.1} mm3, a ring {want:.1}; wall {:.2}",
        f("dog_wall")
    );
    assert!((v - want).abs() < 0.005 * want);
    assert!(f("dog_wall") > 2.0, "wall enough to print");
    assert!(f("h") < 12.7, "under 1/2 in MDF");
}

#[test]
fn the_drill_bushing_is_flanged_with_a_half_inch_bore_on_its_axis() {
    let (mut doc, n) = (load(), numbers());
    let f = |k: &str| n[k].as_f64().unwrap();
    let b = one_body(&mut doc, "drill bushing");
    let (lo, hi) = b.bounds().unwrap();
    assert!((hi.x - lo.x - f("flange")).abs() < 1e-3);
    assert!(lo.z.abs() < 1e-6 && (hi.z - f("drill_h")).abs() < 1e-6);
    assert!((f("drill_h") - f("flange_t") - f("h")).abs() < 1e-9);
    for d in ["flange", "od", "guide"] {
        assert!(has_bore(&b, f(d), 0.0), "{d} on the axis");
    }
    let slip = f("guide") - f("guide_nominal");
    println!("guide bore {:.2}: {slip:.2} over 1/2 in", f("guide"));
    assert!((f("guide_nominal") - 12.7).abs() < 1e-9 && (0.0..0.3).contains(&slip));
    assert!(
        f("flange") > f("od") + 4.0,
        "the flange cannot drop through"
    );
    let want = ring(f("flange"), f("guide"), f("flange_t")) + ring(f("od"), f("guide"), f("h"));
    let v = b.volume();
    println!("drill bushing: {v:.1} mm3, by its rings {want:.1}");
    assert!((v - want).abs() < 0.005 * want);
}

#[test]
fn the_print_stands_one_of_each_apart_on_the_bed() {
    let (mut doc, n) = (load(), numbers());
    let f = |k: &str| n[k].as_f64().unwrap();
    let r = doc.regenerate_assembly(tab_named(&doc, "print")).unwrap();
    assert!(r.instance_errors.is_empty() && r.mate_errors.is_empty());
    assert_eq!(r.bodies.len(), 2);
    let (a, b) = (&r.bodies[0].solid, &r.bodies[1].solid);
    assert!(has_bore(a, f("dog"), 0.0) && has_bore(b, f("guide"), f("drill_x")));
    let common = ok_brep::boolean(a, b, BoolOp::Intersection)
        .map(|s| s.volume().abs())
        .unwrap_or(0.0);
    assert!(common < 1e-6);
    let gap = b.bounds().unwrap().0.x - a.bounds().unwrap().1.x;
    println!("{gap:.1} mm between them");
    assert!(gap > 5.0);
    // The STL: both on the bed, the drill bushing flange down.
    let bytes = std::fs::read(dir().join("out/bushings.stl")).unwrap();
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
    assert!(zlo.abs() < 1e-3 && (zhi - f("drill_h")).abs() < 1e-3);
}

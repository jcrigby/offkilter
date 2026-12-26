//! The MFT routing template and its pin plugs (examples/mft-template):
//! the template regenerates as one flat plate with vertical bores on
//! four lines each way, three at 96 mm and one 64 from the middle
//! line for the top's outer rows, and four windows between them,
//! small enough for the bed; a plug is a flanged body that fits a template bore with a
//! little clearance, as tall as the plate is thick below its flange,
//! with a bore for a 3/8 in pin on its axis; and the print puts four
//! plugs in the windows, touching nothing, everything on the bed.

use ok_brep::{BoolOp, Solid, Surface};
use ok_model::{Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/mft-template")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/mft_template.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    serde_json::from_str(&std::fs::read_to_string(dir().join("out/mft_template.json")).unwrap())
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

/// Where the vertical cylinders of diameter `d` stand, as (x, y),
/// sorted by y then x.
fn bores(s: &Solid, d: f64) -> Vec<(f64, f64)> {
    let mut at: Vec<(f64, f64)> = s
        .surfaces
        .iter()
        .filter_map(|sf| match sf {
            Surface::Cylinder {
                origin,
                axis,
                radius,
            } if (radius - d / 2.0).abs() < 1e-6 && axis.normalized().unwrap().z.abs() > 0.999 => {
                Some((origin.x, origin.y))
            }
            _ => None,
        })
        .collect();
    at.sort_by(|a, b| (a.1, a.0).partial_cmp(&(b.1, b.0)).unwrap());
    at.dedup_by(|a, b| (a.0 - b.0).abs() < 1e-6 && (a.1 - b.1).abs() < 1e-6);
    at
}

#[test]
fn the_template_is_a_flat_plate_with_bores_at_both_spacings() {
    let (mut doc, n) = (load(), numbers());
    let f = |k: &str| n[k].as_f64().unwrap();
    let plate = one_body(&mut doc, "template");
    let (pitch, side, t, margin) = (f("pitch"), f("side"), f("t"), f("margin"));
    let (lo, hi) = plate.bounds().unwrap();
    println!(
        "plate: {:.1} x {:.1} x {:.1}",
        hi.x - lo.x,
        hi.y - lo.y,
        hi.z - lo.z
    );
    assert!((hi.x - lo.x - side).abs() < 1e-6 && (hi.y - lo.y - side).abs() < 1e-6);
    assert!((lo.x + margin).abs() < 1e-6 && (lo.y + margin).abs() < 1e-6);
    assert!(lo.z.abs() < 1e-6 && (hi.z - t).abs() < 1e-6);
    assert!(
        side <= 236.0,
        "inside a 256 mm bed less the corner the printer keeps"
    );
    // The lines: three a pitch apart, and one more that is the edge
    // step from the middle line, so with dogs on the middle and far
    // lines it stands over the top's outer row.
    let lines: Vec<f64> = n["lines"]
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_f64().unwrap())
        .collect();
    println!("lines at {lines:?}");
    assert_eq!(lines, vec![0.0, 32.0, 96.0, 192.0]);
    let step = f("edge_step");
    assert!(
        (lines[2] - lines[1] - step).abs() < 1e-9 && (lines[3] - lines[2] - pitch).abs() < 1e-9
    );
    assert!((lines[2] - lines[0] - pitch).abs() < 1e-9);
    // A bore on every crossing, a touch over 20 for what a printed
    // hole loses.
    let holes = bores(&plate, f("bore"));
    assert_eq!(holes.len(), lines.len() * lines.len());
    for (k, (x, y)) in holes.iter().enumerate() {
        let (i, j) = (k % lines.len(), k / lines.len());
        assert!((x - lines[i]).abs() < 1e-6 && (y - lines[j]).abs() < 1e-6);
    }
    assert!(f("bore") >= 20.0 && f("bore") <= 20.3);
    // Four windows, each where the JSON has it, with plate left
    // between a window and the bores round it.
    let circle = |d: f64| std::f64::consts::PI * d * d / 4.0;
    let mut cut = holes.len() as f64 * circle(f("bore"));
    let windows = n["windows"].as_array().unwrap();
    assert_eq!(windows.len(), 4);
    for w in windows {
        let (x, y, d) = (
            w[0].as_f64().unwrap(),
            w[1].as_f64().unwrap(),
            w[2].as_f64().unwrap(),
        );
        assert_eq!(
            bores(&plate, d)
                .iter()
                .filter(|c| (c.0 - x).abs() < 1e-6 && (c.1 - y).abs() < 1e-6)
                .count(),
            1
        );
        cut += circle(d);
    }
    println!("least web between a bore and a window: {:.1}", f("web"));
    assert!(f("web") > 12.0);
    // The plate's volume: its outline less the bores and windows,
    // straight through.
    let want = (f("area") - cut) * t;
    let v = plate.volume();
    println!("volume {v:.0} mm3, by the outline {want:.0}");
    assert!((v - want).abs() < 0.002 * want);
    assert!(plate.surfaces.iter().all(|sf| match sf {
        Surface::Plane { normal, .. } => normal.z.abs() < 1e-6 || normal.z.abs() > 0.999,
        Surface::Cylinder { axis, .. } => axis.normalized().unwrap().z.abs() > 0.999,
        _ => false,
    }));
}

#[test]
fn a_plug_fits_a_bore_and_carries_a_three_eighths_pin_on_its_axis() {
    let (mut doc, n) = (load(), numbers());
    let f = |k: &str| n[k].as_f64().unwrap();
    let plug = one_body(&mut doc, "plug");
    let (lo, hi) = plug.bounds().unwrap();
    assert!((hi.x - lo.x - f("flange")).abs() < 1e-3 && lo.z.abs() < 1e-6);
    assert!((hi.z - f("plug_h")).abs() < 1e-6);
    // Below the flange the body is as long as the plate is thick, so
    // it ends flush with the template's underside.
    assert!((f("plug_h") - f("flange_t") - f("t")).abs() < 1e-9);
    for d in ["plug", "pin", "flange"] {
        assert_eq!(bores(&plug, f(d)), vec![(0.0, 0.0)], "{d} on the axis");
    }
    let (slip, pin) = (f("bore") - f("plug"), f("pin") - f("pin_nominal"));
    println!("plug in a bore: {slip:.2} on the diameter; pin in the plug: {pin:.3}");
    assert!(slip > 0.05 && slip < 0.4);
    assert!((f("pin_nominal") - 9.525).abs() < 1e-9 && pin > 0.05 && pin < 0.4);
    assert!(
        f("flange") > f("bore") + 4.0,
        "the flange cannot drop through"
    );
}

#[test]
fn the_print_holds_the_template_and_four_plugs_apart_on_the_bed() {
    let (mut doc, n) = (load(), numbers());
    let f = |k: &str| n[k].as_f64().unwrap();
    let r = doc.regenerate_assembly(tab_named(&doc, "print")).unwrap();
    assert!(r.instance_errors.is_empty() && r.mate_errors.is_empty());
    let plugs = n["plugs"].as_u64().unwrap() as usize;
    assert_eq!(r.bodies.len(), 1 + plugs);
    let plate = &r.bodies[0].solid;
    for b in &r.bodies[1..] {
        let (lo, hi) = b.solid.bounds().unwrap();
        assert!(lo.z.abs() < 1e-6, "{} on the bed", b.name);
        let c = ((lo.x + hi.x) / 2.0, (lo.y + hi.y) / 2.0);
        assert!(
            n["windows"].as_array().unwrap().iter().any(|w| {
                (w[0].as_f64().unwrap() - c.0).abs() < 1e-3
                    && (w[1].as_f64().unwrap() - c.1).abs() < 1e-3
            }),
            "{} in a window",
            b.name
        );
        let common = ok_brep::boolean(plate, &b.solid, BoolOp::Intersection)
            .map(|s| s.volume().abs())
            .unwrap_or(0.0);
        assert!(common < 1e-6, "{} touches the template", b.name);
    }
    let gap = n["windows"]
        .as_array()
        .unwrap()
        .iter()
        .map(|w| (w[2].as_f64().unwrap() - f("flange")) / 2.0)
        .fold(f64::INFINITY, f64::min);
    println!("{gap:.0} mm at least between a plug and its window");
    assert!(gap > 5.0);
    // The STL: everything from the bed up to the plugs' tops.
    let bytes = std::fs::read(dir().join("out/plate.stl")).unwrap();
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
    assert!(zlo.abs() < 1e-3 && (zhi - f("plug_h")).abs() < 1e-3);
}

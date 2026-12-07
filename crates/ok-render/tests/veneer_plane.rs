//! The veneer plane (examples/veneer-plane): a pull saw blade flat on
//! two shims on a board, the stock slid along its teeth by hand. The
//! stock at the middle and both ends of its stroke, clear of everything
//! with the free teeth passing it; the gap under the blade, which a
//! sheet of veneer slides through from end to end; the veneer the kerf
//! leaves; and the pull the plate needs to lie flat.
//! Every number prints (`--nocapture`).

use ok_brep::{BoolOp, Solid};
use ok_math::{Plane, Vec2};
use ok_model::{AssemblyResult, Document, TabId};
use ok_sketch::{Loop, Profile};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/veneer-plane")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/veneer_plane.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    serde_json::from_str(&std::fs::read_to_string(dir().join("out/veneer_plane.json")).unwrap())
        .unwrap()
}

fn assembly(doc: &mut Document, name: &str) -> AssemblyResult {
    let tab: TabId = doc
        .tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id;
    doc.regenerate_assembly(tab).unwrap()
}

fn solid<'a>(r: &'a AssemblyResult, name: &str) -> &'a Solid {
    &r.bodies
        .iter()
        .find(|b| b.name == name)
        .unwrap_or_else(|| panic!("no body {name}"))
        .solid
}

fn bounds(r: &AssemblyResult, name: &str) -> ([f64; 3], [f64; 3]) {
    let (lo, hi) = solid(r, name).bounds().unwrap();
    ([lo.x, lo.y, lo.z], [hi.x, hi.y, hi.z])
}

/// A box from `lo` to `hi`, extruded up the z axis.
fn slab(lo: [f64; 3], hi: [f64; 3]) -> Solid {
    let p = Profile {
        outer: Loop::polygon(vec![
            Vec2::new(lo[0], lo[1]),
            Vec2::new(hi[0], lo[1]),
            Vec2::new(hi[0], hi[1]),
            Vec2::new(lo[0], hi[1]),
        ]),
        holes: Vec::new(),
    };
    ok_brep::extrude(&p, &Plane::XY, lo[2], hi[2], 1).unwrap()
}

fn overlap(a: &Solid, b: &Solid) -> f64 {
    ok_brep::boolean(a, b, BoolOp::Intersection)
        .map(|x| x.volume())
        .unwrap_or(f64::NAN)
}

/// Pairs of bodies that overlap by more than a sliver, with the volume.
/// The stock and its carrier move together and are skipped.
fn hits(r: &AssemblyResult) -> Vec<(String, String, f64)> {
    let mut out = Vec::new();
    for i in 0..r.bodies.len() {
        for j in i + 1..r.bodies.len() {
            let (a, b) = (&r.bodies[i], &r.bodies[j]);
            if (a.name == "stock" && b.name == "carrier")
                || (a.name == "carrier" && b.name == "stock")
            {
                continue;
            }
            let (alo, ahi) = a.solid.bounds().unwrap();
            let (blo, bhi) = b.solid.bounds().unwrap();
            if alo.x > bhi.x
                || blo.x > ahi.x
                || alo.y > bhi.y
                || blo.y > ahi.y
                || alo.z > bhi.z
                || blo.z > ahi.z
            {
                continue;
            }
            let v = overlap(&a.solid, &b.solid);
            if v.is_nan() || v > 1e-3 {
                out.push((a.name.clone(), b.name.clone(), v));
            }
        }
    }
    out
}

#[test]
fn the_stock_strokes_clear_of_the_holders_with_the_teeth_passing_it() {
    let n = numbers();
    let f = |k: &str| n[k].as_f64().unwrap();
    let (stroke, reach, width) = (f("stroke"), f("reach"), n["stock"][0].as_f64().unwrap());
    assert!(
        stroke > width,
        "every tooth leaves the wood: {stroke} over {width}"
    );
    let mut doc = load();
    for (pose, across) in [
        ("veneer plane, stroke left", -stroke / 2.0),
        ("veneer plane", 0.0),
        ("veneer plane, stroke right", stroke / 2.0),
    ] {
        let r = assembly(&mut doc, pose);
        let (slo, shi) = bounds(&r, "stock");
        assert!(((slo[0] + shi[0]) / 2.0 - across).abs() < 1e-6, "{pose}");
        assert!(slo[2].abs() < 1e-6, "the stock slides on the bed");
        // The free teeth run from one shim to the other.
        let free = (bounds(&r, "shim, tang").1[0], bounds(&r, "shim, tip").0[0]);
        let past = (slo[0] - free.0, free.1 - shi[0]);
        eprintln!(
            "{pose}: the free teeth pass the stock by {:.1} and {:.1}",
            past.0, past.1
        );
        assert!(past.0 >= reach - 1e-6 && past.1 >= reach - 1e-6, "{past:?}");
        let bad = hits(&r);
        assert!(bad.is_empty(), "{pose}: {bad:?}");
    }
}

#[test]
fn a_sheet_of_veneer_slides_under_the_blade_from_end_to_end() {
    let n = numbers();
    let f = |k: &str| n[k].as_f64().unwrap();
    let (shim, plate, kerf, veneer) = (f("shim"), f("blade_t"), f("kerf"), f("veneer"));
    let mut doc = load();
    let r = assembly(&mut doc, "veneer plane, empty");
    let (blo, bhi) = bounds(&r, "blade");
    let free = (bounds(&r, "shim, tang").1[0], bounds(&r, "shim, tip").0[0]);
    eprintln!(
        "the blade lies from {:.4} to {:.4} over the bed, free from {:.1} to {:.1}",
        blo[2], bhi[2], free.0, free.1
    );
    assert!((blo[2] - shim).abs() < 1e-6, "the plate lies on the shims");
    assert!((bhi[2] - blo[2] - plate).abs() < 1e-6, "the plate");
    assert!((free.1 - free.0 - f("free")).abs() < 1e-6, "the free teeth");
    // A sheet as thick as the shims and as long as the free teeth, slid
    // right through under the blade, meets nothing.
    let sheet = slab(
        [free.0, blo[1] - 100.0, 0.0],
        [free.1, bhi[1] + 100.0, shim],
    );
    for b in &r.bodies {
        let v = overlap(&b.solid, &sheet);
        assert!(v < 1e-3, "{} is in the sheet's way: {v}", b.name);
    }
    // The teeth are set below the plate by half of what the kerf is wider than it.
    assert!((veneer - (shim - (kerf - plate) / 2.0)).abs() < 1e-9);

    // In the stock: behind the teeth, a post up from the bed meets the
    // veneer, then the kerf with the plate in it, then the rest.
    let cut = assembly(&mut doc, "veneer plane");
    let stock = solid(&cut, "stock");
    let y = bounds(&cut, "blade").0[1] + 50.0;
    let post = |z0: f64, z1: f64| slab([-5.0, y - 5.0, z0], [5.0, y + 5.0, z1]);
    let under = overlap(stock, &post(0.0, f("cut_z"))) / 100.0;
    eprintln!("the veneer behind the teeth is {under:.4} thick; the kerf above it is {kerf}");
    assert!((under - veneer).abs() < 1e-4, "{under}");
    let (top_of_kerf, plate_top) = (f("cut_z"), bounds(&cut, "blade").1[2]);
    assert!(
        top_of_kerf > plate_top && plate_top - plate > veneer,
        "the plate is inside the kerf"
    );
    // In front of the teeth the stock is whole down to the bed.
    let front = bounds(&cut, "blade").0[1] - 20.0;
    let whole = overlap(
        stock,
        &slab([-5.0, front - 5.0, 0.0], [5.0, front + 5.0, 5.0]),
    );
    assert!((whole - 500.0).abs() < 1e-3, "{whole}");
}

#[test]
fn the_carrier_holds_the_stock_and_the_handle_is_over_what_is_not_cut() {
    let n = numbers();
    let mut doc = load();
    let r = assembly(&mut doc, "veneer plane");
    let (slo, shi) = bounds(&r, "stock");
    let (clo, chi) = bounds(&r, "carrier");
    let teeth = bounds(&r, "blade").0[1];
    // The carrier's cleats reach round both sides and behind, and stop above the straps.
    assert!(
        clo[0] < slo[0] && chi[0] > shi[0] && clo[1] < slo[1],
        "round the stock"
    );
    let strap_top = bounds(&r, "strap, tip").1[2];
    eprintln!(
        "the carrier's cleats come down to {:.1}; the straps are {:.1} tall",
        clo[2], strap_top
    );
    assert!(clo[2] > strap_top + 5.0, "over the straps");
    // The handle is the carrier's top 45 mm: a slab at its height lies in front of the teeth.
    let grip = ok_brep::boolean(
        solid(&r, "carrier"),
        &slab(
            [clo[0], clo[1], chi[2] - 20.0],
            [chi[0], chi[1], chi[2] + 1.0],
        ),
        BoolOp::Intersection,
    )
    .unwrap();
    let (_, ghi) = grip.bounds().unwrap();
    eprintln!("the handle ends {:.1} in front of the teeth", teeth - ghi.y);
    assert!(ghi.y < teeth, "the hand presses on what is not cut");
    assert!(n["cut"].as_f64().unwrap() > 0.0);
}

#[test]
fn a_pull_on_the_tip_takes_the_sag_out_of_the_plate() {
    let n = numbers();
    let f = |k: &str| n[k].as_f64().unwrap();
    let sag: Vec<(f64, f64)> = n["sag"]
        .as_array()
        .unwrap()
        .iter()
        .map(|p| (p[0].as_f64().unwrap(), p[1].as_f64().unwrap()))
        .collect();
    for (t, s) in &sag {
        eprintln!("{t:>5} N: the plate hangs {s:.3} mm in its middle");
    }
    // Slack, the plate hangs more than a tenth of the veneer; pulled
    // by a bolt, less than a fortieth.
    assert_eq!(sag[0].0, 0.0);
    assert!(sag[0].1 > f("veneer") / 10.0, "{}", sag[0].1);
    let last = sag.last().unwrap();
    assert!(last.0 >= 1000.0 && last.1 < f("veneer") / 40.0, "{last:?}");
    assert!(
        sag.windows(2).all(|w| w[1].1 < w[0].1),
        "more pull, less sag"
    );
    // The bolt pulls the tip's strap through its middle, and there is room to pull.
    let mut doc = load();
    let r = assembly(&mut doc, "veneer plane, empty");
    let (slo, shi) = bounds(&r, "strap, tip");
    let (blo, bhi) = bounds(&r, "tension bolt");
    assert!(((blo[2] + bhi[2]) / 2.0 - (slo[2] + shi[2]) / 2.0).abs() < 1e-6);
    assert!(
        (blo[0] - shi[0]).abs() < 1e-6,
        "the bolt starts at the strap"
    );
    let cleat = bounds(&r, "cleat").0[0];
    assert!((cleat - shi[0] - f("pull_room")).abs() < 1e-6);
}

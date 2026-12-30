//! Low-profile MFT bench dog cam clamp (examples/dog-clamp): every part
//! regenerates closed at its sizes; the logarithmic-spiral cam (constant
//! 8.5 deg pressure angle, self-locking on PETG) drives the sliding jaw
//! across its 13.3 mm stroke on a captive 45 deg dovetail rail with zero
//! interference, real contact at every angle, positive capture against
//! vertical lift, and maximum height 16.8 mm (< 18 mm birch ply); in use
//! it clamps a 2 in x 18 mm strip against two stop dogs while a track saw
//! rail bridges clear over the top; and the six printed parts lie flat,
//! apart and inside a 256 mm bed in `out/plate.stl`.

use ok_brep::{BoolOp, Solid, Surface, Transform};
use ok_math::{Plane, Vec2, Vec3};
use ok_model::{AssemblyResult, Document, TabId};
use ok_sketch::{Loop, Profile};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/dog-clamp")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/dog_clamp.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/dog_clamp.json")).unwrap();
    serde_json::from_str(&json).unwrap()
}

fn tab_named(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn studio_body(doc: &mut Document, tab: &str) -> Solid {
    let r = doc.regenerate_studio(tab_named(doc, tab), None).unwrap();
    assert!(
        r.statuses.iter().all(|f| f.error.is_none()),
        "{tab}: {:?}",
        r.statuses
    );
    assert_eq!(r.bodies.len(), 1, "one body in {tab}");
    let s = r.bodies[0].solid.clone();
    s.validate().unwrap();
    s
}

fn asm_body<'a>(r: &'a AssemblyResult, name: &str) -> &'a Solid {
    &r.bodies
        .iter()
        .find(|b| b.name == name)
        .unwrap_or_else(|| panic!("no body {name}"))
        .solid
}

fn box_solid(lo: Vec3, hi: Vec3) -> Solid {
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

fn hits(r: &AssemblyResult) -> Vec<(String, String, f64)> {
    let mut out = Vec::new();
    for i in 0..r.bodies.len() {
        for j in i + 1..r.bodies.len() {
            if r.placed[i] == r.placed[j] {
                continue;
            }
            let (a, b) = (&r.bodies[i], &r.bodies[j]);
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
            match ok_brep::boolean(&a.solid, &b.solid, BoolOp::Intersection) {
                Ok(x) if x.volume() > 1e-3 => {
                    out.push((a.name.clone(), b.name.clone(), x.volume()))
                }
                Ok(_) => {}
                Err(_) => out.push((a.name.clone(), b.name.clone(), f64::NAN)),
            }
        }
    }
    out
}

fn contact_x(n: &serde_json::Value, phi_deg: f64) -> f64 {
    let cx = n["cam"]["x"].as_f64().unwrap();
    let r0 = n["cam"]["r0"].as_f64().unwrap();
    let alpha = n["cam"]["alpha_deg"].as_f64().unwrap().to_radians();
    let b = alpha.tan();
    let theta = phi_deg.to_radians() + alpha;
    cx + r0 * (b * theta).exp() * alpha.cos()
}

#[test]
fn every_part_regenerates_closed_at_its_sizes() {
    let (mut doc, n) = (load(), numbers());
    let pitch = n["grid"]["pitch"].as_f64().unwrap();
    let dog_d = n["grid"]["dog_d"].as_f64().unwrap();
    let ply = n["grid"]["ply"].as_f64().unwrap();

    // Base: 140 mm long, 96 mm dog-hole pitch, 20.2 mm bores, trapped M5 nut pocket
    // with a solid shelf above it, and 45-degree dovetail rail on the front half.
    let base = studio_body(&mut doc, "base");
    let (blo, bhi) = base.bounds().unwrap();
    assert!((blo.x - (-20.0)).abs() < 1e-6 && (bhi.x - 120.0).abs() < 1e-6);
    assert!((blo.y - (-24.5)).abs() < 1e-6 && (bhi.y - 24.5).abs() < 1e-6);
    assert!(blo.z.abs() < 1e-6 && (bhi.z - 8.0).abs() < 1e-6);
    let dog_bore_r = n["base"]["dog_bore"].as_f64().unwrap() / 2.0;
    let mut dog_xs: Vec<f64> = base
        .surfaces
        .iter()
        .filter_map(|s| match s {
            Surface::Cylinder {
                origin,
                axis,
                radius,
            } if axis.normalized().unwrap().z.abs() > 0.999
                && (*radius - dog_bore_r).abs() < 1e-4 =>
            {
                Some(origin.x)
            }
            _ => None,
        })
        .collect();
    dog_xs.sort_by(|a, b| a.total_cmp(b));
    dog_xs.dedup_by(|a, b| (*a - *b).abs() < 1e-3);
    assert_eq!(dog_xs.len(), 2, "two dog bores in base: {dog_xs:?}");
    assert!(
        (dog_xs[1] - dog_xs[0] - pitch).abs() < 1e-6,
        "96 mm MFT dog pitch"
    );
    // Probe the trapped M5 nut pocket (open at z = 0.5..3.8) and solid shelf above (z = 4.6..7.0).
    let cx = n["cam"]["x"].as_f64().unwrap();
    let pocket_probe = ok_brep::boolean(
        &base,
        &box_solid(
            Vec3::new(cx - 3.0, -3.0, 0.5),
            Vec3::new(cx + 3.0, 3.0, 3.8),
        ),
        BoolOp::Intersection,
    )
    .map(|s| s.volume())
    .unwrap_or(0.0);
    assert!(
        pocket_probe < 1e-3,
        "M5 nut pocket is open, got {pocket_probe}"
    );
    let shelf_probe = ok_brep::boolean(
        &base,
        &box_solid(
            Vec3::new(cx + 3.2, -2.0, 4.6),
            Vec3::new(cx + 5.5, 2.0, 7.0),
        ),
        BoolOp::Intersection,
    )
    .map(|s| s.volume())
    .unwrap_or(0.0);
    assert!(shelf_probe > 10.0, "solid shelf above M5 nut pocket");

    // Printed dogs: 19.8 mm post reaching 16 mm into 18 mm ply, flush head at 7.2 (< 7.5 deck).
    for (name, expect_x) in [("rear dog", 0.0), ("front dog", pitch)] {
        let dog = studio_body(&mut doc, name);
        let (lo, hi) = dog.bounds().unwrap();
        assert!((lo.z - (-16.0)).abs() < 1e-6 && (hi.z - 7.2).abs() < 1e-6);
        assert!(
            hi.z < n["base"]["t"].as_f64().unwrap(),
            "{name} sits flush below deck"
        );
        let has_post = dog.surfaces.iter().any(|s| match s {
            Surface::Cylinder {
                origin,
                axis,
                radius,
            } => {
                axis.normalized().unwrap().z.abs() > 0.999
                    && (*radius - dog_d / 2.0).abs() < 1e-4
                    && (origin.x - expect_x).abs() < 1e-4
            }
            _ => false,
        });
        assert!(has_post, "{name} has 19.8 mm post at x = {expect_x}");
    }

    // Cam: constant self-locking pressure angle (tan alpha < 0.20) and 608 bearing bore.
    let cam = studio_body(&mut doc, "cam");
    let (clo, chi) = cam.bounds().unwrap();
    assert!((clo.z - 8.0).abs() < 1e-6 && (chi.z - 16.0).abs() < 1e-6);
    let tan_alpha = n["cam"]["tan_alpha"].as_f64().unwrap();
    assert!(
        tan_alpha < 0.16,
        "self-locking pressure angle: tan(alpha) = {tan_alpha:.4}"
    );
    let has_brg_bore = cam.surfaces.iter().any(|s| match s {
        Surface::Cylinder { radius, .. } => (*radius - 11.05).abs() < 1e-4,
        _ => false,
    });
    assert!(has_brg_bore, "cam has 22.1 mm 608 bearing pocket");

    // Jaw, bushing, bearing, screw, nut: validate and check low-profile stack height < 18 mm ply.
    let jaw = studio_body(&mut doc, "jaw");
    let bushing = studio_body(&mut doc, "bushing");
    let bearing = studio_body(&mut doc, "bearing");
    let screw = studio_body(&mut doc, "screw");
    let nut = studio_body(&mut doc, "nut");
    let max_z = [
        bhi.z,
        chi.z,
        jaw.bounds().unwrap().1.z,
        bushing.bounds().unwrap().1.z,
        bearing.bounds().unwrap().1.z,
        screw.bounds().unwrap().1.z,
        nut.bounds().unwrap().1.z,
    ]
    .into_iter()
    .fold(f64::NEG_INFINITY, f64::max);
    let screw_lo_z = screw.bounds().unwrap().0.z;
    let nut_bounds = nut.bounds().unwrap();
    println!(
        "stack: max_z = {max_z:.2} mm ({:.2} mm below {ply:.0} mm ply), screw z = {screw_lo_z:.2}..{:.2}, nut z = {:.2}..{:.2}",
        ply - max_z,
        screw.bounds().unwrap().1.z,
        nut_bounds.0.z,
        nut_bounds.1.z
    );
    assert!(
        (max_z - 16.8).abs() < 1e-4 && max_z <= ply - 1.0,
        "clamp stays at least 1 mm below 18 mm birch ply"
    );
    assert!(
        screw_lo_z > 0.2 && screw_lo_z < nut_bounds.1.z - 3.0,
        "M5 x 16 screw stays clear of bench and engages > 3 mm of the M5 nut"
    );
}

#[test]
fn the_cam_drives_the_jaw_across_the_full_stroke_without_interference() {
    let (mut doc, n) = (load(), numbers());
    let clamp = tab_named(&doc, "clamp");
    let (cam_id, cam_a0, cam_off, jaw_id, jaw_a0, jaw_o0) = {
        let asm = doc.assembly(clamp).unwrap();
        let mc = asm.mates.iter().find(|m| m.name == "cam").unwrap();
        let mj = asm.mates.iter().find(|m| m.name == "jaw").unwrap();
        (mc.id, mc.angle, mc.offset, mj.id, mj.angle, mj.offset)
    };
    let cam_sign = n["mates"]["cam_sign"].as_f64().unwrap();
    let jaw_sign = n["mates"]["jaw_sign"].as_f64().unwrap();
    let rear_open = n["jaw"]["rear_open"].as_f64().unwrap();
    let jaw_l = n["jaw"]["l"].as_f64().unwrap();
    let ply = n["grid"]["ply"].as_f64().unwrap();

    let mut nose_open = 0.0;
    let mut nose_closed = 0.0;
    for phi in [0.0, 30.0, 60.0, 90.0, 120.0, 150.0, 180.0] {
        let slide = contact_x(&n, phi) - rear_open;
        let r = doc
            .preview_assembly_at(
                clamp,
                &[
                    (cam_id, cam_a0 + cam_sign * phi, cam_off),
                    (jaw_id, jaw_a0, jaw_o0 + jaw_sign * slide),
                ],
            )
            .unwrap();
        assert!(
            r.instance_errors.is_empty(),
            "{phi}: {:?}",
            r.instance_errors
        );
        assert!(r.mate_errors.is_empty(), "{phi}: {:?}", r.mate_errors);
        let bad = hits(&r);
        assert!(
            bad.is_empty(),
            "at {phi} deg, expected zero interference, got {bad:?}"
        );

        let base = asm_body(&r, "base");
        let cam = asm_body(&r, "cam");
        let jaw = asm_body(&r, "jaw");
        let (jlo, jhi) = jaw.bounds().unwrap();
        let (clo, chi) = cam.bounds().unwrap();
        assert!(
            (jlo.x - contact_x(&n, phi)).abs() < 0.02,
            "{phi} deg: jaw rear at {:.3}, expected {:.3}",
            jlo.x,
            contact_x(&n, phi)
        );
        assert!(jhi.x > 120.0, "{phi} deg: jaw nose stays proud of base");
        assert!(
            chi.z < ply - 1.0 && jhi.z < ply - 1.0,
            "{phi} deg: clamp stays below 18 mm ply"
        );
        // Handle sweeps behind the pivot over the flush rear dog at 90 deg.
        if (phi - 90.0).abs() < 1e-6 {
            assert!(
                clo.x < -20.0,
                "at 90 deg handle swings back past the rear dog (cam lo.x = {:.1})",
                clo.x
            );
        }

        // Contact check: pushing the jaw back 0.25 mm toward the cam must bite into the cam.
        let jaw_back = jaw.transformed(&Transform::translation(Vec3::new(-0.25, 0.0, 0.0)));
        let bite = ok_brep::boolean(cam, &jaw_back, BoolOp::Intersection)
            .map(|s| s.volume())
            .unwrap_or(0.0);
        assert!(
            bite > 0.1,
            "{phi} deg: cam must drive the jaw follower face (0.25 mm shift gave {bite:.3} mm3)"
        );

        // Dovetail capture check: lifting the jaw 0.5 mm vertically must hit the base rail.
        let jaw_up = jaw.transformed(&Transform::translation(Vec3::new(0.0, 0.0, 0.5)));
        let catch = ok_brep::boolean(base, &jaw_up, BoolOp::Intersection)
            .map(|s| s.volume())
            .unwrap_or(0.0);
        assert!(
            catch > 1.0,
            "{phi} deg: 45 deg dovetail must trap jaw against lift (0.5 mm lift gave {catch:.2} mm3)"
        );

        if phi == 0.0 {
            nose_open = jhi.x;
        }
        if phi == 180.0 {
            nose_closed = jhi.x;
        }
        println!(
            "phi {phi:5.1} deg: slide +{slide:5.2} mm, nose x = {:.2}, cam bite = {bite:5.2} mm3, dovetail catch = {catch:6.1} mm3",
            jhi.x
        );
    }
    let stroke = nose_closed - nose_open;
    assert!(
        (stroke - n["jaw"]["stroke"].as_f64().unwrap()).abs() < 0.02 && stroke > 13.0,
        "stroke = {stroke:.2} mm"
    );
    assert!((nose_open - (rear_open + jaw_l)).abs() < 0.02);
}

#[test]
fn in_use_the_clamp_holds_a_two_inch_strip_under_the_track_rail() {
    let (mut doc, n) = (load(), numbers());
    let in_use = tab_named(&doc, "in use");
    let r = doc.regenerate_assembly(in_use).unwrap();
    assert!(r.instance_errors.is_empty(), "{:?}", r.instance_errors);
    assert!(r.mate_errors.is_empty(), "{:?}", r.mate_errors);
    let bad = hits(&r);
    assert!(bad.is_empty(), "in use interference: {bad:?}");

    let jaw = asm_body(&r, "jaw").bounds().unwrap();
    let work = asm_body(&r, "workpiece").bounds().unwrap();
    let stop1 = asm_body(&r, "stop dog 1").bounds().unwrap();
    let track = asm_body(&r, "track").bounds().unwrap();

    let work_w = work.1.x - work.0.x;
    assert!(
        (work_w - 50.8).abs() < 0.02,
        "2 in (50.8 mm) strip, got {work_w:.3}"
    );
    assert!(
        (jaw.1.x - work.0.x).abs() < 0.05,
        "jaw nose {:.3} presses squarely on workpiece {:.3}",
        jaw.1.x,
        work.0.x
    );
    assert!(
        (stop1.0.x - work.1.x).abs() < 0.15,
        "workpiece {:.3} backed by stop dog {:.3}",
        work.1.x,
        stop1.0.x
    );
    // Track rail rests on the 18 mm workpiece and clears every clamp part by at least 1.0 mm.
    assert!((track.0.z - 18.0).abs() < 1e-6);
    let clamp_top = [
        "base",
        "cam",
        "jaw",
        "rear dog",
        "front dog",
        "bushing",
        "bearing",
        "screw",
        "nut",
    ]
    .iter()
    .map(|name| asm_body(&r, name).bounds().unwrap().1.z)
    .fold(f64::NEG_INFINITY, f64::max);
    let gap = track.0.z - clamp_top;
    println!(
        "in use: 2 in strip ({work_w:.2} mm) clamped at phi = {:.1} deg; track z = {:.1}, clamp top = {:.1}, air gap = {gap:.2} mm",
        n["in_use"]["clamp_phi_deg"].as_f64().unwrap(),
        track.0.z,
        clamp_top
    );
    assert!(
        (gap - 1.2).abs() < 0.02,
        "1.2 mm air gap under track saw rail, got {gap:.3}"
    );
}

#[test]
fn the_print_plate_sits_flat_apart_on_a_256_mm_bed_and_exports_a_valid_stl() {
    let (mut doc, n) = (load(), numbers());
    let bed = n["bed"].as_f64().unwrap();
    let plate = tab_named(&doc, "print plate");
    let r = doc.regenerate_assembly(plate).unwrap();
    assert!(r.instance_errors.is_empty() && r.mate_errors.is_empty());
    assert_eq!(r.bodies.len(), 6, "base, cam, jaw, two dogs, bushing");
    assert!(hits(&r).is_empty(), "printed parts must not overlap");

    let mut boxes = Vec::new();
    for b in &r.bodies {
        let (lo, hi) = b.solid.bounds().unwrap();
        assert!(
            lo.z.abs() < 1e-3,
            "{} rests on bed z = 0 (lo.z = {})",
            b.name,
            lo.z
        );
        assert!(
            lo.x >= 0.0 && hi.x <= bed && lo.y >= 0.0 && hi.y <= bed,
            "{} fits inside {bed} mm bed: x {:.1}..{:.1}, y {:.1}..{:.1}",
            b.name,
            lo.x,
            hi.x,
            lo.y,
            hi.y
        );
        boxes.push((b.name.clone(), lo, hi));
    }
    // Every pair of bounding boxes separated by at least 5 mm on the bed.
    for i in 0..boxes.len() {
        for j in i + 1..boxes.len() {
            let (na, alo, ahi) = &boxes[i];
            let (nb, blo, bhi) = &boxes[j];
            let dx = (alo.x - bhi.x).max(blo.x - ahi.x);
            let dy = (alo.y - bhi.y).max(blo.y - ahi.y);
            assert!(
                dx.max(dy) >= 5.0,
                "{na} and {nb} too close on bed (dx={dx:.1}, dy={dy:.1})"
            );
        }
    }

    // Binary STL check.
    let bytes = std::fs::read(dir().join("out/plate.stl")).unwrap();
    let tris = u32::from_le_bytes(bytes[80..84].try_into().unwrap()) as usize;
    assert_eq!(
        bytes.len(),
        84 + 50 * tris,
        "valid binary STL of {tris} tris"
    );
    assert!(tris >= 1000, "all six parts in plate.stl ({tris} tris)");
    let (mut zlo, mut zhi) = (f64::INFINITY, f64::NEG_INFINITY);
    for t in 0..tris {
        let rec = &bytes[84 + 50 * t..84 + 50 * t + 48];
        for v in 0..3 {
            let at = 12 + 12 * v + 8;
            let z = f32::from_le_bytes(rec[at..at + 4].try_into().unwrap()) as f64;
            zlo = zlo.min(z);
            zhi = zhi.max(z);
        }
    }
    println!("plate.stl: {tris} triangles, z {zlo:.3}..{zhi:.3} mm");
    assert!(zlo.abs() < 1e-3, "plate.stl sits on z = 0");
    assert!(
        (zhi - n["jaw"]["l"].as_f64().unwrap()).abs() < 1e-2,
        "tallest part on plate is the jaw standing nose-down ({zhi:.2} mm)"
    );
}

//! Garage door scissor-jack triangular brace (examples/door-brace): every
//! lumber, plywood and hardware part regenerates closed; the brace assembly
//! has zero interference (anchors clear their 7/16 in bores, gussets sit
//! flush on the sill without overlapping); both push poses (18 in seam 1-2
//! and 36 in seam 2-3) capture the Harbor Freight scissor jack between the
//! upright cleats and the spreader's saddle pocket, clear the recessed pan
//! door skins while bearing on the proud interlock rails, leave > 5 in of
//! dent clearance and > 6 in of overpush, and embed the concrete anchors
//! 2.5 in into the slab.

use ok_brep::{BoolOp, Solid};
use ok_model::{AssemblyResult, Document, TabId};
use std::path::PathBuf;

const IN: f64 = 25.4;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/door-brace")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/door_brace.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/door_brace.json")).unwrap();
    serde_json::from_str(&json).unwrap()
}

fn tab_named(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn asm_body<'a>(r: &'a AssemblyResult, name: &str) -> &'a Solid {
    &r.bodies
        .iter()
        .find(|b| b.name == name)
        .unwrap_or_else(|| panic!("no body {name}"))
        .solid
}

fn hits(r: &AssemblyResult, skip_slab_anchors: bool) -> Vec<(String, String, f64)> {
    let mut out = Vec::new();
    for i in 0..r.bodies.len() {
        for j in i + 1..r.bodies.len() {
            let (a, b) = (&r.bodies[i], &r.bodies[j]);
            if skip_slab_anchors
                && ((a.name.contains("anchor") && b.name.contains("slab"))
                    || (b.name.contains("anchor") && a.name.contains("slab")))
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
            match ok_brep::boolean(&a.solid, &b.solid, BoolOp::Intersection) {
                Ok(x) if x.volume() > 1e-2 => {
                    out.push((a.name.clone(), b.name.clone(), x.volume()))
                }
                Ok(_) => {}
                Err(_) => out.push((a.name.clone(), b.name.clone(), f64::NAN)),
            }
        }
    }
    out
}

#[test]
fn the_brace_regenerates_closed_with_zero_interference_and_proper_anchor_embedment() {
    let (mut doc, n) = (load(), numbers());
    let brace = tab_named(&doc, "brace");
    let r = doc.regenerate_assembly(brace).unwrap();
    assert!(r.instance_errors.is_empty(), "{:?}", r.instance_errors);
    assert!(r.mate_errors.is_empty(), "{:?}", r.mate_errors);
    assert_eq!(
        r.bodies.len(),
        29,
        "7 2x4s + 10 gussets + 10 pocket pieces (2x5) + 2 anchors"
    );
    for b in &r.bodies {
        b.solid.validate().unwrap();
    }
    let bad = hits(&r, false);
    assert!(bad.is_empty(), "brace interference: {bad:?}");

    // Bottom sill is 48 in long on z = 0..1.5, front upright rises to 40.5 in.
    let (slo, shi) = asm_body(&r, "bottom sill, 2x4 x 48 in").bounds().unwrap();
    assert!(((shi.x - slo.x) / IN - 48.0).abs() < 1e-4);
    assert!(slo.z.abs() < 1e-4 && ((shi.z / IN) - 1.5).abs() < 1e-4);

    let (ulo, uhi) = asm_body(&r, "upright face, 2x4 x 39 in").bounds().unwrap();
    assert!(((ulo.x / IN) - n["brace"]["front_x_in"].as_f64().unwrap()).abs() < 1e-4);
    assert!(((uhi.z / IN) - n["brace"]["upright_top_z_in"].as_f64().unwrap()).abs() < 1e-4);

    // Concrete anchors embed 2.5 in below z = 0 (>= 2.25 in minimum for 3/8 Titen HD).
    for name in [
        "front anchor (3/8 x 5-1/2 in Titen HD)",
        "rear anchor (3/8 x 5-1/2 in Titen HD)",
    ] {
        let (alo, ahi) = asm_body(&r, name).bounds().unwrap();
        let embed = -alo.z / IN;
        println!(
            "{name}: embed {embed:.2} in below slab, head top {:.2} in",
            ahi.z / IN
        );
        assert!(embed >= 2.25, "{name} embedment {embed:.2} in < 2.25 in");
        assert!((ahi.z / IN - 3.475).abs() < 0.05);
    }

    // Static load check at 1000 lbf push.
    let uplift_36 = n["loads_at_1000_lbf"]["uplift_36_lbf"].as_f64().unwrap();
    let uplift_18 = n["loads_at_1000_lbf"]["uplift_18_lbf"].as_f64().unwrap();
    println!(
        "at 1000 lbf push: front uplift = {uplift_36:.0} lbf (36 in) / {uplift_18:.0} lbf (18 in)"
    );
    assert!(uplift_36 < 1100.0 && uplift_18 < 550.0);
}

#[test]
fn both_seam_push_setups_capture_the_jack_and_clear_the_door_pan() {
    let (mut doc, n) = (load(), numbers());
    let span_flush = n["jack"]["span_flush_in"].as_f64().unwrap();
    let dent_clear = n["jack"]["max_dent_clear_in"].as_f64().unwrap();
    let overpush = n["jack"]["max_overpush_in"].as_f64().unwrap();
    assert!((span_flush - 9.0).abs() < 1e-4);
    assert!(
        dent_clear >= 5.0,
        "clears >= 5 in inward dent: {dent_clear:.2}"
    );
    assert!(overpush >= 6.0, "pushes >= 6 in past flush: {overpush:.2}");

    for (tab_name, seam_in, jack_name, spreader_name, shelf_name, keeper_name) in [
        (
            "push 36 in",
            36.0,
            "HF 1.5-ton scissor jack (36 in seam, 9.00 in)",
            "door spreader bar (36 in seam)",
            "jack shelf cleat (36 in seam)",
            "jack keeper cleat (36 in seam)",
        ),
        (
            "push 18 in",
            18.0,
            "HF 1.5-ton scissor jack (18 in seam, 9.00 in)",
            "door spreader bar (18 in seam)",
            "jack shelf cleat (18 in seam)",
            "jack keeper cleat (18 in seam)",
        ),
    ] {
        let asm = tab_named(&doc, tab_name);
        let r = doc.regenerate_assembly(asm).unwrap();
        assert!(
            r.instance_errors.is_empty(),
            "{tab_name}: {:?}",
            r.instance_errors
        );
        assert!(r.mate_errors.is_empty(), "{tab_name}: {:?}", r.mate_errors);
        let bad = hits(&r, true);
        assert!(bad.is_empty(), "{tab_name} interference: {bad:?}");

        let (jlo, jhi) = asm_body(&r, jack_name).bounds().unwrap();
        let (slo, shi) = asm_body(&r, spreader_name).bounds().unwrap();
        let (shelf_lo, shelf_hi) = asm_body(&r, shelf_name).bounds().unwrap();
        let (keep_lo, _) = asm_body(&r, keeper_name).bounds().unwrap();
        let seam_tag = if seam_in > 24.0 { "36 in" } else { "18 in" };
        let (_, cheek_l_hi) = asm_body(&r, &format!("pocket side cheek L ({seam_tag} seam)"))
            .bounds()
            .unwrap();
        let (cheek_r_lo, _) = asm_body(&r, &format!("pocket side cheek R ({seam_tag} seam)"))
            .bounds()
            .unwrap();

        // Spreader front face bears on the interlock rail at x = 0, centred on seam_in.
        assert!(
            (slo.x / IN).abs() < 1e-4,
            "{tab_name}: spreader flush on rail x=0"
        );
        let sp_mid_z = (slo.z + shi.z) / (2.0 * IN);
        assert!(
            (sp_mid_z - seam_in).abs() < 1e-4,
            "{tab_name}: spreader centred at {sp_mid_z:.2} in (want {seam_in})"
        );

        // Jack spans cleanly from spreader back face (x = 1.5) to pocket backplate (x = 10.5).
        assert!(
            ((jlo.x / IN) - 1.5).abs() < 1e-3,
            "{tab_name}: jack saddle on spreader"
        );
        assert!(
            ((jhi.x / IN) - 10.5).abs() < 1e-3,
            "{tab_name}: jack foot on pocket backplate"
        );

        // 4-sided recessed pocket: 4.0 in wide x 5.5 in tall x 0.75 in deep (> 5/8 in foot).
        let pocket_h = (keep_lo.z - shelf_hi.z) / IN;
        let pocket_mid = (keep_lo.z + shelf_hi.z) / (2.0 * IN);
        let pocket_w = (cheek_r_lo.y - cheek_l_hi.y) / IN;
        let pocket_d = (jhi.x - shelf_lo.x) / IN;
        println!(
            "{tab_name}: jack x {:.2}..{:.2} in, 4-sided pocket {pocket_w:.2} x {pocket_h:.2} x {pocket_d:.2} in at z = {pocket_mid:.2} in",
            jlo.x / IN,
            jhi.x / IN
        );
        assert!((pocket_h - 5.5).abs() < 1e-3 && (pocket_mid - seam_in).abs() < 1e-3);
        assert!((pocket_w - 4.0).abs() < 1e-3);
        assert!((pocket_d - 0.75).abs() < 1e-3);
    }

    for (tab_name, pdf_name) in [
        ("detail: jack cleats", "out/cleats_detail.pdf"),
        ("detail: jack saddle", "out/saddle_detail.pdf"),
    ] {
        let asm = tab_named(&doc, tab_name);
        let r = doc.regenerate_assembly(asm).unwrap();
        assert!(
            r.instance_errors.is_empty(),
            "{tab_name}: {:?}",
            r.instance_errors
        );
        assert!(r.mate_errors.is_empty(), "{tab_name}: {:?}", r.mate_errors);
        assert!(
            std::fs::metadata(dir().join(pdf_name)).unwrap().len() > 1000,
            "{pdf_name} missing or empty"
        );
    }
}

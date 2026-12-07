//! The foot-powered veneer saw (examples/veneer-saw): the sash slid
//! through its stroke and the treadle swung through its own, with the
//! teeth's reach past the board, the rails' clearances, the stiles'
//! hold in the guides and interference checked at each position, and
//! the fence's distance from the blade, and the stops under the table
//! that end the stroke. Every number prints
//! (`--nocapture`); the requirements are asserted.

use ok_brep::{BoolOp, Solid};
use ok_model::{AssemblyResult, Document, MateId, TabId};
use std::path::PathBuf;

const IN: f64 = 25.4;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/veneer-saw")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/veneer_saw.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    serde_json::from_str(&std::fs::read_to_string(dir().join("out/veneer_saw.json")).unwrap())
        .unwrap()
}

fn tab_named(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn body<'a>(r: &'a AssemblyResult, name: &str) -> &'a Solid {
    &r.bodies
        .iter()
        .find(|b| b.name == name)
        .unwrap_or_else(|| panic!("no body {name}"))
        .solid
}

/// A body's extent along z, inches.
fn z(s: &Solid) -> (f64, f64) {
    let (lo, hi) = s.bounds().unwrap();
    (lo.z / IN, hi.z / IN)
}

/// Pairs of bodies that overlap by more than a sliver, with the volume.
/// Pairs inside one sub-assembly (the sash and its blade) are rigid
/// together and skipped, and so are the bungee and the rope, which are
/// drawn at one length and stretch.
fn hits(r: &AssemblyResult) -> Vec<(String, String, f64)> {
    let cord = |n: &str| n == "bungee" || n == "rope";
    let mut out = Vec::new();
    for i in 0..r.bodies.len() {
        for j in i + 1..r.bodies.len() {
            let (a, b) = (&r.bodies[i], &r.bodies[j]);
            if r.placed[i] == r.placed[j] && a.name.starts_with("sash assembly /") {
                continue;
            }
            if cord(&a.name) || cord(&b.name) {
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

fn mate(doc: &Document, tab: TabId, name: &str) -> (MateId, f64, f64) {
    let m = doc
        .assembly(tab)
        .unwrap()
        .mates
        .iter()
        .find(|m| m.name == name)
        .unwrap_or_else(|| panic!("no mate {name}"));
    (m.id, m.angle, m.offset)
}

#[test]
fn the_teeth_clear_a_four_inch_board_at_both_ends_of_the_stroke() {
    let n = numbers();
    let f = |k: &str| n[k].as_f64().unwrap();
    let (board_w, teeth, stroke) = (f("board_w"), f("teeth"), f("stroke"));
    let (table_z, table_t) = (f("table_z"), f("table_t"));
    let mut doc = load();
    let saw = tab_named(&doc, "veneer saw");
    let (id, angle, offset0) = mate(&doc, saw, "stroke");
    let at = |doc: &mut Document, o: f64| doc.preview_assembly(saw, id, angle, o).unwrap();
    let sash_low = |r: &AssemblyResult| z(body(r, "sash assembly / sash")).0;
    let up = if sash_low(&at(&mut doc, offset0 + IN)) > sash_low(&at(&mut doc, offset0)) {
        1.0
    } else {
        -1.0
    };

    let mut failures = Vec::new();
    let mut must = |ok: bool, what: String| {
        eprintln!("{} {what}", if ok { "PASS" } else { "FAIL" });
        if !ok {
            failures.push(what);
        }
    };
    must(
        stroke > board_w,
        format!("the stroke, {stroke} in, is longer than the board is wide, {board_w}: every tooth leaves the wood each stroke"),
    );
    let down = at(&mut doc, offset0);
    let (sash0, _) = z(body(&down, "sash assembly / sash"));
    let board = z(body(&down, "board"));
    must(
        (board.0 - table_z).abs() < 1e-6 && (board.1 - table_z - board_w).abs() < 1e-6,
        format!(
            "the board stands on the table, {:.2} to {:.2}",
            board.0, board.1
        ),
    );
    for lift in [0.0, 2.0, 4.0, stroke] {
        let r = at(&mut doc, offset0 + up * lift * IN);
        assert!(r.mate_errors.is_empty(), "{lift}: {:?}", r.mate_errors);
        assert!(
            r.instance_errors.is_empty(),
            "{lift}: {:?}",
            r.instance_errors
        );
        let (lo, hi) = z(body(&r, "sash assembly / sash"));
        must(
            (lo - sash0 - lift).abs() < 1e-6,
            format!("lift {lift}: the sash is {:.3} in up", lo - sash0),
        );
        // The teeth are the middle 300 mm of the plate.
        let (blo, bhi) = z(body(&r, "sash assembly / blade"));
        let mid = (blo + bhi) / 2.0;
        let (t0, t1) = (mid - teeth / 2.0, mid + teeth / 2.0);
        must(
            t0 <= board.0 - 0.5 && t1 >= board.1 + 0.5,
            format!(
                "lift {lift}: teeth from {t0:.2} to {t1:.2}, {:.2} below the board and {:.2} above it",
                board.0 - t0,
                t1 - board.1
            ),
        );
        // The rails are 4 in in from the stiles' ends and 1.5 tall
        // (build.py HORN, RAIL_H).
        let (bottom_rail, top_rail) = (lo + 5.5, hi - 5.5);
        must(
            table_z - table_t - bottom_rail >= 0.75 - 1e-6 && top_rail - board.1 >= 1.5 - 1e-6,
            format!(
                "lift {lift}: the bottom rail is {:.2} under the table, the top rail {:.2} over the board",
                table_z - table_t - bottom_rail,
                top_rail - board.1
            ),
        );
        // A stile runs the whole length of every guide strip.
        let mut short = Vec::new();
        for b in r
            .bodies
            .iter()
            .filter(|b| b.name.starts_with("guide strip"))
        {
            let (glo, ghi) = z(&b.solid);
            if lo > glo + 1e-6 || hi < ghi - 1e-6 {
                short.push(b.name.clone());
            }
        }
        must(
            short.is_empty(),
            format!("lift {lift}: the stiles fill all eight guide strips {short:?}"),
        );
        let bad = hits(&r);
        must(
            bad.is_empty(),
            format!("lift {lift}: no interference {bad:?}"),
        );
    }
    assert!(failures.is_empty(), "{failures:#?}");
}

#[test]
fn the_treadle_lifts_off_the_sleeper_and_stays_off_the_floor() {
    let n = numbers();
    let f = |k: &str| n[k].as_f64().unwrap();
    let (swing, stroke, foot) = (f("swing"), f("stroke"), f("foot_travel"));
    let mut doc = load();
    let saw = tab_named(&doc, "veneer saw");
    let (id, angle0, offset) = mate(&doc, saw, "hinge");
    let at = |doc: &mut Document, a: f64| doc.preview_assembly(saw, id, a, offset).unwrap();
    let low = |r: &AssemblyResult| z(body(r, "treadle")).0;
    // Lifting the front barely moves the lowest point; dipping it goes through the floor.
    let up = if low(&at(&mut doc, angle0 + 5.0)) > low(&at(&mut doc, angle0 - 5.0)) {
        1.0
    } else {
        -1.0
    };
    let down = at(&mut doc, angle0);
    let sleeper = z(body(&down, "sleeper, front")).1;
    assert!(
        (low(&down) - sleeper).abs() < 1e-6,
        "down, the treadle lies on the front sleeper: {} on {sleeper}",
        low(&down)
    );
    let bad = hits(&down);
    assert!(bad.is_empty(), "down: {bad:?}");
    for deg in [swing / 2.0, swing] {
        let r = at(&mut doc, angle0 + up * deg);
        assert!(r.mate_errors.is_empty(), "{deg}: {:?}", r.mate_errors);
        eprintln!("up {deg:.1} degrees: lowest point {:.2} in", low(&r));
        assert!(low(&r) > 0.5, "up {deg}: off the floor, {}", low(&r));
        let bad = hits(&r);
        assert!(bad.is_empty(), "up {deg}: {bad:?}");
    }
    // The rope's knot is on the treadle's top, 0.75 in below the rod
    // and rope_arm in front of it: the swing lifts it by the stroke.
    let t = swing.to_radians();
    let rise = -0.75 * t.cos() + f("rope_arm") * t.sin() + 0.75;
    assert!((rise - stroke).abs() < 1e-6, "the knot rises {rise}");
    eprintln!("the foot travels {foot:.2} in for {stroke} at the blade");
    assert!(foot < 9.0, "a foot's travel: {foot}");
}

#[test]
fn the_fence_is_a_veneer_from_the_kerf() {
    let n = numbers();
    let f = |k: &str| n[k].as_f64().unwrap();
    let mut doc = load();
    let saw = tab_named(&doc, "veneer saw");
    let (id, angle, offset) = mate(&doc, saw, "stroke");
    let r = doc.preview_assembly(saw, id, angle, offset).unwrap();
    let fence = body(&r, "fence").bounds().unwrap().0.x / IN;
    let (blo, bhi) = body(&r, "sash assembly / blade").bounds().unwrap();
    let plate = (bhi.x - blo.x) / IN;
    let centre = (bhi.x + blo.x) / 2.0 / IN;
    eprintln!("fence face {fence:.4} in from the blade's middle, plate {plate:.4}");
    assert!((plate - f("blade_t")).abs() < 1e-6, "{plate}");
    assert!(centre.abs() < 1e-6, "{centre}");
    assert!(
        (fence - f("kerf") / 2.0 - f("veneer")).abs() < 1e-6,
        "{fence}"
    );
    // The board's face is on the fence, and its kerf is as wide as the teeth.
    let board = body(&r, "board").bounds().unwrap().1.x / IN;
    assert!((board - fence).abs() < 1e-6, "{board}");
}

#[test]
fn the_stops_under_the_table_end_the_stroke() {
    let n = numbers();
    let f = |k: &str| n[k].as_f64().unwrap();
    let (stroke, stop_z) = (f("stroke"), f("stop_z"));
    let mut doc = load();
    let saw = tab_named(&doc, "veneer saw");
    let (id, angle, offset0) = mate(&doc, saw, "stroke");
    let up = n["mates"]["stroke"]["up"].as_f64().unwrap();
    let at = |doc: &mut Document, lift: f64| {
        doc.preview_assembly(saw, id, angle, offset0 + up * lift * IN)
            .unwrap()
    };
    // The bottom rail's top is 5.5 in above the stiles' feet (build.py HORN, RAIL_H).
    let rail_top = |r: &AssemblyResult| z(body(r, "sash assembly / sash")).0 + 5.5;
    let top = at(&mut doc, stroke);
    let (rlo, rhi) = body(&top, "sash assembly / sash").bounds().unwrap();
    for side in ["left", "right"] {
        let name = format!("stop, {side}");
        let (lo, hi) = body(&top, &name).bounds().unwrap();
        eprintln!(
            "{name}: underside {:.3} in, the rail's top {:.3} at the top of the stroke",
            lo.z / IN,
            rail_top(&top)
        );
        assert!((lo.z / IN - stop_z).abs() < 1e-6, "{name}: {}", lo.z / IN);
        assert!(
            (rail_top(&top) - stop_z).abs() < 1e-6,
            "the rail meets {name}"
        );
        // Over the rail: inside the sash front to back, and between the stiles.
        assert!(lo.y >= rlo.y - 1e-6 && hi.y <= rhi.y + 1e-6, "{name} in y");
        assert!(
            lo.x >= rlo.x + IN - 1e-6 && hi.x <= rhi.x - IN + 1e-6,
            "{name} in x"
        );
    }
    // A quarter inch further and the rail is in both blocks.
    let past = hits(&at(&mut doc, stroke + 0.25));
    eprintln!("a quarter inch past the top: {past:?}");
    for side in ["left", "right"] {
        let name = format!("stop, {side}");
        assert!(
            past.iter().any(|(a, b, _)| *a == name || *b == name),
            "{name} stops the sash: {past:?}"
        );
    }
}

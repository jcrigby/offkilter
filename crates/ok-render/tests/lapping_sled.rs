//! The lapping sled (examples/lapping-sled): a block with abrasive on
//! the middle of its underside riding two steel rails over a sheet of
//! veneer. The block at the middle and both ends of its run, clear of
//! everything; the paper's face at the rails' own thickness above the
//! base whatever the paper's is; the paper off the rails and across the
//! veneer; the stops under it; and how little the block bows.
//! Every number prints (`--nocapture`).

use ok_brep::{BoolOp, Solid};
use ok_model::{AssemblyResult, Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/lapping-sled")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/lapping_sled.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    serde_json::from_str(&std::fs::read_to_string(dir().join("out/lapping_sled.json")).unwrap())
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

fn bounds(r: &AssemblyResult, name: &str) -> ([f64; 3], [f64; 3]) {
    let s: &Solid = &r
        .bodies
        .iter()
        .find(|b| b.name == name)
        .unwrap_or_else(|| panic!("no body {name}"))
        .solid;
    let (lo, hi) = s.bounds().unwrap();
    ([lo.x, lo.y, lo.z], [hi.x, hi.y, hi.z])
}

/// Pairs of bodies that overlap by more than a sliver, with the volume.
/// The block and its paper move together and are skipped.
fn hits(r: &AssemblyResult) -> Vec<(String, String, f64)> {
    let moving = |n: &str| n == "block" || n == "paper";
    let mut out = Vec::new();
    for i in 0..r.bodies.len() {
        for j in i + 1..r.bodies.len() {
            let (a, b) = (&r.bodies[i], &r.bodies[j]);
            if moving(&a.name) && moving(&b.name) {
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

#[test]
fn the_block_runs_the_rails_from_end_to_end_over_the_veneer_and_both_stops() {
    let n = numbers();
    let mut doc = load();
    let ends = (
        n["ends"][0].as_f64().unwrap(),
        n["ends"][1].as_f64().unwrap(),
    );
    let mid = bounds(&assembly(&mut doc, "lapping sled"), "block");
    for (pose, along) in [
        ("lapping sled, near end", ends.0),
        ("lapping sled", 0.0),
        ("lapping sled, far end", ends.1),
    ] {
        let r = assembly(&mut doc, pose);
        let (blo, bhi) = bounds(&r, "block");
        assert!((blo[1] - mid.0[1] - along).abs() < 1e-6, "{pose}");
        let (base_lo, base_hi) = bounds(&r, "base");
        assert!(
            blo[1] >= base_lo[1] - 1e-6 && bhi[1] <= base_hi[1] + 1e-6,
            "{pose}: the block stays on the sled"
        );
        let bad = hits(&r);
        assert!(bad.is_empty(), "{pose}: {bad:?}");
    }
    // At each end the block is right off the veneer and past the stop.
    let (vlo, vhi) = bounds(&assembly(&mut doc, "lapping sled"), "veneer");
    let near = assembly(&mut doc, "lapping sled, near end");
    let far = assembly(&mut doc, "lapping sled, far end");
    let (near_block, near_stop) = (bounds(&near, "block"), bounds(&near, "stop, near"));
    let (far_block, far_stop) = (bounds(&far, "block"), bounds(&far, "stop, far"));
    eprintln!(
        "the block runs from {:.1} before the veneer to {:.1} past it",
        vlo[1] - near_block.1[1],
        far_block.0[1] - vhi[1]
    );
    assert!(near_block.1[1] < near_stop.0[1] && far_block.0[1] > far_stop.1[1]);
}

#[test]
fn the_veneer_ends_as_thick_as_the_rails_whatever_the_paper_is() {
    let n = numbers();
    let f = |k: &str| n[k].as_f64().unwrap();
    let (rail_t, paper_t) = (f("rail_t"), f("paper_t"));
    let mut doc = load();
    let r = assembly(&mut doc, "lapping sled");
    let (block_lo, block_hi) = bounds(&r, "block");
    let (paper_lo, paper_hi) = bounds(&r, "paper");
    let (veneer_lo, veneer_hi) = bounds(&r, "veneer");
    for side in ["left", "right"] {
        let (rlo, rhi) = bounds(&r, &format!("rail, {side}"));
        let (ulo, uhi) = bounds(&r, &format!("paper under rail, {side}"));
        // A rail is on a strip of the block's own paper, and the block's bare end is on the rail.
        assert!(ulo[2].abs() < 1e-6 && (uhi[2] - ulo[2] - paper_t).abs() < 1e-6);
        assert!((rlo[2] - uhi[2]).abs() < 1e-6 && (rhi[2] - rlo[2] - rail_t).abs() < 1e-6);
        assert!(
            (block_lo[2] - rhi[2]).abs() < 1e-6,
            "the block rides the {side} rail"
        );
        assert!(block_lo[0] <= rlo[0] + 1e-6 && block_hi[0] >= rhi[0] - 1e-6);
        // The paper stops short of the rail, so it does not grind it down.
        let gap = if side == "left" {
            paper_lo[0] - rhi[0]
        } else {
            rlo[0] - paper_hi[0]
        };
        eprintln!("the paper stops {gap:.1} short of the {side} rail");
        assert!(gap >= 3.0, "{gap}");
    }
    // The paper's face is the rails' thickness above the base: the paper's own thickness has cancelled.
    eprintln!(
        "block at {:.3}, paper {:.3} to {:.3}, veneer to {:.3}; rail {rail_t:.3}, paper {paper_t}",
        block_lo[2], paper_lo[2], paper_hi[2], veneer_hi[2]
    );
    assert!(
        (paper_hi[2] - block_lo[2]).abs() < 1e-6,
        "the paper is on the block"
    );
    assert!((paper_lo[2] - rail_t).abs() < 1e-6, "{}", paper_lo[2]);
    assert!(veneer_lo[2].abs() < 1e-6 && (veneer_hi[2] - rail_t).abs() < 1e-6);
    // It covers the veneer's whole width, and the stops are under it.
    assert!(paper_lo[0] <= veneer_lo[0] && paper_hi[0] >= veneer_hi[0]);
    for stop in ["stop, near", "stop, far"] {
        let top = bounds(&r, stop).1[2];
        assert!(
            (top - f("stop_t")).abs() < 1e-6 && top < paper_lo[2] - 0.5,
            "{stop}"
        );
    }
    // What there is to take off.
    eprintln!(
        "sawn {} to {:.3}: {:.2} to take off",
        f("sawn"),
        rail_t,
        f("sawn") - rail_t
    );
    assert!(f("sawn") > rail_t + 0.3);
}

#[test]
fn the_block_does_not_bow_enough_to_matter() {
    let n = numbers();
    let rail_t = n["rail_t"].as_f64().unwrap();
    let bow = |k: &str| n["bow"][k].as_f64().unwrap();
    for k in ["aluminium", "hard maple", "MDF"] {
        eprintln!(
            "{k}: {:.4} mm, {:.2} % of the veneer",
            bow(k),
            100.0 * bow(k) / rail_t
        );
    }
    assert!(bow("aluminium") < bow("hard maple") && bow("hard maple") < bow("MDF"));
    assert!(bow("aluminium") < rail_t / 500.0);
    assert!(bow("hard maple") < rail_t / 100.0);
    assert!(bow("MDF") > rail_t / 100.0, "MDF is the one to avoid");
}

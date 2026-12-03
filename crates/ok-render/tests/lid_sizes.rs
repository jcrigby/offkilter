//! The lid on paper at several sizes (examples/lid-sizes): one tab a
//! lid, the leaning half-ellipse tile trimmed to the lid's square.
//! Checked from the committed document and numbers: every lid has the
//! pieces and the wood the script wrote down, the wood is the square
//! less the gaps and no more, and a smaller tile puts more pieces in
//! the same lid.

use ok_model::{Document, TabId};
use serde_json::Value;
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/lid-sizes/out")
}

fn numbers() -> Value {
    serde_json::from_str(&std::fs::read_to_string(dir().join("lid_sizes.json")).unwrap()).unwrap()
}

#[test]
fn every_lid_is_its_square_less_the_gaps() {
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("lid_sizes.okpart")).unwrap())
            .unwrap();
    let n = numbers();
    let thick = n["thickness"].as_f64().unwrap();
    let lids = n["lids"].as_array().unwrap();
    assert_eq!(lids.len(), 7);
    for lid in lids {
        let side = lid["side"].as_f64().unwrap();
        let r = doc
            .regenerate_studio(TabId(lid["tab"].as_u64().unwrap() as u32), None)
            .unwrap();
        assert_eq!(r.bodies.len() as u64, lid["pieces"].as_u64().unwrap());
        let wood: f64 = r.bodies.iter().map(|b| b.solid.volume()).sum::<f64>() / thick;
        let want = lid["wood"].as_f64().unwrap();
        println!(
            "{} in at {}: {wood:.0} mm2 of {:.0}",
            lid["side_in"],
            lid["edge"],
            side * side
        );
        assert!((wood - want).abs() < 1e-6 * want);
        // The gaps and the border's bites take between a tenth and a fifth.
        assert!(wood < 0.92 * side * side && wood > 0.80 * side * side);
        for b in &r.bodies {
            b.solid.validate().unwrap();
        }
    }
}

#[test]
fn a_smaller_tile_means_more_pieces() {
    let n = numbers();
    let lids = n["lids"].as_array().unwrap();
    let pieces = |i: usize| lids[i]["pieces"].as_u64().unwrap();
    assert!(pieces(0) > pieces(1) && pieces(1) > pieces(2));
    assert!(pieces(3) > pieces(4) && pieces(4) > pieces(5));
    // The one between: 3.75 in at 9 mm, its tile 43 mm across.
    let mid = &lids[6];
    assert!((mid["side"].as_f64().unwrap() - 95.25).abs() < 1e-9);
    assert!((mid["across"].as_f64().unwrap() - 43.3).abs() < 0.05);
}

/// The sawing pattern: as many tiles as whole ones reach the chosen
/// square, and the outline lies with its longest size along x, where
/// the pattern says the grain runs.
#[test]
fn the_pattern_is_the_lids_tiles_with_the_grain_along_the_longest_size() {
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("lid_sizes.okpart")).unwrap())
            .unwrap();
    let n = numbers();
    let p = &n["pattern"];
    let r = doc
        .regenerate_studio(TabId(p["tab"].as_u64().unwrap() as u32), None)
        .unwrap();
    assert_eq!(r.bodies.len() as u64, p["tiles"].as_u64().unwrap());
    assert!(
        p["per_sheet"].as_u64().unwrap() * p["sheets"].as_u64().unwrap() >= r.bodies.len() as u64
    );
    let o: Vec<(f64, f64)> = p["outline"]
        .as_array()
        .unwrap()
        .iter()
        .map(|q| (q[0].as_f64().unwrap(), q[1].as_f64().unwrap()))
        .collect();
    // Shoelace: the outline is the tool's tile, and every whole tile on the lid is that tile
    // (the lid's is faceted a little more coarsely: a quarter of a percent under).
    let area = 0.5
        * (0..o.len())
            .map(|i| {
                let (a, b) = (o[i], o[(i + 1) % o.len()]);
                a.0 * b.1 - b.0 * a.1
            })
            .sum::<f64>();
    let want = p["area"].as_f64().unwrap();
    assert!((area - want).abs() < 1e-6 * want);
    let thick = n["thickness"].as_f64().unwrap();
    for b in &r.bodies {
        assert!((b.solid.volume() / thick - want).abs() < 5e-3 * want);
    }
    // The farthest pair of points is level, and is the length written.
    let mut far = (0.0, 0.0);
    for a in &o {
        for b in &o {
            let d = (a.0 - b.0).hypot(a.1 - b.1);
            if d > far.0 {
                far = (d, (a.1 - b.1).abs());
            }
        }
    }
    println!(
        "tile {:.2} long, {area:.1} mm2, {} of them",
        far.0,
        r.bodies.len()
    );
    assert!((far.0 - p["long"].as_f64().unwrap()).abs() < 1e-9 && far.1 < 1e-9);
}

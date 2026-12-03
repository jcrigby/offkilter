//! The tile's positive and negative (examples/tile-gauge): the print
//! that measures the printer before the Spectre tile is fixed as a
//! standard. Checked from the committed document and numbers: the
//! positive is the stick sled's tile at a quarter inch, less its
//! dots; the negative is a plate with that tile's pocket a tenth off
//! it all round and two slots through it; the L's arms are the sizes
//! given; the tile goes into its pocket touching nothing; and each
//! marked pair is a place a micrometer sits square, the size across
//! worked again here from the outline.

use ok_brep::{BoolOp, Solid};
use ok_model::{Document, TabId};
use serde_json::Value;
use std::f64::consts::PI;
use std::path::PathBuf;

type P2 = (f64, f64);

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/tile-gauge")
}

fn load() -> Document {
    Document::from_json(&std::fs::read_to_string(dir().join("out/tile_gauge.okpart")).unwrap())
        .unwrap()
}

fn json(path: PathBuf) -> Value {
    serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap()
}

fn numbers() -> Value {
    json(dir().join("out/tile_gauge.json"))
}

fn f(v: &Value) -> f64 {
    v.as_f64().unwrap()
}

fn points(v: &Value) -> Vec<P2> {
    v.as_array()
        .unwrap()
        .iter()
        .map(|q| (f(&q[0]), f(&q[1])))
        .collect()
}

fn tab(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn body(doc: &mut Document, name: &str) -> Solid {
    let r = doc.regenerate_studio(tab(doc, name), None).unwrap();
    assert!(
        r.statuses.iter().all(|f| f.error.is_none()),
        "{name}: {:?}",
        r.statuses
    );
    assert_eq!(r.bodies.len(), 1, "{name}");
    r.bodies[0].solid.validate().unwrap();
    r.bodies[0].solid.clone()
}

/// What a piece's label takes out of it, about: its strokes' length by their width and depth. Strokes that meet
/// are counted twice there and their round ends not at all, so a volume is held to this within a little.
fn label(n: &Value, piece: &str) -> f64 {
    f(&n["labels"][piece][1]) * f(&n["letter"][1]) * f(&n["letter"][2])
}

fn area(p: &[P2]) -> f64 {
    let m = p.len();
    (0..m)
        .map(|i| p[i].0 * p[(i + 1) % m].1 - p[(i + 1) % m].0 * p[i].1)
        .sum::<f64>()
        .abs()
        / 2.0
}

#[test]
fn the_positive_is_the_sled_s_tile_and_the_negative_its_pocket() {
    let n = numbers();
    let sled = json(dir().join("../stick-sled/out/sled.json"));
    let tile = points(&n["tile"]["outline"]);
    let thick = f(&n["thick"]);
    // the same tile: its area, its edge, its gap
    assert!((area(&tile) - f(&sled["tile"]["area"])).abs() < 0.01);
    assert!((f(&n["edge"]) - f(&sled["edge"])).abs() < 1e-9 && (f(&n["gap"]) - 0.7).abs() < 1e-9);
    assert!((thick - 6.35).abs() < 1e-9);
    // The first print came out small everywhere, holes and outsides alike: shrinkage. So this one is drawn 0.4 %
    // up across the bed and nothing else is changed.
    let scale = f(&n["scale"]);
    assert!((scale - 1.004).abs() < 1e-9);
    assert!(f(&n["comp_out"]) == 0.0 && f(&n["comp_in"]) == 0.0);

    let mut doc = load();
    let dot = (f(&n["dot"][0]), f(&n["dot"][1]));
    let dots = f(&n["dots"]) * PI * (dot.0 / 2.0).powi(2) * dot.1;
    let pos = body(&mut doc, "Tile, the positive");
    let want = area(&tile) * scale * scale * thick - dots - label(&n, "Tile, the positive");
    println!("positive {:.1} mm3, {want:.1} by its outline", pos.volume());
    assert!((pos.volume() - want).abs() < 0.002 * want);

    let pocket = points(&n["pocket"]["outline"]);
    let plate = (
        f(&n["plate"][0][1]) - f(&n["plate"][0][0]),
        f(&n["plate"][1][1]) - f(&n["plate"][1][0]),
    );
    let slot = f(&n["slot"][0]) * f(&n["slot"][1]);
    let neg = body(&mut doc, "Pocket plate, the negative");
    let want = (plate.0 * plate.1 - area(&pocket) - 2.0 * slot) * scale * scale * thick
        - label(&n, "Pocket plate, the negative");
    println!(
        "negative {:.1} mm3, {want:.1} by its outlines",
        neg.volume()
    );
    assert!((neg.volume() - want).abs() < 0.002 * want);
    // the pocket is the tile a tenth bigger all round: every point of it that far from the tile, and its area
    // the tile's and a band that wide
    let fit = f(&n["fit"]);
    for q in &pocket {
        let near = tile
            .iter()
            .map(|t| ((q.0 - t.0).powi(2) + (q.1 - t.1).powi(2)).sqrt())
            .fold(f64::MAX, f64::min);
        assert!((fit - 0.02..fit + 0.05).contains(&near), "{near}");
    }
    assert!(area(&pocket) > area(&tile) + 0.9 * fit * 150.0);
    // and the tile lies in it touching nothing
    let both = ok_brep::boolean(&pos, &neg, BoolOp::Intersection)
        .map(|s| s.volume().abs())
        .unwrap_or(0.0);
    assert!(both < 1e-6, "the tile is {both} mm3 into its plate");
    // it fits a 256 mm bed many times over
    assert!(plate.0 < 120.0 && plate.1 < 80.0);
}

#[test]
fn the_l_has_a_length_and_a_width_each_way() {
    let n = numbers();
    let mut doc = load();
    let l = body(&mut doc, "L gauge");
    let (long, wide, thick) = (f(&n["arm"][0]), f(&n["arm"][1]), f(&n["thick"]));
    assert!((long - 40.0).abs() < 1e-9 && (wide - 10.0).abs() < 1e-9);
    let scale = f(&n["scale"]);
    let want = (long * wide + (long - wide) * wide) * scale * scale * thick - label(&n, "L gauge");
    assert!((l.volume() - want).abs() < 2e-3 * want);
    // it says which arm lay along X, and every piece says which print it is
    assert_eq!(n["labels"]["L gauge"][0].as_str().unwrap(), "X Y P2");
    assert_eq!(n["labels"]["Tile, the positive"][0].as_str().unwrap(), "P2");
    assert_eq!(
        n["labels"]["Pocket plate, the negative"][0]
            .as_str()
            .unwrap(),
        "P2 X-> S1 S2"
    );
    assert_eq!(f(&n["print"]) as usize, 2);
    let (lo, hi) = l.bounds().unwrap();
    assert!((hi.x - lo.x - long * scale).abs() < 1e-3 && (hi.y - lo.y - long * scale).abs() < 1e-3);
    // an L pushed up is six sides and two ends; its labels add to them
    assert!(l.faces.len() > 8);
}

#[test]
fn each_marked_pair_is_square_under_a_micrometer() {
    let n = numbers();
    let tile = points(&n["tile"]["outline"]);
    let pairs = n["pairs"].as_array().unwrap();
    assert_eq!(pairs.len(), 3);
    // one dot for the first pair, two for the second, three for the third, at each of its two places
    assert_eq!(f(&n["dots"]) as usize, 2 * (1 + 2 + 3));
    let mut seen: Vec<f64> = Vec::new();
    for p in pairs {
        let deg = f(&p["deg"]);
        let d = (deg.to_radians().cos(), deg.to_radians().sin());
        // between two flat anvils square to d, the tile is as wide as the pair says
        let along: Vec<f64> = tile.iter().map(|q| q.0 * d.0 + q.1 * d.1).collect();
        let (hi, lo) = (
            along.iter().cloned().fold(f64::MIN, f64::max),
            along.iter().cloned().fold(f64::MAX, f64::min),
        );
        assert!((hi - lo - f(&p["across"])).abs() < 1e-3);
        // and the two places touched are opposite each other: well within an anvil, so it does not rock
        let (a, b) = (
            (f(&p["a"][0]), f(&p["a"][1])),
            (f(&p["b"][0]), f(&p["b"][1])),
        );
        let aside = (a.0 - b.0) * -d.1 + (a.1 - b.1) * d.0;
        println!("{deg:.2} deg: {:.3} across, {aside:.3} aside", hi - lo);
        assert!(aside.abs() < 0.05 && aside.abs() < f(&n["anvil"]) / 4.0);
        // no two pairs measure nearly the same way
        for o in &seen {
            let apart = (deg - o).abs().min(180.0 - (deg - o).abs());
            assert!(apart >= 25.0);
        }
        seen.push(deg);
    }
}

#[test]
fn the_one_plate_is_the_same_three_laid_apart_on_the_bed() {
    let n = numbers();
    let mut doc = load();
    let single: Vec<f64> = [
        "Tile, the positive",
        "Pocket plate, the negative",
        "L gauge",
    ]
    .iter()
    .map(|t| body(&mut doc, t).volume())
    .collect();
    let r = doc
        .regenerate_studio(tab(&doc, "All three, one plate to print"), None)
        .unwrap();
    assert!(r.statuses.iter().all(|f| f.error.is_none()));
    let laid: Vec<Solid> = r.bodies.iter().map(|b| b.solid.clone()).collect();
    assert_eq!(laid.len(), 3);
    for (s, want) in laid.iter().zip(&single) {
        s.validate().unwrap();
        assert!((s.volume() - want).abs() < 1e-3 * want);
        // flat on the bed, a quarter inch up
        let (lo, hi) = s.bounds().unwrap();
        assert!(lo.z.abs() < 1e-9 && (hi.z - f(&n["thick"])).abs() < 1e-9);
    }
    // apart: no two boxes within 5 mm of each other, so they print as three
    for i in 0..3 {
        for j in i + 1..3 {
            let ((a0, a1), (b0, b1)) = (laid[i].bounds().unwrap(), laid[j].bounds().unwrap());
            let gap = (b0.x - a1.x)
                .max(a0.x - b1.x)
                .max(b0.y - a1.y)
                .max(a0.y - b1.y);
            assert!(gap >= 5.0, "{i} and {j} are {gap} apart");
        }
    }
    assert!(f(&n["bed"][0]) < 200.0 && f(&n["bed"][1]) < 200.0);
}

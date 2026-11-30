//! The tile pantograph (examples/tile-pantograph): a 3 to 1 reducing
//! pantograph that carries the owner's router round the Spectre tile,
//! its wooden parts all rectangles of glued-up plywood and its pivots
//! the owner's 20 mm round rail. Checked from the committed document
//! and numbers: the linkage is a pantograph, and the bit is a third of
//! the way from the fixed pivot to the follower wherever the follower
//! is put, worked here by other code; every wooden part is what a rip
//! and a chop make, the size the cut list says; no part is in another
//! as drawn, and the check can tell; the rail on hand is enough; the
//! pattern is the sled's tile three times over and the follower three
//! times the bit; and the build's own try of every place round the
//! three patterns found nothing within 10 mm of anything.

use ok_brep::{BoolOp, Solid};
use ok_model::{Document, TabId};
use serde_json::Value;
use std::f64::consts::PI;
use std::path::PathBuf;

type P2 = (f64, f64);

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/tile-pantograph")
}

fn load() -> Document {
    Document::from_json(&std::fs::read_to_string(dir().join("out/pantograph.okpart")).unwrap())
        .unwrap()
}

fn json(path: PathBuf) -> Value {
    serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap()
}

fn numbers() -> Value {
    json(dir().join("out/pantograph.json"))
}

fn f(v: &Value) -> f64 {
    v.as_f64().unwrap()
}

fn pair(v: &Value) -> P2 {
    (f(&v[0]), f(&v[1]))
}

fn tab(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn bodies_of(doc: &mut Document, name: &str) -> Vec<Solid> {
    let r = doc.regenerate_studio(tab(doc, name), None).unwrap();
    assert!(
        r.statuses.iter().all(|f| f.error.is_none()),
        "{name}: {:?}",
        r.statuses
    );
    r.bodies
        .iter()
        .map(|b| {
            b.solid.validate().unwrap();
            b.solid.clone()
        })
        .collect()
}

fn overlap(a: &Solid, b: &Solid) -> f64 {
    ok_brep::boolean(a, b, BoolOp::Intersection)
        .map(|s| s.volume().abs())
        .unwrap_or(0.0)
}

fn dist(p: P2, q: P2) -> f64 {
    ((p.0 - q.0).powi(2) + (p.1 - q.1).powi(2)).sqrt()
}

/// The linkage, solved here for a place of the follower: the elbow A on the left of the line from the pivot to the
/// follower, arm 2's direction, and the bit. `router` and `follower` are each (along its link, aside), aside
/// taken to the left of arm 2's direction when `side` is 1.
fn solve(arm: f64, router: P2, follower: P2, side: f64, at: P2) -> Option<(P2, P2, P2)> {
    let (fa, fnn) = (follower.0, side * follower.1);
    let reach = fa.hypot(fnn);
    let d = at.0.hypot(at.1);
    if !((arm - reach).abs() < d && d < arm + reach) {
        return None;
    }
    let c = (arm * arm + d * d - reach * reach) / (2.0 * arm * d);
    let th = at.1.atan2(at.0) + c.clamp(-1.0, 1.0).acos();
    let a = (arm * th.cos(), arm * th.sin());
    let w = (at.0 - a.0, at.1 - a.1);
    let u2 = (
        (w.0 * fa + w.1 * fnn) / (reach * reach),
        (w.1 * fa - w.0 * fnn) / (reach * reach),
    );
    let left = (-u2.1, u2.0);
    let b = (a.0 / 3.0, a.1 / 3.0);
    let p = (b.0 + u2.0 * arm / 3.0, b.1 + u2.1 * arm / 3.0);
    let bit = (
        p.0 + u2.0 * router.0 + left.0 * side * router.1,
        p.1 + u2.1 * router.0 + left.1 * side * router.1,
    );
    Some((a, u2, bit))
}

#[test]
fn the_bit_is_a_third_of_the_way_to_the_follower_wherever_the_follower_is() {
    let n = numbers();
    let (arm, router, follower) = (f(&n["arm"]), pair(&n["router_at"]), pair(&n["follower_at"]));
    // the follower is three times as far past its arm's end as the router is past its link's pivot, both ways
    assert!(
        (follower.0 - arm - 3.0 * router.0).abs() < 1e-9
            && (follower.1 - 3.0 * router.1).abs() < 1e-9
    );
    assert!((f(&n["ratio"]) - 1.0 / 3.0).abs() < 1e-12);
    // as drawn: B a third along arm 1, the four pivots a parallelogram, the follower where arm 2 puts it
    let d = &n["drawn"];
    let (o, a, b, c, p) = (
        pair(&d["O"]),
        pair(&d["A"]),
        pair(&d["B"]),
        pair(&d["C"]),
        pair(&d["P"]),
    );
    let (bit, fol) = (pair(&d["bit"]), pair(&d["follower"]));
    assert!(dist(o, (0.0, 0.0)) < 1e-9 && (dist(o, a) - arm).abs() < 1e-3);
    assert!(dist(b, (a.0 / 3.0, a.1 / 3.0)) < 1e-3);
    assert!((dist(a, c) - arm / 3.0).abs() < 1e-3 && (dist(b, p) - arm / 3.0).abs() < 1e-3);
    assert!(
        dist((p.0 - b.0, p.1 - b.1), (c.0 - a.0, c.1 - a.1)) < 1e-3,
        "B to P is A to C"
    );
    assert!(dist(bit, (fol.0 / 3.0, fol.1 / 3.0)) < 1e-3);
    // and everywhere: round each of the three patterns, the follower's centre its radius off the pattern's wall
    let tile: Vec<P2> = n["tile"]["outline"]
        .as_array()
        .unwrap()
        .iter()
        .map(pair)
        .collect();
    let half = f(&n["follower_d"]) / 2.0;
    let (mut worst, mut elbow, mut tried) = (0.0f64, (f64::MAX, f64::MIN), 0);
    for centre in n["centres"].as_array().unwrap().iter().map(pair) {
        for i in (0..tile.len()).step_by(5) {
            let (q0, q1) = (
                tile[(i + tile.len() - 1) % tile.len()],
                tile[(i + 1) % tile.len()],
            );
            let t = (q1.0 - q0.0, q1.1 - q0.1);
            let ln = t.0.hypot(t.1);
            for sign in [1.0, -1.0] {
                // whichever way round the outline runs, one of the two normals is outward: try both sides of the wall
                let at = (
                    centre.0 + 3.0 * tile[i].0 + sign * half * t.1 / ln,
                    centre.1 + 3.0 * tile[i].1 - sign * half * t.0 / ln,
                );
                // the router is toward its link's face, which is on the side of arm 2 that arm 1 points to
                let mut got = None;
                for side in [1.0, -1.0] {
                    if let Some((a, u2, bit)) = solve(arm, router, follower, side, at) {
                        let toward = -u2.1 * a.0 + u2.0 * a.1;
                        if (toward > 0.0) == (side > 0.0) {
                            got = Some((a, u2, bit));
                        }
                    }
                }
                let (a, u2, bit) = got.expect("the follower reaches it");
                worst = worst.max(dist(bit, (at.0 / 3.0, at.1 / 3.0)));
                let cos = -(a.0 * u2.0 + a.1 * u2.1) / arm;
                let e = cos.clamp(-1.0, 1.0).acos().to_degrees();
                elbow = (elbow.0.min(e), elbow.1.max(e));
                tried += 1;
            }
        }
    }
    println!("{tried} places round the three patterns: the bit is off a third of the follower by {worst:.1e} mm at most; the elbow opens {:.0} to {:.0} deg", elbow.0, elbow.1);
    assert!(tried > 500 && worst < 1e-9);
    assert!(
        elbow.0 > 45.0 && elbow.1 < 135.0,
        "the linkage is never near folded or straight"
    );
    let s = &n["sweep"];
    assert!(
        f(&s["off"]) < 1e-9
            && f(&s["elbow"][0]) >= elbow.0 - 1.0
            && f(&s["elbow"][1]) <= elbow.1 + 1.0
    );
}

#[test]
fn every_wooden_part_is_what_a_rip_and_a_chop_make() {
    let n = numbers();
    let mut doc = load();
    let ply = f(&n["ply"]);
    let cut = |part: &str| -> (f64, f64, f64) {
        let row = n["cutlist"]
            .as_array()
            .unwrap()
            .iter()
            .find(|r| r["part"].as_str() == Some(part))
            .unwrap_or_else(|| panic!("no {part} in the cut list"));
        (f(&row["layers"]), f(&row["long"]), f(&row["wide"]))
    };
    // a rectangle of so many layers, so long and so wide: the part's volume is that and nothing else
    for (tab_name, part, less) in [
        ("Arm 1", "arm 1", 0.0),
        ("Arm 2", "arm 2", 0.0),
        ("Router link", "router link", 0.0),
        ("Packing", "packing", 0.0),
        ("Fourth link", "fourth link", 0.0),
        ("Post", "post", 0.0),
        ("Keeper bar", "keeper bar", 0.5),
        (
            "Follower block",
            "follower block",
            PI * (f(&n["follower_d"]) / 2.0 + 0.05).powi(2) * f(&n["low_h"]),
        ),
    ] {
        let found = bodies_of(&mut doc, tab_name);
        assert_eq!(found.len(), 1, "{tab_name}");
        let (layers, long, wide) = cut(part);
        // the keeper bar is drawn one layer thick and two wide: the same piece, the other way up
        // less its bolt holes: so many, so wide, through it (or, in the post, as deep as the lag screws' pilots)
        let (drilled, holes) = match n["holes"].get(tab_name) {
            Some(h) => {
                let count = h["at"].as_array().unwrap().len();
                let deep = if tab_name == "Post" {
                    f(&n["hardware"]["lag_in"])
                } else {
                    f(&h["through"])
                };
                (count as f64 * PI * (f(&h["d"]) / 2.0).powi(2) * deep, count)
            }
            None => (0.0, 0),
        };
        let want = if less == 0.5 {
            long * wide * ply
        } else {
            layers * ply * long * wide - less - drilled
        };
        let got = found[0].volume();
        println!("{part}: {layers} layers, {long:.1} x {wide:.1}: {got:.0} mm3, {want:.0} by the cut list");
        assert!((got - want).abs() < 0.002 * want, "{part}");
        // and but for the follower's hole and the bolts' it is a box: six flat faces, nothing curved
        if part != "follower block" && holes == 0 {
            assert_eq!(found[0].faces.len(), 6, "{part}");
        } else if holes > 0 {
            assert!(found[0].faces.len() > 6 + holes, "{part}");
        }
    }
    // the V: two wedges, each half of a square stick of two layers, as long as the stick is square
    let wedges = bodies_of(&mut doc, "Router's V");
    assert_eq!(wedges.len(), 2);
    let side = f(&n["wedge"]);
    assert!((side - 2.0 * ply).abs() < 1e-9);
    for w in &wedges {
        assert!((w.volume() - side * side / 2.0 * side).abs() < 0.002 * w.volume());
        assert_eq!(w.faces.len(), 5, "a wedge is a triangle pushed up");
    }
    // the router lies in that V with its axis where the numbers say: on the line of the link's pivots, less a hair
    let r = &n["router"];
    assert!((f(&r["v_axis"]) - f(&r["d"]) / 2.0 * 2f64.sqrt()).abs() < 1e-9);
    // The router link's supports stand on one layer of packing: a support alone puts its shaft 31 mm off the
    // face, the V's axis is 50 off its corner, and with the packing the two are within a tenth.
    assert!((f(&n["rl_off"]) - (f(&n["sk"][2]) + ply)).abs() < 1e-9);
    assert!((f(&n["router_at"][1]) - (f(&n["rl_off"]) - f(&r["v_axis"]))).abs() < 1e-9);
    assert!(f(&n["router_at"][1]) < 0.1);
    // The bolts. A block's four holes are 40 x 40 and a block has four; a support has two. Six blocks on arm 1 and
    // two on the fourth link, three supports each on arm 2 and the router link, two on the post.
    let count = |part: &str| n["holes"][part]["at"].as_array().unwrap().len();
    assert_eq!(
        (
            count("Arm 1"),
            count("Fourth link"),
            count("Arm 2"),
            count("Router link"),
            count("Packing"),
            count("Post")
        ),
        (24, 8, 6, 6, 6, 4)
    );
    for part in [
        "Arm 1",
        "Fourth link",
        "Arm 2",
        "Router link",
        "Packing",
        "Post",
    ] {
        // wood as wide as the hole, at least, between any hole and the beam's edge
        assert!(
            f(&n["holes"][part]["edge"]) >= f(&n["holes"][part]["d"]),
            "{part}"
        );
    }
    // a bolt into a block has 8 mm of thread in it or more and is not so long as to come out of its top
    for (part, layers) in [("Arm 1", 2.0), ("Fourth link", 1.0)] {
        let bolt = n["holes"][part]["bolt"].as_str().unwrap();
        let long: f64 = bolt.trim_start_matches("M6 x ").parse().unwrap();
        let inside = long - layers * ply - 1.6;
        assert!(
            (8.0..f(&n["blk"][2])).contains(&inside),
            "{part}: {inside} in the block"
        );
    }
    // the callipers' sizes: a support 50.8 tall with its shaft at 31, a block 50.1 long
    assert!((f(&n["sk"][3]) - 50.8).abs() < 0.1 && (f(&n["sk"][2]) - 31.0).abs() < 0.1);
    assert!((f(&n["blk"][1]) - 50.1).abs() < 0.1);
    assert!(f(&n["router_at"][1]) >= 0.0 && f(&n["router_at"][1]) < 6.0);
}

#[test]
fn no_part_is_in_another_as_drawn_and_the_check_can_tell() {
    let n = numbers();
    let mut doc = load();
    let mut all: Vec<(String, Solid)> = Vec::new();
    for name in n["bodies"].as_object().unwrap().keys() {
        if name.ends_with("to print") {
            continue;
        }
        for s in bodies_of(&mut doc, name) {
            all.push((name.clone(), s));
        }
    }
    let (mut worst, mut tried) = ((0.0f64, String::new()), 0);
    for i in 0..all.len() {
        let (alo, ahi) = all[i].1.bounds().unwrap();
        for j in i + 1..all.len() {
            let (blo, bhi) = all[j].1.bounds().unwrap();
            if alo.x >= bhi.x
                || blo.x >= ahi.x
                || alo.y >= bhi.y
                || blo.y >= ahi.y
                || alo.z >= bhi.z
                || blo.z >= ahi.z
            {
                continue;
            }
            tried += 1;
            let v = overlap(&all[i].1, &all[j].1);
            // the bit is half a millimetre into the board under the work: that is the cut
            let cutting = (all[i].0 == "Router" && all[j].0 == "Work")
                || (all[i].0 == "Work" && all[j].0 == "Router");
            if cutting {
                assert!(v < 6.0, "the bit is {v} mm3 into the work");
                continue;
            }
            if v > worst.0 {
                worst = (v, format!("{} and {}", all[i].0, all[j].0));
            }
        }
    }
    println!(
        "{} bodies, {tried} pairs near each other: the most any two share is {:.3} mm3 ({})",
        all.len(),
        worst.0,
        worst.1
    );
    assert!(all.len() >= 40 && tried >= 30);
    assert!(worst.0 < 1.0, "{} share {}", worst.1, worst.0);
    // the check can tell: arm 1 let down to the low links' height is in them
    let arm1 = &all.iter().find(|b| b.0 == "Arm 1").unwrap().1;
    let down = arm1.transformed(&ok_brep::Transform::translation(ok_math::Vec3::new(
        0.0, 0.0, -60.0,
    )));
    let hit: f64 = all
        .iter()
        .filter(|b| b.0 == "Arm 2" || b.0 == "Router link" || b.0 == "Post")
        .map(|b| overlap(&down, &b.1))
        .sum();
    println!(
        "as a check: arm 1 let down 60 mm shares {hit:.0} mm3 with the low links and the post"
    );
    assert!(hit > 1000.0);
    // the links are at two heights, a washer apart: the low ones under the high ones
    let z = &n["z"];
    let (low, high) = (pair(&z["low"]), pair(&z["high"]));
    assert!((high.0 - low.1 - f(&n["washer"])).abs() < 1e-9);
    for (name, lvl) in [("Router link", low), ("Arm 2", low), ("Arm 1", high)] {
        let (lo, hi) = all
            .iter()
            .find(|b| b.0 == name)
            .unwrap()
            .1
            .bounds()
            .unwrap();
        assert!(
            (lo.z - lvl.0).abs() < 1e-6 && (hi.z - lvl.1).abs() < 1e-6,
            "{name}"
        );
    }
    // and the low links clear the work by room for a hold-down
    assert!(low.0 - (f(&z["spoil"]) + f(&z["tile"])) >= 40.0);
}

#[test]
fn the_rail_on_hand_is_enough_and_the_sweep_found_nothing_near() {
    let n = numbers();
    let mut doc = load();
    let (supports, blocks, shafts) = (
        bodies_of(&mut doc, "Supports SK20"),
        bodies_of(&mut doc, "Blocks SC20UU"),
        bodies_of(&mut doc, "Shafts"),
    );
    assert_eq!((supports.len(), blocks.len(), shafts.len()), (8, 8, 5));
    assert_eq!(n["used"][0].as_f64().unwrap() as usize, supports.len());
    assert!(f(&n["used"][0]) <= f(&n["on_hand"][0]) && f(&n["used"][1]) <= f(&n["on_hand"][1]));
    let mut total = 0.0;
    for s in &shafts {
        let (lo, hi) = s.bounds().unwrap();
        total += hi.z - lo.z;
        assert!((hi.x - lo.x - f(&n["shaft_d"])).abs() < 0.2);
    }
    println!(
        "8 supports, 8 blocks, five shafts {total:.0} mm in all of {} on hand",
        n["on_hand"][2]
    );
    assert!((total - f(&n["used"][2])).abs() < 1e-6 && total < f(&n["on_hand"][2]) / 4.0);
    // two collars carry the low links from arm 1
    assert_eq!(bodies_of(&mut doc, "Collars").len(), 2);
    // the build tried every place round the three patterns
    let s = &n["sweep"];
    println!(
        "the build's own sweep: {} places, nothing nearer than {:.1} mm ({}); with two beams on the wrong side {} are {:.1} apart",
        s["places"], f(&s["least"]), s["least_between"], s["wrong_between"], f(&s["wrong_side"])
    );
    assert!(
        s["places"].as_u64().unwrap() > 200 && f(&s["least"]) >= 10.0 && f(&s["wrong_side"]) < 0.0
    );
    // how true it is, summed again
    let t = &n["true"];
    let rod_i = PI * f(&n["follower_d"]).powi(4) / 64.0;
    let bends = f(&t["hand"]) * f(&t["rod"]).powi(3) / (3.0 * 200000.0 * rod_i);
    assert!((bends - f(&t["rod_bends"])).abs() < 1e-9);
    let all = 5.0 * f(&n["play"]) + f(&t["print_off"]) / 3.0 + bends / 3.0;
    assert!((all - f(&t["all"])).abs() < 1e-9 && all < 0.25);
}

#[test]
fn the_pattern_is_the_sled_s_tile_three_times_over_and_the_follower_three_times_the_bit() {
    let n = numbers();
    let sled = json(dir().join("../stick-sled/out/sled.json"));
    let mut doc = load();
    assert!(
        (f(&n["bit"]) - f(&sled["bit"])).abs() < 1e-9
            && (f(&n["follower_d"]) - 3.0 * f(&n["bit"])).abs() < 1e-9
    );
    assert!((f(&n["follower_d"]) - 9.525).abs() < 1e-9, "a 3/8 in rod");
    let ours = n["tile"]["outline"].as_array().unwrap();
    let theirs = sled["tile"]["outline"].as_array().unwrap();
    assert_eq!(ours.len(), theirs.len());
    for (a, b) in ours.iter().zip(theirs.iter()) {
        assert!(dist(pair(a), pair(b)) < 1e-3);
    }
    // the plate to print: its floor, and the tile nine times its area standing off it
    let plate = bodies_of(&mut doc, "Pattern plate, to print").remove(0);
    let p: Vec<f64> = n["plate"].as_array().unwrap().iter().map(f).collect();
    let area = f(&sled["tile"]["area"]);
    let want = p[0] * p[0] * p[1] + 9.0 * area * p[2];
    println!("the pattern plate: {:.0} mm3, {want:.0} for a {} square floor and nine times the tile's {area:.1} mm2", plate.volume(), p[0]);
    assert!((plate.volume() - want).abs() < 0.002 * want);
    let (lo, hi) = plate.bounds().unwrap();
    assert!(
        hi.x - lo.x <= 250.0 && (hi.z - lo.z - p[1] - p[2]).abs() < 1e-6,
        "it fits a 256 mm bed"
    );
    // the follower, its radius outside the pattern at its furthest, is still on the plate
    assert!(3.0 * f(&n["tile"]["swing"]) + f(&n["follower_d"]) <= p[0] / 2.0);
    // three plates side by side, and the work a third of the way out: three tiles to a set-up
    let centres: Vec<P2> = n["centres"].as_array().unwrap().iter().map(pair).collect();
    let work: Vec<P2> = n["work"].as_array().unwrap().iter().map(pair).collect();
    assert_eq!(centres.len(), 3);
    for (c, w) in centres.iter().zip(work.iter()) {
        assert!(dist(*w, (c.0 / 3.0, c.1 / 3.0)) < 1e-9);
    }
    assert!((centres[1].0 - centres[0].0 - p[0]).abs() < 1e-9);
    let tiles = bodies_of(&mut doc, "Work");
    assert_eq!(tiles.len(), 4, "a spoilboard and three tiles");
    for t in &tiles[1..] {
        assert!((t.volume() - area * f(&n["z"]["tile"])).abs() < 0.002 * t.volume());
    }
    // the roughing sleeve leaves a third of its wall on the tile
    let sleeve = bodies_of(&mut doc, "Roughing sleeve, to print").remove(0);
    let (slo, shi) = sleeve.bounds().unwrap();
    let wall = (shi.x - slo.x - f(&n["follower_d"])) / 2.0;
    assert!(
        (f(&n["sleeve_leaves"]) - f(&n["sleeve"][0]) / 3.0).abs() < 1e-9
            && wall > f(&n["sleeve"][0]) - 0.1
    );
}

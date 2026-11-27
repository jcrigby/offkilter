//! The router positioner on round rail (examples/rail-positioner): the
//! owner's two sets of 20 mm rail carrying the Colt on two axes off one
//! plywood wall. Checked from the committed document and numbers: the
//! rail on hand is enough, to the support and the block; at the four
//! corners of the travel no part meets another and every block is
//! clear of its supports; nothing but the router's own nose comes in
//! front of the face; the router sits in its block where the numbers
//! say; what the stick sled takes from it is what the first positioner
//! gave, so the sled's table does not change; and the two sums that
//! say it is stiff enough and that its bushings stay pressed one way
//! come out the same by other code.

use ok_brep::{BoolOp, Solid};
use ok_model::{Document, TabId};
use serde_json::Value;
use std::f64::consts::PI;
use std::path::PathBuf;

type P2 = (f64, f64);

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/rail-positioner")
}

fn load() -> Document {
    Document::from_json(&std::fs::read_to_string(dir().join("out/positioner.okpart")).unwrap())
        .unwrap()
}

fn json(path: PathBuf) -> Value {
    serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap()
}

fn numbers() -> Value {
    json(dir().join("out/positioner.json"))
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

/// Every body of the model: its tab, what it moves with, and the solid, drawn at home.
fn all(doc: &mut Document, n: &Value) -> Vec<(String, String, Solid)> {
    let mut out = Vec::new();
    for (name, moves) in n["moves"].as_object().unwrap() {
        for s in bodies_of(doc, name) {
            out.push((name.clone(), moves.as_str().unwrap().to_string(), s));
        }
    }
    out
}

fn moved(s: &Solid, moves: &str, depth: f64, height: f64) -> Solid {
    let dx = if moves.contains('x') { -depth } else { 0.0 };
    let dz = if moves.contains('z') { height } else { 0.0 };
    s.transformed(&ok_brep::Transform::translation(ok_math::Vec3::new(
        dx, 0.0, dz,
    )))
}

#[test]
fn the_rail_on_hand_is_enough_to_the_support_and_the_block() {
    let n = numbers();
    let mut doc = load();
    let r = &n["rail"];
    let bought: Vec<f64> = r["bought"].as_array().unwrap().iter().map(f).collect();
    let supports = bodies_of(&mut doc, "Upright supports SK20").len()
        + bodies_of(&mut doc, "Level supports SK20").len();
    let blocks = bodies_of(&mut doc, "Height blocks SC20UU").len()
        + bodies_of(&mut doc, "Level blocks SC20UU").len();
    assert_eq!((supports as f64, blocks as f64), (bought[2], bought[3]));
    // the shafts: two level and two upright, each as long as the numbers say, a level one and an upright one out
    // of one bought shaft with something over
    let level = bodies_of(&mut doc, "Level shafts");
    let upright = bodies_of(&mut doc, "Upright shafts");
    assert_eq!((level.len(), upright.len()), (2, 2));
    let cuts: Vec<f64> = r["cuts"].as_array().unwrap().iter().map(f).collect();
    for s in &level {
        let (lo, hi) = s.bounds().unwrap();
        assert!((hi.x - lo.x - cuts[0]).abs() < 1e-6);
        assert!((s.volume() - PI * 100.0 * cuts[0]).abs() < 0.01 * s.volume());
    }
    for s in &upright {
        let (lo, hi) = s.bounds().unwrap();
        assert!((hi.z - lo.z - cuts[2]).abs() < 1e-6 && lo.z >= 0.0);
    }
    let over = bought[0] - cuts[0] - cuts[2];
    println!(
        "8 supports, 8 blocks; shafts {} and {} long, {over:.0} over from each of two bought shafts, two of the {} left whole",
        cuts[0], cuts[2], bought[1]
    );
    assert!(over > 6.0 && (over - f(&r["over"])).abs() < 1e-9 && bought[1] >= 4.0);
}

#[test]
fn at_the_four_corners_of_the_travel_nothing_meets_and_every_block_clears_its_supports() {
    let n = numbers();
    let mut doc = load();
    let parts = all(&mut doc, &n);
    let (xt, zt) = (f(&n["travel"]["x"]), f(&n["travel"]["z"]));
    let end = f(&n["rail"]["end"]);
    let mut worst = (0.0f64, String::new());
    for (depth, height) in [(0.0, 0.0), (xt, 0.0), (0.0, zt), (xt, zt)] {
        let placed: Vec<(&String, Solid)> = parts
            .iter()
            .map(|(name, moves, s)| (name, moved(s, moves, depth, height)))
            .collect();
        for i in 0..placed.len() {
            let (alo, ahi) = placed[i].1.bounds().unwrap();
            for j in i + 1..placed.len() {
                let (blo, bhi) = placed[j].1.bounds().unwrap();
                let apart = alo.x >= bhi.x
                    || blo.x >= ahi.x
                    || alo.y >= bhi.y
                    || blo.y >= ahi.y
                    || alo.z >= bhi.z
                    || blo.z >= ahi.z;
                if apart {
                    continue;
                }
                let v = overlap(&placed[i].1, &placed[j].1);
                if v > worst.0 {
                    worst = (
                        v,
                        format!("{} and {} at {depth}, {height}", placed[i].0, placed[j].0),
                    );
                }
            }
        }
        // the blocks, between their supports with the margin at each end
        let span = |name: &str, along_x: bool| -> Vec<P2> {
            placed
                .iter()
                .filter(|p| p.0 == name)
                .map(|p| {
                    let (lo, hi) = p.1.bounds().unwrap();
                    if along_x {
                        (lo.x, hi.x)
                    } else {
                        (lo.z, hi.z)
                    }
                })
                .collect()
        };
        for (blocks, supports, along_x) in [
            ("Level blocks SC20UU", "Level supports SK20", true),
            ("Height blocks SC20UU", "Upright supports SK20", false),
        ] {
            let sup = span(supports, along_x);
            let inner = (
                sup.iter().map(|s| s.1).fold(f64::MAX, f64::min),
                sup.iter().map(|s| s.0).fold(f64::MIN, f64::max),
            );
            for b in span(blocks, along_x) {
                assert!(
                    b.0 >= inner.0 + end - 1e-6 && b.1 <= inner.1 - end + 1e-6,
                    "{blocks} {b:?} between {inner:?} at {depth}, {height}"
                );
            }
        }
        // nothing goes below what the module stands on
        for p in &placed {
            assert!(
                p.1.bounds().unwrap().0.z >= -1e-6,
                "{} is below the base",
                p.0
            );
        }
    }
    // and the check can see a meeting: the cradle run 10 mm past its travel is in the front supports, and the
    // router pushed sideways is in its block
    let part = |name: &str| {
        parts
            .iter()
            .filter(|p| p.0 == name)
            .map(|p| p.2.clone())
            .collect::<Vec<Solid>>()
    };
    let past: f64 = part("Level blocks SC20UU")
        .iter()
        .map(|b| moved(b, "x", xt + 10.0, 0.0))
        .map(|b| {
            part("Level supports SK20")
                .iter()
                .map(|s| overlap(&b, s))
                .sum::<f64>()
        })
        .sum();
    let shoved = part("Router")[0].transformed(&ok_brep::Transform::translation(
        ok_math::Vec3::new(0.0, 5.0, 0.0),
    ));
    let in_block = overlap(&shoved, &part("Cradle")[0]);
    println!("as a check: blocks run 10 past their travel share {past:.0} mm3 with the supports, the router pushed 5 sideways {in_block:.0} with its block");
    assert!(past > 1000.0 && in_block > 1000.0);
    println!(
        "the most any two parts share at a corner of the travel: {:.3} mm3 ({})",
        worst.0, worst.1
    );
    assert!(worst.0 < 1.0, "{} share {}", worst.1, worst.0);
}

#[test]
fn nothing_but_the_router_s_nose_comes_in_front_of_the_face() {
    let n = numbers();
    let mut doc = load();
    let parts = all(&mut doc, &n);
    let xt = f(&n["travel"]["x"]);
    let mut nose = 0.0f64;
    for (name, moves, s) in &parts {
        let lo = moved(s, moves, xt, 0.0).bounds().unwrap().0;
        if name == "Router" {
            nose = lo.x;
        } else {
            assert!(lo.x >= -1e-6, "{name} is {} in front of the face", -lo.x);
        }
    }
    // run right out, the collet nut's face is in front of the face by the travel less what it is behind at home
    let (behind, bit) = (f(&n["nut_behind"]), f(&n["give"]["bit_out"]));
    println!(
        "run out, the bit's tip is {:.1} in front of the face and the collet nut's face {:.1}",
        -nose,
        xt - behind
    );
    assert!((nose - (behind - xt - bit)).abs() < 1e-6 && xt - behind > 10.0);
    // the module's size is what it says
    let size: Vec<f64> = n["size"].as_array().unwrap().iter().map(f).collect();
    let (mut far, mut top, mut deep) = (0.0f64, 0.0f64, 0.0f64);
    for (_, moves, s) in &parts {
        let hi = moved(s, moves, 0.0, f(&n["travel"]["z"]))
            .bounds()
            .unwrap()
            .1;
        far = far.max(hi.y);
        top = top.max(hi.z);
        deep = deep.max(hi.x);
    }
    assert!(
        (deep - size[1]).abs() < 1e-6
            && (top - size[2]).abs() < 1e-6
            && (deep - f(&n["depth"])).abs() < 1e-6
    );
    assert!(far <= f(&n["reach"]["tail"]) + 1e-6 && far >= f(&n["y"]["wall"][1]) - 1e-6);
}

#[test]
fn the_router_sits_in_its_block_where_the_numbers_say() {
    let n = numbers();
    let mut doc = load();
    let router = bodies_of(&mut doc, "Router").remove(0);
    let cradle = bodies_of(&mut doc, "Cradle").remove(0);
    let r = &n["router"];
    let (rim, home_up) = (f(&n["rim_home"]), f(&n["home_up"]));
    let (lo, hi) = router.bounds().unwrap();
    assert!((hi.x - (rim + f(&r["length"]))).abs() < 1e-6);
    assert!(((lo.z + hi.z) / 2.0 - home_up).abs() < 1e-6 && ((lo.y + hi.y) / 2.0).abs() < 1e-6);
    assert!((rim - f(&r["nut_face"]) - f(&n["nut_behind"])).abs() < 1e-9);
    // the block is on the ring and the body behind it, bored a little over the ring, and the router passes
    // through it touching nothing
    let block = pair(&n["x"]["block"]);
    assert!(block.0 > rim && block.1 <= rim + f(&r["housing"]) + 1e-9);
    assert!(
        block.0 - rim < f(&r["ring"]),
        "the front land is on the ring"
    );
    let shared = overlap(&router, &cradle);
    println!("the block from {:.1} to {:.1} behind the face, the rim at {rim:.1}; router and cradle share {shared:.4} mm3", block.0, block.1);
    assert!(shared < 1e-3);
    let fit = f(&n["block"]["body_fit"]);
    assert!(fit > 0.0 && fit < 1.0 && f(&n["block"]["square"]) / 2.0 > f(&r["d"]) / 2.0 + 10.0);
    // the cradle's blocks are behind the block's front and its rear: the grip is between the bushings
    let home: Vec<P2> = n["x"]["blocks_home"]
        .as_array()
        .unwrap()
        .iter()
        .map(pair)
        .collect();
    assert!(home[0].0 <= block.1 && block.1 <= home[1].1);
}

#[test]
fn what_the_sled_takes_is_what_the_first_positioner_gave() {
    let n = numbers();
    let first = json(dir().join("../router-positioner/out/positioner.json"));
    let box_x = pair(&first["box"]["x"]);
    let behind = f(&first["quill"]["front"]) - box_x.0 - f(&first["router"]["nut_face"]);
    let home_up = f(&first["box"]["inside_height"]) + f(&first["outer_wall"]) - f(&first["axis_z"]);
    println!(
        "the collet nut {:.2} behind the face at home (the first: {behind:.2}); the bit {:.2} over the base (the first: {home_up:.2})",
        f(&n["nut_behind"]),
        f(&n["home_up"])
    );
    assert!(
        (f(&n["nut_behind"]) - behind).abs() < 1e-6 && (f(&n["home_up"]) - home_up).abs() < 1e-6
    );
    for axis in ["x", "z"] {
        assert!((f(&n["travel"][axis]) - f(&first["travel"][axis])).abs() < 1e-9);
    }
    assert!((f(&n["screw"]["pitch"]) - f(&first["screw"]["pitch"])).abs() < 1e-9);
    for key in ["d", "nut_face", "shank_in"] {
        assert!(
            (f(&n["router"][key]) - f(&first["router"][key])).abs() < 1e-9,
            "{key}"
        );
    }
    assert_eq!(n["router"]["collet"], first["router"]["collet"]);
    // and it is smaller: less deep, less tall, and nearer the bit on the side the sled's wheel passes
    assert!(
        f(&n["depth"]) < f(&first["x"]["end"]) - box_x.0
            && f(&n["reach"]["head"]) < f(&first["box"]["y"])
    );
}

#[test]
fn it_is_stiff_enough_and_its_bushings_stay_pressed_one_way() {
    let n = numbers();
    let (g, p, r) = (&n["give"], &n["press"], &n["rail"]);
    let (e, d) = (f(&g["steel_e"]), f(&r["shaft_d"]));
    let inertia = PI * d.powi(4) / 64.0;
    let span = f(&g["span"]);
    let sinks = |load: f64, at: f64, at_where: f64| {
        let (a, x) = if at_where <= at {
            (at, at_where)
        } else {
            (span - at, span - at_where)
        };
        let b = span - a;
        load * b * x * (span * span - b * b - x * x) / (6.0 * e * inertia * span)
    };
    let (cut, apart) = (f(&g["cut"]), f(&r["x_apart"]));
    let front_sk = pair(&n["x"]["sk_front"]).1;
    let tip_out =
        f(&n["rim_home"]) - f(&n["travel"]["x"]) - f(&n["router"]["nut_face"]) - f(&g["bit_out"]);
    let (mut most, mut heaviest, mut lever_most) = (0.0f64, 0.0f64, 0.0f64);
    for (key, tip) in [
        ("blocks_out", tip_out),
        ("blocks_home", tip_out + f(&n["travel"]["x"])),
    ] {
        let blocks: Vec<P2> = n["x"][key].as_array().unwrap().iter().map(pair).collect();
        let at: Vec<f64> = blocks
            .iter()
            .map(|b| (b.0 + b.1) / 2.0 - front_sk)
            .collect();
        let lever = (blocks[0].0 + blocks[0].1) / 2.0 - tip;
        let (front, rear) = (
            cut * (1.0 + lever / apart) / 2.0,
            -cut * lever / apart / 2.0,
        );
        let d0 = sinks(front, at[0], at[0]) + sinks(rear, at[1], at[0]);
        let d1 = sinks(front, at[0], at[1]) + sinks(rear, at[1], at[1]);
        most = most.max(d0 + (d0 - d1) * lever / apart);
        heaviest = heaviest.max(front);
        lever_most = lever_most.max(lever);
    }
    println!("{cut} N sideways at the tip, {lever_most:.0} in front of the nearest block: the tip moves {:.1} um", 1000.0 * most);
    assert!((most - f(&g["tip"])).abs() < 1e-9 && most <= 0.005);
    assert!((f(&g["slop"]) - f(&g["play"]) * (1.0 + 2.0 * lever_most / apart)).abs() < 1e-9);
    // the bushings: the weight's push and the plungers', against what the cut takes from the worst of them
    let weight = f(&p["kg"]) * 9.81 * f(&n["y"]["level_shafts"]) / (2.0 * f(&r["x_shafts"])) / 2.0;
    let spring = f(&p["plungers"][0]) * f(&p["plungers"][1]) / 4.0;
    let least = (weight + spring).min(spring - weight);
    println!("each level bushing pressed {least:.1} N or more; the cut takes {heaviest:.1}: {:.1} times over", least / heaviest);
    assert!((least - f(&p["least"])).abs() < 1e-9 && (heaviest - f(&p["cut"])).abs() < 1e-9);
    assert!(least / heaviest >= f(&p["keep"]) && f(&p["keep"]) >= 1.5 && spring > weight);
}

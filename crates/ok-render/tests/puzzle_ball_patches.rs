//! The puzzle ball in patches (examples/puzzle-ball-patches): the cast
//! ball's piece with grooves cut in its dome and one magnet's seat in
//! its flat face; twelve of them on a folded steel core that no piece
//! enters, every magnet over steel and clear of the core's holes; the
//! ball sitting in its base's dish; the core's flat pattern with a
//! fold or a tab for every edge; and the mould's cap, pegs and number
//! plugs.

use ok_math::Vec3;
use ok_model::{Body, Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-ball-patches")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_patches.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_patches.json")).unwrap();
    serde_json::from_str(&json).unwrap()
}

fn num(n: &serde_json::Value, a: &str, b: &str) -> f64 {
    n[a][b].as_f64().unwrap_or_else(|| panic!("no {a}.{b}"))
}

fn tab_named(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn body<'a>(bodies: &'a [Body], name: &str) -> &'a Body {
    bodies
        .iter()
        .find(|b| b.name == name)
        .unwrap_or_else(|| panic!("no body {name}"))
}

fn studio(doc: &mut Document, name: &str) -> Vec<Body> {
    let r = doc.regenerate_studio(tab_named(doc, name), None).unwrap();
    assert!(
        r.statuses.iter().all(|f| f.error.is_none()),
        "{name}: {:?}",
        r.statuses
    );
    r.bodies
}

/// The z range of a binary STL and its triangle count.
fn stl_z(name: &str) -> (usize, f64, f64) {
    let bytes = std::fs::read(dir().join("out").join(name)).unwrap();
    let count = u32::from_le_bytes(bytes[80..84].try_into().unwrap()) as usize;
    assert_eq!(bytes.len(), 84 + 50 * count, "{name}");
    let (mut lo, mut hi) = (f64::INFINITY, f64::NEG_INFINITY);
    for t in 0..count {
        for v in 0..3 {
            let at = 84 + 50 * t + 12 + 12 * v + 8;
            let z = f32::from_le_bytes(bytes[at..at + 4].try_into().unwrap()) as f64;
            lo = lo.min(z);
            hi = hi.max(z);
        }
    }
    (count, lo, hi)
}

#[test]
fn the_piece_is_grooved_to_its_depth_and_seated_for_one_magnet() {
    let (mut doc, n) = (load(), numbers());
    let (r, rho) = (
        num(&n, "ball", "outer_radius"),
        num(&n, "ball", "flat_face_from_centre"),
    );
    let bodies = studio(&mut doc, "piece");
    assert_eq!(bodies.len(), 1);
    let p = &bodies[0].solid;
    p.validate().unwrap();
    let (lo, hi) = p.bounds().unwrap();
    assert!((lo.z - rho).abs() < 1e-6, "flat face at {}", lo.z);
    let far = p.vertices.iter().map(|v| v.length()).fold(0.0, f64::max);
    assert!((far - r).abs() < 1e-6 && hi.z < r, "farthest corner {far}");
    assert!((p.volume() / 1000.0 - num(&n, "piece", "volume_cm3")).abs() < 1e-3);
    // The grooves: floors at their depth under the sphere, a little
    // deeper between a long one's ends, and nothing in the dome deeper.
    let depth = n["piece"]["groove"]["depth"].as_f64().unwrap();
    let grooves = n["piece"]["grooves"].as_u64().unwrap();
    assert!(grooves >= 20 && grooves % 5 == 0, "{grooves} grooves");
    let dome: Vec<f64> = p
        .vertices
        .iter()
        .filter(|v| v.z > rho + 8.0 && v.x.hypot(v.y) < 18.0)
        .map(|v| r - v.length())
        .collect();
    let floors = dome.iter().filter(|d| **d > depth - 0.01).count();
    let deepest = dome.iter().cloned().fold(0.0, f64::max);
    println!("{floors} corners on groove floors, the deepest {deepest:.2} mm under the sphere");
    assert!(floors >= 40, "{floors}");
    assert!(deepest < depth + 0.4, "{deepest}");
    // The seat: a round pocket up from the flat face, off the middle.
    let seat = n["magnet"]["seat"].as_array().unwrap();
    let (sd, sh) = (seat[0].as_f64().unwrap(), seat[1].as_f64().unwrap());
    let at = n["magnet"]["at"].as_array().unwrap();
    let c = Vec3::new(at[0].as_f64().unwrap(), at[1].as_f64().unwrap(), rho + sh);
    let rim = p
        .vertices
        .iter()
        .filter(|v| (v.z - c.z).abs() < 1e-6)
        .map(|v| (v.x - c.x).hypot(v.y - c.y))
        .collect::<Vec<_>>();
    assert!(rim.len() >= 32, "{} corners on the seat's floor", rim.len());
    assert!(rim.iter().all(|d| (d - sd / 2.0).abs() < 1e-6));
    // The print: on its flat face.
    let (count, zlo, zhi) = stl_z("piece.stl");
    assert!(count > 1000 && zlo.abs() < 1e-4 && zhi < r - rho && zhi > r - rho - 0.2);
}

#[test]
fn twelve_hold_to_the_core_by_a_magnet_each_and_the_ball_sits_in_its_base() {
    let (mut doc, n) = (load(), numbers());
    let (r, rho) = (
        num(&n, "ball", "outer_radius"),
        num(&n, "ball", "flat_face_from_centre"),
    );
    let res = doc
        .regenerate_assembly(tab_named(&doc, "ball on its base"))
        .unwrap();
    assert!(res.instance_errors.is_empty() && res.mate_errors.is_empty());
    assert_eq!(res.bodies.len(), 12 + 12 + 2, "pieces, magnets, core, base");
    let core = &body(&res.bodies, "core").solid;
    core.validate().unwrap();
    let face = num(&n, "core", "face_from_centre");
    let sheet = num(&n, "core", "sheet");
    assert!((core.volume() * 7.85 / 1000.0 - num(&n, "core", "grams")).abs() < 0.01);
    let disc = n["magnet"]["disc"].as_array().unwrap();
    let (dd, dt) = (disc[0].as_f64().unwrap(), disc[1].as_f64().unwrap());
    let hole = num(&n, "core", "access_hole");
    let normals: Vec<Vec3> = core
        .polygons()
        .iter()
        .map(|poly| poly.plane.normal)
        .filter(|nrm| core.vertices.iter().all(|v| v.dot(*nrm) < face + 1e-6))
        .filter(|nrm| {
            core.vertices
                .iter()
                .any(|v| (v.dot(*nrm) - face).abs() < 1e-6)
        })
        .collect();
    for k in 1..=12 {
        let piece = &body(&res.bodies, &format!("piece {k}")).solid;
        // The piece's own axis: the core's face normal nearest its
        // middle (the seat and the grooves pull the middle off it).
        let toward = piece.centroid().unwrap().normalized().unwrap();
        let axis = normals
            .iter()
            .copied()
            .max_by(|a, b| a.dot(toward).total_cmp(&b.dot(toward)))
            .unwrap();
        assert!(axis.dot(toward) > 0.99);
        // The piece stops at its flat face, the core under it.
        let low = piece
            .vertices
            .iter()
            .map(|v| v.dot(axis))
            .fold(f64::INFINITY, f64::min);
        let high = core
            .vertices
            .iter()
            .map(|v| v.dot(axis))
            .fold(f64::NEG_INFINITY, f64::max);
        assert!((low - rho).abs() < 1e-6, "piece {k}'s flat face at {low}");
        assert!((high - face).abs() < 1e-6 && high < low, "core face {high}");
        // Its magnet: in the seat, its face just inside the flat face,
        // over steel between the core's hole and the face's edge.
        let magnet = &body(&res.bodies, &format!("magnet {k}")).solid;
        let c = magnet.centroid().unwrap();
        let up = c.dot(axis);
        let out = (c - axis * up).length();
        assert!(
            (up - dt / 2.0 - rho - 0.3).abs() < 1e-6,
            "magnet {k} at {up}"
        );
        assert!(
            out - dd / 2.0 > hole / 2.0 + 1.5,
            "magnet {k} over the hole"
        );
        assert!(out + dd / 2.0 < num(&n, "core", "edge") * 0.688 - sheet);
    }
    // The base: the ball's lowest point above the dish's, the dish
    // wider than the ball all the way up.
    let base = &body(&res.bodies, "base").solid;
    base.validate().unwrap();
    let dish = num(&n, "base", "dish_radius");
    let (lo, hi) = base.bounds().unwrap();
    assert!((hi.z + dish - num(&n, "base", "dish_depth")).abs() < 1e-6);
    assert!((hi.z - lo.z - num(&n, "base", "height")).abs() < 1e-6);
    let nearest = base
        .vertices
        .iter()
        .map(|v| v.length())
        .fold(f64::INFINITY, f64::min);
    assert!((nearest - dish).abs() < 1e-6 && nearest > r, "{nearest}");
    assert!((base.volume() * 2.1 / 1000.0 - num(&n, "base", "grams")).abs() < 0.01);
}

#[test]
fn the_flat_pattern_folds_shut_and_the_cap_keys_to_the_mould() {
    let (mut doc, n) = (load(), numbers());
    // The pattern: 11 folds join 12 faces, a tab closes each of the
    // other 19 edges, a hole in every face.
    let dxf = std::fs::read_to_string(dir().join("out/core_flat.dxf")).unwrap();
    let rows: Vec<&str> = dxf.lines().collect();
    let (mut folds, mut cuts, mut circles) = (Vec::new(), 0, 0);
    for (i, row) in rows.iter().enumerate() {
        match *row {
            "LINE" => {
                let f = |k: usize| rows[i + k].parse::<f64>().unwrap();
                if rows[i + 2] == "FOLD" {
                    folds.push((f(4) - f(8)).hypot(f(6) - f(10)));
                } else {
                    cuts += 1;
                }
            }
            "CIRCLE" => circles += 1,
            _ => {}
        }
    }
    assert_eq!(n["core"]["folds"].as_u64(), Some(11));
    assert_eq!(n["core"]["tabs"].as_u64(), Some(19));
    // Each seam is two edges in the flat: one bare, one with a tab of
    // three cut sides on a fold.
    assert_eq!((folds.len(), cuts, circles), (11 + 19, 19 + 3 * 19, 12));
    let edge = num(&n, "core", "edge");
    assert!(folds.iter().all(|l| (l - edge).abs() < 1e-3));
    let seams = n["core"]["seams"].as_array().unwrap();
    assert_eq!(seams.len(), 19);

    // The mould: the cap inside the ring, as thick as it says, with
    // the boss the seat's size; three pegs on cap and floor alike.
    let bodies = studio(&mut doc, "mould");
    assert_eq!(bodies.len(), 3);
    let cap = &body(&bodies, "mould cap").solid;
    cap.validate().unwrap();
    let (lo, hi) = cap.bounds().unwrap();
    let seat_h = n["magnet"]["seat"][1].as_f64().unwrap();
    assert!((lo.z + num(&n, "mould", "cap_thickness")).abs() < 1e-6);
    assert!((hi.z - seat_h).abs() < 1e-6, "boss to {}", hi.z);
    assert!(hi.x - lo.x < num(&n, "mould", "ring_inside_diameter"));
    let peg_h = n["mould"]["pegs"]["height"].as_f64().unwrap();
    let peg_r = n["mould"]["pegs"]["from_the_middle"].as_f64().unwrap();
    for name in ["mould cap", "mould floor"] {
        let s = &body(&bodies, name).solid;
        let tops = s
            .vertices
            .iter()
            .filter(|v| (v.z - peg_h).abs() < 1e-6 && (v.x.hypot(v.y) - peg_r).abs() < 3.01)
            .count();
        assert_eq!(tops, 3 * 32, "{name}'s pegs");
    }
    // The plugs: twelve, each through the cap with its number proud.
    let plugs = studio(&mut doc, "number plugs");
    assert_eq!(plugs.len(), 12);
    let digit = n["mould"]["plug"]["digit_depth"].as_f64().unwrap();
    for (k, b) in plugs.iter().enumerate() {
        assert_eq!(b.name, format!("number plug {}", k + 1));
        b.solid.validate().unwrap();
        let (lo, hi) = b.solid.bounds().unwrap();
        assert!((hi.z - digit).abs() < 1e-6 && lo.z < -num(&n, "mould", "cap_thickness"));
    }
    let (count, zlo, zhi) = stl_z("mold_cap.stl");
    assert!(count > 200 && zlo.abs() < 1e-4 && (zhi - 3.0 - seat_h).abs() < 1e-3);
}

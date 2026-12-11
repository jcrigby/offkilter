//! The puzzle ball in wood and epoxy (examples/puzzle-ball-epoxy): the
//! cast ball's piece with S-curve seams, made of two bodies that fill
//! the master's shape between them: tinted epoxy, and a block of wood
//! whose curvy outline follows the wall a set distance inside it and
//! is shaped down to the sphere; the block as cast, flat-ended and
//! proud of the ball; the master's boss that leaves the block's socket
//! in the silicone; twelve of each on the steel core; and the wood's
//! outline to rout by, with no hollow too tight for the bit.

use ok_math::Vec3;
use ok_model::{Body, Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-ball-epoxy")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_epoxy.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_epoxy.json")).unwrap();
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

/// The wood's outline as the build wrote it for the router: the DXF's
/// lines, end to end.
fn outline() -> Vec<(f64, f64)> {
    let dxf = std::fs::read_to_string(dir().join("out/wood.dxf")).unwrap();
    let lines: Vec<&str> = dxf.lines().map(str::trim).collect();
    let mut pts = Vec::new();
    let mut last: Option<(f64, f64)> = None;
    for (i, l) in lines.iter().enumerate() {
        if *l == "LINE" {
            let v = |k: usize| lines[i + k].parse::<f64>().unwrap();
            assert_eq!(lines[i + 2], "CUT");
            if let Some((x, y)) = last {
                assert!((v(4) - x).abs() < 1e-9 && (v(6) - y).abs() < 1e-9);
            }
            pts.push((v(4), v(6)));
            last = Some((v(8), v(10)));
        }
    }
    assert_eq!(last, Some(pts[0]), "closed");
    pts
}

/// How far the point is from the nearest side of the closed outline.
fn from_outline(x: f64, y: f64, pts: &[(f64, f64)]) -> f64 {
    (0..pts.len())
        .map(|k| {
            let ((ax, ay), (bx, by)) = (pts[k], pts[(k + 1) % pts.len()]);
            let (dx, dy) = (bx - ax, by - ay);
            let t = (((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)).clamp(0.0, 1.0);
            (x - ax - t * dx).hypot(y - ay - t * dy)
        })
        .fold(f64::INFINITY, f64::min)
}

#[test]
fn the_piece_is_a_block_of_wood_in_tinted_epoxy_shaped_to_the_sphere() {
    let (mut doc, n) = (load(), numbers());
    let (r, rho) = (
        num(&n, "ball", "outer_radius"),
        num(&n, "ball", "flat_face_from_centre"),
    );
    let bodies = studio(&mut doc, "piece");
    assert_eq!(bodies.len(), 2);
    let (epoxy, wood) = (
        &body(&bodies, "epoxy body").solid,
        &body(&bodies, "wood").solid,
    );
    epoxy.validate().unwrap();
    wood.validate().unwrap();
    assert!((epoxy.volume() / 1000.0 - num(&n, "body", "volume_cm3")).abs() < 1e-3);
    assert!((wood.volume() / 1000.0 - num(&n, "wood", "volume_cm3")).abs() < 1e-3);

    // The block as cast: the routed outline, square-edged, of the
    // stock's thickness, its flat end proud of the top of the ball.
    let shape = outline();
    let t = num(&n, "wood", "thickness");
    let (z0, z1) = (
        num(&n, "wood", "inner_face_from_centre"),
        num(&n, "wood", "flat_end_from_centre"),
    );
    let proud = num(&n, "wood", "proud");
    assert_eq!(shape.len() as u64, n["wood"]["points"].as_u64().unwrap());
    assert!((z1 - r - proud).abs() < 1e-9 && (z1 - z0 - t).abs() < 1e-9);
    assert!(z0 > rho + 3.3 + 2.0, "epoxy between the seat and the wood");
    let area = (0..shape.len())
        .map(|k| {
            let (a, b) = (shape[k], shape[(k + 1) % shape.len()]);
            a.0 * b.1 - b.0 * a.1
        })
        .sum::<f64>()
        / 2.0;
    assert!((area / 100.0 - num(&n, "wood", "area_cm2")).abs() < 1e-3);
    let block = studio(&mut doc, "as cast");
    let block = &body(&block, "wood block").solid;
    assert!(
        (block.volume() - area * t).abs() < 1.0,
        "{} against {}",
        block.volume(),
        area * t
    );
    for v in &block.vertices {
        assert!(from_outline(v.x, v.y, &shape) < 1e-3 || v.x.hypot(v.y) < 1e-9);
        assert!((v.z - z0).abs() < 1e-6 || (v.z - z1).abs() < 1e-6);
    }

    // A bit can follow it: no hollow tighter than the bit's radius.
    let bit = num(&n, "wood", "bit");
    let m = shape.len();
    let mut tightest = f64::INFINITY;
    for k in 0..m {
        let (a, b, c) = (shape[(k + m - 1) % m], shape[k], shape[(k + 1) % m]);
        let cross = (b.0 - a.0) * (c.1 - b.1) - (b.1 - a.1) * (c.0 - b.0);
        if cross < -1e-9 {
            let d = |p: (f64, f64), q: (f64, f64)| (p.0 - q.0).hypot(p.1 - q.1);
            tightest = tightest.min(d(a, b) * d(b, c) * d(a, c) / (2.0 * cross.abs()));
        }
    }
    println!("the tightest hollow is {tightest:.2} mm in radius, the bit {bit} across");
    assert!(tightest > bit / 2.0 + 0.5, "{tightest}");
    assert!((tightest - num(&n, "wood", "tightest_hollow")).abs() < 0.01);

    // Shaped: the same block under the sphere. Even its farthest edge
    // is on the sphere well above its inner face, so the epoxy holds
    // it all round.
    let (lo, hi) = wood.bounds().unwrap();
    assert!((lo.z - z0).abs() < 1e-6 && (hi.z - r).abs() < 1e-6);
    assert!(wood.vertices.iter().all(|v| v.length() < r + 1e-6));
    let far = shape.iter().map(|p| p.0.hypot(p.1)).fold(0.0, f64::max);
    assert!((far - num(&n, "wood", "farthest_edge")).abs() < 1e-3);
    let held = n["wood"]["in_the_epoxy"].as_array().unwrap();
    let gripped = n["wood"]["in_the_socket"].as_array().unwrap();
    let rim = (r * r - far * far).sqrt();
    assert!((held[1].as_f64().unwrap() - (rim - z0)).abs() < 1e-3);
    assert!((gripped[1].as_f64().unwrap() - (z1 - rim)).abs() < 1e-3);
    assert!(held[1].as_f64().unwrap() > 4.0 && gripped[0].as_f64().unwrap() > 5.0);

    // The wood stays inside the curves: the walls run through the
    // ball's centre, so the flat face's outline, scaled out to the
    // level of the wood's inner face, is the wall where the piece is
    // narrowest for the wood.
    let clear = num(&n, "wood", "clear_of_the_wall");
    let nearest = epoxy
        .vertices
        .iter()
        .filter(|v| (v.z - rho).abs() < 1e-6 && v.x.hypot(v.y) > 18.5)
        .map(|v| from_outline(v.x * z0 / v.z, v.y * z0 / v.z, &shape))
        .fold(f64::INFINITY, f64::min);
    println!("the wall passes {nearest:.2} mm from the wood at the nearest");
    assert!((nearest - clear).abs() < 0.02 && clear > 2.49, "{nearest}");

    // The two fill the master between them, less the magnet's seat, and
    // the master's boss is the block drawn in by the socket's fit.
    let master = studio(&mut doc, "master");
    assert_eq!(master.len(), 2);
    let seat = n["magnet"]["seat"].as_array().unwrap();
    let (sd, sh) = (seat[0].as_f64().unwrap(), seat[1].as_f64().unwrap());
    let all = epoxy.volume() + wood.volume();
    let whole = body(&master, "master").solid.volume();
    let pocket = std::f64::consts::PI * sd * sd / 4.0 * sh;
    println!("master {whole:.1} mm3, the two {all:.1}, the seat {pocket:.1}");
    // To a part in a thousand: the seat is a prism of many sides, not
    // a cylinder, and the booleans weld corners a hair apart.
    assert!(
        (whole - all - pocket).abs() < whole / 1000.0,
        "{}",
        whole - all
    );
    let boss = &body(&master, "socket's boss").solid;
    let fit = num(&n, "wood", "socket_fit");
    let inside = boss
        .vertices
        .iter()
        .filter(|v| v.x.hypot(v.y) > 1e-9)
        .map(|v| from_outline(v.x, v.y, &shape))
        .fold(f64::INFINITY, f64::min);
    println!("the boss is {inside:.3} mm inside the wood's outline at the least");
    assert!(inside > fit - 0.03 && inside < fit + 0.03, "{inside}");
    assert!(boss.volume() < block.volume());
    let (lo, hi) = boss.bounds().unwrap();
    assert!((lo.z - z0).abs() < 1e-6 && (hi.z - z1).abs() < 1e-6);
    let ml = epoxy.volume() / 1000.0;
    assert!((ml - num(&n, "piece", "epoxy_ml")).abs() < 1e-3);
}

#[test]
fn twelve_of_each_sit_on_the_core_and_no_two_neighbours_share_a_wood() {
    let (mut doc, n) = (load(), numbers());
    let r = num(&n, "ball", "outer_radius");
    let res = doc
        .regenerate_assembly(tab_named(&doc, "ball on its base"))
        .unwrap();
    assert!(res.instance_errors.is_empty() && res.mate_errors.is_empty());
    assert_eq!(res.bodies.len(), 2 * 12 + 12 + 2);
    let middle = |name: String| -> Vec3 {
        let s = &body(&res.bodies, &name).solid;
        let sum = s
            .vertices
            .iter()
            .fold(Vec3::new(0.0, 0.0, 0.0), |a, v| a + *v);
        sum * (1.0 / s.vertices.len() as f64)
    };
    let woods: Vec<Vec3> = (1..=12).map(|k| middle(format!("wood {k}"))).collect();
    let far = res
        .bodies
        .iter()
        .filter(|b| b.name.starts_with("wood") || b.name.starts_with("epoxy"))
        .flat_map(|b| b.solid.vertices.iter().map(|v| v.length()))
        .fold(0.0, f64::max);
    assert!((far - r).abs() < 1e-6, "{far}");
    // Neighbouring faces of a dodecahedron are 63.4 degrees apart.
    let kinds = n["wood"]["by_piece"].as_array().unwrap();
    assert_eq!(kinds.len(), 12);
    let mut joints = 0;
    for a in 0..12 {
        for b in a + 1..12 {
            let cos = woods[a].dot(woods[b]) / woods[a].length() / woods[b].length();
            if cos > 0.3 {
                joints += 1;
                assert_ne!(kinds[a], kinds[b], "pieces {} and {}", a + 1, b + 1);
            }
        }
    }
    assert_eq!(joints, 30);
    let weights = &n["weights"];
    let sum = weights["epoxy"].as_f64().unwrap() + weights["wood"].as_f64().unwrap();
    assert!(sum < weights["ball"].as_f64().unwrap());
}

#[test]
fn the_wood_is_one_closed_outline_wider_than_the_pentagon_it_replaced() {
    let n = numbers();
    let shape = outline();
    let across = (0..shape.len())
        .flat_map(|a| (0..a).map(move |b| (a, b)))
        .map(|(a, b)| (shape[a].0 - shape[b].0).hypot(shape[a].1 - shape[b].1))
        .fold(0.0, f64::max);
    assert!((across - num(&n, "wood", "across")).abs() < 1e-3);
    assert!(across > 55.0, "{across}");
    // Seen from the middle, every point in turn: nothing folds back.
    for k in 0..shape.len() {
        let (a, b) = (shape[k], shape[(k + 1) % shape.len()]);
        assert!(a.0 * b.1 - b.0 * a.1 > 0.0);
    }
}

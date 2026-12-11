//! The soccer ball in wood and black epoxy
//! (examples/puzzle-ball-soccer-wood): twelve plain pentagons and
//! twenty plain hexagons from two drawings, each a block of walnut
//! bevelled to its piece's walls and a set distance inside them, under
//! the sphere, in an epoxy body with a magnet's seat; the two masters
//! with their socket bosses; all thirty-two on a hollow steel core; and
//! the line of maple: one round trip through every piece.

use ok_model::{Body, Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-ball-soccer-wood")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_soccer_wood.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_soccer_wood.json")).unwrap();
    serde_json::from_str(&json).unwrap()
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

/// The wood's outline as the build wrote it for the router.
fn outline(kind: &str) -> Vec<(f64, f64)> {
    let dxf = std::fs::read_to_string(dir().join(format!("out/wood_{kind}.dxf"))).unwrap();
    let lines: Vec<&str> = dxf.lines().map(str::trim).collect();
    let mut pts = Vec::new();
    for (i, l) in lines.iter().enumerate() {
        if *l == "LINE" {
            let v = |k: usize| lines[i + k].parse::<f64>().unwrap();
            pts.push((v(4), v(6)));
        }
    }
    pts
}

#[test]
fn each_kind_is_wood_inside_its_walls_under_the_sphere() {
    let (mut doc, n) = (load(), numbers());
    let r = n["ball"]["outer_radius"].as_f64().unwrap();
    let wood_n = &n["wood"];
    let (z0, z1) = (
        wood_n["inner_face_from_centre"].as_f64().unwrap(),
        wood_n["flat_end_from_centre"].as_f64().unwrap(),
    );
    let clear = wood_n["clear_of_the_wall"].as_f64().unwrap();
    let fit = wood_n["socket_fit"].as_f64().unwrap();
    for (kind, sides) in [("pentagon", 5usize), ("hexagon", 6)] {
        let k = &n[kind];
        let rho = k["flat_face_from_centre"].as_f64().unwrap();
        let bodies = studio(&mut doc, kind);
        assert_eq!(bodies.len(), 3);
        let (epoxy, wood) = (
            &body(&bodies, "epoxy body").solid,
            &body(&bodies, "wood").solid,
        );
        epoxy.validate().unwrap();
        wood.validate().unwrap();
        assert!((epoxy.volume() / 1000.0 - k["epoxy_cm3"].as_f64().unwrap()).abs() < 1e-3);
        assert!((wood.volume() / 1000.0 - k["wood"]["volume_cm3"].as_f64().unwrap()).abs() < 1e-3);
        let (lo, hi) = epoxy.bounds().unwrap();
        assert!((lo.z - rho).abs() < 1e-6 && hi.z < r);
        let (lo, hi) = wood.bounds().unwrap();
        assert!((lo.z - z0).abs() < 1e-6 && (hi.z - r).abs() < 1e-6);
        assert!(wood.vertices.iter().all(|v| v.length() < r + 1e-6));
        assert!(z0 > rho + 3.3 + 1.0, "epoxy between the seat and the wood");

        // The wood's flat end, as it is cut: a regular polygon, and
        // level with it the piece's wall is `clear` outside each side.
        let shape = outline(kind);
        assert_eq!(shape.len(), sides);
        let half = std::f64::consts::PI / sides as f64;
        let across = shape.iter().map(|p| p.0.hypot(p.1)).fold(0.0, f64::max);
        assert!(shape.iter().all(|p| (p.0.hypot(p.1) - across).abs() < 1e-3));
        let side = k["wood"]["side_at_the_flat_end"].as_f64().unwrap();
        assert!((2.0 * across * half.sin() - side).abs() < 1e-3);
        let wall = epoxy
            .vertices
            .iter()
            .filter(|v| (v.z - rho).abs() < 1e-6)
            .map(|v| v.x.hypot(v.y) * z1 / rho)
            .fold(0.0, f64::max);
        let level = (wall - across) * half.cos();
        println!("{kind}: the wall is {level:.3} mm outside the wood, level with its flat end");
        assert!((level - clear).abs() < 1e-3, "{kind} {level}");
        // The bevel is the wall's lean, so the black line is as narrow
        // at the surface as at depth.
        let bevel = k["wood"]["bevel_deg"].as_f64().unwrap();
        let lean = (wall * half.cos() / z1).atan().to_degrees();
        assert!((bevel - lean).abs() < 0.05, "{kind} {bevel} against {lean}");
        let low = wood
            .vertices
            .iter()
            .filter(|v| (v.z - z0).abs() < 1e-6)
            .map(|v| v.x.hypot(v.y))
            .fold(0.0, f64::max);
        let tilt = ((across - low) * half.cos() / (z1 - z0))
            .atan()
            .to_degrees();
        assert!((tilt - bevel).abs() < 0.05, "{kind} {tilt}");
        let band = k["epoxy_at_the_surface"].as_f64().unwrap();
        assert!(band < clear && band > 0.9 * clear);
        let held = k["wood"]["in_the_epoxy"].as_array().unwrap();
        assert!(held[1].as_f64().unwrap() > 4.0);

        // The master: the piece's whole shape, and a boss the socket's
        // fit inside the wood, proud of the ball.
        let master = studio(&mut doc, &format!("{kind} master"));
        let whole = body(&master, "master").solid.volume();
        let all = epoxy.volume() + wood.volume();
        let pocket = std::f64::consts::PI * 8.2 * 8.2 / 4.0 * 3.3;
        // To half a percent: the seat is a prism of many sides and the
        // booleans weld corners a hair apart.
        assert!(
            (whole - all - pocket).abs() < whole / 200.0,
            "{}",
            whole - all
        );
        let boss = &body(&master, "socket's boss").solid;
        let top = boss
            .vertices
            .iter()
            .filter(|v| (v.z - z1).abs() < 1e-6)
            .map(|v| v.x.hypot(v.y))
            .fold(0.0, f64::max);
        assert!(((across - top) * half.cos() - fit).abs() < 1e-3, "{kind}");
        let (lo, hi) = boss.bounds().unwrap();
        assert!((lo.z - z0).abs() < 1e-6 && (hi.z - z1).abs() < 1e-6 && z1 > r);
        let mould = studio(&mut doc, &format!("{kind} mould"));
        assert_eq!(mould.len(), 3);
        let ring = k["mould"]["ring_height"].as_f64().unwrap();
        assert!(ring > z1 - rho + 5.0, "silicone under the socket");
    }
}

#[test]
fn thirty_two_sit_on_the_core_and_fill_the_sphere() {
    let (mut doc, n) = (load(), numbers());
    let r = n["ball"]["outer_radius"].as_f64().unwrap();
    let res = doc
        .regenerate_assembly(tab_named(&doc, "ball on its base"))
        .unwrap();
    assert!(res.instance_errors.is_empty() && res.mate_errors.is_empty());
    assert_eq!(res.bodies.len(), 3 * 32 + 2);
    let core = &body(&res.bodies, "core").solid;
    core.validate().unwrap();
    assert!((core.volume() * 7.85 / 1000.0 - n["core"]["grams"].as_f64().unwrap()).abs() < 0.01);
    let reach = core.vertices.iter().map(|v| v.length()).fold(0.0, f64::max);
    let (mut woods, mut volume) = (0, 0.0);
    for b in &res.bodies {
        if b.name.starts_with("wood") || b.name.starts_with("epoxy body") {
            let far = b
                .solid
                .vertices
                .iter()
                .map(|v| v.length())
                .fold(0.0, f64::max);
            assert!(far < r + 1e-6, "{}", b.name);
            volume += b.solid.volume();
            woods += usize::from(b.name.starts_with("wood"));
        }
    }
    assert_eq!(woods, 32);
    let kinds = n["faces"].as_array().unwrap();
    assert_eq!(kinds.iter().filter(|k| *k == "pentagon").count(), 12);
    assert_eq!(kinds.iter().filter(|k| *k == "hexagon").count(), 20);
    // The pieces fill most of the shell between the core and the
    // sphere: the rest is the gaps, the seats and the sphere's facets.
    let inside = |rho: f64| -> f64 {
        // A truncated icosahedron's volume from its pentagons' distance.
        let edge = rho / 2.327_438_436_766_327;
        (125.0 + 43.0 * 5f64.sqrt()) / 4.0 * edge.powi(3)
    };
    let shell = 4.0 / 3.0 * std::f64::consts::PI * r.powi(3)
        - inside(n["pentagon"]["flat_face_from_centre"].as_f64().unwrap());
    println!(
        "the pieces are {:.1} % of the shell",
        100.0 * volume / shell
    );
    assert!(volume / shell > 0.97 && volume < shell);
    assert!(reach < r - n["ball"]["shell"].as_f64().unwrap() + 10.0);
    let weights = &n["weights"];
    assert!(weights["ball"].as_f64().unwrap() > weights["core"].as_f64().unwrap());
}

#[test]
fn the_line_of_maple_goes_through_every_piece_once_and_closes() {
    let (mut doc, n) = (load(), numbers());
    let res = doc
        .regenerate_assembly(tab_named(&doc, "ball on its base"))
        .unwrap();
    // Where each piece is: the middle of its wood, as a direction.
    let at: Vec<ok_math::Vec3> = (1..=32)
        .map(|k| {
            let s = &body(&res.bodies, &format!("wood {k}")).solid;
            let sum = s
                .vertices
                .iter()
                .fold(ok_math::Vec3::new(0.0, 0.0, 0.0), |a, v| a + *v);
            sum * (1.0 / sum.length())
        })
        .collect();
    // Neighbours are 37 or 42 degrees apart; nothing else is nearer
    // than 63.
    let beside = |a: usize, b: usize| at[a].dot(at[b]) > 50f64.to_radians().cos();
    let line = &n["line"];
    let order: Vec<usize> = line["order"]
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_u64().unwrap() as usize - 1)
        .collect();
    let mut seen = order.clone();
    seen.sort_unstable();
    assert_eq!(seen, (0..32).collect::<Vec<_>>());
    let kinds = n["faces"].as_array().unwrap();
    let mut blanks = std::collections::BTreeMap::new();
    for i in 0..32 {
        let (before, here, after) = (order[(i + 31) % 32], order[i], order[(i + 1) % 32]);
        assert!(beside(here, after), "pieces {} and {}", here + 1, after + 1);
        // The strip leaves by the sides the two neighbours are across.
        let across = n["neighbours"][here].as_array().unwrap();
        let sides = line["sides"][here].as_array().unwrap();
        let (a, c) = (
            sides[0].as_u64().unwrap() as usize,
            sides[1].as_u64().unwrap() as usize,
        );
        assert_eq!(across[a].as_u64().unwrap() as usize - 1, before);
        assert_eq!(across[c].as_u64().unwrap() as usize - 1, after);
        for g in across {
            assert!(beside(here, g.as_u64().unwrap() as usize - 1));
        }
        let m = across.len();
        let d = a.abs_diff(c).min(m - a.abs_diff(c));
        *blanks
            .entry(format!(
                "{}, {} degrees",
                kinds[here].as_str().unwrap(),
                360 * d / m
            ))
            .or_insert(0u64) += 1;
    }
    println!("{blanks:?}");
    assert_eq!(blanks.len(), 3, "three kinds of block");
    for (kind, count) in &blanks {
        assert_eq!(line["blanks"][kind].as_u64().unwrap(), *count);
    }
    assert!(line["width"].as_f64().unwrap() < 10.0);
    // Where the line turns it is an arc about the point where the two
    // sides' lines meet, so it crosses both sides squarely.
    for (kind, turn) in [("pentagon", 72.0f64), ("hexagon", 120.0)] {
        let middle = n[kind]["wood"]["side_middle_from_axis"].as_f64().unwrap();
        let radius = line["arc_radius"][format!("{kind}, {turn} degrees")]
            .as_f64()
            .unwrap();
        assert!((radius - middle * (turn / 2.0).to_radians().tan()).abs() < 1e-9);
        assert!(radius > 20.0, "{kind} {radius}");
    }
}

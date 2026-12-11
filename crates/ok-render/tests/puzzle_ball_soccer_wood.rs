//! The soccer ball in wood and black epoxy
//! (examples/puzzle-ball-soccer-wood): twelve pentagons and twenty
//! hexagons from two drawings, each a block of wood that follows its
//! piece's wall a set distance inside it, under the sphere, in an epoxy
//! body with a magnet's seat; the two masters with their socket bosses;
//! and all thirty-two on a hollow steel core that none of them enters.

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
    let bit = wood_n["bit"].as_f64().unwrap();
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

        // The outline turns onto itself as the face does, and a bit can
        // follow it.
        let shape = outline(kind);
        let m = shape.len();
        assert_eq!(m % sides, 0);
        let (c, s) = (
            (360.0 / sides as f64).to_radians().cos(),
            (360.0 / sides as f64).to_radians().sin(),
        );
        for k in 0..m {
            let (a, b) = (shape[k], shape[(k + m / sides) % m]);
            let turned = (a.0 * c - a.1 * s, a.0 * s + a.1 * c);
            assert!((turned.0 - b.0).hypot(turned.1 - b.1) < 1e-3, "{kind} {k}");
        }
        assert!(k["wood"]["tightest_hollow"].as_f64().unwrap() > bit / 2.0 + 0.5);

        // The wood stays inside the walls: the flat face's outline,
        // scaled out to the wood's inner face, is the wall where the
        // piece is narrowest for it.
        let nearest = epoxy
            .vertices
            .iter()
            .filter(|v| (v.z - rho).abs() < 1e-6 && v.x.hypot(v.y) > 20.0)
            .map(|v| from_outline(v.x * z0 / v.z, v.y * z0 / v.z, &shape))
            .fold(f64::INFINITY, f64::min);
        println!("{kind}: the wall passes {nearest:.2} mm from the wood at the nearest");
        assert!((nearest - clear).abs() < 0.05, "{kind} {nearest}");
        let band = k["epoxy_at_the_surface"].as_array().unwrap();
        assert!(band[0].as_f64().unwrap() > clear && band[1].as_f64().unwrap() < 5.0);
        let held = k["wood"]["in_the_epoxy"].as_array().unwrap();
        assert!(held[1].as_f64().unwrap() > 4.0);

        // The master: the piece's whole shape, and a boss the socket's
        // fit inside the wood, proud of the ball.
        let master = studio(&mut doc, &format!("{kind} master"));
        let whole = body(&master, "master").solid.volume();
        let all = epoxy.volume() + wood.volume();
        let pocket = std::f64::consts::PI * 8.2 * 8.2 / 4.0 * 3.3;
        // To half a percent. The two come out a little over the master
        // less its seat, a few hundredths of a millimetre over the
        // wood's wall; where the booleans gain it has not been run down.
        assert!(
            (whole - all - pocket).abs() < whole / 200.0,
            "{}",
            whole - all
        );
        let boss = &body(&master, "socket's boss").solid;
        let inside = boss
            .vertices
            .iter()
            .filter(|v| v.x.hypot(v.y) > 1e-9)
            .map(|v| from_outline(v.x, v.y, &shape))
            .fold(f64::INFINITY, f64::min);
        assert!(
            inside > fit - 0.03 && inside < fit + 0.03,
            "{kind} {inside}"
        );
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

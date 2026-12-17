//! The puzzle ball (examples/puzzle-ball): the piece regenerates as
//! one closed body from the core's face to the sphere; every wall lies
//! on rays through the ball's centre and leans back from the piece's
//! own axis, so it lifts straight out; turned a fifth of a turn it is
//! itself; the twelve in the ball, their pins and magnets and the core
//! have nothing in common, piece against piece and every part against
//! the core, and fill the sphere round the core but for the gaps; one
//! piece drawn out goes along its own radius; and the STLs lie on the
//! bed.

use ok_brep::{BoolOp, Solid, Transform};
use ok_math::Vec3;
use ok_model::{Body, Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-ball")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball.json")).unwrap();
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

fn common(a: &Solid, b: &Solid) -> f64 {
    ok_brep::boolean(a, b, BoolOp::Intersection)
        .map(|s| s.volume().abs())
        .unwrap_or(0.0)
}

fn piece(doc: &mut Document) -> Solid {
    let r = doc
        .regenerate_studio(tab_named(doc, "piece"), None)
        .unwrap();
    assert!(
        r.statuses.iter().all(|f| f.error.is_none()),
        "{:?}",
        r.statuses
    );
    assert_eq!(r.bodies.len(), 1, "one piece");
    let b = &r.bodies[0];
    b.solid.validate().unwrap();
    assert_eq!(
        b.material.as_ref().map(|m| m.name.as_str()),
        Some("hard maple")
    );
    b.solid.clone()
}

/// The z range of a binary STL and its triangle count.
fn stl_z(name: &str) -> (usize, f64, f64) {
    let bytes = std::fs::read(dir().join("out").join(name)).unwrap();
    let tris = u32::from_le_bytes(bytes[80..84].try_into().unwrap()) as usize;
    assert_eq!(bytes.len(), 84 + 50 * tris, "{name}: a binary STL");
    let (mut lo, mut hi) = (f64::INFINITY, f64::NEG_INFINITY);
    for t in 0..tris {
        let rec = &bytes[84 + 50 * t..84 + 50 * t + 48];
        for v in 0..3 {
            let at = 12 + 12 * v + 8;
            let z = f32::from_le_bytes(rec[at..at + 4].try_into().unwrap()) as f64;
            lo = lo.min(z);
            hi = hi.max(z);
        }
    }
    (tris, lo, hi)
}

#[test]
fn the_piece_is_a_wedge_that_lifts_straight_out() {
    let (mut doc, n) = (load(), numbers());
    let (r, rho) = (num(&n, "ball", "r"), num(&n, "ball", "rho"));
    let p = piece(&mut doc);
    // From the core's face to the sphere, and nothing outside the sphere.
    let (lo, hi) = p.bounds().unwrap();
    println!("piece: z {:.3}..{:.3}, {:.0} mm3", lo.z, hi.z, p.volume());
    assert!((lo.z - rho).abs() < 1e-6, "underside at {}", lo.z);
    assert!(hi.z <= r + 1e-6 && hi.z > r - 0.1, "dome top at {}", hi.z);
    let far = p.vertices.iter().map(|v| v.length()).fold(0.0, f64::max);
    assert!(
        (far - r).abs() < 1e-6,
        "farthest corner {far} from the centre"
    );
    assert!((p.volume() - num(&n, "piece", "volume")).abs() < 1.0);
    // The walls: the faces whose planes hold the ball's centre. Five
    // edges of `steps` pieces each, and every one leaning back from
    // +z, the way the piece comes out, by at least what the script
    // found on its outline.
    let least = num(&n, "edge", "least_draft_deg");
    let mut walls = 0;
    let mut worst = 90.0_f64;
    let mut wall_area = 0.0;
    for poly in p.polygons() {
        let nrm = poly.plane.normal;
        if nrm.dot(poly.plane.origin).abs() > 1e-6 {
            continue;
        }
        walls += 1;
        worst = worst.min((-nrm.z).asin().to_degrees());
        let ring = &poly.loops[0];
        let mut a = Vec3::ZERO;
        for i in 1..ring.len() - 1 {
            a += (ring[i] - ring[0]).cross(ring[i + 1] - ring[0]);
        }
        wall_area += a.length() / 2.0;
    }
    let steps = num(&n, "edge", "steps") as usize;
    println!("{walls} wall facets, leaning back {worst:.2} deg at least, {wall_area:.0} mm2");
    assert!(walls >= 5 * steps, "{walls} wall facets");
    assert!(
        worst > least - 0.01 && worst > 10.0,
        "a wall leans back only {worst} deg"
    );
    // Five ways round: a fifth of a turn about its own axis puts
    // every corner of the underside's outline on another.
    let turn = Transform::rotation(Vec3::ZERO, Vec3::Z, 72.0_f64.to_radians());
    let outline: Vec<Vec3> = p
        .vertices
        .iter()
        .filter(|v| (v.z - rho).abs() < 1e-9 && v.x.hypot(v.y) > 10.0)
        .copied()
        .collect();
    assert_eq!(outline.len(), 5 * steps, "corners of the outline");
    let off = outline
        .iter()
        .map(|v| {
            let t = turn.apply_point(*v);
            outline
                .iter()
                .map(|w| (*w - t).length())
                .fold(f64::INFINITY, f64::min)
        })
        .fold(0.0, f64::max);
    println!("turned 72 deg: the outline's corners within {off:.2e} mm of each other");
    assert!(off < 1e-6, "{off}");
    // The pin's hole: a post down it from the underside finds no wood.
    let hole = num(&n, "pin", "hole");
    let depth = num(&n, "pin", "in_piece");
    let post = |d: f64, z0: f64, z1: f64| {
        let ring: Vec<ok_math::Vec2> = (0..48)
            .map(|i| {
                let a = i as f64 * std::f64::consts::TAU / 48.0;
                ok_math::Vec2::new(d / 2.0 * a.cos(), d / 2.0 * a.sin())
            })
            .collect();
        let profile = ok_sketch::Profile {
            outer: ok_sketch::Loop::polygon(ring),
            holes: Vec::new(),
        };
        ok_brep::extrude(&profile, &ok_math::Plane::XY, z0, z1, 1).unwrap()
    };
    assert!(common(&p, &post(hole - 0.2, rho, rho + depth - 0.1)) < 1e-6);
    assert!(
        common(&p, &post(hole - 0.2, rho + depth + 0.1, rho + depth + 2.0)) > 1.0,
        "wood above the hole"
    );
}

#[test]
fn the_twelve_fit_round_the_core_without_touching() {
    let (mut doc, n) = (load(), numbers());
    let (r, rho) = (num(&n, "ball", "r"), num(&n, "ball", "rho"));
    let res = doc.regenerate_assembly(tab_named(&doc, "ball")).unwrap();
    assert!(res.instance_errors.is_empty() && res.mate_errors.is_empty());
    assert_eq!(res.bodies.len(), 37, "a core, 12 pieces, pins and magnets");
    let core = &body(&res.bodies, "core").solid;
    core.validate().unwrap();
    let (clo, chi) = core.bounds().unwrap();
    assert!((chi.z - rho).abs() < 1e-6 && (clo.z + rho).abs() < 1e-6);
    assert!((core.volume() - num(&n, "core", "volume")).abs() < 1.0);
    let pieces: Vec<&Solid> = (1..=12)
        .map(|k| &body(&res.bodies, &format!("piece {k}")).solid)
        .collect();
    // Each piece on its own face: the twelve middles point twelve
    // ways, each opposite another, and no piece reaches past the ball.
    let dirs: Vec<Vec3> = pieces
        .iter()
        .map(|p| p.centroid().unwrap().normalized().unwrap())
        .collect();
    for (i, a) in dirs.iter().enumerate() {
        let opposite = dirs.iter().filter(|b| a.dot(**b) < -0.999).count();
        let beside = dirs
            .iter()
            .filter(|b| (a.dot(**b) - 0.2_f64.sqrt()).abs() < 1e-3)
            .count();
        assert_eq!((opposite, beside), (1, 5), "piece {}", i + 1);
        let far = pieces[i]
            .vertices
            .iter()
            .map(|v| v.length())
            .fold(0.0, f64::max);
        assert!(far < r + 1e-6, "piece {} out to {far}", i + 1);
    }
    // Nothing in common: every piece against the core and against
    // every other piece, each pin and magnet against the core and the
    // pin against its piece.
    let mut pairs = 0;
    for (i, a) in pieces.iter().enumerate() {
        let c = common(a, core);
        assert!(c < 1e-6, "piece {} and the core share {c} mm3", i + 1);
        for (j, b) in pieces.iter().enumerate().skip(i + 1) {
            if dirs[i].dot(dirs[j]) < 0.0 {
                continue;
            }
            let c = common(a, b);
            assert!(c < 1e-6, "pieces {} and {} share {c} mm3", i + 1, j + 1);
            pairs += 1;
        }
        let pin = &body(&res.bodies, &format!("pin {}", i + 1)).solid;
        let magnet = &body(&res.bodies, &format!("magnet {}", i + 1)).solid;
        for (what, s) in [("pin", pin), ("magnet", magnet)] {
            let c = common(s, core);
            assert!(c < 1e-6, "{what} {} and the core share {c} mm3", i + 1);
        }
        let c = common(pin, a);
        assert!(c < 1e-6, "pin {} and its piece share {c} mm3", i + 1);
        // The pin stands in both: its ends either side of the face.
        let along = |v: &Vec3| v.dot(dirs_axis(&res.bodies, i + 1));
        let (lo, hi) = pin.vertices.iter().fold((f64::INFINITY, 0.0_f64), |m, v| {
            (m.0.min(along(v)), m.1.max(along(v)))
        });
        assert!(
            (hi - rho - num(&n, "pin", "in_piece")).abs() < 1e-6
                && (lo - rho + num(&n, "pin", "l") - num(&n, "pin", "in_piece")).abs() < 1e-6,
            "pin {} from {lo} to {hi}",
            i + 1
        );
    }
    assert_eq!(pairs, 30, "one pair to each of the dodecahedron's edges");
    // And the check can see: a piece turned a tenth of a turn in its
    // place, bumps where its neighbours' bumps are, runs into them.
    let wrong = pieces[0].transformed(&Transform::rotation(
        Vec3::ZERO,
        dirs[0],
        36.0_f64.to_radians(),
    ));
    let next = (1..12).find(|&j| dirs[0].dot(dirs[j]) > 0.0).unwrap();
    let c = common(&wrong, pieces[next]);
    println!("a piece turned 36 deg shares {c:.0} mm3 with a neighbour");
    assert!(c > 10.0, "{c}");
    // The twelve fill the sphere round the core but for the gaps and
    // the dome's facets: the fraction the script wrote, over 96 %.
    let total: f64 = pieces.iter().map(|p| p.volume()).sum();
    let holes = 12.0
        * std::f64::consts::PI
        * (num(&n, "core", "hole") / 2.0).powi(2)
        * num(&n, "core", "hole_depth");
    let shell = 4.0 / 3.0 * std::f64::consts::PI * r.powi(3) - core.volume() - holes;
    let filled = total / shell;
    println!("the twelve fill {:.2} % of the shell", 100.0 * filled);
    assert!((filled - n["filled"].as_f64().unwrap()).abs() < 2e-3);
    assert!(filled > 0.96 && filled < 1.0, "{filled}");
}

/// The axis of piece `k`: the magnet under it lies along it.
fn dirs_axis(bodies: &[Body], k: usize) -> Vec3 {
    body(bodies, &format!("magnet {k}"))
        .solid
        .centroid()
        .unwrap()
        .normalized()
        .unwrap()
}

#[test]
fn one_piece_comes_out_along_its_own_radius_and_the_prints_lie_on_the_bed() {
    let (mut doc, n) = (load(), numbers());
    let lift = n["lift"].as_f64().unwrap();
    let inside = doc.regenerate_assembly(tab_named(&doc, "ball")).unwrap();
    let out = doc.regenerate_assembly(tab_named(&doc, "one out")).unwrap();
    assert!(out.instance_errors.is_empty() && out.mate_errors.is_empty());
    for (what, k) in [("piece", 1), ("pin", 1)] {
        let name = format!("{what} {k}");
        let was = body(&inside.bodies, &name).solid.centroid().unwrap();
        let is = body(&out.bodies, &name).solid.centroid().unwrap();
        let moved = is - was;
        assert!(
            (moved.length() - lift).abs() < 1e-6
                && moved
                    .normalized()
                    .unwrap()
                    .dot(dirs_axis(&inside.bodies, k))
                    > 0.999_999,
            "{name} moved {moved:?}"
        );
    }
    for k in 2..=12 {
        let name = format!("piece {k}");
        let was = body(&inside.bodies, &name).solid.centroid().unwrap();
        let is = body(&out.bodies, &name).solid.centroid().unwrap();
        assert!((is - was).length() < 1e-9, "{name} stays");
    }
    // The STLs: the piece on its underside, as thick as the shell; the
    // core on a face, twice its inradius tall.
    let shell = num(&n, "ball", "shell");
    let (tris, lo, hi) = stl_z("piece.stl");
    println!("piece.stl: {tris} triangles, z {lo:.3}..{hi:.3}");
    assert!(lo.abs() < 1e-3 && (hi - shell).abs() < 1e-3);
    let (tris, lo, hi) = stl_z("core.stl");
    println!("core.stl: {tris} triangles, z {lo:.3}..{hi:.3}");
    assert!(lo.abs() < 1e-3 && (hi - 2.0 * num(&n, "ball", "rho")).abs() < 1e-3);
}

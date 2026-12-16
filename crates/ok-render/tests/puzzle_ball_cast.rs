//! The puzzle ball to cast (examples/puzzle-ball-cast): the piece is
//! one closed body from its flat face to the sphere, every wall
//! leaning back from its own axis so that it drops straight in, and
//! itself after a fifth of a turn; the twelve in the ball share
//! nothing; in every seam a magnet in one piece faces a steel disc in
//! the other across the gap, each in its own seat and clear of both
//! pieces; the mould's ring stands round the master with silicone to
//! spare; and each stencil is a thin cap inside the piece's outline
//! with as many holes as the script counted dots.

use ok_brep::{BoolOp, Solid, Transform};
use ok_math::Vec3;
use ok_model::{Body, Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-ball-cast")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_cast.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_cast.json")).unwrap();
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
fn the_piece_drops_straight_in_and_is_itself_after_a_fifth_of_a_turn() {
    let (mut doc, n) = (load(), numbers());
    let (r, rho) = (num(&n, "ball", "r"), num(&n, "ball", "rho"));
    let bodies = studio(&mut doc, "piece");
    assert_eq!(bodies.len(), 1);
    let p = &bodies[0].solid;
    p.validate().unwrap();
    let (lo, hi) = p.bounds().unwrap();
    assert!((lo.z - rho).abs() < 1e-6, "flat face at {}", lo.z);
    assert!(hi.z <= r + 1e-6 && hi.z > r - 0.1, "dome top at {}", hi.z);
    let far = p.vertices.iter().map(|v| v.length()).fold(0.0, f64::max);
    assert!((far - r).abs() < 1e-6, "farthest corner {far}");
    assert!((p.volume() - num(&n, "piece", "volume")).abs() < 1.0);
    // The walls: the facets whose planes hold the ball's centre. Each
    // leans back from +z, the way the piece goes in, by what the
    // script found on its outline.
    let least = num(&n, "seam", "least_draft_deg");
    let mut worst = 90.0_f64;
    let mut walls = 0;
    for poly in p.polygons() {
        let nrm = poly.plane.normal;
        if nrm.dot(poly.plane.origin).abs() > 1e-6 {
            continue;
        }
        walls += 1;
        worst = worst.min((-nrm.z).asin().to_degrees());
    }
    println!("{walls} wall facets, leaning back {worst:.2} deg at least");
    assert!(walls > 100);
    assert!(worst > least - 0.01 && worst > 8.0, "{worst}");
    // A fifth of a turn about its own axis puts every corner of the
    // flat face's outline on another.
    let turn = Transform::rotation(Vec3::ZERO, Vec3::Z, 72.0_f64.to_radians());
    let outline: Vec<Vec3> = p
        .vertices
        .iter()
        .filter(|v| (v.z - rho).abs() < 1e-9)
        .copied()
        .collect();
    assert!(outline.len() >= 200, "{} corners", outline.len());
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
    // The print: on its flat face.
    let (count, zlo, zhi) = stl_z("piece.stl");
    assert!(count > 500 && zlo.abs() < 1e-4 && (zhi - (r - rho)).abs() < 1e-3);
}

#[test]
fn the_twelve_share_nothing_and_a_magnet_faces_steel_in_every_seam() {
    let (mut doc, n) = (load(), numbers());
    let res = doc.regenerate_assembly(tab_named(&doc, "ball")).unwrap();
    assert!(res.instance_errors.is_empty() && res.mate_errors.is_empty());
    assert_eq!(res.bodies.len(), 12 + 60, "12 pieces, 30 magnets, 30 discs");
    let pieces: Vec<&Solid> = (1..=12)
        .map(|k| &body(&res.bodies, &format!("piece {k}")).solid)
        .collect();
    let dirs: Vec<Vec3> = pieces
        .iter()
        .map(|p| p.centroid().unwrap().normalized().unwrap())
        .collect();
    let mut seams = 0;
    for i in 0..12 {
        for j in i + 1..12 {
            if dirs[i].dot(dirs[j]) < 0.0 {
                continue;
            }
            let c = common(pieces[i], pieces[j]);
            assert!(c < 1e-6, "pieces {} and {} share {c} mm3", i + 1, j + 1);
            seams += 1;
        }
    }
    assert_eq!(seams, 30);

    let pairs = n["pairs"].as_array().unwrap();
    assert_eq!(pairs.len(), 30);
    let (t, under) = (num(&n, "disc", "t"), num(&n, "disc", "under"));
    let mut widest = 0.0_f64;
    for pair in pairs {
        let magnet = &body(&res.bodies, pair["magnet"].as_str().unwrap()).solid;
        let steel = &body(&res.bodies, pair["steel"].as_str().unwrap()).solid;
        let (a, b) = (
            pair["pieces"][0].as_u64().unwrap() as usize - 1,
            pair["pieces"][1].as_u64().unwrap() as usize - 1,
        );
        for (what, s) in [("magnet", magnet), ("steel", steel)] {
            for k in [a, b] {
                let c = common(s, pieces[k]);
                assert!(c < 1e-6, "{what} of {pair} in piece {}: {c} mm3", k + 1);
            }
        }
        assert!(common(magnet, steel) < 1e-9);
        // And the check can see: the magnet 2 mm deeper is in the piece.
        let deeper = (magnet.centroid().unwrap() - steel.centroid().unwrap())
            .normalized()
            .unwrap()
            * 2.0;
        let sunk = magnet.transformed(&Transform::translation(deeper));
        assert!(common(&sunk, pieces[a]) > 5.0, "{pair}");
        // Face to face: on one line square to both, their middles the
        // discs' thickness and the gap between their faces apart.
        let (cm, cs) = (magnet.centroid().unwrap(), steel.centroid().unwrap());
        let between = cs - cm;
        let gap = between.length() - t;
        widest = widest.max(gap);
        assert!(
            gap > 2.0 * under && gap < 2.0 * under + 0.6,
            "{pair}: {gap}"
        );
        let line = between.normalized().unwrap();
        let spread = |s: &Solid| {
            s.vertices
                .iter()
                .map(|v| (*v - cm).dot(line))
                .fold((f64::INFINITY, f64::NEG_INFINITY), |m, x| {
                    (m.0.min(x), m.1.max(x))
                })
        };
        let (m, s) = (spread(magnet), spread(steel));
        assert!(
            (m.1 - m.0 - t).abs() < 1e-6,
            "{pair}: magnet square to the line"
        );
        assert!(
            (s.1 - s.0 - t).abs() < 1e-6,
            "{pair}: steel square to the line"
        );
        // Each in its own piece's seat: wood all round it there.
        assert!((cm.dot(dirs[a]) > cm.dot(dirs[b])) && (cs.dot(dirs[b]) > cs.dot(dirs[a])));
    }
    println!("magnet to steel: {widest:.2} mm between faces at most");

    // One out: piece 1 and its discs along its own radius.
    let out = doc.regenerate_assembly(tab_named(&doc, "one out")).unwrap();
    let lift = n["lift"].as_f64().unwrap();
    let moved =
        body(&out.bodies, "piece 1").solid.centroid().unwrap() - pieces[0].centroid().unwrap();
    assert!((moved - dirs[0] * lift).length() < 1e-3);
}

#[test]
fn the_mould_holds_the_master_and_the_stencils_have_their_dots() {
    let (mut doc, n) = (load(), numbers());
    let (r, rho) = (num(&n, "ball", "r"), num(&n, "ball", "rho"));
    let res = doc
        .regenerate_assembly(tab_named(&doc, "pouring the mould"))
        .unwrap();
    assert_eq!(res.bodies.len(), 3);
    let master = &body(&res.bodies, "master").solid;
    let ring = &body(&res.bodies, "ring").solid;
    let floor = &body(&res.bodies, "floor").solid;
    assert!(common(master, ring) < 1e-6 && common(master, floor) < 1e-6);
    assert!(common(ring, floor) < 1e-6);
    let (mlo, mhi) = master.bounds().unwrap();
    let (rlo, rhi) = ring.bounds().unwrap();
    assert!(
        mlo.z.abs() < 1e-6 && rlo.z.abs() < 1e-6,
        "both on the floor"
    );
    let wall = num(&n, "mold", "wall");
    assert!((rhi.z - mhi.z - wall).abs() < 0.1, "silicone over the top");
    let reach = master
        .vertices
        .iter()
        .map(|v| v.x.hypot(v.y))
        .fold(0.0, f64::max);
    let inner = num(&n, "mold", "inner_r");
    println!("master out to {reach:.2}, ring inside {inner:.2}");
    assert!(inner - reach > wall - 0.5 && inner - reach < wall + 0.5);
    let poured = std::f64::consts::PI * inner * inner * rhi.z - master.volume();
    let ml = num(&n, "mold", "silicone_ml");
    assert!((poured / 1000.0 - ml).abs() < 1.0 && ml > 80.0 && ml < 200.0);
    for name in ["mold_ring.stl", "mold_floor.stl"] {
        let (count, zlo, _) = stl_z(name);
        assert!(count > 50 && zlo.abs() < 1e-4, "{name}");
    }

    // The stencils. A piece's two have every dot between them; each is
    // a cap 1.2 thick under the sphere, and a hole takes out about its
    // own cylinder.
    let (t, dot) = (num(&n, "stencil", "t"), num(&n, "stencil", "dot"));
    let (plo, phi) = studio(&mut doc, "piece")[0].solid.bounds().unwrap();
    let (mut holes, mut made) = (0, 0);
    for row in n["stencils"].as_array().unwrap() {
        let k = row["piece"].as_u64().unwrap();
        let mut blank = None;
        for what in ["land", "sea"] {
            let dots = row[what].as_u64().unwrap() as usize;
            holes += dots;
            let name = format!("stencil {k} {what}");
            if dots == 0 {
                assert!(doc.tabs.iter().all(|tab| tab.name() != name));
                continue;
            }
            let bodies = studio(&mut doc, &name);
            assert_eq!(bodies.len(), 1, "{name}");
            let s = &bodies[0].solid;
            s.validate().unwrap();
            made += 1;
            let (near, far) = s
                .vertices
                .iter()
                .map(|v| v.length())
                .fold((f64::INFINITY, 0.0_f64), |m, x| (m.0.min(x), m.1.max(x)));
            assert!((far - r).abs() < 1e-6 && near > r - t - 0.3, "{name}");
            assert!((s.volume() - n["stencil"]["volume"][&name].as_f64().unwrap()).abs() < 1.0);
            // Inside the piece's own outline, so it lies in the mould.
            let (slo, shi) = s.bounds().unwrap();
            assert!(slo.x > plo.x && slo.y > plo.y && shi.x < phi.x && shi.y < phi.y);
            // With no holes it would be this much: the same for both.
            let whole = s.volume() + dots as f64 * std::f64::consts::PI * dot * dot / 4.0 * t;
            if let Some(other) = blank {
                let off: f64 = whole - other;
                assert!(off.abs() < 0.12 * whole, "{name}: {whole} and {other}");
            }
            blank = Some(whole);
        }
    }
    assert_eq!(holes as f64, num(&n, "stencil", "placed"));
    assert!(
        holes > 1200 && made >= 20,
        "{holes} dots on {made} stencils"
    );
    for name in ["stencil_03_land.stl", "stencil_03_sea.stl"] {
        let (count, zlo, zhi) = stl_z(name);
        assert!(
            count > 1000 && zlo > rho && (zhi - r).abs() < 0.05,
            "{name}"
        );
    }
}

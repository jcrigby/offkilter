//! The soccer puzzle ball (examples/puzzle-ball-soccer): the keyed
//! ball as a truncated icosahedron. Thirty-two pieces, twelve
//! pentagons and twenty hexagons, each one closed body from the
//! hollow's flat face to the sphere, with as many knobs as it has
//! neighbours that go in before it; in the ball no piece shares
//! anything with a neighbour; every piece, drawn out along its own
//! axis, clears every neighbour that went in before it, so the ball
//! goes together in the order of the pieces' numbers; every piece but
//! the last, drawn out the same way, runs into a later neighbour's
//! knob, so the last piece is the key; a magnet beside every knob
//! faces a steel disc beside its socket across the gap, each in its
//! own hole; and the STLs lie on the bed.

use ok_brep::{BoolOp, Solid, Transform};
use ok_math::Vec3;
use ok_model::{Body, Document, TabId};
use std::path::PathBuf;

const PIECES: usize = 32;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-ball-soccer")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_soccer.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_ball_soccer.json")).unwrap();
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

fn axis(n: &serde_json::Value, k: usize) -> Vec3 {
    let a = &n["pieces"][k]["axis"];
    Vec3::new(
        a[0].as_f64().unwrap(),
        a[1].as_f64().unwrap(),
        a[2].as_f64().unwrap(),
    )
}

#[test]
fn thirty_two_pieces_each_from_its_flat_face_to_the_sphere() {
    let (mut doc, n) = (load(), numbers());
    let r = num(&n, "ball", "r");
    assert_eq!(n["pieces"].as_array().unwrap().len(), PIECES);
    let mut knobs = Vec::new();
    let mut sides = [0; 7];
    for k in 0..PIECES {
        let rho = n["pieces"][k]["rho"].as_f64().unwrap();
        let m = n["pieces"][k]["sides"].as_u64().unwrap() as usize;
        sides[m] += 1;
        let name = format!("piece {}", k + 1);
        let res = doc.regenerate_studio(tab_named(&doc, &name), None).unwrap();
        assert!(
            res.statuses.iter().all(|f| f.error.is_none()),
            "{name}: {:?}",
            res.statuses
        );
        assert_eq!(res.bodies.len(), 1, "{name}: one body");
        let s = &res.bodies[0].solid;
        s.validate().unwrap();
        let (lo, hi) = s.bounds().unwrap();
        assert!((lo.z - rho).abs() < 1e-6, "{name}: underside at {}", lo.z);
        assert!(
            hi.z <= r + 1e-6 && hi.z > r - 0.1,
            "{name}: top at {}",
            hi.z
        );
        let far = s.vertices.iter().map(|v| v.length()).fold(0.0, f64::max);
        assert!(far < r + 1e-6, "{name}: out to {far}");
        let v = n["pieces"][k]["volume"].as_f64().unwrap();
        assert!((s.volume() - v).abs() < 1.0, "{name}: {}", s.volume());
        knobs.push((n["pieces"][k]["knobs"].as_u64().unwrap(), s.volume(), m));
        // A flat inside face with as many sides as the piece.
        assert!(m == 5 || m == 6, "{name}: {m} sides");
    }
    assert_eq!((sides[5], sides[6]), (12, 20));
    // The knobs: none on the first piece, five on the last (both
    // pentagons), ninety in all, one to an edge; and of two pieces of
    // one shape, the one with more knobs and fewer sockets has more
    // in it.
    let counts: Vec<u64> = knobs.iter().map(|k| k.0).collect();
    println!("knobs by piece: {counts:?}");
    assert_eq!((counts[0], counts[PIECES - 1]), (0, 5));
    assert_eq!((knobs[0].2, knobs[PIECES - 1].2), (5, 5));
    assert_eq!(counts.iter().sum::<u64>(), 90);
    for a in &knobs {
        for b in &knobs {
            assert!(a.2 != b.2 || a.0 <= b.0 || a.1 > b.1, "{a:?} against {b:?}");
        }
    }
    // The knobs drop in: the least their flanks lean back from their
    // owner's axis, as the script found it, is over three degrees; and
    // every head is wider than its neck.
    assert!(num(&n, "knob", "least_draft_deg") > 3.0);
    assert!(num(&n, "knob", "least_spread") > 0.9);
}

/// How many corners of `a` are inside `b`, or of `b` inside `a`: a
/// check for two bodies in each other's way that does not depend on a
/// boolean of surfaces that nearly touch.
fn corners_inside(a: &Solid, b: &Solid) -> usize {
    let one_way = |from: &Solid, into: &Solid| {
        let (lo, hi) = into.bounds().unwrap();
        from.vertices
            .iter()
            .filter(|v| {
                v.x > lo.x && v.x < hi.x && v.y > lo.y && v.y < hi.y && v.z > lo.z && v.z < hi.z
            })
            .filter(|v| into.contains(**v))
            .count()
    };
    one_way(a, b) + one_way(b, a)
}

#[test]
fn the_ball_goes_together_in_order_and_the_last_piece_is_the_key() {
    let (mut doc, n) = (load(), numbers());
    let res = doc.regenerate_assembly(tab_named(&doc, "ball")).unwrap();
    assert!(res.instance_errors.is_empty() && res.mate_errors.is_empty());
    assert_eq!(
        res.bodies.len(),
        PIECES + 180,
        "32 pieces, 90 magnets, 90 steel discs"
    );
    let pieces: Vec<&Solid> = (1..=PIECES)
        .map(|k| &body(&res.bodies, &format!("piece {k}")).solid)
        .collect();
    let axes: Vec<Vec3> = (0..PIECES).map(|k| axis(&n, k)).collect();
    for (k, p) in pieces.iter().enumerate() {
        let c = p.centroid().unwrap().normalized().unwrap();
        assert!(c.dot(axes[k]) > 0.99, "piece {} on its face", k + 1);
    }
    let lifted = |k: usize, by: f64| pieces[k].transformed(&Transform::translation(axes[k] * by));
    let mut pairs = 0;
    let mut by_corners = 0;
    let mut held = [false; PIECES];
    // The neighbours are the script's pairs, one to an edge, the
    // knob's piece the later of the two.
    for p in n["pairs"].as_array().unwrap() {
        {
            let late = p["knob"].as_u64().unwrap() as usize - 1;
            let early = p["socket"].as_u64().unwrap() as usize - 1;
            assert!(early < late && axes[late].dot(axes[early]) > 0.7);
            pairs += 1;
            // In place: nothing in common, by the boolean; where the
            // boolean gives up on two bodies whose walls nearly touch
            // along a knob, no corner of either inside the other.
            match ok_brep::boolean(pieces[late], pieces[early], BoolOp::Intersection) {
                Ok(s) => {
                    let shared = s.volume().abs();
                    assert!(
                        shared < 1e-6,
                        "pieces {} and {} share {shared} mm3",
                        late + 1,
                        early + 1
                    );
                }
                Err(_) => {
                    by_corners += 1;
                    assert_eq!(
                        corners_inside(pieces[late], pieces[early]),
                        0,
                        "pieces {} and {} are in each other",
                        late + 1,
                        early + 1
                    );
                }
            }
            // On the way in: no corner of the later piece inside the
            // earlier one, nor of the earlier inside the later, at
            // any height.
            for by in [0.5, 2.0, 6.0, 14.0] {
                let inside = corners_inside(&lifted(late, by), pieces[early]);
                assert_eq!(
                    inside,
                    0,
                    "piece {} at {by} mm out is in piece {}",
                    late + 1,
                    early + 1
                );
            }
            // The earlier one, drawn out under the later one's knob,
            // runs into it.
            let inside = corners_inside(&lifted(early, 2.0), pieces[late]);
            println!(
                "piece {} drawn 2 mm out under piece {}'s knob: {inside} corners in the way",
                early + 1,
                late + 1
            );
            assert!(
                inside > 10,
                "piece {} is not held by {}",
                early + 1,
                late + 1
            );
            held[early] = true;
        }
    }
    assert_eq!(pairs, 90, "one pair to each edge");
    println!("{by_corners} pairs checked in place by corners, the boolean having failed");
    assert!(
        by_corners < 30,
        "the boolean failed on {by_corners} pairs of 90"
    );
    assert!(
        held[..PIECES - 1].iter().all(|h| *h) && !held[PIECES - 1],
        "{held:?}"
    );
}

#[test]
fn a_magnet_beside_every_knob_faces_steel_beside_its_socket() {
    let (mut doc, n) = (load(), numbers());
    let res = doc.regenerate_assembly(tab_named(&doc, "ball")).unwrap();
    let (t, r) = (num(&n, "disc", "t"), num(&n, "disc", "r"));
    let pairs = n["pairs"].as_array().unwrap();
    assert_eq!(pairs.len(), 90);
    let mut magnets = [0u64; PIECES];
    for p in pairs {
        let (knob, socket) = (
            p["knob"].as_u64().unwrap() as usize,
            p["socket"].as_u64().unwrap() as usize,
        );
        assert!(knob > socket, "the knob is the later piece's");
        magnets[knob - 1] += 1;
        let magnet = body(&res.bodies, p["magnet"].as_str().unwrap());
        let steel = body(&res.bodies, p["steel"].as_str().unwrap());
        assert_eq!(
            magnet.material.as_ref().map(|m| m.name.as_str()),
            Some("neodymium")
        );
        assert_eq!(
            steel.material.as_ref().map(|m| m.name.as_str()),
            Some("steel")
        );
        // Each in its own piece's hole: nothing in common with either
        // piece, the whole disc under its own piece's wall.
        for (disc, own, other) in [(magnet, knob, socket), (steel, socket, knob)] {
            for k in [own, other] {
                let piece = &body(&res.bodies, &format!("piece {k}")).solid;
                let shared = common(&disc.solid, piece);
                assert!(
                    shared < 1e-6,
                    "{} shares {shared} mm3 with piece {k}",
                    disc.name
                );
            }
        }
        // Face to face: on one line square to the wall, a disc's
        // thickness and the gap apart, low in the wall.
        let (a, b) = (
            magnet.solid.centroid().unwrap(),
            steel.solid.centroid().unwrap(),
        );
        let between = (b - a).length();
        let gap = between - t;
        let mid = (a + b) / 2.0;
        assert!(
            gap > 0.2 && gap < 0.45,
            "{}: {gap} mm between the faces",
            magnet.name
        );
        assert!(
            (mid.length() - r).abs() < 0.05,
            "at {} from the centre",
            mid.length()
        );
        // Square to the wall: the line between them is square to the
        // radius there, and each disc's flat faces are square to it.
        let line = (b - a).normalized().unwrap();
        assert!(line.dot(mid.normalized().unwrap()).abs() < 0.01);
        for disc in [magnet, steel] {
            let flat = disc
                .solid
                .polygons()
                .iter()
                .filter(|q| q.plane.normal.dot(line).abs() > 0.999_99)
                .count();
            assert!(flat >= 2, "{} is not square to its wall", disc.name);
        }
    }
    println!("magnets by piece: {magnets:?}");
    for (k, m) in magnets.iter().enumerate() {
        assert_eq!(*m, n["pieces"][k]["knobs"].as_u64().unwrap());
    }
}

#[test]
fn the_key_comes_out_along_its_radius_and_the_prints_lie_on_the_bed() {
    let (mut doc, n) = (load(), numbers());
    let lift = n["lift"].as_f64().unwrap();
    let inside = doc.regenerate_assembly(tab_named(&doc, "ball")).unwrap();
    let out = doc.regenerate_assembly(tab_named(&doc, "key out")).unwrap();
    for k in 1..=PIECES {
        let name = format!("piece {k}");
        let was = body(&inside.bodies, &name).solid.centroid().unwrap();
        let is = body(&out.bodies, &name).solid.centroid().unwrap();
        let moved = is - was;
        if k == PIECES {
            assert!(
                (moved.length() - lift).abs() < 1e-6
                    && moved.normalized().unwrap().dot(axis(&n, PIECES - 1)) > 0.999_999,
                "the key moved {moved:?}"
            );
        } else {
            assert!(moved.length() < 1e-9, "{name} stays");
        }
    }
    let half = doc
        .regenerate_assembly(tab_named(&doc, "sixteen in"))
        .unwrap();
    let discs: u64 = (0..16)
        .map(|k| n["pieces"][k]["sides"].as_u64().unwrap())
        .sum();
    assert_eq!(
        half.bodies.len() as u64,
        16 + discs,
        "sixteen pieces and a disc in each of their walls"
    );
    // On the bed: each on its flat face, as tall as the shell is
    // through that piece, 20 for a pentagon and more for a hexagon.
    let (r, shell) = (num(&n, "ball", "r"), num(&n, "ball", "shell"));
    for k in 1..=PIECES {
        let (tris, lo, hi) = stl_z(&format!("piece_{k:02}.stl"));
        println!("piece_{k:02}.stl: {tris} triangles, z {lo:.3}..{hi:.3}");
        let tall = r - n["pieces"][k - 1]["rho"].as_f64().unwrap();
        assert!(lo.abs() < 1e-3 && (hi - tall).abs() < 1e-3);
        assert!(tall > shell - 1e-6 && tall < shell + 1.5);
    }
}

/// `reach.py`'s account of the pieces cut from a board with one
/// ball-nose bit, the outside face down and then up: it is of these
/// pieces, the bit leaves a little at every knob's foot and next to
/// nothing shut in under wood, the sockets stand back from it below
/// the surface, and so what is left on one piece is nowhere its
/// neighbour is by more than a shaving.
#[test]
fn a_ball_nose_bit_from_both_faces_leaves_nothing_in_a_neighbours_way() {
    let n = numbers();
    let json = std::fs::read_to_string(dir().join("out/reach.json")).unwrap();
    let reach: serde_json::Value = serde_json::from_str(&json).unwrap();
    let pieces = n["pieces"].as_array().unwrap();
    let cut = reach["pieces"].as_array().unwrap();
    assert_eq!(cut.len(), pieces.len());
    assert_eq!(
        reach["seams"].as_array().unwrap().len(),
        n["pairs"].as_array().unwrap().len()
    );
    assert!((reach["bit"].as_f64().unwrap() - 3.175).abs() < 1e-9);
    let relief = n["knob"]["socket_relief"].as_f64().unwrap();
    assert!(relief > 0.1);
    let shell = n["ball"]["shell"].as_f64().unwrap();
    for (k, c) in cut.iter().enumerate() {
        let left = c["left_mm3"].as_f64().unwrap();
        assert!(
            left > 1.0 && left < 45.0,
            "piece {}: {left} mm3 left",
            k + 1
        );
        assert!(c["hidden_mm3"].as_f64().unwrap() < 16.0, "piece {}", k + 1);
        assert!(c["reach_outside_up"].as_f64().unwrap() < shell + 2.0);
        assert!(c["reach_outside_down"].as_f64().unwrap() < shell + 2.0);
        let own = pieces[k]["relief"].as_f64().unwrap();
        assert!(
            own > 0.3 * relief && own < relief + 1e-9,
            "piece {}: relief {own}",
            k + 1
        );
    }
    let clash = reach["clash_mm3"].as_f64().unwrap();
    assert!(
        clash < 4.0,
        "{clash} mm3 of one piece's leavings in another"
    );
    for s in reach["seams"].as_array().unwrap() {
        assert!(s["clash_mm3"].as_f64().unwrap() < 0.6, "{s}");
    }
}

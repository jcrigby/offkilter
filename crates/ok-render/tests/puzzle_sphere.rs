//! The jigsaw puzzle on a sphere (examples/puzzle-sphere): the sector's
//! eighteen pieces regenerate closed, each between the shell's two
//! radii and inside its sector, at the volumes the script wrote; ten
//! sectors' worth fill the shell but for the gap; neighbours have
//! nothing in common, across a row, across the sector's side and
//! across the equator; the ball is 180 instances that cover every
//! direction once; and the plate's pieces lie face up on the bed.

use ok_brep::{BoolOp, Solid, Transform};
use ok_math::Vec3;
use ok_model::{Body, Document, TabId};
use std::f64::consts::PI;
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-sphere")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_sphere.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_sphere.json")).unwrap();
    serde_json::from_str(&json).unwrap()
}

fn tab_named(doc: &Document, name: &str) -> TabId {
    doc.tabs
        .iter()
        .find(|t| t.name() == name)
        .unwrap_or_else(|| panic!("no tab {name}"))
        .id
}

fn studio(doc: &mut Document, tab: &str) -> Vec<Body> {
    let r = doc.regenerate_studio(tab_named(doc, tab), None).unwrap();
    assert!(
        r.statuses.iter().all(|f| f.error.is_none()),
        "{:?}",
        r.statuses
    );
    for b in &r.bodies {
        b.solid.validate().unwrap();
    }
    r.bodies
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

#[test]
fn the_sector_is_eighteen_closed_pieces_of_the_shell() {
    let (mut doc, n) = (load(), numbers());
    let (ro, wall) = (
        n["diameter"].as_f64().unwrap() / 2.0,
        n["wall"].as_f64().unwrap(),
    );
    let sector = 360.0 / n["sectors"].as_f64().unwrap();
    let reach = n["reach"].as_f64().unwrap() + n["head_r"].as_f64().unwrap();
    // The pole piece's own edge: above it the sector's sides close in
    // and a knob's reach is many degrees of longitude.
    let top = n["lats"][5].as_f64().unwrap();
    let bodies = studio(&mut doc, "sector");
    let pieces = n["pieces"].as_array().unwrap();
    assert_eq!(bodies.len(), 18);
    assert_eq!(pieces.len(), 18);
    let mut sum = 0.0;
    for p in pieces {
        let b = body(&bodies, p["name"].as_str().unwrap());
        let v = b.solid.volume();
        sum += v;
        assert!(
            (v - p["volume"].as_f64().unwrap()).abs() < 0.01,
            "{}: {v} mm3",
            b.name
        );
        // Every corner on one of the shell's two spheres, and no
        // further outside the sector than a knob reaches.
        let slack = (reach / ro).to_degrees() / top.to_radians().cos();
        for q in &b.solid.vertices {
            let r = q.length();
            assert!(
                (r - ro).abs() < 1e-4 || (r - (ro - wall)).abs() < 1e-4,
                "{}: a corner at radius {r}",
                b.name
            );
            assert!(q.z > -reach, "{}: below the equator by {}", b.name, -q.z);
            let lat = (q.z / r).asin().to_degrees();
            let lon = q.y.atan2(q.x).to_degrees();
            if lat < top {
                assert!(
                    lon > -slack && lon < sector + slack,
                    "{}: a corner at longitude {lon}, latitude {lat}",
                    b.name
                );
            }
        }
    }
    // Ten sectors fill the shell, less the gap round every piece and
    // what flat facets leave off a sphere.
    let shell = 4.0 / 3.0 * PI * (ro.powi(3) - (ro - wall).powi(3));
    let made = 10.0 * sum;
    println!(
        "shell {shell:.0} mm3, pieces {made:.0} mm3, {:.2} % short",
        100.0 * (1.0 - made / shell)
    );
    assert!((shell - n["shell_volume"].as_f64().unwrap()).abs() < 1e-6);
    assert!(made < shell && made > 0.95 * shell, "{made} of {shell}");
}

#[test]
fn neighbours_have_nothing_in_common() {
    let (mut doc, n) = (load(), numbers());
    let sector = (2.0 * PI) / n["sectors"].as_f64().unwrap();
    let bodies = studio(&mut doc, "sector");
    let s = |name: &str| body(&bodies, name).solid.clone();
    let turned = |name: &str, k: f64| {
        s(name).transformed(&Transform::rotation(Vec3::ZERO, Vec3::Z, k * sector))
    };
    let over = |name: &str| s(name).transformed(&Transform::rotation(Vec3::ZERO, Vec3::X, PI));
    let pairs: Vec<(&str, Solid, Solid)> = vec![
        ("along a row", s("row 1 piece 1"), s("row 1 piece 2")),
        ("up a row", s("row 1 piece 2"), s("row 2 piece 2")),
        ("four to three", s("row 3 piece 2"), s("row 4 piece 1")),
        ("three to two", s("row 4 piece 2"), s("row 5 piece 1")),
        (
            "under the pole piece",
            s("row 5 piece 2"),
            s("row 6 piece 1"),
        ),
        (
            "across the sector's side",
            s("row 2 piece 4"),
            turned("row 2 piece 1", 1.0),
        ),
        (
            "two pole pieces",
            s("row 6 piece 1"),
            turned("row 6 piece 1", 1.0),
        ),
        (
            // Turned over about x, longitude 0..72 lands on -72..0;
            // one sector on and it is under the northern one again,
            // its fourth piece under the first.
            "across the equator",
            s("row 1 piece 1"),
            over("row 1 piece 4").transformed(&Transform::rotation(Vec3::ZERO, Vec3::Z, sector)),
        ),
    ];
    for (what, a, b) in pairs {
        let (alo, ahi) = a.bounds().unwrap();
        let (blo, bhi) = b.bounds().unwrap();
        let apart = (blo.x - ahi.x)
            .max(alo.x - bhi.x)
            .max(blo.y - ahi.y)
            .max(alo.y - bhi.y)
            .max(blo.z - ahi.z)
            .max(alo.z - bhi.z);
        assert!(
            apart < 0.0,
            "{what}: the boxes do not even overlap ({apart}), so these are not neighbours"
        );
        let c = common(&a, &b);
        println!("{what}: {c:.6} mm3 in common");
        assert!(c < 1e-6, "{what}: {c} mm3 in common");
    }
}

#[test]
fn the_ball_is_ten_sectors_that_cover_every_direction_once() {
    let (mut doc, n) = (load(), numbers());
    let ro = n["diameter"].as_f64().unwrap() / 2.0;
    let r = doc.regenerate_assembly(tab_named(&doc, "sphere")).unwrap();
    assert!(r.instance_errors.is_empty() && r.mate_errors.is_empty());
    assert_eq!(r.bodies.len(), 180);
    let sum: f64 = r.bodies.iter().map(|b| b.solid.volume()).sum();
    assert!(
        (sum - n["pieces_volume"].as_f64().unwrap()).abs() < 0.5,
        "{sum}"
    );
    // The pieces' middles: ten of each latitude, north and south, and
    // no two pieces in one place.
    let mids: Vec<Vec3> = r
        .bodies
        .iter()
        .map(|b| {
            let mut c = Vec3::ZERO;
            for q in &b.solid.vertices {
                c += *q;
            }
            c * (1.0 / b.solid.vertices.len() as f64)
        })
        .collect();
    let (north, south) = (
        mids.iter().filter(|c| c.z > 0.0).count(),
        mids.iter().filter(|c| c.z < 0.0).count(),
    );
    assert_eq!((north, south), (90, 90));
    let mut nearest = f64::INFINITY;
    for (i, a) in mids.iter().enumerate() {
        for b in &mids[i + 1..] {
            nearest = nearest.min((*a - *b).length());
        }
    }
    println!("the nearest two pieces' middles are {nearest:.2} mm apart");
    assert!(nearest > 5.0, "two pieces in one place: {nearest}");
    let (mut lo, mut hi) = (Vec3::ZERO, Vec3::ZERO);
    for b in &r.bodies {
        let (l, h) = b.solid.bounds().unwrap();
        lo = Vec3::new(lo.x.min(l.x), lo.y.min(l.y), lo.z.min(l.z));
        hi = Vec3::new(hi.x.max(h.x), hi.y.max(h.y), hi.z.max(h.z));
    }
    for (a, b) in [(lo.x, hi.x), (lo.y, hi.y), (lo.z, hi.z)] {
        assert!(
            (b - a - 2.0 * ro).abs() < 0.05,
            "the ball is {} across",
            b - a
        );
    }
}

#[test]
fn the_plate_has_every_piece_face_up_on_the_bed() {
    let (mut doc, n) = (load(), numbers());
    let wall = n["wall"].as_f64().unwrap();
    let sector = studio(&mut doc, "sector");
    let plate = studio(&mut doc, "plate");
    assert_eq!(plate.len(), 18);
    for b in &plate {
        let (lo, hi) = b.solid.bounds().unwrap();
        assert!(lo.z.abs() < 1e-4, "{} rests at z {}", b.name, lo.z);
        // Its rim on the bed and its crown no more than the dome of a
        // piece above the wall.
        assert!(
            hi.z > wall && hi.z < wall + 2.5,
            "{} is {} tall",
            b.name,
            hi.z
        );
        let same = body(&sector, &b.name).solid.volume();
        assert!((b.solid.volume() - same).abs() < 1e-3, "{}", b.name);
    }
    // No two overlap on the plate.
    for (i, a) in plate.iter().enumerate() {
        let (alo, ahi) = a.solid.bounds().unwrap();
        for b in &plate[i + 1..] {
            let (blo, bhi) = b.solid.bounds().unwrap();
            let apart = (blo.x - ahi.x)
                .max(alo.x - bhi.x)
                .max(blo.y - ahi.y)
                .max(alo.y - bhi.y);
            assert!(apart > 0.5, "{} and {} are {apart} apart", a.name, b.name);
        }
    }
    let bytes = std::fs::read(dir().join("out/sector_plate.stl")).unwrap();
    let tris = u32::from_le_bytes(bytes[80..84].try_into().unwrap()) as usize;
    assert_eq!(bytes.len(), 84 + 50 * tris);
    let expect: u64 = n["pieces"]
        .as_array()
        .unwrap()
        .iter()
        .map(|p| p["triangles"].as_u64().unwrap())
        .sum();
    assert_eq!(tris as u64, expect, "the plate's STL is the pieces' meshes");
}

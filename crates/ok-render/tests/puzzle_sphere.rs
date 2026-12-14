//! The jigsaw puzzle on a sphere (examples/puzzle-sphere): the sector's
//! twelve pieces (two of them the bottom two rows' eight cells joined
//! four and four) regenerate closed, each with its face on the outer
//! sphere and a flat back inside the inner one, inside its sector, at
//! the volumes the script wrote; neighbours have nothing in common,
//! across a row, across the sector's side and across the equator; the
//! ball is 120 instances that cover every direction once; the plate's
//! pieces lie on their flat backs with no wall leaning past 40 degrees,
//! each with its two-digit label cut into the top; and the three fit
//! plates have the same four pieces, one plate a gap.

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

/// A binary STL's triangle count, the volume it encloses and its lowest z.
fn stl(name: &str) -> (usize, f64, f64) {
    let bytes = std::fs::read(dir().join("out").join(name)).unwrap();
    let tris = u32::from_le_bytes(bytes[80..84].try_into().unwrap()) as usize;
    assert_eq!(bytes.len(), 84 + 50 * tris, "{name}: a binary STL");
    let (mut v, mut zlo) = (0.0, f64::INFINITY);
    for t in 0..tris {
        let rec = &bytes[84 + 50 * t + 12..84 + 50 * t + 48];
        let p: Vec<Vec3> = (0..3)
            .map(|k| {
                let f = |i: usize| {
                    f32::from_le_bytes(rec[12 * k + 4 * i..12 * k + 4 * i + 4].try_into().unwrap())
                        as f64
                };
                Vec3::new(f(0), f(1), f(2))
            })
            .collect();
        v += p[0].dot(p[1].cross(p[2])) / 6.0;
        zlo = zlo.min(p[0].z.min(p[1].z).min(p[2].z));
    }
    (tris, v, zlo)
}

/// The volume a piece's label should take: its grooves' area times
/// the least depth, and times the most (the least and the dome's fall
/// from the label's lowest corner up to the crown).
fn grooves(p: &serde_json::Value, depth: f64) -> (f64, f64) {
    let area = p["label_area"].as_f64().unwrap();
    let sag = p["label_sag"].as_f64().unwrap();
    (area * depth, area * (depth + sag))
}

fn common(a: &Solid, b: &Solid) -> f64 {
    ok_brep::boolean(a, b, BoolOp::Intersection)
        .map(|s| s.volume().abs())
        .unwrap_or(0.0)
}

#[test]
fn the_sector_is_twelve_closed_pieces_of_the_shell() {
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
    assert_eq!(bodies.len(), 12);
    assert_eq!(pieces.len(), 12);
    // The joined pieces: each four cells, two rows of two.
    for p in &pieces[..2] {
        assert_eq!(p["cells"].as_array().unwrap().len(), 4, "{}", p["name"]);
    }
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
        // Every corner on the outer sphere or on the flat back, which
        // lies inside the inner sphere; none further outside the
        // sector than a knob reaches.
        let (lon, lat) = (
            p["centre"][0].as_f64().unwrap().to_radians(),
            p["centre"][1].as_f64().unwrap().to_radians(),
        );
        let mid = Vec3::new(lat.cos() * lon.cos(), lat.cos() * lon.sin(), lat.sin());
        let back = p["back"].as_f64().unwrap();
        assert!(back < ro - wall, "{}: the back at {back}", b.name);
        let slack = (reach / ro).to_degrees() / top.to_radians().cos();
        for q in &b.solid.vertices {
            let r = q.length();
            assert!(
                (r - ro).abs() < 1e-4 || ((q.dot(mid) - back).abs() < 1e-3 && r < ro - wall + 1e-4),
                "{}: a corner at radius {r}, {} from the back's plane",
                b.name,
                q.dot(mid) - back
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
    // Ten sectors are more than the shell, the flat backs filling in
    // under the inner sphere, but not twice as much: the joined
    // pieces, 36 by 28 degrees, are 7.6 mm thick in the middle, and
    // the twelve come to 1.8 times the shell where the eighteen
    // cells as pieces were 1.4.
    let shell = 4.0 / 3.0 * PI * (ro.powi(3) - (ro - wall).powi(3));
    let made = 10.0 * sum;
    println!("shell {shell:.0} mm3, pieces {made:.0} mm3");
    assert!((shell - n["shell_volume"].as_f64().unwrap()).abs() < 1e-6);
    assert!((made - n["pieces_volume"].as_f64().unwrap()).abs() < 0.5);
    assert!(made > shell && made < 2.0 * shell, "{made} of {shell}");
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
        (
            "the two joined pieces",
            s("rows 1-2 piece 1"),
            s("rows 1-2 piece 2"),
        ),
        ("along a row", s("row 3 piece 1"), s("row 3 piece 2")),
        (
            "up onto a joined piece",
            s("rows 1-2 piece 2"),
            s("row 3 piece 3"),
        ),
        ("four to three", s("row 3 piece 2"), s("row 4 piece 1")),
        ("three to two", s("row 4 piece 2"), s("row 5 piece 1")),
        (
            "under the pole piece",
            s("row 5 piece 2"),
            s("row 6 piece 1"),
        ),
        (
            "across the sector's side",
            s("row 3 piece 4"),
            turned("row 3 piece 1", 1.0),
        ),
        (
            "joined pieces across the sector's side",
            s("rows 1-2 piece 2"),
            turned("rows 1-2 piece 1", 1.0),
        ),
        (
            "two pole pieces",
            s("row 6 piece 1"),
            turned("row 6 piece 1", 1.0),
        ),
        (
            // Turned over about x, longitude 0..72 lands on -72..0;
            // one sector on and it is under the northern one again,
            // its second joined piece under the first.
            "across the equator",
            s("rows 1-2 piece 1"),
            over("rows 1-2 piece 2").transformed(&Transform::rotation(Vec3::ZERO, Vec3::Z, sector)),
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
    assert_eq!(r.bodies.len(), 120);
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
    assert_eq!((north, south), (60, 60));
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
    let (ro, wall) = (
        n["diameter"].as_f64().unwrap() / 2.0,
        n["wall"].as_f64().unwrap(),
    );
    let sector = studio(&mut doc, "sector");
    let plate = studio(&mut doc, "plate");
    assert_eq!(plate.len(), 12);
    let limit = n["lean"].as_f64().unwrap();
    let depth = n["depth"].as_f64().unwrap();
    for p in n["pieces"].as_array().unwrap() {
        let b = body(&plate, p["name"].as_str().unwrap());
        let (lo, hi) = b.solid.bounds().unwrap();
        assert!(lo.z.abs() < 1e-4, "{} rests at z {}", b.name, lo.z);
        // On its flat back: the whole back is on the bed.
        let on_bed = b.solid.vertices.iter().filter(|q| q.z.abs() < 1e-4).count();
        let round = p["outline_points"].as_u64().unwrap() as usize;
        assert!(on_bed >= round, "{}: {on_bed} corners on the bed", b.name);
        // No thicker than the outer sphere above the back, nor thinner than the wall.
        let thick = ro - p["back"].as_f64().unwrap();
        assert!(
            hi.z <= thick + 1e-4 && hi.z > thick - 0.1 && thick > wall,
            "{} is {} tall, {thick} at its middle",
            b.name,
            hi.z
        );
        let lean = p["lean"].as_f64().unwrap();
        assert!(lean < limit, "{}: the wall leans {lean}", b.name);
        // The label: its grooves are what the plate's piece lacks
        // against the sector's, at least DEPTH deep and no deeper than
        // that and the dome's fall across the label.
        let same = body(&sector, &b.name).solid.volume();
        let lost = same - b.solid.volume();
        let (least, most) = grooves(p, depth);
        assert!(
            least > 1.0 && lost > 0.99 * least && lost < 1.01 * most,
            "{}: the label {:?} took {lost} mm3, between {least} and {most} expected",
            b.name,
            p["label"]
        );
        // On the top: its grooves start at the crown's height or below.
        let crown = p["label_crown"][2].as_f64().unwrap();
        assert!(
            (hi.z - crown).abs() < 0.05,
            "{}: top {} crown {crown}",
            b.name,
            hi.z
        );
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
    // The STL is the plate's bodies, on the bed.
    let (tris, v, zlo) = stl("sector_plate.stl");
    let sum: f64 = plate.iter().map(|b| b.solid.volume()).sum();
    println!("sector_plate.stl: {tris} triangles, {v:.0} mm3 of {sum:.0}");
    assert!(
        (v - sum).abs() < 0.01 * sum && zlo.abs() < 1e-3,
        "{v} {zlo}"
    );
}

#[test]
fn the_fit_plates_are_four_neighbours_a_plate_at_each_of_three_gaps() {
    let (mut doc, n) = (load(), numbers());
    let fits = n["fits"].as_array().unwrap();
    let gaps: Vec<f64> = n["gaps"]
        .as_array()
        .unwrap()
        .iter()
        .map(|g| g.as_f64().unwrap())
        .collect();
    assert_eq!(gaps.len(), 3);
    assert_eq!(fits.len(), 12);
    let depth = n["depth"].as_f64().unwrap();
    for g in &gaps {
        let tab = format!("fit {g}");
        let fit = studio(&mut doc, &tab);
        assert_eq!(fit.len(), 4, "{tab}");
        for f in fits.iter().filter(|f| f["tab"] == tab.as_str()) {
            let b = body(&fit, f["name"].as_str().unwrap());
            let (lo, _) = b.solid.bounds().unwrap();
            assert!(lo.z.abs() < 1e-4, "{} rests at z {}", b.name, lo.z);
            let lost = f["volume"].as_f64().unwrap() - b.solid.volume();
            let (least, most) = grooves(f, depth);
            assert!(
                least > 1.0 && lost > 0.99 * least && lost < 1.01 * most,
                "{}: the label took {lost} mm3, between {least} and {most} expected",
                b.name
            );
        }
        for (i, a) in fit.iter().enumerate() {
            let (alo, ahi) = a.solid.bounds().unwrap();
            for b in &fit[i + 1..] {
                let (blo, bhi) = b.solid.bounds().unwrap();
                let apart = (blo.x - ahi.x)
                    .max(alo.x - bhi.x)
                    .max(blo.y - ahi.y)
                    .max(alo.y - bhi.y);
                assert!(apart > 0.5, "{} and {} are {apart} apart", a.name, b.name);
            }
        }
        // Each plate's own STL is its four pieces, on the bed.
        let (tris, v, zlo) = stl(&format!("fit_{g}.stl"));
        let sum: f64 = fit.iter().map(|b| b.solid.volume()).sum();
        println!("fit_{g}.stl: {tris} triangles, {v:.0} mm3 of {sum:.0}");
        assert!(
            (v - sum).abs() < 0.01 * sum && zlo.abs() < 1e-3,
            "{v} {zlo}"
        );
    }
    // The same piece is smaller the wider its gap.
    for (row, piece) in [(1, 1), (1, 2), (2, 1), (2, 2)] {
        let v: Vec<f64> = gaps
            .iter()
            .map(|g| {
                fits.iter()
                    .find(|f| {
                        f["gap"].as_f64().unwrap() == *g
                            && f["row"].as_u64().unwrap() == row
                            && f["piece"].as_u64().unwrap() == piece
                    })
                    .unwrap()["volume"]
                    .as_f64()
                    .unwrap()
            })
            .collect();
        println!("row {row} piece {piece}: {v:?} mm3 at gaps {gaps:?}");
        assert!(v[0] > v[1] && v[1] > v[2], "{v:?}");
    }
}

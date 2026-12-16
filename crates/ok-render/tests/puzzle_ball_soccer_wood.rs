//! The soccer ball in wood and clear epoxy
//! (examples/puzzle-ball-soccer-wood): twelve plain pentagons and
//! twenty plain hexagons from two drawings, each a square-edged block
//! of walnut with rounded corners, a set distance inside its piece's
//! walls, under the sphere, in an epoxy body with a magnet's seat; the
//! two masters with their socket bosses; all thirty-two on a hollow
//! clear core; and the line of maple: one round trip through every
//! piece.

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

        // The wood as it is cut: a regular polygon with its corners
        // rounded, the same all the way down, and at its inner face
        // the piece's wall is `clear` outside each side.
        let shape = outline(kind);
        assert_eq!(shape.len() % sides, 0);
        let half = std::f64::consts::PI / sides as f64;
        let across = shape.iter().map(|p| p.0.hypot(p.1)).fold(0.0, f64::max);
        let flats = k["wood"]["side_middle_from_axis"].as_f64().unwrap();
        let round = wood_n["corner_radius"].as_f64().unwrap();
        assert!((across - ((flats - round) / half.cos() + round)).abs() < 1e-3);
        let turned = shape.iter().map(|p| p.0 * half.cos() + p.1 * half.sin());
        assert!((turned.fold(0.0, f64::max) - flats).abs() < 1e-3, "a flat");
        for v in &wood.vertices {
            assert!(v.x.hypot(v.y) < across + 1e-6, "square edges");
        }
        let low = wood
            .vertices
            .iter()
            .filter(|v| (v.z - z0).abs() < 1e-6)
            .map(|v| v.x.hypot(v.y))
            .fold(0.0, f64::max);
        assert!((low - across).abs() < 1e-3);
        let wall = epoxy
            .vertices
            .iter()
            .filter(|v| (v.z - rho).abs() < 1e-6)
            .map(|v| v.x.hypot(v.y) * z0 / rho)
            .fold(0.0, f64::max);
        let level = wall * half.cos() - flats;
        println!("{kind}: the wall is {level:.3} mm outside the wood at its inner face");
        assert!((level - clear).abs() < 1e-3, "{kind} {level}");
        // The walls lean and the wood does not: the band is wider at
        // the surface.
        let band = k["epoxy_at_the_surface"].as_array().unwrap();
        assert!(band[0].as_f64().unwrap() > 2.0 * clear && band[1].as_f64().unwrap() < 6.0);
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
    assert_eq!(
        res.bodies.len(),
        4 * 32 + 2,
        "epoxy, wood, magnet and key each"
    );
    let core = &body(&res.bodies, "core").solid;
    core.validate().unwrap();
    let density = n["core"]["density"].as_f64().unwrap();
    assert!((core.volume() * density / 1000.0 - n["core"]["grams"].as_f64().unwrap()).abs() < 0.01);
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
fn the_line_of_maple_goes_through_every_piece_once_from_dot_to_dot() {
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
    // The digits of pi, three a piece in the line's order, each three
    // written backwards.
    let pi = "314159265358979323846264338327950288419716939937510582097494459230781640628620899862803482534211";
    for i in 0..32 {
        let (before, here, after) = (order[(i + 31) % 32], order[i], order[(i + 1) % 32]);
        // The last piece is beside the first: the line stops one seam
        // short of closing.
        assert!(beside(here, after), "pieces {} and {}", here + 1, after + 1);
        let across = n["neighbours"][here].as_array().unwrap();
        for g in across {
            assert!(beside(here, g.as_u64().unwrap() as usize - 1));
        }
        let m = across.len();
        let sides = line["sides"][here].as_array().unwrap();
        let side = |v: &serde_json::Value| v.as_u64().map(|x| x as usize);
        let (a, c) = (side(&sides[0]), side(&sides[1]));
        // It starts at a dot in the first piece and stops at a dot in
        // the last; everywhere else it comes in by the side the piece
        // before is across and leaves by the side the next is across.
        assert_eq!(a.is_none(), i == 0);
        assert_eq!(c.is_none(), i == 31);
        if let Some(a) = a {
            assert_eq!(across[a].as_u64().unwrap() as usize - 1, before);
        }
        if let Some(c) = c {
            assert_eq!(across[c].as_u64().unwrap() as usize - 1, after);
        }
        let kind = kinds[here].as_str().unwrap();
        let name = match (a, c) {
            (Some(a), Some(c)) => {
                let d = a.abs_diff(c).min(m - a.abs_diff(c));
                format!("{kind}, {} degrees", 360 * d / m)
            }
            (None, _) => format!("{kind}, start"),
            _ => format!("{kind}, end"),
        };
        *blanks.entry(name).or_insert(0u64) += 1;
        let backwards: String = pi[3 * i..3 * i + 3].chars().rev().collect();
        assert_eq!(line["digits"][here].as_str().unwrap(), backwards);
    }
    assert_eq!(line["digits"][order[0]], "413");
    assert_eq!(n["faces"][order[0]], "pentagon");
    println!("{blanks:?}");
    assert_eq!(blanks.len(), 5, "three kinds of block, a start and an end");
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
        assert!(radius > 15.0, "{kind} {radius}");
    }
}

/// The (face, turn) pairs each piece of a kind seats in: every lug in a
/// notch.
fn seats(
    lugs: &[Vec<u64>],
    notches: &[Vec<u64>],
    sides: u64,
    slots: u64,
) -> Vec<Vec<(usize, u64)>> {
    lugs.iter()
        .map(|l| {
            let mut out = Vec::new();
            for (f, n) in notches.iter().enumerate() {
                for t in 0..sides {
                    if l.iter()
                        .all(|s| n.contains(&((s + slots / sides * t) % slots)))
                    {
                        out.push((f, t));
                    }
                }
            }
            out
        })
        .collect()
}

fn ways(seats: &[Vec<(usize, u64)>], piece: usize, used: u64) -> u64 {
    if piece == seats.len() {
        return 1;
    }
    seats[piece]
        .iter()
        .filter(|(f, _)| used & (1 << f) == 0)
        .map(|(f, _)| ways(seats, piece + 1, used | (1 << f)))
        .sum()
}

#[test]
fn the_keys_allow_false_fits_but_one_arrangement_found_by_looking() {
    let n = numbers();
    let keys = &n["keys"];
    let kinds = n["faces"].as_array().unwrap();
    let list = |v: &serde_json::Value| -> Vec<u64> {
        v.as_array()
            .unwrap()
            .iter()
            .map(|x| x.as_u64().unwrap())
            .collect()
    };
    for (kind, sides) in [("pentagon", 5u64), ("hexagon", 6)] {
        let slots = keys["slots"][kind].as_u64().unwrap();
        let own: Vec<usize> = (0..32).filter(|i| kinds[*i] == kind).collect();
        let lugs: Vec<Vec<u64>> = own.iter().map(|i| list(&keys["lugs"][*i])).collect();
        let notches: Vec<Vec<u64>> = own.iter().map(|i| list(&keys["notches"][*i])).collect();
        assert!(lugs.iter().all(|l| !l.is_empty() && l.len() <= 3));
        let seats = seats(&lugs, &notches, sides, slots);
        // At home in one turn, and in other places too.
        let mut homes = 0;
        for (p, s) in seats.iter().enumerate() {
            assert_eq!(s.iter().filter(|(f, _)| *f == p).count(), 1, "{kind} {p}");
            let mut faces: Vec<usize> = s.iter().map(|(f, _)| *f).collect();
            faces.sort_unstable();
            faces.dedup();
            homes += faces.len();
            let told: Vec<usize> = list(&keys["seats_on"][own[p]])
                .iter()
                .map(|x| *x as usize - 1)
                .collect();
            assert_eq!(faces.iter().map(|f| own[*f]).collect::<Vec<_>>(), told);
        }
        let mean = homes as f64 / own.len() as f64;
        println!("{kind}: a piece seats on {mean:.2} faces on average");
        assert!((3.5..5.0).contains(&mean), "{kind} {mean}");
        // One whole arrangement, turns counted.
        assert_eq!(ways(&seats, 0, 0), 1, "{kind}");
        // And it is found by looking: at each step a piece with one
        // face left, or a face with one piece left.
        let (mut pieces, mut faces): (Vec<usize>, Vec<usize>) =
            ((0..own.len()).collect(), (0..own.len()).collect());
        while !pieces.is_empty() {
            let open = |p: usize, faces: &[usize]| -> Vec<usize> {
                let mut f: Vec<usize> = seats[p]
                    .iter()
                    .map(|(f, _)| *f)
                    .filter(|f| faces.contains(f))
                    .collect();
                f.dedup();
                f.sort_unstable();
                f.dedup();
                f
            };
            let step = pieces
                .iter()
                .find(|p| open(**p, &faces).len() == 1)
                .map(|p| (*p, open(*p, &faces)[0]))
                .or_else(|| {
                    faces.iter().find_map(|f| {
                        let takers: Vec<usize> = pieces
                            .iter()
                            .filter(|p| open(**p, &faces).contains(f))
                            .copied()
                            .collect();
                        (takers.len() == 1).then(|| (takers[0], *f))
                    })
                });
            let (p, f) = step.unwrap_or_else(|| panic!("{kind}: nothing follows, {pieces:?}"));
            assert_eq!(p, f, "{kind}: looking leads astray");
            pieces.retain(|x| *x != p);
            faces.retain(|x| *x != f);
        }
    }
    // The boss and its lugs stay clear of the magnet.
    let boss = keys["boss"].as_array().unwrap()[0].as_f64().unwrap();
    let lug = keys["lug"].as_array().unwrap()[0].as_f64().unwrap();
    let magnet = n["magnet"]["at"].as_array().unwrap()[0].as_f64().unwrap();
    let seat = n["magnet"]["seat"].as_array().unwrap()[0].as_f64().unwrap();
    assert!(magnet - seat / 2.0 > boss / 2.0 + lug + keys["fit"].as_f64().unwrap());
}

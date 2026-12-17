//! The dome router (examples/dome-router): the jig that cuts the puzzle
//! sphere's wood faces, a router on a parallelogram over a turntable.
//! Read off the document, at each set-up's three swing angles: the
//! links stay parallel and the carriage only translates, so the router
//! stays upright; the ball of the bit is on a sphere about a point on
//! the turntable's axis, its radius the face's less the ball (concave)
//! or more (convex); the swing carries the cut past the axis one way
//! and past the blank's rim the other; nothing that swings touches the
//! frame, the table or the work, but the ball, which touches the face
//! it cuts; the bolts pass through the uprights' and the plates' holes
//! and the bearings sit in the links' pockets; and the print plates hold
//! the same links as the set-ups and fit the printer's bed; and the
//! setting blocks stand where the ball bottoms with the links upright.

use ok_brep::{BoolOp, Solid, Transform};
use ok_math::Vec3;
use ok_model::{Body, Document, TabId};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/dome-router")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/dome_router.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/dome_router.json")).unwrap();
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

/// A bolt's axis, where it crosses the x z plane: the middle of its box.
fn axis(b: &Body) -> (f64, f64) {
    let (lo, hi) = b.solid.bounds().unwrap();
    ((lo.x + hi.x) / 2.0, (lo.z + hi.z) / 2.0)
}

fn common(a: &Solid, b: &Solid) -> f64 {
    let (alo, ahi) = a.bounds().unwrap();
    let (blo, bhi) = b.bounds().unwrap();
    if alo.x > bhi.x
        || blo.x > ahi.x
        || alo.y > bhi.y
        || blo.y > ahi.y
        || alo.z > bhi.z
        || blo.z > ahi.z
    {
        return 0.0;
    }
    // An empty intersection comes back as an error; any other error is
    // the kernel's, and must not pass for "nothing in common".
    match ok_brep::boolean(a, b, BoolOp::Intersection) {
        Ok(s) => s.volume().abs(),
        Err(e) => {
            let e = format!("{e:?}");
            assert!(
                e.to_lowercase().contains("empty"),
                "the intersection failed: {e}"
            );
            0.0
        }
    }
}

fn f(v: &serde_json::Value) -> f64 {
    v.as_f64().unwrap()
}

#[test]
fn the_ball_runs_on_a_sphere_about_the_turntable_axis() {
    let (mut doc, n) = (load(), numbers());
    let (ball, kz, h, ro, wood) = (
        f(&n["ball"]),
        f(&n["kz"]),
        f(&n["h"]),
        f(&n["ro"]),
        f(&n["wood"]),
    );
    let tabs = n["tabs"].as_array().unwrap();
    assert_eq!(tabs.len(), 6);
    for t in tabs {
        let name = t["name"].as_str().unwrap();
        let setup = &n["setups"][t["setup"].as_str().unwrap()];
        let (centre, reach, face) = (f(&setup["centre"]), f(&setup["reach"]), f(&setup["face"]));
        // The face the ball cuts: the puzzle's outer sphere, or that and the wood.
        let want = if t["setup"] == "concave" {
            ro
        } else {
            ro + wood
        };
        // The ball's centre the ball's radius inside the concave face, outside the convex.
        assert!(
            (face - want).abs() < 1e-9 && (reach - (face + f(&setup["way"]) * ball)).abs() < 1e-9,
            "{name}: the face {face}, the ball's centre at {reach}"
        );
        let bodies = studio(&mut doc, name);
        for side in ["right", "left"] {
            let pu = axis(body(&bodies, &format!("bolt upright 1 {side}")));
            let pl = axis(body(&bodies, &format!("bolt upright 2 {side}")));
            let cu = axis(body(&bodies, &format!("bolt carriage 1 {side}")));
            let cl = axis(body(&bodies, &format!("bolt carriage 2 {side}")));
            // The pivots H apart side by side, in the upright and on the
            // carriage, and both links the same length: a parallelogram,
            // a rectangle with the links upright.
            for (a, b, what) in [(pu, pl, "upright"), (cu, cl, "carriage")] {
                assert!(
                    (b.0 - a.0 - h).abs() < 1e-3 && (a.1 - b.1).abs() < 1e-3,
                    "{name} {side}: the {what}'s pivots at {a:?} and {b:?}"
                );
            }
            let (lu, ll) = (
                ((cu.0 - pu.0).powi(2) + (cu.1 - pu.1).powi(2)).sqrt(),
                ((cl.0 - pl.0).powi(2) + (cl.1 - pl.1).powi(2)).sqrt(),
            );
            assert!(
                (lu - reach).abs() < 1e-3 && (ll - reach).abs() < 1e-3,
                "{name} {side}: links {lu} and {ll}, {reach} wanted"
            );
            // Between the upright's pivots is the sphere's centre moved by
            // the carriage's offset: straight over the turntable's axis.
            assert!(
                (pu.0 + pl.0).abs() < 1e-3 && (pu.1 - centre - kz).abs() < 1e-3,
                "{name} {side}: the upright's pivots at {pu:?} and {pl:?}"
            );
            assert!(
                (pu.1 - f(&setup["post_z"])).abs() < 1e-3,
                "{name} {side}: the pivots at z {}, the holes at {}",
                pu.1,
                f(&setup["post_z"])
            );
        }
        // The bit, upright under the router: the ball's centre BALL over
        // its lowest point, KZ under the middle of the carriage's pivots.
        let (lo, hi) = body(&bodies, "bit").solid.bounds().unwrap();
        let b = ((lo.x + hi.x) / 2.0, lo.z + ball);
        assert!(
            ((lo.y + hi.y) / 2.0).abs() < 1e-3,
            "{name}: the bit off the plane y = 0"
        );
        let (rlo, rhi) = body(&bodies, "router").solid.bounds().unwrap();
        assert!(
            ((rlo.x + rhi.x) / 2.0 - b.0).abs() < 1e-3,
            "{name}: the router's axis is not the bit's"
        );
        let (c1, c2) = (
            axis(body(&bodies, "bolt carriage 1 right")),
            axis(body(&bodies, "bolt carriage 2 right")),
        );
        let cu = ((c1.0 + c2.0) / 2.0, c1.1);
        assert!(
            (cu.0 - b.0).abs() < 1e-3 && (cu.1 - kz - b.1).abs() < 1e-3,
            "{name}: the ball at {b:?}, the carriage's pivots at {cu:?}"
        );
        // On the sphere of radius `reach` about the centre on the axis, so
        // the ball's surface sweeps the face.
        let r = (b.0 * b.0 + (b.1 - centre).powi(2)).sqrt();
        println!(
            "{name}: the ball at ({:.3}, {:.3}), {r:.4} from the centre",
            b.0, b.1
        );
        assert!(
            (r - reach).abs() < 1e-3,
            "{name}: {r} from the centre, {reach} wanted"
        );
    }
    // The swing: past the axis one way, the cut past the blank's rim the other.
    for setup in ["concave", "convex"] {
        let s = &n["setups"][setup];
        let (reach, face) = (f(&s["reach"]), f(&s["face"]));
        let xs: Vec<f64> = tabs
            .iter()
            .filter(|t| t["setup"] == setup)
            .map(|t| f(&t["ball"][0]))
            .collect();
        let near = xs.iter().cloned().fold(f64::INFINITY, f64::min);
        let far = xs.iter().cloned().fold(f64::NEG_INFINITY, f64::max) * face / reach;
        assert!(near < 0.0, "{setup}: the ball never crosses the axis");
        assert!(
            far > f(&n["dish_d"]) / 2.0,
            "{setup}: the cut reaches {far} out, the blank is {} across",
            f(&n["dish_d"])
        );
    }
}

#[test]
fn nothing_that_swings_touches_the_frame_the_table_or_the_work() {
    let (mut doc, n) = (load(), numbers());
    let fixed = [
        "base",
        "back",
        "upright right",
        "upright left",
        "bearing housing",
        "platter",
        "shim 1",
        "shim 2",
        "stop concave right",
        "stop concave left",
        "stop convex right",
        "stop convex left",
    ];
    let mut moving = vec![
        "router".to_string(),
        "collet nut".to_string(),
        "clamp".to_string(),
        "bit".to_string(),
    ];
    for side in ["right", "left"] {
        moving.push(format!("carriage plate {side}"));
        for k in ["1", "2"] {
            moving.push(format!("link {k} {side}"));
        }
    }
    for t in n["tabs"].as_array().unwrap() {
        let name = t["name"].as_str().unwrap();
        let bodies = studio(&mut doc, name);
        let work: Vec<&str> = if t["setup"] == "concave" {
            vec!["blank"]
        } else {
            vec!["piece", "blank"]
        };
        for m in &moving {
            let a = &body(&bodies, m).solid;
            for x in fixed.iter().chain(work.iter()) {
                let c = common(a, &body(&bodies, x).solid);
                // The ball touches the face it cuts, and that only: the
                // faceting of two spheres lets them overlap a little.
                let allowed = if m == "bit" && *x == "blank" {
                    0.02
                } else {
                    1e-6
                };
                assert!(
                    c <= allowed,
                    "{name}: the {m} and the {x} have {c} mm3 in common"
                );
            }
        }
        // The ball is on the face and not short of it: pushed 0.3 mm
        // further, into the face, it cuts wood, wherever the cut is over
        // the blank.
        let setup = &n["setups"][t["setup"].as_str().unwrap()];
        let (centre, reach, face) = (f(&setup["centre"]), f(&setup["reach"]), f(&setup["face"]));
        let (bx, bz) = (f(&t["ball"][0]), f(&t["ball"][1]));
        if (bx * face / reach).abs() < f(&n["dish_d"]) / 2.0 - 2.0 {
            let out = Vec3::new(bx, 0.0, bz - centre) * (1.0 / reach);
            let push = out * (-f(&setup["way"]) * 0.3);
            let bit = body(&bodies, "bit")
                .solid
                .transformed(&Transform::translation(push));
            let c = common(&bit, &body(&bodies, work[work.len() - 1]).solid);
            println!("{name}: the ball 0.3 into the face takes {c:.4} mm3");
            assert!(
                c > 1e-3,
                "{name}: pushed into the face the ball takes {c} mm3"
            );
        }
        // The links clear the carriage's plates, the uprights and each
        // other; the bolts go through the holes in the uprights and the
        // plates, and the bearings sit in the links' pockets, touching
        // nothing but their bolts: the holes are where the geometry says.
        let mut pairs: Vec<(String, String)> = Vec::new();
        for side in ["right", "left"] {
            pairs.push((format!("link 1 {side}"), format!("link 2 {side}")));
            for k in ["1", "2"] {
                let l = format!("link {k} {side}");
                pairs.push((l.clone(), format!("carriage plate {side}")));
                pairs.push((l.clone(), format!("upright {side}")));
                pairs.push((
                    format!("bolt upright {k} {side}"),
                    format!("upright {side}"),
                ));
                pairs.push((
                    format!("bolt carriage {k} {side}"),
                    format!("carriage plate {side}"),
                ));
                for end in ["upright", "carriage"] {
                    let br = format!("bearing {end} {k} {side}");
                    pairs.push((br.clone(), l.clone()));
                    pairs.push((br.clone(), format!("upright {side}")));
                    pairs.push((br, format!("carriage plate {side}")));
                }
            }
        }
        for side in ["right", "left"] {
            for st in ["concave", "convex"] {
                pairs.push((format!("stop {st} {side}"), format!("upright {side}")));
            }
        }
        // The blank drops into the pocket, the piece hangs through the
        // shims clear of everything but its glue line.
        pairs.push(("blank".to_string(), "platter".to_string()));
        if t["setup"] == "convex" {
            for x in ["blank", "platter", "shim 1", "shim 2"] {
                pairs.push(("piece".to_string(), x.to_string()));
            }
        }
        for (a, b) in &pairs {
            let c = common(&body(&bodies, a).solid, &body(&bodies, b).solid);
            assert!(
                c < 1e-6,
                "{name}: the {a} and the {b} have {c} mm3 in common"
            );
        }
    }
}

#[test]
fn the_blank_registers_both_ways_up_and_the_stack_comes_out() {
    let (mut doc, n) = (load(), numbers());
    let (blank, pocket, stack) = (f(&n["blank"]), f(&n["pocket"]), f(&n["stack"]));
    for setup in ["concave", "convex"] {
        let bodies = studio(&mut doc, &format!("{setup} 14"));
        // The square blank, centred on the turntable's axis by the pocket
        // whichever way up it lies, a 0.1 clearance a side.
        let (lo, hi) = body(&bodies, "blank").solid.bounds().unwrap();
        assert!(
            ((lo.x + hi.x) / 2.0).abs() < 1e-6 && ((lo.y + hi.y) / 2.0).abs() < 1e-6,
            "{setup}: the blank is off the axis"
        );
        assert!(
            (hi.x - lo.x - blank).abs() < 1e-6 && (hi.y - lo.y - blank).abs() < 1e-6,
            "{setup}: the blank is {} x {}",
            hi.x - lo.x,
            hi.y - lo.y
        );
        assert!(
            ((pocket - blank) / 2.0 - 0.1).abs() < 1e-9,
            "the pocket's clearance"
        );
        assert!(
            (lo.z - stack).abs() < 1e-6,
            "{setup}: the blank on the stack"
        );
        // The first pass, the shims out: the blank and the piece down by
        // the stack, the piece's back still clear of the pocket's floor.
        if setup == "convex" {
            let down = Transform::translation(Vec3::new(0.0, 0.0, -stack));
            let piece = body(&bodies, "piece").solid.transformed(&down);
            let c = common(&piece, &body(&bodies, "platter").solid);
            let (plo, _) = piece.bounds().unwrap();
            println!(
                "the piece's back, the shims out: z {:.2}, under the floor",
                plo.z
            );
            assert!(
                plo.z < 0.0,
                "the piece's back never reaches the floor's plane"
            );
            assert!(
                c < 1e-6,
                "the shims out, the piece meets the platter: {c} mm3"
            );
        }
    }
    // The stop pins: the -x link's side meets its set-up's pin just past
    // the furthest swing drawn, and no further than a degree on.
    let (lw, pin) = (f(&n["link_w"]), f(&n["pin_r"]));
    for t in n["tabs"].as_array().unwrap() {
        let name = t["name"].as_str().unwrap();
        let setup = t["setup"].as_str().unwrap();
        let way = f(&n["setups"][setup]["way"]);
        let bodies = studio(&mut doc, name);
        let p = axis(body(&bodies, "bolt upright 1 right"));
        let q = axis(body(&bodies, &format!("stop {setup} right")));
        let (dx, dz) = (q.0 - p.0, q.1 - p.1);
        let d = (dx * dx + dz * dz).sqrt();
        let phi = dx.atan2(way * dz).to_degrees();
        let contact = phi - ((lw / 2.0 + pin) / d).asin().to_degrees();
        let at = f(&t["theta"]);
        assert!(
            contact > f(&n["theta_max"]) && contact <= f(&n["theta_max"]) + 1.0,
            "{name}: the stop holds the links at {contact} degrees"
        );
        assert!(at < contact, "{name}: drawn past the stop");
    }
}

#[test]
fn the_print_plates_fit_the_bed_and_hold_the_same_links() {
    let (mut doc, n) = (load(), numbers());
    let prints = n["prints"].as_object().unwrap();
    assert_eq!(prints.len(), 3);
    for (tab, _) in prints {
        let bodies = studio(&mut doc, tab);
        let (mut lo, mut hi) = (Vec3::new(1e9, 1e9, 1e9), Vec3::new(-1e9, -1e9, -1e9));
        for b in &bodies {
            let (a, c) = b.solid.bounds().unwrap();
            lo = Vec3::new(lo.x.min(a.x), lo.y.min(a.y), lo.z.min(a.z));
            hi = Vec3::new(hi.x.max(c.x), hi.y.max(c.y), hi.z.max(c.z));
            // Every part flat on the bed.
            assert!(
                a.z.abs() < 1e-6,
                "{tab}: the {} starts at z {}",
                b.name,
                a.z
            );
        }
        println!(
            "{tab}: {} bodies over {:.1} x {:.1}, {:.1} high",
            bodies.len(),
            hi.x - lo.x,
            hi.y - lo.y,
            hi.z
        );
        assert!(
            hi.x - lo.x < 250.0 && hi.y - lo.y < 250.0,
            "{tab}: {:.1} x {:.1} is more than the bed",
            hi.x - lo.x,
            hi.y - lo.y
        );
        // The parts do not touch one another.
        for (i, a) in bodies.iter().enumerate() {
            for b in &bodies[i + 1..] {
                let c = common(&a.solid, &b.solid);
                assert!(c < 1e-6, "{tab}: the {} and the {} touch", a.name, b.name);
            }
        }
    }
    // The links on the plate are the links in the set-ups, four of each.
    let links = studio(&mut doc, "print links");
    assert_eq!(links.len(), 8);
    for setup in ["concave", "convex"] {
        let set = studio(&mut doc, &format!("{setup} 14"));
        let want = body(&set, "link 1 right").solid.volume();
        for k in 1..=4 {
            let got = body(&links, &format!("link {setup} {k}")).solid.volume();
            assert!(
                (got - want).abs() < 1e-3 * want,
                "{setup}: the printed link {k} is {got} mm3, the set-up's {want}"
            );
        }
    }
}

#[test]
fn the_setting_blocks_stand_where_the_ball_bottoms_with_the_links_upright() {
    let (mut doc, n) = (load(), numbers());
    let plate = studio(&mut doc, "print table");
    let blank = f(&n["blank"]);
    for setup in ["concave", "convex"] {
        let s = &n["setups"][setup];
        let (c, face) = (f(&s["centre"]), f(&s["face"]));
        // The ball's lowest point, links upright: the middle of the dish
        // (centre above, the face R 60 under it) or of the face (centre
        // below, R 61.5 over it).
        let want = if setup == "concave" {
            c - face
        } else {
            c + face
        };
        let (lo, hi) = body(&plate, &format!("gauge {setup}"))
            .solid
            .bounds()
            .unwrap();
        println!(
            "gauge {setup}: {:.2} x {:.2}, its pad {:.3} high",
            hi.x - lo.x,
            hi.y - lo.y,
            hi.z - lo.z
        );
        assert!(
            (hi.x - lo.x - blank).abs() < 1e-6 && (hi.y - lo.y - blank).abs() < 1e-6,
            "gauge {setup}: not the blank's square, so the pocket would not centre it"
        );
        assert!(
            (hi.z - lo.z - want).abs() < 1e-6,
            "gauge {setup}: the pad at {}, the ball's bottom at {want}",
            hi.z - lo.z
        );
        assert!(
            (f(&n["gauges"][setup]) - want).abs() < 1e-9,
            "the numbers' gauge"
        );
    }
    // The bit as drawn agrees: swung 3 degrees past upright over the
    // dish, its lowest point is a hair over the concave pad, the bottom
    // of the swing being at upright.
    let pad = f(&n["gauges"]["concave"]);
    let name = format!("concave {}", f(&n["theta_min"]));
    let bodies = studio(&mut doc, &name);
    let (lo, _) = body(&bodies, "bit").solid.bounds().unwrap();
    println!(
        "{name}: the bit's lowest point {:.3}, the pad {pad:.3}",
        lo.z
    );
    assert!(
        lo.z >= pad - 1e-3 && lo.z - pad < 0.2,
        "{name}: the bit's lowest point at {}, the pad at {pad}",
        lo.z
    );
}

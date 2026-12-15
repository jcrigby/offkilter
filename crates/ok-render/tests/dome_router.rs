//! The dome router (examples/dome-router): the jig that cuts the puzzle
//! sphere's wood faces, a router on a parallelogram over a turntable.
//! Read off the document, at each set-up's three swing angles: the
//! links stay parallel and the carriage only translates, so the router
//! stays upright; the ball of the bit is on a sphere about a point on
//! the turntable's axis, its radius the face's less the ball (concave)
//! or more (convex); the swing carries the cut past the axis one way
//! and past the blank's rim the other; and nothing that swings touches
//! the table, the posts or the work, but the ball, which touches the
//! face it cuts.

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

/// A pin's axis, where it crosses the x z plane: the middle of its box.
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
            let pu = axis(body(&bodies, &format!("post pin 1 {side}")));
            let pl = axis(body(&bodies, &format!("post pin 2 {side}")));
            let cu = axis(body(&bodies, &format!("carriage pin 1 {side}")));
            let cl = axis(body(&bodies, &format!("carriage pin 2 {side}")));
            // The pivots H apart side by side, on the post and on the
            // carriage, and both links the same length: a parallelogram,
            // a rectangle with the links upright.
            for (a, b, what) in [(pu, pl, "post"), (cu, cl, "carriage")] {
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
            // Between the post's pivots is the sphere's centre moved by
            // the carriage's offset: straight over the turntable's axis.
            assert!(
                (pu.0 + pl.0).abs() < 1e-3 && (pu.1 - centre - kz).abs() < 1e-3,
                "{name} {side}: the post's pivots at {pu:?} and {pl:?}"
            );
        }
        // The bit, upright under the router: the ball's centre BALL over
        // its lowest point, KZ under the middle of the carriage's pins.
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
            axis(body(&bodies, "carriage pin 1 right")),
            axis(body(&bodies, "carriage pin 2 right")),
        );
        let cu = ((c1.0 + c2.0) / 2.0, c1.1);
        assert!(
            (cu.0 - b.0).abs() < 1e-3 && (cu.1 - kz - b.1).abs() < 1e-3,
            "{name}: the ball at {b:?}, the carriage's pin at {cu:?}"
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
            far > f(&n["blank_d"]) / 2.0,
            "{setup}: the cut reaches {far} out, the blank is {} across",
            f(&n["blank_d"])
        );
    }
}

#[test]
fn nothing_that_swings_touches_the_table_the_posts_or_the_work() {
    let (mut doc, n) = (load(), numbers());
    let fixed = [
        "base",
        "bearing column",
        "turntable",
        "post right",
        "post left",
    ];
    let moving = [
        "router",
        "collet nut",
        "clamp",
        "clamp arm right",
        "clamp arm left",
        "carriage plate right",
        "carriage plate left",
        "link 1 right",
        "link 2 right",
        "link 1 left",
        "link 2 left",
        "bit",
    ];
    for t in n["tabs"].as_array().unwrap() {
        let name = t["name"].as_str().unwrap();
        let bodies = studio(&mut doc, name);
        let work: Vec<&str> = if t["setup"] == "concave" {
            vec!["blank"]
        } else {
            vec!["form", "face"]
        };
        for m in moving {
            let a = &body(&bodies, m).solid;
            for x in fixed.iter().chain(work.iter()) {
                let c = common(a, &body(&bodies, x).solid);
                // The ball touches the face it cuts, and that only: the
                // faceting of two spheres lets them overlap a little.
                let allowed = if m == "bit" && (*x == "blank" || *x == "face") {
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
        if (bx * face / reach).abs() < f(&n["blank_d"]) / 2.0 - 2.0 {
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
        // And the links clear the carriage's plates and each other.
        for (a, b) in [
            ("link 1 right", "carriage plate right"),
            ("link 2 right", "carriage plate right"),
            ("link 1 right", "link 2 right"),
            ("link 1 left", "carriage plate left"),
        ] {
            let c = common(&body(&bodies, a).solid, &body(&bodies, b).solid);
            assert!(
                c < 1e-6,
                "{name}: the {a} and the {b} have {c} mm3 in common"
            );
        }
    }
}

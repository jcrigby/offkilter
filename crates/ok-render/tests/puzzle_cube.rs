//! The puzzle cube, a subset (examples/puzzle-cube): two racks at right
//! angles in two layers of a printed cube, each driven by two worms, one
//! on a spindle parallel to the rack and one turned through a pair of
//! bevel gears by a spindle through an orthogonal face. Every spindle
//! is a push-push: a hex lug that sits in the worm's socket when pushed
//! in and clears it when out, with a heart cam in a cartridge on the
//! face. Tried on the solids: the racks share nothing with their worms
//! in step and material with a worm left behind, the bevels mesh as
//! they turn, the lugs are in or out as the stroke says, and nothing
//! that moves touches the housing shut or open.

use ok_model::{Body, Document};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-cube")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_cube.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_cube.json")).unwrap();
    serde_json::from_str(&json).unwrap()
}

/// The bodies of the `nth` tab called `name`.
fn studio(doc: &mut Document, name: &str, nth: usize) -> Vec<Body> {
    let id = doc
        .tabs
        .iter()
        .filter(|t| t.name() == name)
        .nth(nth)
        .unwrap_or_else(|| panic!("no tab {name} {nth}"))
        .id;
    let r = doc.regenerate_studio(id, None).unwrap();
    assert!(
        r.statuses.iter().all(|f| f.error.is_none()),
        "{name}: {:?}",
        r.statuses
    );
    r.bodies
}

fn f(v: &serde_json::Value) -> f64 {
    v.as_f64().unwrap()
}

#[test]
fn the_parts_and_the_cube() {
    let n = numbers();
    let mut doc = load();
    for part in [
        "rack", "worm_p", "worm_o", "sleeve_o", "spindle", "carrier", "block",
    ] {
        let bodies = studio(&mut doc, part, 0);
        assert_eq!(bodies.len(), 1, "{part}");
        assert!(
            (bodies[0].solid.volume() - f(&n["volumes"][part])).abs() < 1e-3,
            "{part}"
        );
    }
    // The housing is three plates: a layer each and the lid.
    let housing = studio(&mut doc, "housing", 0);
    assert_eq!(housing.len(), 3);
    let plate = f(&n["cube"]["plate"]);
    let half = f(&n["cube"]["half"]);
    let mut tops: Vec<f64> = housing
        .iter()
        .map(|b| {
            let (lo, hi) = b.solid.bounds().unwrap();
            assert!((hi.x - lo.x - 2.0 * half).abs() < 1e-6);
            assert!((hi.y - lo.y - 2.0 * half).abs() < 1e-6);
            hi.z
        })
        .collect();
    tops.sort_by(|a, b| a.partial_cmp(b).unwrap());
    assert!(
        (tops[0] - 0.0).abs() < 1e-6 && (tops[1] - plate).abs() < 1e-6,
        "{tops:?}"
    );
    assert!(
        (tops[2] - plate - f(&n["cube"]["lid"])).abs() < 1e-6,
        "{tops:?}"
    );
    // The worms hold: the thread is flatter than plastic slides at.
    let lead_angle = (f(&n["worm"]["lead"])
        / (std::f64::consts::PI * f(&n["worm"]["pitch_diameter"])))
    .atan()
    .to_degrees();
    assert!((lead_angle - f(&n["holds"]["lead_angle"])).abs() < 1e-9);
    assert!(lead_angle < 0.7 * f(&n["holds"]["friction_angle"]));
    // The bevels: 1:1 at 90 degrees, so a 45 degree cone, and enough teeth not to undercut.
    assert!((f(&n["bevel"]["cone"]) - 45.0).abs() < 1e-9);
    assert!(f(&n["bevel"]["teeth"]) >= 13.0);
    // The racks go all the way through the cube and out, shut and open.
    let (from, to) = (f(&n["rack"]["length"][0]), f(&n["rack"]["length"][1]));
    let travel = f(&n["rack"]["travel"]);
    assert!(from < -half - 10.0 && to > half + 10.0);
    assert!(from + travel < -half, "the rack is still in the cube open");
    for (name, shift) in [("shut", 0.0), ("open", travel)] {
        let bodies = studio(&mut doc, name, 0);
        assert_eq!(
            bodies.len(),
            29,
            "{name}: housing, 2 racks, 4 worms, 2 sleeves, 4 cartridges of 5"
        );
        let racks: Vec<&Body> = bodies
            .iter()
            .filter(|b| (b.solid.volume() - f(&n["volumes"]["rack"])).abs() < 1.0)
            .collect();
        assert_eq!(racks.len(), 2, "{name}");
        let mut spans = Vec::new();
        for r in &racks {
            let (lo, hi) = r.solid.bounds().unwrap();
            // one runs along x, the other along y, each 140 long
            if hi.x - lo.x > hi.y - lo.y {
                assert!(
                    (lo.x - from - shift).abs() < 1e-6,
                    "{name}: rack X at {}",
                    lo.x
                );
                spans.push("x");
            } else {
                assert!(
                    (hi.y - to + shift).abs() < 1e-6,
                    "{name}: rack Y at {}",
                    hi.y
                );
                spans.push("y");
            }
        }
        spans.sort();
        assert_eq!(spans, ["x", "y"], "{name}");
    }
}

#[test]
fn worms_in_step_bevels_in_mesh_lugs_in_and_out() {
    let n = numbers();
    let checks = &n["checks"];
    let in_step = checks["in_step"].as_array().unwrap();
    assert_eq!(in_step.len(), 8);
    for r in in_step {
        assert!(f(&r["shared"]).abs() < 1e-6, "{r}");
    }
    let one = checks["one"].as_array().unwrap();
    assert_eq!(one.len(), 4);
    for r in one {
        // The turned worm goes with the rack; the other is in its way.
        assert!(f(&r["turned_shares"]).abs() < 1e-6, "{r}");
        assert!(f(&r["other_shares"]) > 1.0, "{r}");
    }
    let bevels = checks["bevels"].as_array().unwrap();
    assert_eq!(bevels.len(), 4);
    for r in bevels {
        assert!(f(&r["shared"]).abs() < 1e-6, "{r}");
    }
    let clutch = checks["clutch"].as_array().unwrap();
    assert_eq!(clutch.len(), 4);
    let stroke = f(&n["clutch"]["stroke"]);
    for r in clutch {
        assert!(f(&r["shared"]).abs() < 1e-6, "{r}");
        let engaged = f(&r["engaged"]);
        if f(&r["pushed"]) > 0.0 {
            assert!(engaged > 4.0 && engaged < stroke, "{r}");
        } else {
            assert!(engaged < -1.0, "{r}");
        }
    }
    let housing = checks["housing"].as_array().unwrap();
    assert_eq!(housing.len(), 16);
    for r in housing {
        assert!(f(&r["shared"]).abs() < 1e-6, "{r}");
    }
}

#[test]
fn the_heart_cam_toggles() {
    // The groove's legs step down on entry round the loop and the return
    // leg ramps back up, so a push from the start can only climb the
    // first leg, the spring can only drop the follower into the notch,
    // the next push can only take the second leg, and the spring then
    // runs it home: two rests, a stroke apart.
    let n = numbers();
    let cam = &n["cam"];
    let legs = cam["legs"].as_array().unwrap();
    assert_eq!(legs.len(), 5);
    let stroke = f(&cam["stroke"]);
    let over = f(&cam["over"]);
    let start = &legs[0][0];
    let top = &legs[0][1];
    let notch = &legs[1][1];
    let bottom = &legs[2][1];
    assert!((f(&top[0]) - stroke - over).abs() < 1e-9);
    assert!(
        (f(&notch[0]) - stroke).abs() < 1e-9,
        "the latch holds the carrier a stroke in"
    );
    assert!((f(&bottom[0]) - stroke - over).abs() < 1e-9);
    assert!((f(&start[0])).abs() < 1e-9);
    // Levels go down on each entry: 0, -1, -2, then the ramp, then 0 again at the start.
    let levels: Vec<Option<i64>> = legs.iter().map(|l| l[2].as_i64()).collect();
    assert_eq!(levels, [Some(0), Some(-1), Some(-2), None, Some(0)]);
    // The groove leaves wall under it in the carrier: top face to floor at the deepest level, over the bore.
    let deepest = f(&cam["depth"]) + 3.0 * f(&cam["level"]);
    let carrier_tall = f(&n["cube"]["carrier"][2]);
    let bore = f(&n["clutch"]["bore"]);
    assert!(carrier_tall / 2.0 - deepest > bore / 2.0 + 1.0, "{deepest}");
}

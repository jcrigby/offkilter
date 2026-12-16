//! It Takes Two (examples/it-takes-two): a bolt with one rack and two
//! worms on it, a knob at each end. A worm holds what it does not
//! drive, so one knob alone gets the backlash and no more; both turned
//! together draw the bolt out of the keeper. Tried on the solids: with
//! both worms in step the rack shares nothing with either, and with one
//! turned and the bolt carried by it the other is in the way.

use ok_model::{Body, Document};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/it-takes-two")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/it_takes_two.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/it_takes_two.json")).unwrap();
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
fn the_parts_and_the_bolt_through_the_keeper() {
    let n = numbers();
    let mut doc = load();
    for part in ["worm", "bolt", "base", "keeper"] {
        let bodies = studio(&mut doc, part, 0);
        assert_eq!(bodies.len(), 1, "{part}");
        assert!(
            (bodies[0].solid.volume() - f(&n["volumes"][part])).abs() < 1e-3,
            "{part}"
        );
    }
    // The worm holds: its thread is flatter than plastic slides at.
    let lead_angle = (f(&n["worm"]["lead"])
        / (std::f64::consts::PI * f(&n["worm"]["pitch_diameter"])))
    .atan()
    .to_degrees();
    assert!((lead_angle - f(&n["holds"]["lead_angle"])).abs() < 1e-9);
    assert!(lead_angle < 0.7 * f(&n["holds"]["friction_angle"]));
    // The knob clears the base and is big enough to hold.
    let worm = studio(&mut doc, "worm", 0);
    let (lo, hi) = worm[0].solid.bounds().unwrap();
    assert!(lo.z > 1.0, "{}", lo.z);
    assert!((hi.z - lo.z - f(&n["worm"]["knob"]["across"])).abs() < 0.1);

    let (from, to) = (f(&n["keeper"]["from"]), f(&n["keeper"]["to"]));
    let travel = f(&n["bolt"]["travel"]);
    let mut tips = Vec::new();
    for name in ["shut", "open"] {
        let bodies = studio(&mut doc, name, 0);
        assert_eq!(bodies.len(), 5, "{name}: base, bolt, two worms, keeper");
        let bolt = bodies
            .iter()
            .find(|b| (b.solid.volume() - f(&n["volumes"]["bolt"])).abs() < 1.0)
            .unwrap_or_else(|| panic!("{name}: no bolt"));
        let (lo, hi) = bolt.solid.bounds().unwrap();
        assert!((lo.z - f(&n["bolt"]["runs_at"])).abs() < 1e-6);
        // The rack's tips, towards the worms.
        assert!((hi.y - f(&n["rack"]["tip_y"])).abs() < 1e-6, "{}", hi.y);
        tips.push(hi.x);
        let worms = bodies
            .iter()
            .filter(|b| (b.solid.volume() - f(&n["volumes"]["worm"])).abs() < 1.0)
            .count();
        assert_eq!(worms, 2, "{name}");
    }
    assert!((tips[0] - f(&n["bolt"]["tip_shut"])).abs() < 1e-6);
    assert!((tips[0] - tips[1] - travel).abs() < 1e-6, "{tips:?}");
    // Shut, the tongue is through the keeper; open, short of it.
    assert!(tips[0] > to + 3.0, "{tips:?}");
    assert!(tips[1] < from - 3.0, "{tips:?}");
    // And it goes through the hole with room round it.
    let keeper = studio(&mut doc, "keeper", 0);
    let (lo, hi) = keeper[0].solid.bounds().unwrap();
    assert!((lo.x - from).abs() < 1e-6 && (hi.x - to).abs() < 1e-6);
    let hole = n["keeper"]["hole"].as_array().unwrap();
    let wide = f(&hole[1][0]) - f(&hole[0][0]);
    let tongue = f(&n["bolt"]["tongue"][1]);
    assert!(wide > tongue + 0.5 && wide < tongue + 1.5, "{wide}");
}

#[test]
fn one_knob_alone_gets_nowhere() {
    let n = numbers();
    let checks = &n["checks"];
    let both = checks["both"].as_array().unwrap();
    assert_eq!(both.len(), 10);
    for r in both {
        assert!(f(&r["shared"]).abs() < 1e-6, "{r}");
    }
    let one = checks["one"].as_array().unwrap();
    assert_eq!(one.len(), 6);
    for r in one {
        // The turned worm goes with the bolt; the other is in its way,
        // whichever knob it was, by more than the backlash's worth.
        assert!(f(&r["turned_shares"]).abs() < 1e-6, "{r}");
        assert!(f(&r["other_shares"]) > 20.0, "{r}");
        assert!(f(&r["moved"]) > f(&n["holds"]["free_play"]));
    }
    // The kernel again, on the ones the build kept.
    let mut doc = load();
    for (nth, kept) in one.iter().enumerate().take(2) {
        let v: f64 = studio(&mut doc, "both", nth)
            .iter()
            .map(|b| b.solid.volume())
            .sum();
        assert!(v.abs() < 1e-6, "both {nth}: {v}");
        let v: f64 = studio(&mut doc, "one, the turned worm", nth)
            .iter()
            .map(|b| b.solid.volume())
            .sum();
        assert!(v.abs() < 1e-6, "turned {nth}: {v}");
        let v: f64 = studio(&mut doc, "one, the other worm", nth)
            .iter()
            .map(|b| b.solid.volume())
            .sum();
        assert!(
            (v - f(&kept["other_shares"])).abs() < 1e-3,
            "other {nth}: {v}"
        );
        assert!(v > 100.0, "other {nth}: {v}");
    }
}

//! The last stage of the gear puzzle (examples/puzzle-lock): a carriage
//! with a rack at each corner and a worm in each rack. The worms hold
//! what they do not drive, so the carriage moves only when all four
//! turn together. The claims are tried on the solids: a worm and its
//! rack in step share nothing, a worm turned alone or a rack pushed
//! alone runs into the other.

use ok_model::{Body, Document};
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/puzzle-lock")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/puzzle_lock.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> serde_json::Value {
    let json = std::fs::read_to_string(dir().join("out/puzzle_lock.json")).unwrap();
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
fn a_worm_that_holds_and_a_rack_that_fits_it() {
    let n = numbers();
    let (worm, rack, holds) = (&n["worm"], &n["rack"], &n["holds"]);
    let (pitch, lead, d) = (
        f(&worm["pitch"]),
        f(&worm["lead"]),
        f(&worm["pitch_diameter"]),
    );
    assert!((pitch - std::f64::consts::PI * f(&worm["module"])).abs() < 1e-12);
    assert!((lead - pitch * f(&worm["starts"])).abs() < 1e-12);
    let lead_angle = (lead / (std::f64::consts::PI * d)).atan().to_degrees();
    assert!((lead_angle - f(&worm["lead_angle"])).abs() < 1e-9);
    // The rack cannot drive the worm: the thread is flatter than
    // plastic slides at, with room to spare.
    assert!(
        lead_angle < 0.7 * f(&holds["friction_angle"]),
        "{lead_angle}"
    );
    // The teeth lean as the thread does, and are thinner than its
    // spaces by the backlash.
    assert!((f(&rack["lean"]) - lead_angle).abs() < 1e-9);
    let b = f(&rack["backlash"]);
    assert!((0.2..=0.5).contains(&b));
    // Tip to root, each way, the two clear by the same amount.
    let clear = (d - f(&worm["root_diameter"])) / 2.0
        - (f(&rack["tooth"]) - (f(&worm["tip_diameter"]) - d) / 2.0);
    assert!(clear.abs() < 1e-9, "{clear}");
    assert!(f(&rack["teeth"]) >= 6.0);

    let mut doc = load();
    let one = studio(&mut doc, "worm", 0);
    assert_eq!(one.len(), 1);
    assert!((one[0].solid.volume() - f(&n["volumes"]["worm"])).abs() < 1e-3);
    let (lo, hi) = one[0].solid.bounds().unwrap();
    // Thread, both ends of the shaft and half the gear beyond it.
    let gear = &worm["gear"];
    let tip = f(&gear["module"]) * (f(&gear["teeth"]) / 2.0 + 1.0 + f(&gear["shift"]));
    assert!(((hi.z - lo.z) / 2.0 - tip).abs() < 0.05, "{}", hi.z - lo.z);
    assert!(((hi.z + lo.z) / 2.0 - f(&worm["axis"]["z"])).abs() < 0.05);
    assert!(lo.z > 0.5, "the gear clears the base: {}", lo.z);
    assert!(hi.x - lo.x > f(&worm["thread"]) + 30.0);
    // The kernel's own worm: its two flanks are one ruled surface each.
    let ruled = one[0]
        .solid
        .surfaces
        .iter()
        .filter(|s| matches!(s, ok_brep::Surface::Ruled))
        .count();
    assert!(ruled >= 2, "{ruled}");
}

#[test]
fn four_worms_one_carriage_shut_and_open() {
    let n = numbers();
    let mut doc = load();
    let travel = f(&n["carriage"]["travel"]);
    assert!((f(&n["carriage"]["turns"]) - travel / f(&n["worm"]["lead"])).abs() < 1e-12);
    let alone = studio(&mut doc, "carriage", 0);
    assert!((alone[0].solid.volume() - f(&n["volumes"]["carriage"])).abs() < 1e-3);
    let (lo, hi) = alone[0].solid.bounds().unwrap();
    // Racks both sides, their tips at the worms' roots less the clearance.
    let reach = f(&n["rack"]["root_y"]) + f(&n["rack"]["tooth"]);
    assert!(
        (hi.y - reach).abs() < 1e-6 && (lo.y + reach).abs() < 1e-6,
        "{} {}",
        lo.y,
        hi.y
    );
    let base = studio(&mut doc, "base", 0);
    assert!((base[0].solid.volume() - f(&n["volumes"]["base"])).abs() < 1e-3);

    let mut at = Vec::new();
    for name in ["shut", "open"] {
        let bodies = studio(&mut doc, name, 0);
        assert_eq!(bodies.len(), 6, "{name}: a base, a carriage and four worms");
        let worm = f(&n["volumes"]["worm"]);
        let worms: Vec<&Body> = bodies
            .iter()
            .filter(|b| (b.solid.volume() - worm).abs() < 0.01 * worm)
            .collect();
        assert_eq!(worms.len(), 4, "{name}");
        // One to a corner.
        let mut corners: Vec<(bool, bool)> = worms
            .iter()
            .map(|b| {
                let (lo, hi) = b.solid.bounds().unwrap();
                (lo.x + hi.x > 0.0, lo.y + hi.y > 0.0)
            })
            .collect();
        corners.sort();
        corners.dedup();
        assert_eq!(corners.len(), 4, "{name}");
        let carriage = bodies
            .iter()
            .find(|b| (b.solid.volume() - f(&n["volumes"]["carriage"])).abs() < 1.0)
            .unwrap_or_else(|| panic!("{name}: no carriage"));
        let (lo, hi) = carriage.solid.bounds().unwrap();
        assert!((lo.z - f(&n["carriage"]["runs_at"])).abs() < 1e-6);
        at.push((lo.x + hi.x) / 2.0);
    }
    assert!((at[1] - at[0] - travel).abs() < 1e-6, "{at:?}");
}

#[test]
fn all_four_or_nothing() {
    let n = numbers();
    let checks = &n["checks"];
    let rows = |k: &str| checks[k].as_array().unwrap().clone();
    // What the build found, at every place it looked.
    let in_step = rows("in_step");
    assert_eq!(in_step.len(), 20);
    for r in &in_step {
        assert!(f(&r["shared"]).abs() < 1e-6, "{r}");
        let turn = -360.0 * f(&r["shift"]) / f(&n["worm"]["lead"]);
        assert!((f(&r["turn"]) - turn).abs() < 1e-9);
    }
    for k in ["worm_alone", "rack_alone"] {
        for r in rows(k) {
            assert!(f(&r["shared"]) > 20.0, "{k}: {r}");
        }
    }
    // And the kernel again, on the ones the build kept in the
    // document: each worm in step, and each way of going wrong.
    let mut doc = load();
    for corner in 0..4 {
        assert!(in_step[corner * 5]["kept"].as_bool().unwrap());
        let bodies = studio(&mut doc, "in step", corner);
        let v: f64 = bodies.iter().map(|b| b.solid.volume()).sum();
        assert!(v.abs() < 1e-6, "corner {corner}: {v}");
    }
    for (name, k) in [("worm alone", "worm_alone"), ("rack alone", "rack_alone")] {
        let bodies = studio(&mut doc, name, 0);
        let v: f64 = bodies.iter().map(|b| b.solid.volume()).sum();
        assert!((v - f(&rows(k)[0]["shared"])).abs() < 1e-3, "{name}: {v}");
        assert!(v > 100.0, "{name}: {v}");
    }
}

/// The algebra of toothed and bare zones (`zones.py`): what its search
/// found for the worked designs.
#[test]
fn the_zones_algebra_on_its_worked_designs() {
    let json = std::fs::read_to_string(dir().join("out/zones.json")).unwrap();
    let z: serde_json::Value = serde_json::from_str(&json).unwrap();
    let design = |name: &str| -> serde_json::Value {
        z["designs"]
            .as_array()
            .unwrap()
            .iter()
            .find(|d| d["name"] == name)
            .unwrap_or_else(|| panic!("no design {name}"))
            .clone()
    };
    let knobs = |m: &serde_json::Value| -> Vec<String> {
        m["knobs"].as_object().unwrap().keys().cloned().collect()
    };
    // One cross rack: two knobs at a time, each handing over to the next.
    let h = design("handover");
    assert!(h["opens"].as_bool().unwrap());
    assert_eq!(h["hands"], 2);
    let moves = h["moves"].as_array().unwrap();
    let pairs: Vec<Vec<String>> = moves.iter().map(knobs).collect();
    assert_eq!(pairs, [["A", "B"], ["B", "C"], ["C", "D"]]);
    let mut at = 0.0;
    for m in moves {
        at += f(&m["racks"]["rack"]);
        assert!((f(&m["to"]["rack"]) - at).abs() < 1e-9);
    }
    assert!((at - 90.0).abs() < 1e-9);
    assert_eq!(moves[1]["knobs"]["B"], "clockwise");
    assert_eq!(moves[1]["knobs"]["C"], "anticlockwise");
    assert!(
        h["loose"].as_array().unwrap().is_empty() && h["jammed"].as_array().unwrap().is_empty()
    );
    // A late arrival leaves one worm holding the rack: one hand moves it.
    let g = design("handover, with a gap");
    let hands: Vec<i64> = g["moves"]
        .as_array()
        .unwrap()
        .iter()
        .map(|m| m["hands"].as_i64().unwrap())
        .collect();
    assert_eq!(hands, [2, 1, 2, 2]);
    // A worm between two racks: two hands in the right order, three in
    // the wrong one, and rack one goes first.
    let s = design("a shared worm");
    assert!(s["opens"].as_bool().unwrap());
    assert_eq!(s["hands"], 2);
    assert_eq!(s["most_hands_of_any_move"], 3);
    let moves = s["moves"].as_array().unwrap();
    assert_eq!(knobs(&moves[0]), ["A", "S"]);
    assert!(moves[0]["racks"].get("two").is_none());
    assert_eq!(knobs(moves.last().unwrap()), ["B", "S"]);
    let end = &moves.last().unwrap()["to"];
    assert!((f(&end["one"]) - 60.0).abs() < 1e-9 && (f(&end["two"]) - 60.0).abs() < 1e-9);
    // Two shared worms that take the racks opposite ways: nothing moves.
    let c = design("two shared worms that disagree");
    assert!(!c["opens"].as_bool().unwrap());
    assert_eq!(c["positions_reached"], 1);
    assert!(!c["jammed"].as_array().unwrap().is_empty());
    // Switches and interlocks: a push is a move of one hand, and a worm whose
    // knob is switched off holds its rack.
    let step = |m: &serde_json::Value| -> String {
        match m.get("push") {
            Some(p) => format!(
                "push {} {}",
                p.as_str().unwrap(),
                if m["on"].as_bool().unwrap() {
                    "on"
                } else {
                    "off"
                }
            ),
            None => knobs(m).join("+"),
        }
    };
    let steps = |name: &str| -> Vec<String> {
        design(name)["moves"]
            .as_array()
            .unwrap()
            .iter()
            .map(step)
            .collect()
    };
    // The mango: the button unblocks one dowel, that dowel the other,
    // and both turn the drawer out.
    let m = design("the mango");
    assert!(m["opens"].as_bool().unwrap());
    assert_eq!(m["hands"], 2);
    assert_eq!(
        steps("the mango"),
        ["push A on", "push B on", "push C on", "B+C"]
    );
    assert!(m["loose"].as_array().unwrap().is_empty());
    // With the hidden bit: the button must go back off before the
    // second dowel will move.
    assert_eq!(
        steps("the mango, relocked"),
        ["push A on", "push B on", "push A off", "push C on", "B+C"]
    );
    // A rack's place as an interlock: rack one moved halfway frees the pin
    // that is rack two's clutch, and one hand does it all, in order.
    let r = design("a rack that frees a pin");
    assert_eq!(r["hands"], 1);
    assert_eq!(steps("a rack that frees a pin"), ["A", "push P on", "B"]);
    let first = &r["moves"][0];
    assert!((f(&first["to"]["one"]) - 10.0).abs() < 1e-9);
    // No Regrets (Theorems 3 and 8): every move from every position the
    // search reaches, pushes included, can be taken back.
    let mut checked = 0;
    for d in z["designs"].as_array().unwrap() {
        assert!(d["reversible"].as_bool().unwrap(), "{}", d["name"]);
        checked += d["moves_checked_for_reversal"].as_i64().unwrap();
    }
    assert_eq!(checked, 146);
    // Plungers (`plungers.py`): two worms, each turned by a rack the hand
    // pushes through spur gears. Both together, two hands, and the bolt
    // and both plungers go the same way; mirrored, with worms of one
    // hand, nothing; with worms steep enough to backdrive, one hand.
    let p = design("two plungers");
    assert!(p["opens"].as_bool().unwrap());
    assert_eq!(p["hands"], 2);
    assert_eq!(steps("two plungers"), ["A+B"]);
    let only = &p["moves"][0];
    assert_eq!(only["knobs"]["A"], "in");
    assert_eq!(only["knobs"]["B"], "in");
    for r in ["bolt", "plunger A", "plunger B"] {
        assert!((f(&only["to"][r]) - 6.0).abs() < 1e-9, "{r}");
    }
    let m = design("two plungers, mirrored");
    assert!(!m["opens"].as_bool().unwrap());
    assert_eq!(m["positions_reached"], 1);
    let s = design("two plungers, steep worms");
    assert!(s["opens"].as_bool().unwrap());
    assert_eq!(s["hands"], 1);
}

/// The reader's two plungers on solids (`plungers.py`): pressed together
/// they turn both worms once and slide the bolt a lead; pressed alone,
/// or with the second plunger drawn as a mirror image, a worm runs into
/// the bolt's rack.
#[test]
fn two_plungers_together_or_not_at_all() {
    let json = std::fs::read_to_string(dir().join("out/plungers.json")).unwrap();
    let n: serde_json::Value = serde_json::from_str(&json).unwrap();
    let lead = f(&n["worm"]["lead"]);
    let g = &n["gears"];
    let (m, pinion, wheel) = (f(&g["module"]), f(&g["pinion"]), f(&g["wheel"]));
    // A push of one small-gear circumference turns the wheel once and the
    // worm wheel/pinion times; the stroke is chosen for one worm turn.
    let stroke = f(&n["stroke"]);
    let per_turn = std::f64::consts::PI * m * pinion * pinion / wheel;
    assert!((stroke - per_turn).abs() < 1e-9, "{stroke}");
    assert!((f(&n["worm_turns"]) - 1.0).abs() < 1e-9);
    assert!((f(&n["bolt_travel"]) - lead).abs() < 1e-9);
    assert!((f(&n["push_per_bolt"]) - 3.6).abs() < 1e-9);
    // Without the compound gear the bolt would go two and a half times
    // less far for the same push.
    let plain = f(&n["without_the_compound_gear"]["bolt_for_this_stroke"]);
    assert!((f(&n["bolt_travel"]) / plain - wheel / pinion).abs() < 1e-9);
    // The same seven bodies out, halfway and in: the bolt, and for each
    // side a worm with its pinion, a compound gear and a plunger.
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("out/plungers.okpart")).unwrap())
            .unwrap();
    let mut bolt_at = Vec::new();
    for name in ["out", "halfway", "in"] {
        let bodies = studio(&mut doc, name, 0);
        assert_eq!(bodies.len(), 7, "{name}");
        let want: Vec<f64> = n["bodies"][name]
            .as_array()
            .unwrap()
            .iter()
            .map(|b| f(&b[1]))
            .collect();
        for (b, v) in bodies.iter().zip(&want) {
            assert!((b.solid.volume() - v).abs() < 1e-3, "{name}");
        }
        let (lo, hi) = bodies[0].solid.bounds().unwrap();
        bolt_at.push((lo.x + hi.x) / 2.0);
    }
    assert!(
        (bolt_at[1] - bolt_at[0] - lead / 2.0).abs() < 1e-6,
        "{bolt_at:?}"
    );
    assert!((bolt_at[2] - bolt_at[0] - lead).abs() < 1e-6, "{bolt_at:?}");
    // Every pair in mesh, both sides, at three places along the stroke:
    // nothing shared. Pressed alone, or mirrored: a collision.
    let checks = &n["checks"];
    let rows = |k: &str| checks[k].as_array().unwrap().clone();
    let in_step = rows("in_step");
    assert_eq!(in_step.len(), 18);
    for r in &in_step {
        assert!(f(&r["shared"]).abs() < 1e-6, "{r}");
    }
    for k in ["alone", "mirrored"] {
        for r in rows(k) {
            assert!(f(&r["shared"]) > 1.0, "{k}: {r}");
        }
    }
    for r in rows("mirrored") {
        assert!(f(&r["worm_b_asks"]) * f(&r["bolt_shift"]) < 0.0, "{r}");
    }
    // And the kernel again on the tabs the build kept.
    for (name, want_zero) in [
        ("worm and bolt A", true),
        ("pinion and wheel A", true),
        ("small gear and plunger A", true),
        ("A alone", false),
        ("B mirrored", false),
    ] {
        let v: f64 = studio(&mut doc, name, 0)
            .iter()
            .map(|b| b.solid.volume())
            .sum();
        if want_zero {
            assert!(v.abs() < 1e-6, "{name}: {v}");
        } else {
            assert!(v > 1.0, "{name}: {v}");
        }
    }
}

/// Two racks in one worm (`phase.py`): the second fits only a whole
/// number of pitches from where it fitted before, within the backlash,
/// on every side and for two threads as for one.
#[test]
fn a_second_rack_fits_a_worm_only_a_whole_pitch_along() {
    let json = std::fs::read_to_string(dir().join("out/phase.json")).unwrap();
    let z: serde_json::Value = serde_json::from_str(&json).unwrap();
    let (pitch, backlash) = (f(&z["pitch"]), f(&z["backlash"]));
    let rows = z["rows"].as_array().unwrap();
    assert_eq!(rows.len(), 48);
    let (mut fits, mut clashes) = (0, 0);
    for r in rows {
        let shift = f(&r["shift"]);
        let off = (shift / pitch - (shift / pitch).round()).abs() * pitch;
        let shared = f(&r["shared"]);
        if off < backlash / 2.0 {
            assert!(shared.abs() < 1e-6, "{r}");
            fits += 1;
        } else {
            assert!(shared > 5.0, "{r}");
            clashes += 1;
        }
    }
    assert_eq!((fits, clashes), (30, 18));
}

/// CI has no Lean, so it cannot run the proofs in `lean/`; `lake build`
/// does that, in two seconds. What it can check is that the paper's
/// Appendix A names only things the Lean files define, and that no
/// proof there has been left as `sorry`.
#[test]
fn the_lean_appendix_names_what_lean_proves() {
    let lean_dir = dir().join("lean/WormAlgebra");
    let mut lean = String::new();
    for entry in std::fs::read_dir(&lean_dir).unwrap() {
        let path = entry.unwrap().path();
        if path.extension().is_some_and(|e| e == "lean") {
            lean += &std::fs::read_to_string(&path).unwrap();
        }
    }
    for word in ["sorry", "admit", "native_decide", "\naxiom "] {
        assert!(!lean.contains(word), "`{}` in the Lean proofs", word.trim());
    }
    let paper = std::fs::read_to_string(dir().join("worm-algebra.md")).unwrap();
    let appendix = &paper[paper.find("## Appendix A. In Lean").expect("no Appendix A")..];
    let table: Vec<&str> = appendix
        .lines()
        .skip_while(|l| !l.starts_with("| the paper"))
        .take_while(|l| l.starts_with('|'))
        .skip(2)
        .collect();
    assert_eq!(table.len(), 15, "Appendix A's table: one row a result");
    let mut names = 0;
    for row in &table {
        let cells: Vec<&str> = row.split('|').collect();
        let file = cells[3].trim().trim_matches('`');
        let text = std::fs::read_to_string(lean_dir.join(file)).unwrap();
        for name in cells[2].split('`').skip(1).step_by(2) {
            let defined = ["theorem ", "def ", "structure "]
                .iter()
                .any(|kw| text.contains(&format!("{kw}{name} ")));
            assert!(
                defined,
                "Appendix A names `{name}`, which {file} does not define"
            );
            names += 1;
        }
    }
    assert_eq!(names, 31);
}

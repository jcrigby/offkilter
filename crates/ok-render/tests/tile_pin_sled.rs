//! The pin-router sled for the Spectre tile (examples/tile-pin-sled):
//! a bit standing up through a table, a pin over it, and between them
//! a printed sled with the blank taped underneath and six tiles, full
//! size, as islands on one channel in its top. Checked from the committed
//! document and numbers: the pin is no fatter than the bit and the bit
//! no fatter than the drawn inside corners; with the pin against the
//! island the bit is on the tile's outline all the way round and
//! nowhere inside it; a pin off the bit's axis costs the tile at most
//! that much; a 1/8 in bit would leave the inside corners proud by the
//! amount the README gives; the sled's volume is its plate, less the
//! two channels, plus its knobs; the ways from the edge and from island
//! to island touch no tile; a lift sheet makes two passes of one bit
//! setting; and where it stands in the machine the pin and the bit are
//! in their grooves and nothing is inside anything else.

use ok_brep::{BoolOp, Solid};
use ok_model::{Body, Document, TabId};
use serde_json::Value;
use std::f64::consts::PI;
use std::path::PathBuf;

type P2 = (f64, f64);

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/tile-pin-sled")
}

fn load() -> Document {
    let json = std::fs::read_to_string(dir().join("out/tile_pin_sled.okpart")).unwrap();
    Document::from_json(&json).unwrap()
}

fn numbers() -> Value {
    let json = std::fs::read_to_string(dir().join("out/tile_pin_sled.json")).unwrap();
    serde_json::from_str(&json).unwrap()
}

fn f(v: &Value) -> f64 {
    v.as_f64().unwrap()
}

fn points(v: &Value) -> Vec<P2> {
    v.as_array()
        .unwrap()
        .iter()
        .map(|q| (f(&q[0]), f(&q[1])))
        .collect()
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

fn body<'a>(bodies: &'a [Body], name: &str) -> &'a Solid {
    &bodies
        .iter()
        .find(|b| b.name == name)
        .unwrap_or_else(|| panic!("no body {name}"))
        .solid
}

fn common(a: &Solid, b: &Solid) -> f64 {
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

fn area(p: &[P2]) -> f64 {
    let m = p.len();
    (0..m)
        .map(|i| p[i].0 * p[(i + 1) % m].1 - p[(i + 1) % m].0 * p[i].1)
        .sum::<f64>()
        .abs()
        / 2.0
}

/// How far a point is from a polygon's boundary.
fn dist(q: P2, poly: &[P2]) -> f64 {
    let m = poly.len();
    (0..m)
        .map(|i| {
            let (a, b) = (poly[i], poly[(i + 1) % m]);
            let (ax, ay) = (b.0 - a.0, b.1 - a.1);
            let ll = ax * ax + ay * ay;
            let t = if ll == 0.0 {
                0.0
            } else {
                (((q.0 - a.0) * ax + (q.1 - a.1) * ay) / ll).clamp(0.0, 1.0)
            };
            ((q.0 - a.0 - t * ax).powi(2) + (q.1 - a.1 - t * ay).powi(2)).sqrt()
        })
        .fold(f64::MAX, f64::min)
}

fn inside(q: P2, poly: &[P2]) -> bool {
    let m = poly.len();
    let mut c = false;
    for i in 0..m {
        let (a, b) = (poly[i], poly[(i + 1) % m]);
        if (a.1 > q.1) != (b.1 > q.1) && q.0 < a.0 + (q.1 - a.1) * (b.0 - a.0) / (b.1 - a.1) {
            c = !c;
        }
    }
    c
}

#[test]
fn the_bit_goes_round_the_whole_tile_and_nowhere_into_it() {
    let n = numbers();
    let (bit, pin, drawn) = (f(&n["bit"]), f(&n["pin"]), f(&n["drawn_bit"]));
    // 3/32 in, both: a pin fatter than the bit would want an island smaller than the tile, and its necks would go
    assert!((bit - 2.38125).abs() < 1e-9 && pin <= bit + 1e-9);
    // and the bit is no wider than the inside corners are drawn, so it cuts them as drawn
    assert!(bit <= drawn && drawn - bit < 0.1);
    let tile = points(&n["tile"]);
    let path = points(&n["path"]);
    let r = bit / 2.0;
    // the lid's tile: a 6.9 mm edge, 33.1 across
    assert!((f(&n["edge"]) - 6.9).abs() < 1e-9 && (f(&n["across"]) - 33.14).abs() < 0.01);
    // The pin's middle, and so the bit's, is a radius off the island everywhere: the bit touches the tile and is
    // never in it.
    let mut worst: f64 = 0.0;
    for q in &path {
        assert!(!inside(*q, &tile));
        worst = worst.max((dist(*q, &tile) - r).abs());
    }
    println!(
        "{} places round the path, the bit off the outline by {worst:.4} at most",
        path.len()
    );
    assert!(worst < 0.01 && path.len() > 1000);
    // And every point of the outline has the bit that near: there is no corner it cannot reach.
    let reach = tile
        .iter()
        .map(|q| (dist(*q, &path) - r).abs())
        .fold(0.0, f64::max);
    println!("every point of the outline is reached within {reach:.4}");
    assert!(reach < 0.012 && (reach - f(&n["bit_reach"])).abs() < 1e-6);
    // the tile's necks are narrower than the pin and the bit together, which is why the pin cannot be fatter:
    // an island drawn in by a 1/4 in pin's extra 2 mm a side would be in pieces
    let pad = points(&n["pad"]);
    assert!(area(&pad) < area(&tile) - 0.3 * 2.0 * 80.0 && area(&pad) > 0.75 * area(&tile));
}

#[test]
fn a_pin_off_the_bit_s_axis_costs_the_tile_that_much_and_no_more() {
    let n = numbers();
    let tile = points(&n["tile"]);
    let path = points(&n["path"]);
    let r = f(&n["bit"]) / 2.0;
    // The pin 0.1 mm off the bit's axis, and the sled turned any way as it goes round: seen from the sled the
    // bit is 0.1 from where the pin is, in a direction that turns with the sled.
    let e = 0.1;
    let (mut deep, mut shy): (f64, f64) = (0.0, 0.0);
    for (k, q) in path.iter().enumerate().step_by(7) {
        for turn in 0..12 {
            let a = (turn as f64 * 30.0 + k as f64).to_radians();
            let b = (q.0 + e * a.cos(), q.1 + e * a.sin());
            let d = dist(b, &tile) - r;
            deep = deep.max(-d);
            shy = shy.max(d);
        }
    }
    println!("0.1 off axis: up to {deep:.3} into the tile, {shy:.3} left on it");
    assert!(deep > 0.9 * e && deep < e + 0.01 && shy > 0.9 * e && shy < e + 0.01);
    // which is what the setting block is for, and why its bore is the fit it is
    assert!(f(&n["set_fit"]) <= 0.15 + 1e-9 && f(&n["print_off"]) <= 0.15 + 1e-9);
}

#[test]
fn an_eighth_inch_bit_would_leave_the_inside_corners_proud() {
    let n = numbers();
    let tile = points(&n["tile"]);
    let eighth = points(&n["eighth"]);
    assert!((f(&n["eighth_bit"]) - 3.175).abs() < 1e-9);
    let proud = eighth
        .iter()
        .filter(|q| !inside(**q, &tile))
        .map(|q| dist(*q, &tile))
        .fold(0.0, f64::max);
    let gap = f(&n["gap"]);
    println!(
        "a 1/8 in bit: {proud:.3} proud, the {gap} gap {:.2} there",
        gap - proud
    );
    assert!((proud - f(&n["proud"])).abs() < 1e-6);
    assert!((0.25..0.30).contains(&proud) && gap - proud > 0.2);
    // in four places, and nowhere else: the two tiles differ by four small fillets
    let more = area(&eighth) - area(&tile);
    assert!((1.0..2.0).contains(&more), "{more}");
}

#[test]
fn the_sled_is_a_plate_less_two_channels_plus_four_knobs() {
    let (mut doc, n) = (load(), numbers());
    let bodies = studio(&mut doc, "sled");
    assert_eq!(bodies.len(), 1);
    let sled = body(&bodies, "sled");
    assert!((f(&n["scale"]) - 1.004).abs() < 1e-9);
    let (px, py, plate_t) = (f(&n["plate"][0]), f(&n["plate"][1]), f(&n["plate_t"]));
    let (pin_groove, tip_groove) = (f(&n["pin_groove"]), f(&n["tip_groove"]));
    let (knob_d, knob_h) = (f(&n["knob"][0]), f(&n["knob"][1]));
    // The channel on top: round six islands, between them and in from the edge. The groove underneath: the same,
    // round the six pads the tiles are taped to. Their areas are the build's, worked line by line.
    let (channel, groove) = (f(&n["channel_area"]), f(&n["groove_area"]));
    let want = px * py * plate_t - channel * pin_groove - groove * tip_groove
        + 4.0 * PI * (knob_d / 2.0).powi(2) * knob_h;
    println!(
        "the sled {:.1} mm3, {want:.1} by its outlines; the channel {channel:.1} mm2, the groove {groove:.1}",
        sled.volume()
    );
    assert!((sled.volume() - want).abs() < 0.002 * want);
    // a channel is at least six rings round six tiles, and less than six whole pockets
    let tile = area(&points(&n["tile"]));
    let wall = area(&points(&n["wall"]));
    assert!(channel > 6.0 * (wall - tile) && channel < 6.0 * (wall - tile) + 6.0 * 100.0 * 3.4);
    let (lo, hi) = sled.bounds().unwrap();
    assert!((hi.x - lo.x - px).abs() < 1e-6 && (hi.y - lo.y - py).abs() < 1e-6);
    assert!((hi.z - lo.z - plate_t - knob_h).abs() < 1e-6 && lo.z.abs() < 1e-9);
    // it fits the printer's 256 mm bed, and there is plate left between the two grooves
    assert!(px < 250.0 && py < 250.0 && plate_t - pin_groove - tip_groove >= 3.0);
    // the far wall is the pin and the slack off the island: the bit can wander that far, into the waste only
    let (pin, slack) = (f(&n["pin"]), f(&n["slack"]));
    let tile_pts = points(&n["tile"]);
    for q in points(&n["wall"]) {
        let d = dist(q, &tile_pts);
        assert!((d - pin - slack).abs() < 0.2, "{d}");
        assert!(!inside(q, &tile_pts));
    }
    // and the groove underneath is wider than anywhere the bit can then be
    for q in points(&n["under"]).iter().step_by(5) {
        assert!(dist(*q, &tile_pts) > f(&n["bit"]) + slack + 0.2);
    }

    // the setting block: a bore that takes the bit from below and the pin from above, taller than the bit stands
    let block = studio(&mut doc, "setting block");
    let (d, h, fit) = (f(&n["set"][0]), f(&n["set"][1]), f(&n["set_fit"]));
    let want = PI * ((d / 2.0).powi(2) - ((f(&n["bit"]) + fit) / 2.0).powi(2)) * h;
    assert!((body(&block, "setting block").volume() - want).abs() < 0.01 * want);
    assert!(h > f(&n["thick"]) + f(&n["into"]) + 4.0);
    // the height gauge: a bridge whose underside is where the bit's tip is to stand, a 32nd over the stock
    let gauge = studio(&mut doc, "height gauge");
    let g = body(&gauge, "height gauge");
    let (long, wide, thick, opening) = (
        f(&n["gauge"][0]),
        f(&n["gauge"][1]),
        f(&n["gauge"][2]),
        f(&n["gauge"][3]),
    );
    let under = f(&n["thick"]) + f(&n["into"]);
    assert!((under - 4.7625).abs() < 1e-9);
    let want = long * wide * thick + (long - opening) * wide * under;
    assert!((g.volume() - want).abs() < 1e-3 * want);
    let (lo, hi) = g.bounds().unwrap();
    assert!(
        lo.z.abs() < 1e-9 && (hi.z - under - thick).abs() < 1e-9 && opening > f(&n["bit"]) + 10.0
    );
}

#[test]
fn six_islands_on_one_channel_and_the_ways_between_touch_no_tile() {
    let n = numbers();
    let tile = points(&n["tile"]);
    let centres = points(&n["centres"]);
    let lines = n["lines"].as_array().unwrap();
    let (bit, pin, slack) = (f(&n["bit"]), f(&n["pin"]), f(&n["slack"]));
    assert_eq!(centres.len(), 6);
    assert!(f(&n["cols"]) as usize == 3 && f(&n["rows"]) as usize == 2);
    // one way in from the edge and one from each island to the next
    assert_eq!(lines.len(), centres.len());
    let placed: Vec<Vec<P2>> = centres
        .iter()
        .map(|c| tile.iter().map(|q| (q.0 + c.0, q.1 + c.1)).collect())
        .collect();
    // no two tiles are nearer than two channels and a wall of plastic between them
    let mut least = f64::MAX;
    for i in 0..placed.len() {
        for j in 0..i {
            let d = placed[i]
                .iter()
                .step_by(3)
                .map(|q| dist(*q, &placed[j]))
                .fold(f64::MAX, f64::min);
            least = least.min(d);
        }
    }
    println!("the tiles are {least:.2} apart at the least");
    assert!(least - 2.0 * (pin + slack) >= f(&n["wall_min"]) - 0.05);
    // The first way starts off the plate's right-hand edge, so the sled slides onto the pin and the arm is never
    // lifted; each of the others starts at the island the one before it ended at.
    let end = |k: usize, e: usize| (f(&lines[k][e][0]), f(&lines[k][e][1]));
    assert!(end(0, 0).0 > f(&n["plate"][0]) / 2.0);
    for k in 0..lines.len() {
        let (a, b) = (end(k, 0), end(k, 1));
        // it ends on its island's outline, and (but for the first) starts on the island before
        assert!(dist(b, &placed[k]) < 0.35, "way {k}");
        if k > 0 {
            assert!(dist(a, &placed[k - 1]) < 0.35, "way {k}");
        }
        // Along it the bit's middle is a radius or more from every tile, but for the two ends, where it is
        // coming off one island and onto the next: the bit touches no tile on the way.
        let len = ((b.0 - a.0).powi(2) + (b.1 - a.1).powi(2)).sqrt();
        let steps = (len / 0.2).ceil() as usize;
        for t in 0..=steps {
            let s = t as f64 / steps as f64;
            let q = (a.0 + (b.0 - a.0) * s, a.1 + (b.1 - a.1) * s);
            let along = (s * len).min((1.0 - s) * len);
            for (j, other) in placed.iter().enumerate() {
                let d = dist(q, other);
                let ends = j == k || (k > 0 && j == k - 1);
                if ends {
                    // nearest its own two islands it is as far off them as it is along from them
                    assert!(
                        inside(q, other) || d > along.min(bit / 2.0) - 0.31,
                        "way {k}"
                    );
                } else {
                    assert!(d > bit / 2.0 + 1.0, "way {k} passes tile {j} at {d}");
                }
            }
        }
    }
    // the blank holds all six cuts with a margin, between the runners
    let kerf = points(&n["kerf"]);
    let (bx, by) = (points(&n["blank"])[0], points(&n["blank"])[1]);
    for c in &centres {
        for q in &kerf {
            let (x, y) = (q.0 + c.0, q.1 + c.1);
            assert!(x > bx.0 + 3.0 && x < bx.1 - 3.0 && y > by.0 + 3.0 && y < by.1 - 3.0);
        }
    }
    assert!(
        by.1 < f(&n["plate"][1]) / 2.0 - f(&n["runner"])
            && -by.0 < f(&n["plate"][1]) / 2.0 - f(&n["runner"])
    );
    println!("the blank {} x {}", bx.1 - bx.0, by.1 - by.0);
}

#[test]
fn the_lift_sheet_makes_two_passes_of_one_bit_setting() {
    let n = numbers();
    let (thick, into, lift) = (f(&n["thick"]), f(&n["into"]), f(&n["lift"]));
    // 1/8 in hardboard under the sled for the first pass
    assert!((lift - 3.175).abs() < 1e-9);
    // on it the bit is part of the way into the blank; off it, through and a 32nd over
    let first = thick + into - lift;
    println!("first pass {first:.2} of {thick:.2}, second through and {into:.2} over");
    assert!((first - f(&n["first_pass"])).abs() < 1e-9);
    assert!(first > 0.25 * thick && first < 0.75 * thick && into > 0.5);
    // the bit's tip stays in the groove under the sled either way
    assert!(into < f(&n["tip_groove"]) - 0.5);
    // the pin stays in its channel on the first pass and off its floor on the second
    let (pin_in, groove) = (f(&n["pin_in"]), f(&n["pin_groove"]));
    assert!(pin_in >= 3.0 && pin_in + lift < groove - 0.5);
    // and on the sheet the sled still passes under the holder and the beam
    assert!(f(&n["holder_up"]) - lift >= 1.0 && f(&n["beam_gap"]) > 5.0);
}

#[test]
fn in_the_machine_the_pin_and_the_bit_are_in_their_grooves_and_nothing_else_meets() {
    let (mut doc, n) = (load(), numbers());
    let bodies = studio(&mut doc, "machine");
    assert_eq!(bodies.len(), 18);
    let (thick, plate_t) = (f(&n["thick"]), f(&n["plate_t"]));
    let top = thick + plate_t;
    let (sled, waste) = (body(&bodies, "sled"), body(&bodies, "waste"));
    let (bit, pin, holder) = (
        body(&bodies, "bit"),
        body(&bodies, "pin"),
        body(&bodies, "pin holder"),
    );
    // each tile is the outline, as thick as the stock: 5/32 in
    let outline = points(&n["tile"]);
    assert!((thick - 3.96875).abs() < 1e-9);
    let tiles: Vec<&Solid> = (1..=6)
        .map(|k| body(&bodies, &format!("tile {k}")))
        .collect();
    for t in &tiles {
        assert!((t.volume() - area(&outline) * thick).abs() < 0.002 * t.volume());
    }
    // the bit and the pin share an axis, the bit's tip in the groove under the sled and the pin's end in the
    // channel on top
    let (blo, bhi) = bit.bounds().unwrap();
    let (plo, phi) = pin.bounds().unwrap();
    assert!((blo.x + bhi.x).abs() < 1e-6 && (blo.y + bhi.y).abs() < 1e-6);
    assert!((plo.x + phi.x).abs() < 1e-6 && (plo.y + phi.y).abs() < 1e-6);
    assert!(bhi.z > thick && bhi.z < thick + f(&n["tip_groove"]) - 0.5);
    assert!(plo.z < top && plo.z > top - f(&n["pin_groove"]));
    assert!((top - plo.z - f(&n["pin_in"])).abs() < 1e-6);
    // the pin is against the fourth island: its middle a radius off that outline, as the sled stands
    let at = (f(&n["at"][0]), f(&n["at"][1]));
    let k = f(&n["at_tile"]) as usize - 1;
    let c = points(&n["centres"])[k];
    let d = dist((-at.0 - c.0, -at.1 - c.1), &outline);
    assert!((d - f(&n["pin"]) / 2.0).abs() < 0.01, "{d}");
    // nothing is inside anything: the bit in its kerf and groove, the pin in its channel, the work under the sled
    let mut pairs = vec![
        (bit, sled, "bit and sled".to_string()),
        (bit, waste, "bit and waste".to_string()),
        (pin, sled, "pin and sled".to_string()),
        (holder, sled, "holder and sled".to_string()),
        (waste, sled, "waste and sled".to_string()),
    ];
    for (j, t) in tiles.iter().enumerate() {
        pairs.push((bit, t, format!("bit and tile {}", j + 1)));
        pairs.push((t, waste, format!("tile {} and waste", j + 1)));
    }
    pairs.push((tiles[k], sled, format!("tile {} and sled", k + 1)));
    for (a, b, what) in pairs {
        let v = common(a, b);
        println!("{what}: {v:.5} mm3 in common");
        assert!(v < 0.02, "{what}: {v}");
    }
    // the sled rides level: the runners, the waste and the tiles are the one thickness, on the table
    for name in ["runner 1", "runner 2", "waste", "tile 1", "tile 6"] {
        let (lo, hi) = body(&bodies, name).bounds().unwrap();
        assert!(lo.z.abs() < 1e-9 && (hi.z - thick).abs() < 1e-9, "{name}");
    }
    // the arm is over the knobs, and the holder over the plate, with the lift sheet's thickness to spare
    let (klo, khi) = sled.bounds().unwrap();
    let (hlo, _) = holder.bounds().unwrap();
    let (beam_lo, _) = body(&bodies, "beam").bounds().unwrap();
    let lift = f(&n["lift"]);
    assert!(klo.z > thick - 1e-9 && beam_lo.z - khi.z > 5.0 + lift && hlo.z - top > 1.0 + lift);
    assert!(f(&n["knob_gap"]) > 2.0 && f(&n["swing"]) < f(&n["reach"]) - 5.0);
}

/// The sled cuts the tile the lid was validated with (the 3.25 in lid
/// printed as jcrigby/offkilter#155, "It's fantastic now"): the same
/// edge, curve, gap, inside corners and thickness as
/// `examples/lid-sizes` has now, so a change to the lid's tile fails
/// here until the sled is rebuilt to it.
#[test]
fn the_sled_cuts_the_lids_own_tile() {
    let s = numbers();
    let path = dir().join("../lid-sizes/out/lid_sizes.json");
    let lid: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    for (a, b) in [
        ("edge", "edge"),
        ("gap", "gap"),
        ("drawn_bit", "bit"),
        ("thick", "thickness"),
    ] {
        assert!(
            (f(&s[a]) - f(&lid[b])).abs() < 1e-12,
            "{a} against the lid's {b}"
        );
    }
    // The bit, swept round the path, leaves the tile proud by no more
    // than a hundredth anywhere: two such tiles keep the 0.5 mm gap to
    // within two hundredths.
    assert!(f(&s["bit_reach"]) < 0.01);
}

/// The one-tile sled (`one.py`), the first print: the same island,
/// channel and printer's scale as the six-tile plate, one closed
/// body flat on the bed, small enough for it.
#[test]
fn the_one_tile_sled_is_the_same_island_on_a_smaller_plate() {
    let six = numbers();
    let json = std::fs::read_to_string(dir().join("out/sled_one.json")).unwrap();
    let one: Value = serde_json::from_str(&json).unwrap();
    assert_eq!(points(&one["tile"]), points(&six["tile"]));
    for k in ["scale", "edge", "gap", "drawn_bit", "thick", "plate_t"] {
        assert!((f(&one[k]) - f(&six[k])).abs() < 1e-12, "{k}");
    }
    assert_eq!(one["centres"].as_array().unwrap().len(), 1);
    assert!(f(&one["bit_reach"]) < 0.01 && f(&one["knob_gap"]) > 2.0);
    let json = std::fs::read_to_string(dir().join("out/sled_one.okpart")).unwrap();
    let mut doc = Document::from_json(&json).unwrap();
    let r = doc.regenerate_studio(TabId(1), None).unwrap();
    assert_eq!(r.bodies.len(), 1);
    let s = &r.bodies[0].solid;
    s.validate().unwrap();
    let (lo, hi) = s.bounds().unwrap();
    assert!(lo.z.abs() < 1e-9 && hi.x - lo.x < 256.0 && hi.y - lo.y < 256.0);
    assert!((s.volume() - f(&one["volume"])).abs() < 1e-6 * s.volume());
    // The plate less one island's two channels plus four knobs: the
    // six-tile plate's arithmetic with one island.
    let (pw, ph, pt) = (f(&one["plate"][0]), f(&one["plate"][1]), f(&one["plate_t"]));
    let knobs = 4.0 * PI * (f(&six["knob"][0]) / 2.0).powi(2) * f(&six["knob"][1]);
    let v = pw * ph * pt
        - f(&one["channel_area"]) * f(&six["pin_groove"])
        - f(&one["groove_area"]) * f(&six["tip_groove"])
        + knobs;
    assert!(
        (s.volume() - v).abs() < 0.01 * v,
        "{} against {v}",
        s.volume()
    );
}

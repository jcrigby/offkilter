//! The lid on paper at several sizes (examples/lid-sizes): one tab a
//! lid, the leaning half-ellipse tile trimmed to the lid's square.
//! Checked from the committed document and numbers: every lid has the
//! pieces and the wood the script wrote down, the wood is the square
//! less the gaps and no more, and a smaller tile puts more pieces in
//! the same lid.

use ok_model::{Document, TabId};
use serde_json::Value;
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../examples/lid-sizes/out")
}

fn numbers() -> Value {
    serde_json::from_str(&std::fs::read_to_string(dir().join("lid_sizes.json")).unwrap()).unwrap()
}

#[test]
fn every_lid_is_its_square_less_the_gaps() {
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("lid_sizes.okpart")).unwrap())
            .unwrap();
    let n = numbers();
    let thick = n["thickness"].as_f64().unwrap();
    let lids = n["lids"].as_array().unwrap();
    assert_eq!(lids.len(), 7);
    for lid in lids {
        let side = lid["side"].as_f64().unwrap();
        let r = doc
            .regenerate_studio(TabId(lid["tab"].as_u64().unwrap() as u32), None)
            .unwrap();
        assert_eq!(r.bodies.len() as u64, lid["pieces"].as_u64().unwrap());
        let wood: f64 = r.bodies.iter().map(|b| b.solid.volume()).sum::<f64>() / thick;
        let want = lid["wood"].as_f64().unwrap();
        println!(
            "{} in at {}: {wood:.0} mm2 of {:.0}",
            lid["side_in"],
            lid["edge"],
            side * side
        );
        assert!((wood - want).abs() < 1e-6 * want);
        // The gaps and the border's bites take between a tenth and a fifth.
        assert!(wood < 0.92 * side * side && wood > 0.80 * side * side);
        for b in &r.bodies {
            b.solid.validate().unwrap();
        }
    }
}

#[test]
fn a_smaller_tile_means_more_pieces() {
    let n = numbers();
    let lids = n["lids"].as_array().unwrap();
    let pieces = |i: usize| lids[i]["pieces"].as_u64().unwrap();
    assert!(pieces(0) > pieces(1) && pieces(1) > pieces(2));
    assert!(pieces(3) > pieces(4) && pieces(4) > pieces(5));
    // The one between: 3.75 in at 9 mm, its tile 43 mm across.
    let mid = &lids[6];
    assert!((mid["side"].as_f64().unwrap() - 95.25).abs() < 1e-9);
    assert!((mid["across"].as_f64().unwrap() - 43.3).abs() < 0.05);
}

/// The sawing pattern: as many tiles as whole ones reach the chosen
/// field, two rows on a 4 in blank, the grain where the thin necks do best.
#[test]
fn the_pattern_is_the_lids_tiles_with_the_grain_best_for_the_necks() {
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("lid_sizes.okpart")).unwrap())
            .unwrap();
    let n = numbers();
    let p = &n["pattern"];
    let r = doc
        .regenerate_studio(TabId(p["tab"].as_u64().unwrap() as u32), None)
        .unwrap();
    assert_eq!(r.bodies.len() as u64, p["tiles"].as_u64().unwrap());
    assert!(
        p["per_sheet"].as_u64().unwrap() * p["sheets"].as_u64().unwrap() >= r.bodies.len() as u64
    );
    let o: Vec<(f64, f64)> = p["outline"]
        .as_array()
        .unwrap()
        .iter()
        .map(|q| (q[0].as_f64().unwrap(), q[1].as_f64().unwrap()))
        .collect();
    // Shoelace: the outline is the tool's tile, and every whole tile on the lid is that tile
    // (the lid's is faceted a little more coarsely: a quarter of a percent under).
    let area = 0.5
        * (0..o.len())
            .map(|i| {
                let (a, b) = (o[i], o[(i + 1) % o.len()]);
                a.0 * b.1 - b.0 * a.1
            })
            .sum::<f64>();
    let want = p["area"].as_f64().unwrap();
    assert!((area - want).abs() < 1e-6 * want);
    let thick = n["thickness"].as_f64().unwrap();
    for b in &r.bodies {
        assert!((b.solid.volume() / thick - want).abs() < 5e-3 * want);
    }
    // The tile as it lies across the grain.
    let ys: Vec<f64> = o.iter().map(|q| q.1).collect();
    let lies =
        ys.iter().cloned().fold(f64::MIN, f64::max) - ys.iter().cloned().fold(f64::MAX, f64::min);
    assert!((lies - p["wide"].as_f64().unwrap()).abs() < 1e-9);
    // Two rows across a 4 in blank and eighteen along its 24 in, with
    // wood to saw in all round every tile.
    let board = [
        p["board"][0].as_f64().unwrap(),
        p["board"][1].as_f64().unwrap(),
    ];
    assert!((board[0] - 101.6).abs() < 1e-9 && (board[1] - 609.6).abs() < 1e-9);
    let (rows, along) = (
        p["rows"].as_f64().unwrap(),
        p["along_board"].as_f64().unwrap(),
    );
    assert_eq!(p["a_board"].as_u64().unwrap(), 36);
    let between = p["between"].as_f64().unwrap();
    assert!((rows * lies + (rows + 1.0) * between - board[0]).abs() < 1e-9 && between > 5.0);
    let (pitch, apart) = (p["pitch"].as_f64().unwrap(), p["apart"].as_f64().unwrap());
    assert!((pitch * along - board[1]).abs() < 1e-9 && apart > 4.0);
    assert!((pitch - apart - p["long"].as_f64().unwrap()).abs() < 1e-9);
    let strip = board[0] / rows;
    // The necks: two under 3.5 mm (2.58, at the 6.9 mm edge), and no way of laying the grain
    // leaves every thin neck better than 45 degrees to it, since the
    // thin ones point four ways. The pattern lies the best of them.
    let necks = p["necks"].as_array().unwrap();
    let thin = necks
        .iter()
        .filter(|n| n["width"].as_f64().unwrap() < 3.5)
        .count();
    assert_eq!(thin, 2);
    let here = p["effective"].as_f64().unwrap();
    let ways: Vec<f64> = p["ways"]
        .as_array()
        .unwrap()
        .iter()
        .map(|w| w["effective"].as_f64().unwrap())
        .collect();
    let (best, worst) = (
        ways.iter().cloned().fold(f64::MIN, f64::max),
        ways.iter().cloned().fold(f64::MAX, f64::min),
    );
    println!("tile {lies:.2} across a {strip:.2} half of the board, {area:.1} mm2; thinnest neck as the grain leaves it {here:.2}, best {best:.2}, worst {worst:.2}");
    assert!(
        best < 2.58 * (45f64).to_radians().sin()
            && worst < 0.2
            && (here - best).abs() < 1e-9
            && here > 1.5
    );
}

/// The grey lid: every whole tile has one of three shades, and of the
/// gaps between tiles only the two written down have the same shade
/// on both sides (a map can need four colours; three were asked for).
#[test]
fn the_grey_lid_has_three_shades_and_two_gaps_alike() {
    let n = numbers();
    let g = &n["grey"];
    let shade: Vec<u64> = g["shade"]
        .as_array()
        .unwrap()
        .iter()
        .map(|s| s.as_u64().unwrap())
        .collect();
    assert_eq!(shade.len() as u64, g["tiles"].as_u64().unwrap());
    assert_eq!(shade.len() as u64, n["pattern"]["tiles"].as_u64().unwrap());
    for k in 0..3 {
        assert!(shade.iter().filter(|&&s| s == k).count() >= 6, "shade {k}");
    }
    let mut alike = 0;
    for (i, facing) in g["facing"].as_array().unwrap().iter().enumerate() {
        for j in facing.as_array().unwrap() {
            let j = j.as_u64().unwrap() as usize;
            if i < j && shade[i] == shade[j] {
                alike += 1;
            }
        }
    }
    assert_eq!(alike, g["alike"].as_array().unwrap().len());
    assert_eq!(alike, 2);
}

/// The batch plan, from the numbers alone (its tiles are flat
/// outlines from `spectre_layout`, never solids): every tile reaches a lid, a tile is sawn once
/// and split where it crosses from one array into another, and the arrays' counts add up to the parts.
#[test]
fn the_plan_saws_a_tile_once_and_splits_it_on_the_arrays_seams() {
    let n = numbers();
    let p = &n["plan"];
    let reach = p["reach"].as_array().unwrap();
    assert_eq!(reach.len() as u64, p["tiles"].as_u64().unwrap());
    // Twenty-four lids as four arrays of six, three lids across and two
    // down: five numbered boxes to sell and one over in each (the
    // owner, 2026-12-05).
    assert_eq!(p["lids"].as_u64().unwrap(), 24);
    let array = [
        p["array"][0].as_u64().unwrap(),
        p["array"][1].as_u64().unwrap(),
    ];
    assert_eq!(array, [3, 2]);
    assert_eq!(p["per_array"].as_object().unwrap().len(), 4);
    let mut made = 0;
    let mut by = [0u64; 5];
    for t in reach {
        let lids = t["lids"].as_array().unwrap();
        let arrays = t["arrays"].as_array().unwrap();
        assert!(!lids.is_empty() && !arrays.is_empty() && arrays.len() <= 4);
        for l in lids {
            let a = [
                l[0].as_u64().unwrap() / array[0],
                l[1].as_u64().unwrap() / array[1],
            ];
            assert!(arrays
                .iter()
                .any(|q| q[0].as_u64().unwrap() == a[0] && q[1].as_u64().unwrap() == a[1]));
        }
        made += arrays.len() as u64;
        by[if arrays.len() > 1 {
            arrays.len()
        } else if lids.len() > 1 {
            1
        } else {
            0
        }] += 1;
    }
    // A tile crossing a seam between arrays is sawn once and split
    // before the glue-ups: as many to saw as there are tiles, and the
    // parts placed are one for each array a tile reaches.
    assert_eq!(p["made"].as_u64().unwrap(), reach.len() as u64);
    assert_eq!(made, p["placed"].as_u64().unwrap());
    let split = p["split"].as_array().unwrap();
    assert_eq!(split.len() as u64, by[2] + by[3] + by[4]);
    let whole = n["pattern"]["area"].as_f64().unwrap();
    for (k, s) in split.iter().enumerate() {
        assert_eq!(s["name"].as_str().unwrap(), format!("S{}", k + 1));
        let t = &reach[s["tile"].as_u64().unwrap() as usize];
        let parts = s["parts"].as_array().unwrap();
        assert_eq!(parts.len(), t["arrays"].as_array().unwrap().len());
        // The parts are the whole tile and no more, each with wood in a
        // lid of its array; a tile where four arrays meet that reaches
        // the lids of three leaves its fourth quarter as offcut.
        let sum: f64 = parts.iter().map(|q| q["area"].as_f64().unwrap()).sum();
        let offcut = s["offcut"].as_f64().unwrap();
        assert!(
            (sum + offcut - whole).abs() < 5e-3 * whole,
            "{sum} of {whole}"
        );
        assert!(offcut < 5e-3 * whole || parts.len() == 3);
        assert!(parts.iter().all(
            |q| q["area"].as_f64().unwrap() > 1.0 && !q["lids"].as_array().unwrap().is_empty()
        ));
        assert_eq!(
            s["shade"].as_u64().unwrap(),
            p["shade"][s["tile"].as_u64().unwrap() as usize]
                .as_u64()
                .unwrap()
        );
    }
    // Each lid sits within an eighth of an inch of its place on the
    // grid, moved to cut fewer tiles down to slivers: fewer than the
    // grid would, and the margin never under a quarter of an inch.
    let nudge = p["nudge"].as_f64().unwrap();
    assert!((nudge - 3.175).abs() < 1e-9);
    let at = p["at"].as_array().unwrap();
    assert_eq!(at.len() as u64, p["lids"].as_u64().unwrap());
    assert!(at
        .iter()
        .all(|q| q[2].as_f64().unwrap().abs() <= nudge + 1e-9
            && q[3].as_f64().unwrap().abs() <= nudge + 1e-9));
    assert!(p["margin"].as_f64().unwrap() - 2.0 * nudge > 6.35 - 1e-9);
    let (was, is) = (
        p["tiny_before"].as_u64().unwrap(),
        p["tiny_after"].as_u64().unwrap(),
    );
    println!(
        "partials under {} mm2: {was} on the grid, {is} as moved",
        p["tiny"]
    );
    assert!(is * 3 < was * 2);
    let per: u64 = p["per_array"]
        .as_object()
        .unwrap()
        .values()
        .map(|v| v.as_u64().unwrap())
        .sum();
    assert_eq!(per, made);
    for (k, want) in by.iter().enumerate() {
        assert_eq!(*want, p["by_reach"][k.to_string()].as_u64().unwrap());
    }
    println!("{} tiles, {made} sawn, {by:?}", reach.len());
    // The three greys over the whole plan: a shade a tile, used about
    // equally, and under a tenth of the gaps the same shade both sides.
    let shade: Vec<u64> = p["shade"]
        .as_array()
        .unwrap()
        .iter()
        .map(|s| s.as_u64().unwrap())
        .collect();
    assert_eq!(shade.len(), reach.len());
    for k in 0..3 {
        let n = shade.iter().filter(|&&s| s == k).count();
        assert!(
            n * 4 > shade.len() && n * 5 < shade.len() * 2,
            "shade {k}: {n}"
        );
    }
    let (mut gaps, mut alike) = (0, 0);
    for (i, facing) in p["facing"].as_array().unwrap().iter().enumerate() {
        for j in facing.as_array().unwrap() {
            let j = j.as_u64().unwrap() as usize;
            if i < j {
                gaps += 1;
                alike += (shade[i] == shade[j]) as u64;
            }
        }
    }
    println!("{alike} of {gaps} gaps alike");
    assert_eq!(alike, p["alike"].as_u64().unwrap());
    assert!(alike * 10 < gaps);
    assert!(p["alike_mm"].as_f64().unwrap() < 0.07 * p["gaps_mm"].as_f64().unwrap());
    // Fewer than lids made singly, though not by as much as when the
    // lids were larger against the same margin.
    assert!(made > reach.len() as u64 && made < p["singly"].as_u64().unwrap() * 9 / 10);
}

/// The print to hold (`sample.py`): the STL is the lid on its base with
/// three tiles taken out and one of them beside it, flat on the plate,
/// the tiles the wood's thickness, the loose one the pattern's tile in
/// area, and all of it small enough to print.
#[test]
fn the_sample_is_the_lid_and_a_loose_tile_flat_on_the_plate() {
    let s: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("lid_sample.json")).unwrap())
            .unwrap();
    let n = numbers();
    let f = |v: &Value| v.as_f64().unwrap();
    let stl = std::fs::read(dir().join("lid_sample.stl")).unwrap();
    let count = u32::from_le_bytes(stl[80..84].try_into().unwrap()) as usize;
    assert_eq!(stl.len(), 84 + 50 * count);
    let (mut lo, mut hi) = ([f64::MAX; 3], [f64::MIN; 3]);
    let mut on_plate = 0;
    for t in 0..count {
        let mut low = 0;
        for v in 0..3 {
            for (i, (a, b)) in lo.iter_mut().zip(hi.iter_mut()).enumerate() {
                let at = 84 + 50 * t + 12 + 12 * v + 4 * i;
                let c = f32::from_le_bytes(stl[at..at + 4].try_into().unwrap()) as f64;
                *a = a.min(c);
                *b = b.max(c);
                if i == 2 && (c + f(&s["base"]) + f(&s["sink"])).abs() < 1e-4 {
                    low += 1;
                }
            }
        }
        on_plate += usize::from(low == 3);
    }
    let size: Vec<f64> = (0..3).map(|i| hi[i] - lo[i]).collect();
    let tile = &s["tile"];
    println!(
        "sample {:.2} x {:.2} x {:.2}, {count} triangles, {on_plate} on the plate; tile {:.1} mm2",
        size[0],
        size[1],
        size[2],
        f(&tile["area"])
    );
    assert!(
        (size[0] - f(&s["plate"][0])).abs() < 1e-3 && (size[1] - f(&s["plate"][1])).abs() < 1e-3
    );
    // The pads stand the wood's thickness on the base, and the loose
    // tile the same off the plate; three tiles are out, each at least
    // six tenths of a tile, nearest the lower right corner first.
    assert!((f(&s["pad"]) - f(&n["thickness"])).abs() < 1e-9);
    assert!((size[2] - f(&s["height"])).abs() < 1e-4);
    // On the field stand two more tiles, glued on top as if set down
    // there: the print is the floor, the field and one of those high.
    let loose = f(&n["loose"]);
    assert!((f(&s["height"]) - f(&s["pad"]) - f(&s["base"]) - f(&s["sink"]) - loose).abs() < 1e-9);
    assert!((f(&tile["thickness"]) - loose).abs() < 1e-9);
    assert_eq!(s["perched"].as_array().unwrap().len(), 2);
    assert!((f(&s["frame"]) - f(&s["pad"]) - f(&s["base"])).abs() < 1e-9);
    let out = s["removed"].as_array().unwrap();
    assert_eq!(out.len(), 3);
    assert!(out.iter().all(|t| f(&t["share"]) >= 0.6));
    assert!(out
        .windows(2)
        .all(|w| f(&w[0]["from_corner"]) <= f(&w[1]["from_corner"])));
    assert!(s["triangles"].as_u64().unwrap() as usize == count);
    assert!(size[0] < 250.0 && size[1] < 250.0 && on_plate > 2);
    // Its area is the sawing pattern's tile: the same tile at the same edge and gap.
    let want = f(&n["pattern"]["area"]);
    assert!((f(&tile["area"]) - want).abs() < 5e-3 * want);
    assert!((f(&s["side"]) - 72.025).abs() < 1e-9 && (f(&s["edge"]) - 6.9).abs() < 1e-9);
    assert!((f(&s["side"]) - f(&n["field"])).abs() < 1e-9 && (f(&s["lid"]) - 82.55).abs() < 1e-9);
    // The plan's margin is the 1/2 in the owner set (docs/TO-VERIFY.md).
    assert!((f(&n["plan"]["margin"]) - 12.7).abs() < 1e-9);
}

/// The lid as it stands (the owner, 2026-12-05): 3 1/4 in over a frame
/// of 1/4 in sticks, two the lid's length and two butted between them,
/// whose window is then routed out to leave sides of 3/16 in and round
/// corners; the field in that 2 7/8 in window with 0.5 mm all round it
/// and between its tiles, its corners rounded to match, 3/16 in thick.
#[test]
fn the_lid_is_a_field_in_a_butt_joined_frame() {
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("lid_sizes.okpart")).unwrap())
            .unwrap();
    let n = numbers();
    let f = |v: &Value| v.as_f64().unwrap();
    let (lid, bezel, gap, thick) = (
        f(&n["lid"]),
        f(&n["bezel"]),
        f(&n["gap"]),
        f(&n["thickness"]),
    );
    let (stick, corner, window, side) = (
        f(&n["stick"]),
        f(&n["corner"]),
        f(&n["window"]),
        f(&n["field"]),
    );
    assert!((lid - 82.55).abs() < 1e-9 && (bezel - 4.7625).abs() < 1e-9);
    assert!((stick - 6.35).abs() < 1e-9 && (corner - 2.38125).abs() < 1e-9);
    assert!((gap - 0.5).abs() < 1e-9 && (thick - 3.96875).abs() < 1e-9);
    // Every tile is 5/32 in, three veneers sanded down; the field is
    // glued to a 1/8 in floor let 3/32 in into the 1/4 in frame, so
    // it comes flush with the frame's top.
    let (floor, inset, loose) = (f(&n["floor"]), f(&n["inset"]), f(&n["loose"]));
    assert!((floor - 3.175).abs() < 1e-9 && (loose - thick).abs() < 1e-9);
    assert!((thick - (stick - inset)).abs() < 1e-9 && inset <= floor + 1e-9);
    assert!((window - 73.025).abs() < 1e-9 && (side - 72.025).abs() < 1e-9);
    // The tile is the printed lid's 9 mm one, smaller as the window is than 3.75 in.
    assert!((f(&n["edge"]) - 9.0 * 73.025 / 95.25).abs() < 1e-9);
    // The 1/4 in sticks have the wood the round corners are left from.
    assert!(corner * (2f64.sqrt() - 1.0) < (stick - bezel) * 2f64.sqrt());
    let fr = &n["pattern"]["framed"];
    let r = doc
        .regenerate_studio(TabId(fr["tab"].as_u64().unwrap() as u32), None)
        .unwrap();
    let pieces = fr["pieces"].as_u64().unwrap() as usize;
    assert_eq!(r.bodies.len(), pieces + 5);
    let (mut field, mut frame) = (0.0, 0.0);
    let (mut lo, mut hi) = ([f64::MAX; 2], [f64::MIN; 2]);
    for b in &r.bodies {
        b.solid.validate().unwrap();
        let (a, z) = b.solid.bounds().unwrap();
        if z.z.abs() < 1e-9 {
            // The floor, under the field.
            assert!((z.z - a.z - floor).abs() < 1e-9 && !b.name.starts_with("Piece "));
        } else if !b.name.starts_with("Piece ") {
            // The frame is 1/4 in tall and flush with the field's top.
            let tall = stick;
            assert!((z.z - a.z - tall).abs() < 1e-9 && (z.z - thick).abs() < 1e-9);
            assert!((a.z + inset).abs() < 1e-9);
            frame += b.solid.volume() / tall;
            lo = [lo[0].min(a.x), lo[1].min(a.y)];
            hi = [hi[0].max(z.x), hi[1].max(z.y)];
        } else {
            assert!((z.z - a.z - thick).abs() < 1e-9);
            field += b.solid.volume() / thick;
            // No tile nearer the frame than the gap.
            assert!(
                a.x > -1e-6 && a.y > -1e-6 && z.x < side + 1e-6 && z.y < side + 1e-6,
                "{} {a:?} {z:?}",
                b.name
            );
        }
    }
    assert!((field - f(&fr["wood"])).abs() < 1e-6 * field);
    // The field is the rounded square less the gaps between its tiles.
    let r_field = corner - gap;
    let square = side * side - (4.0 - std::f64::consts::PI) * r_field * r_field;
    assert!(field < 0.95 * square && field > 0.85 * square);
    // The four sticks cover the lid's square less its round-cornered
    // window, so they neither overlap nor leave a corner open: two of
    // 3 1/4 in and two of 2 3/4, as they were before the routing.
    assert!((hi[0] - lo[0] - lid).abs() < 1e-9 && (hi[1] - lo[1] - lid).abs() < 1e-9);
    assert!((lo[0] + gap + bezel).abs() < 1e-9 && (lo[1] + gap + bezel).abs() < 1e-9);
    // Its four upright corners are chamfered 3/64 in.
    let chamfer = f(&n["chamfer"]);
    assert!((chamfer - 1.190625).abs() < 1e-9 && f(&n["ease"]) < chamfer);
    let ring = lid * lid - window * window + (4.0 - std::f64::consts::PI) * corner * corner
        - 2.0 * chamfer * chamfer;
    assert!((frame - ring).abs() < 1e-3 * ring, "{frame} of {ring}");
    let long: Vec<f64> = fr["sticks"]
        .as_array()
        .unwrap()
        .iter()
        .map(|k| f(&k["long"]))
        .collect();
    assert!((long[0] - lid).abs() < 1e-9 && (long[1] - lid).abs() < 1e-9);
    assert!((long[2] - (lid - 2.0 * stick)).abs() < 1e-9 && (long[3] - long[2]).abs() < 1e-9);
    println!("field {field:.0} mm2 of wood in {pieces} pieces, frame {frame:.0} mm2");
}

/// The movie (`movie.py`) stages `mesh.py`'s states on a box whose floor
/// and sides are planks of one width, one floor plank a wood spring.
#[test]
fn the_movie_stages_the_studied_solve_on_a_planked_box() {
    let read = |name: &str| -> Value {
        serde_json::from_str(&std::fs::read_to_string(dir().join(name)).unwrap()).unwrap()
    };
    let (m, scene, s) = (
        read("mesh.json"),
        read("mesh_scene.json"),
        read("solve.json"),
    );
    let f = |v: &Value| v.as_f64().unwrap();
    // The movie's states are the study's: the same posts, ending meshed.
    for k in 0..2 {
        assert!((f(&scene["at_a"][k]) - f(&m["on_lid"]["a"][k])).abs() < 1e-3);
        assert!((f(&scene["at_b"][k]) - f(&m["on_lid"]["b"][k])).abs() < 1e-3);
    }
    let states = scene["states"].as_array().unwrap();
    assert_eq!(states.len(), scene["notes"].as_array().unwrap().len());
    let last = &states[states.len() - 1];
    assert!(f(&last[0]) == 0.0 && f(&last[1]) == 0.0 && f(&last[2]) == 0.0);
    let most = states.iter().map(|q| f(&q[2])).fold(0.0, f64::max);
    assert!((most - f(&m["push"])).abs() < 1e-9);
    // The floor's planks are one width; the sides' are about two thirds
    // of it, four to a side, the middle two the drawer's front.
    let plank = f(&s["plank"]);
    assert!((f(&s["band"][1]) - f(&s["band"][0]) - plank).abs() < 1e-9);
    assert_eq!(s["rows"], 4);
    let side = f(&s["side_plank"]);
    assert!((side / plank - 2.0 / 3.0).abs() < 0.05);
    assert!((f(&s["box_tall"]) - 4.0 * side).abs() < 1e-9);
    assert_eq!(s["drawer_rows"], serde_json::json!([1, 2]));
    // The spring plank: most of it free, pressed less than the subfloor
    // is thick, and bare enough to put a finger on.
    let free = f(&s["free"]);
    assert!(free > 40.0 && free < f(&s["plank_long"]));
    assert!(f(&s["press"]) < 25.4 / 16.0 && f(&s["bare_of_free"]) > 0.5);
    assert_eq!(s["out"].as_array().unwrap().len(), 3);
    assert!((f(&s["seconds"]) - f(&s["frames"]) / f(&s["fps"])).abs() < 1e-9);
}

/// The owner's mechanism (`mech.py`): the second tile's axle rests out,
/// where the two turn freely and can be turned right; the plank then
/// carries it home into mesh, and back out to reset.
#[test]
fn the_plank_carries_the_axle_home_only_from_turned_right() {
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("mech.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    let far = f(&m["far"]);
    // Out there everything the stops allow that is free is one region,
    // each tile turns its whole sweep, and turned-right is in it.
    assert_eq!(m["regions"], 1);
    assert!(f(&m["region"]) > 0.4 && (f(&m["region"]) - f(&m["free_far"])).abs() < 1e-12);
    assert!(f(&m["swing"][0]) == f(&m["sweep"]) && f(&m["swing"][1]) == f(&m["sweep"]));
    // The way home: from turned right and out to meshed, a step at a
    // time, the tiles let wiggle a few degrees and no more.
    let home = m["home"].as_array().unwrap();
    let (first, last) = (&home[0], &home[home.len() - 1]);
    assert!(f(&first[0]) == 0.0 && f(&first[1]) == 0.0 && f(&first[2]) == far);
    assert!(f(&last[0]) == 0.0 && f(&last[1]) == 0.0 && f(&last[2]) == 0.0);
    for w in home.windows(2) {
        let moved: f64 = (0..3).map(|k| (f(&w[1][k]) - f(&w[0][k])).abs()).sum();
        assert!(moved <= 1.0 + 1e-9);
    }
    let most = home
        .iter()
        .map(|q| f(&q[0]).abs().max(f(&q[1]).abs()))
        .fold(0.0, f64::max);
    assert!((most - f(&m["wiggle"])).abs() < 1e-9 && most <= 4.0);
    // Why the discs: at home a great many pairs of angles are free
    // without being meshed, so the axle must not go home from them.
    assert!(f(&m["free_near"]) > 0.3);
    // The plank's slide, stepped up to the axle's travel by a crank
    // whose arms are as the two travels.
    assert!((f(&m["plank_slide"]) * f(&m["ratio"]) - far).abs() < 1e-9);
    assert!((f(&m["arms"][1]) / f(&m["arms"][0]) - f(&m["ratio"])).abs() < 1e-9);
    assert!(f(&m["crank_swing"]) < 30.0);
    assert!(f(&m["disc"]) > f(&m["offset"]) + far);
}

/// The T slot in a tab under the plank (`tslot.py`): the axle stands
/// in the foot of a T whose stem crosses the floor's slot, so it is
/// held; the plank, pressed at its butted end and slid the stem's
/// length under its neighbour, brings the T's bar over the slot.
#[test]
fn the_t_slot_under_the_plank_holds_the_axle_until_the_plank_slides() {
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("tslot.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    // The stem crosses the slot near enough square to hold the axle,
    // and is long enough that the axle is clear of the bar at rest.
    assert!((f(&m["stem_angle"]) - 90.0).abs() < 15.0);
    assert!(f(&m["stem"]) > f(&m["post_d"]) && f(&m["slot"]) > f(&m["post_d"]));
    // The bar covers the push the mesh needs and no more than the
    // floor's slot allows.
    assert!(f(&m["bar"]) > f(&m["push"]) && f(&m["push"]) < f(&m["travel"]));
    // Pressed on bare floor at the butted end; the gap the slide
    // opens at the other end lies under glued tiles.
    assert_eq!(m["pressed_on_bare"], true);
    assert_eq!(m["gap_covered"], true);
    assert!((f(&m["plank"][1]) - f(&m["plank"][0]) - f(&m["plank_long"])).abs() < 1e-9);
    // The tab is wider than the plank, which is what keeps the plank
    // in the floor.
    assert!(f(&m["tab"][1]) > f(&m["wide"]) + 6.0);
    assert!(f(&m["solved_at"]) < f(&m["frames"]));
    // A 3/16 in axle, its slot still under the tile.
    assert!((f(&m["axle"]) - 25.4 * 3.0 / 16.0).abs() < 1e-9);
    assert!(f(&m["slot_reach"]) < f(&m["tile_cover"]));
    // The D discs and the rail: the discs clear each other, the
    // round catches the rail even with the axle pushed right out,
    // and of the studied solve's states the top could slide only in
    // the last few, the tiles within a few degrees of meshed.
    assert!(2.0 * f(&m["disc"]) < f(&m["axles_apart"]));
    assert!(f(&m["bite_pushed"]) > 1.0 && f(&m["flat"]) > f(&m["axle"]) / 2.0 + 2.0);
    assert!(f(&m["slack_deg"]) < 3.0 && f(&m["home_slack"]) < 1.0);
    let could = m["could_slide"].as_array().unwrap();
    assert!(f(&could[0]) > f(&m["meshed_from"]) - 8.0);
    assert_eq!(f(&could[1]) + 1.0, f(&m["states"]));
    assert_eq!(f(&could[1]) - f(&could[0]) + 1.0, f(&could[2]));
}

/// The second axle through a plank that slides with it (`ride.py`):
/// the planks run along the line through the posts, nothing in the
/// floor that is seen is slotted, and the plank is pressed on bare
/// floor where it butts its neighbour.
#[test]
fn the_second_tile_rides_a_plank_so_no_slot_shows() {
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("ride.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    assert_eq!(m["floor_slots"], 0);
    assert_eq!(m["pressed_on_bare"], true);
    // Not the 45 degrees of the other studies: the posts' line.
    assert!((f(&m["plank_angle"]) - 56.0).abs() < 1.0);
    // The plank ends short of the first axle and holds the second
    // with wood all round it.
    assert!(-f(&m["plank"][0]) < f(&m["axles_apart"]) - f(&m["axle"]) / 2.0 - 1.0);
    assert!(f(&m["wide"]) - f(&m["axle"]) > 6.0);
    // The seam behind the plank is mostly under the tiles, not all.
    let seam = m["seam_covered"].as_array().unwrap();
    assert!(f(&seam[0]) > 0.8 && f(&seam[1]) > 0.88 && f(&seam[1]) < 1.0);
    // The end dips clear of its neighbour, into a pocket that leaves
    // subfloor between it and the axle's slot.
    assert!(f(&m["dip"]) > f(&m["layer"]) && f(&m["between"]) > 4.0);
    assert!(f(&m["push"]) < f(&m["travel"]));
    let could = m["could_slide"].as_array().unwrap();
    assert!(f(&could[0]) > f(&m["meshed_from"]) - 8.0);
    assert_eq!(f(&could[1]) + 1.0, f(&m["states"]));
}

/// The proposal's numbers (`propose.py`): which jobs suit a magnet
/// and which a spring, the plank as a leaf, the drawer's groove.
#[test]
fn the_proposal_puts_magnets_on_short_holds_and_springs_on_long_pushes() {
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("proposal.json")).unwrap())
            .unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    // A magnet's pull dies with distance: more than ten times weaker
    // 3 mm on than at half a millimetre, whichever it pulls on.
    for size in m["pull"].as_object().unwrap().values() {
        for kind in ["steel", "magnet"] {
            let row = size[kind].as_array().unwrap();
            assert!(row.windows(2).all(|w| f(&w[1]) < f(&w[0])));
            assert!(f(&row[3]) < f(&row[0]) / 3.9);
        }
        assert!(f(&size["steel"][3]) < f(&size["steel"][0]) / 9.0);
    }
    // The tiles: the magnet holds as hard at home as the spring and
    // lets go as they part, where the spring pulls harder.
    let (mag, spr) = (&m["tiles_magnet"], &m["tiles_spring"]);
    assert!(f(&mag[0]) > 0.5 && f(&mag[1]) < f(&mag[0]) / 4.0);
    assert!(f(&spr[1]) > f(&spr[0]) && f(&spr[1]) > 5.0 * f(&mag[1]));
    // The plank: long enough to bend safely, and a press of a few
    // hundred grams.
    assert!(f(&m["leaf"]) > f(&m["leaf_shortest"]) && f(&m["leaf_stress"]) < f(&m["safe"]));
    assert!(f(&m["leaf_press"]) > 1.0 && f(&m["leaf_press"]) < 5.0);
    assert!(f(&m["dip"]) > f(&m["layer"]));
    // The drawer: the groove's legs hold the tongue through the
    // top's slide and the drawer's travel; the spring still pushes
    // at the end of its pop, where a magnet pair has all but gone.
    assert!(f(&m["groove"][0]) > f(&m["tongue"][0]) + f(&m["slide"]));
    assert!(f(&m["groove"][1]) > f(&m["tongue"][1]) + f(&m["pull_out"]));
    assert!(f(&m["pop_spring"][1]) > f(&m["pop_magnet"][1]));
    assert!(f(&m["pop_magnet"][0]) > 4.0 * f(&m["pop_spring"][0]));
    assert!(f(&m["pop_rub"]) < 0.5);
}

/// The top on the diagonal (`deck.py`): the rail passes nearly
/// square between the discs, four buttons hold the lid down all
/// round its middle, the top goes no further than the plank's foot
/// has backed off, and the drawer is pushed through with no spring.
#[test]
fn the_top_slides_on_the_diagonal_under_four_buttons() {
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("deck.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    assert!((f(&m["square"]) - 90.0).abs() < 15.0 && f(&m["away"]) > 0.9);
    assert!(f(&m["bite_pushed"]) > 1.0 && f(&m["flat"]) > f(&m["axle"]) / 2.0 + 2.0);
    let could = m["could_slide"].as_array().unwrap();
    assert!(f(&could[0]) > f(&m["meshed_from"]) - 8.0);
    assert_eq!(f(&could[1]) + 1.0, f(&m["states"]));
    // The top's travel is inside what the plank's slide leaves it.
    assert!(f(&m["top"]) < f(&m["bolt"]) && f(&m["room"]) > f(&m["top"]) + 0.5);
    assert_eq!(f(&m["notch"]), f(&m["top"]));
    // Four buttons, well apart, with the lid's middle well inside.
    let buttons = m["buttons"].as_array().unwrap();
    assert_eq!(buttons.len(), 4);
    assert!(f(&m["stance"]) > 15.0 && f(&m["held"]) > 10.0);
    assert!(f(&m["button"][1]) > f(&m["button"][0]) + 3.0);
    // Two of them share a slot down the rail, which keeps a strip
    // each side; three plugs and the keeper are the stops.
    assert_eq!(m["on_rail"], 2);
    assert!(f(&m["strip"]) > 2.0 && f(&m["rail"]) > f(&m["button"][1]) + 4.0);
    assert_eq!(m["plugs"], 4);
    assert_eq!(m["drawer_through"], true);
    assert_eq!(m["spring"], false);
}

/// The stack reset (`stack.py`): six layers in the owner's order, no
/// buttons, and three dovetail rails, one under the sub floor between
/// two on the sub sub floor, which are also the rail the discs slide
/// along. The box's walls are the stops.
#[test]
fn the_stack_slides_on_three_dovetail_rails_and_has_no_buttons() {
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("stack.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    let layers = m["layers"].as_array().unwrap();
    let names: Vec<&str> = layers.iter().map(|l| l[0].as_str().unwrap()).collect();
    assert_eq!(
        names,
        [
            "rotating pieces",
            "fixed pieces",
            "plank layer",
            "sub floor",
            "mechanism layer",
            "sub sub floor"
        ]
    );
    let high: f64 = layers.iter().map(|l| f(&l[1])).sum();
    assert!((high - f(&m["height"])).abs() < 1e-9 && high < 18.0);
    assert_eq!(m["buttons"], 0);
    let d = &m["dovetail"];
    assert_eq!(d["under_sub_floor"], 1);
    assert_eq!(d["on_sub_sub_floor"], 2);
    assert_eq!(d["is_the_rail"], true);
    // The lip is the layer's thickness leaning at the slope; the
    // three rails and their play fill the rail's width.
    let lip = f(&layers[4][1]) * f(&d["slope"]).to_radians().tan();
    assert!((f(&d["lip"]) - lip).abs() < 1e-9 && lip > 1.0);
    assert!((f(&d["wide"]) - 2.0 * lip - f(&d["neck"])).abs() < 1e-9);
    let across = f(&d["wide"]) + 2.0 * (f(&d["play"]) + f(&d["glued"]));
    assert!((across - f(&m["rail"])).abs() < 1e-9);
    assert!(f(&d["neck"]) > 4.0 && f(&d["glued"]) > 3.5);
    // Each length of the hanging rail stays under a lip both sides,
    // at home and with the top slid.
    assert!(f(&d["grip_home"]) > 15.0 && f(&d["grip_slid"]) > 15.0);
    // The locks are as they were, and the walls leave the top its travel.
    assert!(f(&m["bite_pushed"]) > 1.0 && f(&m["flat"]) > f(&m["axle"]) / 2.0 + 1.5);
    assert!(f(&m["top"]) < f(&m["bolt"]) && f(&m["room"]) > f(&m["top"]) + 0.5);
    assert!(f(&m["wall_gap"]) * 2f64.sqrt() > f(&m["top"]));
    assert_eq!(m["stops"], "the box's walls");
    // The drawer is narrower than the box by a fixed wall each side,
    // has one back and no false one, and a front to pull.
    let w = &m["drawer"];
    assert!((f(&w["box_inside"]) - f(&w["width"]) - 2.0 * f(&w["inner_walls"]) - 0.6).abs() < 1e-9);
    assert_eq!(w["backs"], 1);
    assert_eq!(w["false_backs"], 0);
    assert_eq!(w["box_back"], "closed");
    // The notch is in a 3/32 in side wall. The top's slide, taken
    // across the drawer, carries the rail clear of it into a pocket
    // that leaves the fixed wall some thickness.
    assert_eq!(w["notch_in"], "a side wall");
    assert!((f(&w["side"]) - 25.4 * 3.0 / 32.0).abs() < 1e-9);
    let across = f(&m["top"]) / 2f64.sqrt();
    let leaves = across - f(&w["blade"][0]) / 2.0 - f(&w["side"]) / 2.0;
    assert!((f(&w["leaves"]) - leaves).abs() < 1e-9 && leaves > 0.7);
    assert!(f(&w["pocket_leaves"]) > 2.0);
    // With the drawer right out the wall is still beside the rail,
    // so the top cannot slide back.
    assert_eq!(w["holds_top_open"], true);
    assert!(f(&w["beside"]) > 1.0);
    // The tab stops the back short of the cavity's length, and a
    // piece has room to spare, for a bag.
    assert!(f(&w["travel"]) < f(&w["cavity"]) && f(&w["travel"]) > 30.0);
    let piece = f(&w["piece"][0]).max(f(&w["piece"][1]));
    assert!(f(&w["travel"]) > piece + 8.0);
    assert!(f(&w["inside"][0]) > 2.0 * piece && f(&w["inside"][1]) > 2.0 * piece);
}

/// The stack as solids (`build.py`'s last tab, from `stack.py`'s
/// plan): every body is closed and the volume the script reported,
/// the simple ones are the volume their outlines give, and each lies
/// in its layer of the owner's six.
#[test]
fn the_stack_is_solid_layer_by_layer() {
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("lid_sizes.okpart")).unwrap())
            .unwrap();
    let n = numbers();
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("stack.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    let st = &n["pattern"]["stack"];
    let r = doc
        .regenerate_studio(TabId(st["tab"].as_u64().unwrap() as u32), None)
        .unwrap();
    let want = st["bodies"].as_array().unwrap();
    assert_eq!(r.bodies.len(), want.len());
    let layers = m["layers"].as_array().unwrap();
    let (t, l, mech, subsub) = (
        f(&layers[0][1]),
        f(&layers[2][1]),
        f(&layers[4][1]),
        f(&layers[5][1]),
    );
    // From the sub sub floor's underside to the rotating pieces' tops
    // is the six layers and no more.
    let (bottom, top, z_mech) = (f(&st["bottom"]), f(&st["top"]), f(&st["z_mech"]));
    let (rim, under) = (f(&st["rim"]), f(&st["under"]));
    // The drawer has room for a piece in a bag: twice a piece each
    // way and three pieces deep.
    let inside = st["drawer_inside"].as_array().unwrap();
    let piece = &m["drawer"]["piece"];
    let longest = f(&piece[0]).max(f(&piece[1]));
    assert!(f(&inside[0]) > 2.0 * longest && f(&inside[1]) > 2.0 * longest);
    assert!(f(&inside[2]) > 3.0 * t);
    assert!((top - bottom - f(&m["height"])).abs() < 1e-9);
    assert!((z_mech + 2.0 * l + mech).abs() < 1e-9 && (bottom - z_mech + subsub).abs() < 1e-9);
    let mut count = std::collections::BTreeMap::new();
    for (b, w) in r.bodies.iter().zip(want) {
        b.solid.validate().unwrap();
        let name = w["name"].as_str().unwrap();
        let volume = b.solid.volume();
        assert!((volume - f(&w["volume"])).abs() < 1e-6 * volume, "{name}");
        if !w["expect"].is_null() {
            assert!((volume - f(&w["expect"])).abs() < 1e-4 * volume, "{name}");
        }
        let (a, z) = b.solid.bounds().unwrap();
        let within = |lo: f64, hi: f64| a.z > lo - 1e-6 && z.z < hi + 1e-6;
        let kind = name.trim_end_matches(|c: char| c.is_ascii_digit() || c == ' ');
        let kind = kind.trim_end_matches(" A").trim_end_matches(" B");
        *count.entry(kind.to_string()).or_insert(0) += 1;
        match kind {
            "Rotating piece" => assert!(within(t, 2.0 * t), "{name}"),
            "Fixed piece" => assert!(within(0.0, t), "{name}"),
            "Plank" | "Loose plank" => assert!(within(-l, 0.0), "{name}"),
            "Sub floor" | "Plank tab" => assert!(within(-2.0 * l, -l), "{name}"),
            "Standing rail" | "Hanging rail" | "Stop rail" | "Keeper" | "Plank foot" | "D disc" => {
                assert!(within(z_mech, -2.0 * l), "{name}")
            }
            "Sub sub floor" => assert!(within(bottom, z_mech), "{name}"),
            // Through the sub sub floor, down to the drawer's wall.
            "Drawer rail" => {
                assert!(
                    (a.z - (bottom - f(&m["plan"]["drop"]))).abs() < 1e-6,
                    "{name}"
                );
                assert!((z.z + 2.0 * l).abs() < 1e-6, "{name}");
            }
            // From the sub floor's underside up into its piece.
            "Axle" => assert!(
                (a.z + 2.0 * l).abs() < 1e-6 && z.z < 2.0 * t - 0.5,
                "{name}"
            ),
            // In a pocket through the plank layer and the sub floor.
            "Magnet" => assert!(within(-2.0 * l, 0.0), "{name}"),
            // The box stops at the rim the frame sits on; its inner
            // walls and its tab at the sub sub floor's underside.
            "Box tab" | "Box inner wall, lower" | "Box inner wall, upper" => {
                assert!((z.z - bottom).abs() < 1e-6 && a.z > under - 1e-6, "{name}")
            }
            k if k.starts_with("Box") => assert!(within(under, rim), "{name}"),
            // The drawer's front is the box's whole face; the rest
            // of it runs under the sub sub floor.
            "Drawer front" => {
                assert!(
                    (a.z - under).abs() < 1e-6 && (z.z - rim).abs() < 1e-6,
                    "{name}"
                )
            }
            k if k.starts_with("Drawer") => assert!(within(under, bottom), "{name}"),
            // The frame's four sticks, as in the framed lid.
            _ => assert!((z.z - t).abs() < 1e-6 && (a.z - rim).abs() < 1e-6, "{name}"),
        }
    }
    assert_eq!(count["Rotating piece"], 2);
    assert_eq!(count["Axle"], 2);
    assert_eq!(count["D disc"], 2);
    assert_eq!(
        count["Fixed piece"],
        m["plan"]["field"].as_array().unwrap().len()
    );
    // Three dovetail rails: the one under the sub floor in two
    // lengths, and each of the two standing ones cut in two by the
    // discs' bites.
    assert_eq!(count["Hanging rail"], 2);
    assert_eq!(count["Standing rail"], 4);
    assert_eq!(count["Sub floor"], 1);
    assert_eq!(count["Sub sub floor"], 1);
    assert_eq!(count["Magnet"], 2);
    assert_eq!(count["Box tab"], 1);
    assert_eq!(count["Drawer front"], 1);
}

/// The mule's fit coupons (`mule.py`, stage A of MULE.md): seven
/// parts apart on one plate, every one flat on the bed, the dovetail
/// at the model's play and two looser.
#[test]
fn the_mules_fit_coupons_lie_flat_on_one_plate() {
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("mule_a.okpart")).unwrap())
            .unwrap();
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("mule_a.json")).unwrap()).unwrap();
    let st: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("stack.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    let r = doc.regenerate_studio(TabId(1), None).unwrap();
    let want = m["bodies"].as_array().unwrap();
    assert_eq!(r.bodies.len(), 7);
    assert_eq!(want.len(), 7);
    let mut total = 0.0;
    for (b, w) in r.bodies.iter().zip(want) {
        b.solid.validate().unwrap();
        let (a, _) = b.solid.bounds().unwrap();
        // Print orientation: on the bed.
        assert!(a.z.abs() < 1e-9, "{}", w["name"]);
        assert!((b.solid.volume() - f(&w["volume"])).abs() < 1e-6 * b.solid.volume());
        total += b.solid.volume();
    }
    assert!((total - f(&m["volume"])).abs() < 1e-6 * total);
    // No two parts' boxes overlap in plan.
    for (i, a) in want.iter().enumerate() {
        for b in &want[i + 1..] {
            let apart = (0..2).any(|k| {
                f(&a["bounds"][1][k]) < f(&b["bounds"][0][k]) - 1.0
                    || f(&b["bounds"][1][k]) < f(&a["bounds"][0][k]) - 1.0
            });
            assert!(apart, "{} and {}", a["name"], b["name"]);
        }
    }
    assert!(f(&m["size"][0]) < f(&m["bed"]) && f(&m["size"][1]) < f(&m["bed"]));
    // The dovetail is the stack's, and its first play the model's.
    let d = &st["dovetail"];
    assert!((f(&m["plays"][0]) - f(&d["play"])).abs() < 1e-9);
    assert!(
        (f(&m["lip"]) - f(&d["lip"])).abs() < 1e-9 && (f(&m["wide"]) - f(&d["wide"])).abs() < 1e-9
    );
    // The three sliders are one part but for the letter cut into each.
    let s: Vec<f64> = (1..4).map(|i| f(&want[i]["volume"])).collect();
    assert!(s.iter().all(|v| (v - s[0]).abs() < 0.005 * s[0]));
    // Every fit has a label printed in it, and no two share one: a
    // letter for each play and each notch, a figure for each hole
    // and each slot, with a stroke two nozzle widths or more.
    let labels = m["labels"].as_object().unwrap();
    let fits = m["plays"].as_array().unwrap().len()
        + m["holes"].as_array().unwrap().len()
        + m["slots"].as_array().unwrap().len()
        + m["grow"].as_array().unwrap().len();
    assert_eq!(labels.len(), fits);
    for (k, play) in ["A", "C", "E"].iter().zip(m["plays"].as_array().unwrap()) {
        assert_eq!(&labels[*k]["play"], play);
    }
    assert!(!labels.contains_key("B") && !labels.contains_key("6"));
    assert!(f(&m["figure"][2]) > 0.8 && f(&m["engrave"]) < f(&m["plate"]) / 2.0);
    // The holes straddle the pin and the notch is the drawer's wall.
    let holes = m["holes"].as_array().unwrap();
    assert!(f(&holes[0]) > f(&m["pin"]) && f(&holes[0]) < f(&m["pin"]) + 0.1);
    assert!((f(&m["wall"]) - 25.4 * 3.0 / 32.0).abs() < 1e-9);
}

/// The second plate of dovetails, after the owner found the first
/// three "quite loose": tighter, and each play's lift is what a 20
/// degree lean makes of it.
#[test]
fn the_mules_second_dovetails_are_tighter_than_the_first() {
    let read = |n: &str| -> Value {
        serde_json::from_str(&std::fs::read_to_string(dir().join(n)).unwrap()).unwrap()
    };
    let (a, m) = (read("mule_a.json"), read("mule_a2.json"));
    let f = |v: &Value| v.as_f64().unwrap();
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("mule_a2.okpart")).unwrap())
            .unwrap();
    let r = doc.regenerate_studio(TabId(1), None).unwrap();
    let want = m["bodies"].as_array().unwrap();
    // Three sliders, their base, and the rail block again: printed
    // rail up and turned over into the notch, so mirrored.
    assert_eq!(r.bodies.len(), 5);
    assert_eq!(m["rail_turned_over"], true);
    for (b, w) in r.bodies.iter().zip(want) {
        b.solid.validate().unwrap();
        let (lo, _) = b.solid.bounds().unwrap();
        assert!(lo.z.abs() < 1e-9);
        assert!((b.solid.volume() - f(&w["volume"])).abs() < 1e-6 * b.solid.volume());
    }
    let plays: Vec<f64> = m["plays"].as_array().unwrap().iter().map(f).collect();
    assert!(plays.iter().all(|p| *p < f(&a["plays"][0])) && plays[0].abs() < 1e-12);
    let tan = f(&m["lean"]).to_radians().tan();
    for (p, lift) in plays.iter().zip(m["lift"].as_array().unwrap()) {
        assert!((p / tan - f(lift)).abs() < 1e-9);
    }
    // The first plate's tightest could rise four tenths of a millimetre.
    assert!(f(&a["lift"][0]) > 0.4 && f(&m["lift"][2]) < 0.3);
    let (la, lm) = (
        a["labels"].as_object().unwrap(),
        m["labels"].as_object().unwrap(),
    );
    assert_eq!(lm.len(), 3);
    assert!(lm.keys().all(|k| !la.contains_key(k)));
}

/// The mule's stage B (`mule_b.py`): the lock's core from the stack's
/// own plan, at the fits stage A found on this printer.
#[test]
fn the_mules_lock_core_takes_its_fits_from_stage_a() {
    let read = |n: &str| -> Value {
        serde_json::from_str(&std::fs::read_to_string(dir().join(n)).unwrap()).unwrap()
    };
    let (a, a2, b) = (
        read("mule_a.json"),
        read("mule_a2.json"),
        read("mule_b.json"),
    );
    let f = |v: &Value| v.as_f64().unwrap();
    let mut doc =
        Document::from_json(&std::fs::read_to_string(dir().join("mule_b.okpart")).unwrap())
            .unwrap();
    let r = doc.regenerate_studio(TabId(1), None).unwrap();
    let want = b["bodies"].as_array().unwrap();
    assert_eq!(r.bodies.len(), 6);
    for (body, w) in r.bodies.iter().zip(want) {
        body.solid.validate().unwrap();
        let (lo, _) = body.solid.bounds().unwrap();
        assert!(lo.z.abs() < 1e-9, "{}", w["name"]);
        assert!((body.solid.volume() - f(&w["volume"])).abs() < 1e-6 * body.solid.volume());
    }
    assert!(f(&b["size"][0]) < f(&b["bed"]) && f(&b["size"][1]) < f(&b["bed"]));
    // The dovetail is plate A2's P, the slot narrower than any gauge
    // slot, the pin hole gauge hole 3.
    assert!((f(&b["play"]) - f(&a2["plays"][1])).abs() < 1e-12);
    assert!(f(&b["slot"]) < f(&a["slots"][0]) && f(&b["slot"]) > f(&b["pin_d"]));
    assert!((f(&b["hole"]) - f(&a["holes"][2])).abs() < 1e-12);
    // The hanging rail is the model's, wider by the play it gives up.
    let grow = 2.0 * (f(&b["model_play"]) - f(&b["play"]));
    for k in 0..2 {
        assert!((f(&b["hanging_wide"][k]) - f(&b["dovetail_wide"]) - grow).abs() < 1e-9);
        assert!((f(&b["hanging_neck"][k]) - f(&b["dovetail_neck"]) - grow).abs() < 1e-9);
    }
    // A disc and a tile: the plan's outline less the pin hole.
    let hole = std::f64::consts::PI * (f(&b["hole"]) / 2.0).powi(2);
    for (k, name) in [(2usize, "discs"), (4, "tiles")] {
        let t = if name == "discs" {
            f(&b["disc_thick"])
        } else {
            f(&b["tile_thick"])
        };
        for j in 0..2 {
            let v = (f(&b["areas"][name][j]) - hole) * t;
            assert!(
                (f(&want[k + j]["volume"]) - v).abs() < 0.01 * v,
                "{name} {j}"
            );
        }
    }
    // Each pin runs from the tile's top through the sub floor and the
    // gap under it to the disc's underside.
    let pin = f(&b["tile_thick"]) + f(&b["layer"]) + f(&b["mech"]) - f(&b["play_z"]);
    assert!((f(&b["pin"]) - pin).abs() < 1e-9 && f(&b["pin"]) < 9.0);
}

/// Two locks (`bolt.py`): the tiles mesh freely in two short slots
/// with a spring between them, the plank is a bolt of its own, and
/// the top slides only with both.
#[test]
fn the_top_slides_only_with_the_tiles_meshed_and_the_plank_slid() {
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("bolt.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    // Half the push each, in slots short enough to hide under the
    // top tiles with more than a millimetre and a half to spare.
    assert!(2.0 * f(&m["half"]) > f(&m["push"]) && f(&m["half"]) < f(&m["push"]));
    let cover = f(&m["tile_cover"][0]).min(f(&m["tile_cover"][1]));
    assert!(f(&m["slot_reach"]) < cover - 1.5);
    assert!((f(&m["axle"]) - 25.4 * 3.0 / 16.0).abs() < 1e-9);
    // Steel axles drawn home by a magnet in the floor at each slot's
    // home end; the two magnets do not meet between the axles.
    assert_eq!(m["spring"], false);
    assert!(f(&m["between_magnets"]) > 4.0 && f(&m["web"]) > 0.3);
    // The tab is at the far end of a long leaf.
    assert!(f(&m["leaf"]) > 40.0 && f(&m["leaf"]) < f(&m["plank_long"]) - 10.0);
    // The discs: both move now, and the round still catches the
    // rail with an axle at the end of its slot.
    assert!(f(&m["bite_pushed"]) > 1.0 && 2.0 * f(&m["disc"]) < f(&m["axles_apart"]));
    let could = m["could_slide"].as_array().unwrap();
    assert!(f(&could[0]) > f(&m["meshed_from"]) - 8.0);
    assert_eq!(f(&could[1]) + 1.0, f(&m["states"]));
    // The plank: at 45 degrees again, pressed on bare floor, its tab
    // wider than it, its foot clear of the keeper once slid.
    assert_eq!(f(&m["plank_angle"]), 45.0);
    assert_eq!(m["pressed_on_bare"], true);
    assert_eq!(m["gap_covered"], true);
    assert!(f(&m["tab_wide"]) > f(&m["wide"]) + 6.0);
    assert!(f(&m["rise"]) > f(&m["catch"]) + 0.6 && f(&m["catch"]) > 2.0);
    // The story shows each lock open by itself, and then both.
    assert!(f(&m["tiles_alone"]) > 0.0 && f(&m["plank_alone"]) > 0.0 && f(&m["both"]) > 0.0);
}

/// The two tiles on top as the lock (`mesh.py`): on posts as far apart
/// as two neighbours' would be, the tiles turn through one large
/// region at rest; the meshed pose is cut off from it, and the way in
/// is by pushing the posts apart, within the slots' travel.
#[test]
fn the_two_tiles_mesh_only_once_pushed_apart() {
    let m: Value =
        serde_json::from_str(&std::fs::read_to_string(dir().join("mesh.json")).unwrap()).unwrap();
    let f = |v: &Value| v.as_f64().unwrap();
    // The posts stand where two neighbours' would: the second tile's
    // post is the first's, turned and moved as the tile is.
    let (t, post) = (
        f(&m["turn"]).to_radians(),
        [f(&m["post"][0]), f(&m["post"][1])],
    );
    let b = [
        post[0] * t.cos() - post[1] * t.sin() + f(&m["offset"][0]),
        post[0] * t.sin() + post[1] * t.cos() + f(&m["offset"][1]),
    ];
    let apart = ((b[0] - post[0]).powi(2) + (b[1] - post[1]).powi(2)).sqrt();
    assert!((apart - f(&m["apart"])).abs() < 1e-9 && apart < 2.0 * f(&m["reach"]));
    // A post has wood round it, and the tiles on the lid are as far
    // apart as that too.
    assert!(f(&m["wood"]) > 1.5 * f(&m["post_d"]));
    let lid = &m["on_lid"];
    let on = ((f(&lid["b"][0]) - f(&lid["a"][0])).powi(2)
        + (f(&lid["b"][1]) - f(&lid["a"][1])).powi(2))
    .sqrt();
    assert!((on - apart).abs() < 1e-9);
    // The upper left post is fixed: it is the nearer the lid's upper
    // left corner (y up). The other slides, and its slot is within a
    // tile's reach of the bare floor that is pressed to free it.
    assert!(lid["slides"] == "b" && f(&lid["a"][0]) < f(&lid["b"][0]));
    assert!(f(&lid["a"][1]) > f(&lid["b"][1]));
    assert!(f(&lid["to_floor"]) < f(&m["reach"]));
    assert!(lid["hinge"] == "right" || lid["hinge"] == "below");
    // At rest: one region holds nearly all the free pairs of angles,
    // each tile swings at least 240 degrees in it with the other
    // parked, and the meshed pose is a few cells on its own.
    let cells = (360.0 / f(&m["step"])).powi(2);
    assert!(f(&m["region"]) > 0.25 && f(&m["region"]) > 0.95 * f(&m["free"]));
    assert!(f(&m["home"]) / cells < 1e-3);
    assert!(f(&m["swing"][0]) >= 240.0 && f(&m["swing"][1]) >= 240.0);
    assert!(f(&m["swing"][0]) <= f(&m["sweep"]) && f(&m["swing"][1]) <= f(&m["sweep"]));
    // Both stops leave meshed and nearly meshed between them.
    for k in 0..2 {
        let (lo, hi) = (f(&m["stops"][k][0]), f(&m["stops"][k][1]));
        assert!((hi - lo - f(&m["sweep"])).abs() < 1e-9);
        for a in [0.0, f(&m["almost"][k])] {
            let mid = (lo + hi) / 2.0;
            assert!(((a - mid + 180.0).rem_euclid(360.0) - 180.0).abs() < 135.0);
        }
    }
    // The way in: from nearly meshed at rest to meshed at rest, a step
    // at a time, pushed apart 3 mm or so on the way and never past the
    // slots' travel.
    let into = m["into"].as_array().unwrap();
    let (first, last) = (&into[0], &into[into.len() - 1]);
    assert!(f(&first[0]) == f(&m["almost"][0]) && f(&first[1]) == f(&m["almost"][1]));
    assert!(f(&first[2]) == 0.0 && f(&last[0]) == 0.0 && f(&last[1]) == 0.0 && f(&last[2]) == 0.0);
    let most = into.iter().map(|q| f(&q[2])).fold(0.0, f64::max);
    let push = f(&m["push"]);
    assert!((most - push).abs() < 1e-9 && push > 2.0 && push < f(&m["travel"]));
    for w in into.windows(2) {
        let turn = |k: usize| ((f(&w[1][k]) - f(&w[0][k]) + 180.0).rem_euclid(360.0) - 180.0).abs();
        let moved =
            (turn(0) > 0.0) as u8 + (turn(1) > 0.0) as u8 + (f(&w[1][2]) != f(&w[0][2])) as u8;
        assert_eq!(moved, 1);
        assert!(turn(0) <= 1.0 && turn(1) <= 1.0 && (f(&w[1][2]) - f(&w[0][2])).abs() <= 0.125);
    }
    println!(
        "posts {apart:.2} apart, push {push}, {} steps in",
        into.len()
    );
}

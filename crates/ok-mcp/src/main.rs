//! `ok-mcp`: a Model Context Protocol server (JSON-RPC over stdio) that
//! lets a language model drive offkilter documents.
//!
//! Two backends:
//!
//! - `--server http://localhost:8080` edits documents on a running
//!   `ok-server`, so every op shows up live in the browser and the model
//!   and a person can work on one document together. `--cookie` passes a
//!   session cookie (`ok_session=...`) or `--login name:password` signs in.
//! - `--file part.okpart` works on a local document file with the kernel
//!   embedded; no server needed.
//!
//! Tools: `offkilter_reference` (the op catalogue), `list_documents`,
//! `create_document`, `open_document`, `report`, `apply`, `screenshot`,
//! `import`, `export`, `document_url`. See docs/MCP.md.

// The list of tools is one `json!` of every tool's schema, and it is long.
#![recursion_limit = "256"]

use ok_math::{Vec2, Vec3};
use serde_json::{json, Value};
use std::io::{BufRead, Write};

const REFERENCE: &str = include_str!("../../../docs/OPS.md");
const PROTOCOL: &str = "2024-11-05";

/// Turns every `{x, y}` in a JSON tree into `[x, y]`, the form the
/// tools give points in.
/// A flat-shaded mesh of triangles, a corner per triangle corner.
fn tri_mesh(tris: &[[Vec3; 3]]) -> ok_mesh::TriMesh {
    let mut m = ok_mesh::TriMesh::new();
    for t in tris {
        let n = (t[1] - t[0])
            .cross(t[2] - t[0])
            .normalized()
            .unwrap_or(Vec3::new(0.0, 0.0, 1.0));
        for p in t {
            let i = m.positions.len() as u32 / 3;
            m.positions.extend([p.x as f32, p.y as f32, p.z as f32]);
            m.normals.extend([n.x as f32, n.y as f32, n.z as f32]);
            m.indices.push(i);
        }
    }
    m
}

/// A convex prism from `bottom` at `z0` to `top` at `z1` (the same corners
/// in the same order, counter-clockwise from above), outward faces.
fn frustum(bottom: &[Vec2], top: &[Vec2], z0: f64, z1: f64) -> ok_mesh::TriMesh {
    let n = bottom.len();
    let b = |i: usize| Vec3::new(bottom[i % n].x, bottom[i % n].y, z0);
    let t = |i: usize| Vec3::new(top[i % n].x, top[i % n].y, z1);
    let mut tris = Vec::new();
    for i in 1..n - 1 {
        tris.push([b(0), b(i + 1), b(i)]);
        tris.push([t(0), t(i), t(i + 1)]);
    }
    for i in 0..n {
        tris.push([b(i), b(i + 1), t(i + 1)]);
        tris.push([b(i), t(i + 1), t(i)]);
    }
    tri_mesh(&tris)
}

fn block(lo: Vec2, hi: Vec2, z0: f64, z1: f64) -> ok_mesh::TriMesh {
    let r = [lo, Vec2::new(hi.x, lo.y), hi, Vec2::new(lo.x, hi.y)];
    frustum(&r, &r, z0, z1)
}

/// A convex counter-clockwise polygon pulled in by `d` on every side.
fn inset(poly: &[Vec2], d: f64) -> Vec<Vec2> {
    let n = poly.len();
    let mut out = Vec::with_capacity(n);
    for i in 0..n {
        let (p0, p1, p2) = (poly[(i + n - 1) % n], poly[i], poly[(i + 1) % n]);
        let n1 = (p1 - p0).perp().normalized().unwrap_or(Vec2::ZERO);
        let n2 = (p2 - p1).perp().normalized().unwrap_or(Vec2::ZERO);
        // The corner moves along the bisector so both sides move by d.
        let bis = n1 + n2;
        let k = bis.dot(n1);
        if k.abs() < 1e-9 {
            return Vec::new();
        }
        out.push(p1 + bis * (d / k));
    }
    // A side that vanished turns the polygon inside out.
    if ok_sketch::signed_area(&out) <= 0.0 {
        return Vec::new();
    }
    out
}

fn points_as_pairs(v: &mut Value) {
    match v {
        Value::Object(m) => {
            if m.len() == 2
                && m.get("x").is_some_and(Value::is_number)
                && m.get("y").is_some_and(Value::is_number)
            {
                *v = json!([m["x"], m["y"]]);
            } else {
                m.values_mut().for_each(points_as_pairs);
            }
        }
        Value::Array(a) => a.iter_mut().for_each(points_as_pairs),
        _ => {}
    }
}

/// A sheet view name as the export tool takes it: lowercased, except
/// the body names after "of" in a view of chosen bodies, which the
/// sheet matches without regard to case and captions as given.
fn sheet_view_name(s: &str) -> String {
    let s = s.trim();
    let lower = s.to_ascii_lowercase();
    match lower.find(" of ") {
        Some(i) => format!("{} of {}", lower[..i].trim(), s[i + 4..].trim()),
        None => lower,
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let backend = match Backend::from_args(&args) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("ok-mcp: {e}");
            eprintln!("usage: ok-mcp --server URL [--cookie ok_session=TOKEN | --login NAME:PASSWORD] [--doc ID]");
            eprintln!("       ok-mcp --file PATH.okpart");
            std::process::exit(2);
        }
    };
    let mut server = Server::new(backend);
    let stdin = std::io::stdin();
    let mut out = std::io::stdout();
    for line in stdin.lock().lines() {
        let Ok(line) = line else { break };
        if line.trim().is_empty() {
            continue;
        }
        if let Some(response) = server.handle_line(&line) {
            let _ = writeln!(out, "{response}");
            let _ = out.flush();
        }
    }
}

// ---------------------------------------------------------------------------
// Backends

enum Backend {
    Server {
        agent: ureq::Agent,
        base: String,
        cookie: Option<String>,
    },
    Local {
        path: std::path::PathBuf,
        doc: ok_model::Document,
    },
}

impl Backend {
    fn from_args(args: &[String]) -> Result<(Backend, Option<String>), String> {
        let mut server = None;
        let mut file = None;
        let mut cookie = None;
        let mut login = None;
        let mut doc = None;
        let mut i = 0;
        while i < args.len() {
            let next = |i: usize| -> Result<String, String> {
                args.get(i + 1)
                    .cloned()
                    .ok_or_else(|| format!("{} needs a value", args[i]))
            };
            match args[i].as_str() {
                "--server" => server = Some(next(i)?),
                "--file" => file = Some(next(i)?),
                "--cookie" => cookie = Some(next(i)?),
                "--login" => login = Some(next(i)?),
                "--doc" => doc = Some(next(i)?),
                other => return Err(format!("unknown argument {other}")),
            }
            i += 2;
        }
        match (server, file) {
            (Some(base), None) => {
                let agent: ureq::Agent = ureq::Agent::config_builder()
                    .http_status_as_error(false)
                    .build()
                    .into();
                let base = base.trim_end_matches('/').to_string();
                let mut backend = Backend::Server {
                    agent,
                    base,
                    cookie,
                };
                if let Some(login) = login {
                    let (name, password) =
                        login.split_once(':').ok_or("--login takes NAME:PASSWORD")?;
                    backend.sign_in(name, password)?;
                }
                Ok((backend, doc))
            }
            (None, Some(path)) => {
                let path = std::path::PathBuf::from(path);
                let doc = if path.exists() {
                    let text = std::fs::read_to_string(&path).map_err(|e| e.to_string())?;
                    ok_model::Document::from_json(&text).map_err(|e| e.to_string())?
                } else {
                    let name = path
                        .file_stem()
                        .and_then(|s| s.to_str())
                        .unwrap_or("document")
                        .to_string();
                    ok_model::Document::new(name)
                };
                Ok((Backend::Local { path, doc }, None))
            }
            (None, None) => Err("give --server URL or --file PATH".into()),
            (Some(_), Some(_)) => Err("give either --server or --file, not both".into()),
        }
    }

    fn request(
        &self,
        method: &str,
        path: &str,
        body: Option<Value>,
    ) -> Result<(u16, String), String> {
        let Backend::Server {
            agent,
            base,
            cookie,
        } = self
        else {
            return Err("not connected to a server".into());
        };
        let url = format!("{base}/api{path}");
        let mut response = match (method, body) {
            ("GET", _) => {
                let mut req = agent.get(&url);
                if let Some(c) = cookie {
                    req = req.header("cookie", c);
                }
                req.call()
            }
            ("POST", body) => {
                let mut req = agent.post(&url).header("content-type", "application/json");
                if let Some(c) = cookie {
                    req = req.header("cookie", c);
                }
                req.send(body.unwrap_or(json!({})).to_string().as_bytes())
            }
            _ => return Err(format!("unsupported method {method}")),
        }
        .map_err(|e| format!("{method} {url}: {e}"))?;
        let status = response.status().as_u16();
        let text = response
            .body_mut()
            .read_to_string()
            .map_err(|e| e.to_string())?;
        Ok((status, text))
    }

    fn request_bytes(&self, path: &str) -> Result<(u16, Vec<u8>), String> {
        let Backend::Server {
            agent,
            base,
            cookie,
        } = self
        else {
            return Err("not connected to a server".into());
        };
        let url = format!("{base}/api{path}");
        let mut req = agent.get(&url);
        if let Some(c) = cookie {
            req = req.header("cookie", c);
        }
        let mut response = req.call().map_err(|e| format!("GET {url}: {e}"))?;
        let status = response.status().as_u16();
        let bytes = response
            .body_mut()
            .read_to_vec()
            .map_err(|e| e.to_string())?;
        Ok((status, bytes))
    }

    fn sign_in(&mut self, name: &str, password: &str) -> Result<(), String> {
        let Backend::Server {
            agent,
            base,
            cookie,
        } = self
        else {
            return Ok(());
        };
        let url = format!("{base}/api/login");
        let body = json!({ "name": name, "password": password }).to_string();
        let response = agent
            .post(&url)
            .header("content-type", "application/json")
            .send(body.as_bytes())
            .map_err(|e| format!("login: {e}"))?;
        if response.status().as_u16() >= 300 {
            return Err(format!("login failed with status {}", response.status()));
        }
        let set = response
            .headers()
            .get("set-cookie")
            .and_then(|v| v.to_str().ok())
            .ok_or("login gave no session cookie")?;
        let session = set.split(';').next().unwrap_or("").trim().to_string();
        *cookie = Some(session);
        Ok(())
    }

    fn expect_ok(status: u16, text: String) -> Result<String, String> {
        if (200..300).contains(&status) {
            Ok(text)
        } else {
            Err(format!("server said {status}: {text}"))
        }
    }

    fn save_local(&self) -> Result<(), String> {
        if let Backend::Local { path, doc } = self {
            std::fs::write(path, doc.to_json()).map_err(|e| e.to_string())?;
        }
        Ok(())
    }

    // ---- operations shared by the tools

    fn list(&self) -> Result<Value, String> {
        match self {
            Backend::Server { .. } => {
                let (s, t) = self.request("GET", "/docs", None)?;
                serde_json::from_str(&Self::expect_ok(s, t)?).map_err(|e| e.to_string())
            }
            Backend::Local { path, doc } => Ok(json!([{
                "id": path.display().to_string(),
                "name": doc.name,
                "tabs": tabs_of(doc),
            }])),
        }
    }

    fn create(&mut self, name: &str) -> Result<(String, Value), String> {
        match self {
            Backend::Server { .. } => {
                let json = ok_model::Document::new(name).to_json();
                let (s, t) =
                    self.request("POST", "/docs", Some(json!({ "name": name, "json": json })))?;
                let meta: Value =
                    serde_json::from_str(&Self::expect_ok(s, t)?).map_err(|e| e.to_string())?;
                let id = meta["id"].as_str().unwrap_or("").to_string();
                Ok((id, meta))
            }
            Backend::Local { path, doc } => {
                *doc = ok_model::Document::new(name);
                let file = path.with_file_name(format!("{}.okpart", safe_name(name)));
                *path = file.clone();
                self.save_local()?;
                Ok((
                    file.display().to_string(),
                    json!({ "path": file.display().to_string() }),
                ))
            }
        }
    }

    fn document(&self, id: &str) -> Result<ok_model::Document, String> {
        match self {
            Backend::Server { .. } => {
                let (s, t) = self.request("GET", &format!("/docs/{id}"), None)?;
                ok_model::Document::from_json(&Self::expect_ok(s, t)?).map_err(|e| e.to_string())
            }
            Backend::Local { doc, .. } => Ok(doc.clone()),
        }
    }

    /// The tab's report, built by the kernel from the current document
    /// (the server's own `/report` gives the same to other scripts).
    fn report(&self, id: &str, tab: Option<u32>) -> Result<ok_model::TabReport, String> {
        let mut doc = self.document(id)?;
        let tab = pick_tab(&doc, tab)?;
        doc.describe(tab)
    }

    fn apply(&mut self, id: &str, ops: Vec<Value>) -> Result<Value, String> {
        match self {
            Backend::Server { .. } => {
                let (s, t) = self.request(
                    "POST",
                    &format!("/docs/{id}/ops"),
                    Some(json!({ "ops": ops })),
                )?;
                serde_json::from_str(&Self::expect_ok(s, t)?).map_err(|e| e.to_string())
            }
            Backend::Local { doc, .. } => {
                let mut results = Vec::new();
                let mut error = None;
                for (i, op) in ops.into_iter().enumerate() {
                    match doc.apply_json_with_base(&op.to_string(), None) {
                        Ok(r) => results.push(serde_json::to_value(r).unwrap_or_default()),
                        Err(e) => {
                            error = Some(format!("op {i} failed: {e}"));
                            break;
                        }
                    }
                }
                self.save_local()?;
                let mut out = json!({ "results": results });
                if let Some(e) = error {
                    out["error"] = Value::String(e);
                }
                Ok(out)
            }
        }
    }

    #[allow(clippy::too_many_arguments)]
    fn export(
        &self,
        id: &str,
        tab: Option<u32>,
        format: &str,
        view: ok_render::View,
        hidden: bool,
        body: Option<&str>,
        sheet: &ok_sheet::Options,
    ) -> Result<Vec<u8>, String> {
        match self {
            Backend::Server { .. } => {
                let mut query: Vec<String> = tab.map(|t| format!("tab={t}")).into_iter().collect();
                if format == "dxf" {
                    query.push(format!("view={}", view_name(view)));
                    query.push(format!("hidden={hidden}"));
                }
                if format == "pdf" {
                    query.push(format!("views={}", urlencode(&sheet.views.join(","))));
                    query.push(format!("sheet={}", sheet.sheet.name()));
                    query.push(format!("parts={}", sheet.parts));
                    if !sheet.note.is_empty() {
                        query.push(format!("note={}", urlencode(&sheet.note)));
                    }
                }
                if let Some(b) = body {
                    query.push(format!("body={}", urlencode(b)));
                }
                let query = if query.is_empty() {
                    String::new()
                } else {
                    format!("?{}", query.join("&"))
                };
                let (s, bytes) =
                    self.request_bytes(&format!("/docs/{id}/export/{format}{query}"))?;
                if (200..300).contains(&s) {
                    Ok(bytes)
                } else {
                    Err(format!(
                        "server said {s}: {}",
                        String::from_utf8_lossy(&bytes)
                    ))
                }
            }
            Backend::Local { doc, .. } => {
                let mut doc = doc.clone();
                let tab = pick_tab(&doc, tab)?;
                if format == "dxf" {
                    return ok_render::view_dxf(&mut doc, tab, view, hidden)
                        .map(String::into_bytes);
                }
                if format == "pdf" {
                    return ok_sheet::drawing_pdf(&mut doc, tab, sheet);
                }
                let kind = doc.tab(tab).map(|t| t.kind_name()).ok_or("no such tab")?;
                let mut bodies = if kind == "assembly" {
                    doc.regenerate_assembly(tab)
                        .map_err(|e| e.to_string())?
                        .bodies
                } else {
                    doc.regenerate_studio(tab, None)
                        .map_err(|e| e.to_string())?
                        .bodies
                };
                if let Some(want) = body {
                    let index: Option<usize> = want.parse().ok();
                    bodies = bodies
                        .into_iter()
                        .enumerate()
                        .filter(|(i, b)| b.name == want || index == Some(*i))
                        .map(|(_, b)| b)
                        .collect();
                    if bodies.is_empty() {
                        return Err(format!("no body {want:?} in the tab"));
                    }
                }
                match format {
                    "stl" => {
                        let meshes: Vec<ok_mesh::TriMesh> =
                            bodies.iter().map(|b| b.mesh.clone()).collect();
                        Ok(ok_mesh::to_stl(
                            &meshes,
                            &format!("offkilter tab {}", tab.0),
                        ))
                    }
                    "step" => {
                        let solids: Vec<(&str, &ok_brep::Solid)> =
                            bodies.iter().map(|b| (b.name.as_str(), &b.solid)).collect();
                        Ok(ok_step::write_step(&solids, &doc.name).into_bytes())
                    }
                    other => Err(format!("unknown format {other}; use stl, step, dxf or pdf")),
                }
            }
        }
    }

    /// A PNG of the tab, rendered by the server or by the embedded kernel.
    fn screenshot(
        &self,
        id: &str,
        tab: Option<u32>,
        options: &ok_render::Options,
    ) -> Result<Vec<u8>, String> {
        match self {
            Backend::Server { .. } => {
                let mut query = vec![
                    format!("width={}", options.width),
                    format!("height={}", options.height),
                    format!("edges={}", options.edges),
                ];
                if let Some(t) = tab {
                    query.push(format!("tab={t}"));
                }
                query.push(format!("view={}", view_name(options.view)));
                if let Some(s) = &options.section {
                    query.push(format!("section={}", section_name(s)));
                }
                if let Some(f) = &options.fit {
                    query.push(format!("fit={}", ok_render::fit_name(f)));
                }
                let (s, bytes) =
                    self.request_bytes(&format!("/docs/{id}/screenshot?{}", query.join("&")))?;
                if (200..300).contains(&s) {
                    Ok(bytes)
                } else {
                    Err(format!(
                        "server said {s}: {}",
                        String::from_utf8_lossy(&bytes)
                    ))
                }
            }
            Backend::Local { doc, .. } => {
                let mut doc = doc.clone();
                let tab = pick_tab(&doc, tab)?;
                ok_render::screenshot(&mut doc, tab, options)
            }
        }
    }

    fn url(&self, id: &str) -> Option<String> {
        match self {
            Backend::Server { base, .. } => Some(format!("{base}/?doc={id}")),
            Backend::Local { .. } => None,
        }
    }
}

type Neighbours = std::collections::HashMap<(u32, u32, u32), [u32; ok_model::NEAR]>;

/// Adds `near` to every face reference in an op that lacks it, from the
/// report's references (matched by feature, local and piece number).
fn attach_neighbours(value: &mut Value, neighbours: &Neighbours) {
    match value {
        Value::Object(map) => {
            let is_ref = map.get("feature").is_some_and(|f| f.is_u64())
                && map.get("local").is_some_and(|l| l.is_u64())
                && map
                    .keys()
                    .all(|k| matches!(k.as_str(), "feature" | "local" | "part" | "near"));
            if is_ref && !map.contains_key("near") {
                let feature = map["feature"].as_u64().unwrap() as u32;
                let local = map["local"].as_u64().unwrap() as u32;
                let part = map.get("part").and_then(|p| p.as_u64()).unwrap_or(0) as u32;
                if let Some(near) = neighbours.get(&(feature, local, part)) {
                    if !ok_model::no_near(near) {
                        map.insert("near".into(), json!(near));
                    }
                }
                return;
            }
            for v in map.values_mut() {
                attach_neighbours(v, neighbours);
            }
        }
        Value::Array(items) => {
            for v in items {
                attach_neighbours(v, neighbours);
            }
        }
        _ => {}
    }
}

/// Percent-encodes a query value (names with spaces, say).
fn urlencode(s: &str) -> String {
    let mut out = String::new();
    for b in s.bytes() {
        match b {
            b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'-' | b'_' | b'.' | b'~' => {
                out.push(b as char)
            }
            _ => out.push_str(&format!("%{b:02X}")),
        }
    }
    out
}

fn view_name(view: ok_render::View) -> String {
    match view {
        ok_render::View::Top => "top".into(),
        ok_render::View::Front => "front".into(),
        ok_render::View::Right => "right".into(),
        ok_render::View::Iso => "iso".into(),
        ok_render::View::Direction(d) => format!("{},{},{}", d.x, d.y, d.z),
    }
}

fn section_name(s: &ok_render::Section) -> String {
    let axis = if s.axis.x != 0.0 {
        "x"
    } else if s.axis.y != 0.0 {
        "y"
    } else {
        "z"
    };
    format!("{axis}:{}{}", s.offset, if s.flip { ":flip" } else { "" })
}

/// Standard base64 (RFC 4648) with padding, for image content.
fn base64(bytes: &[u8]) -> String {
    const TABLE: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut out = String::with_capacity(bytes.len().div_ceil(3) * 4);
    for chunk in bytes.chunks(3) {
        let n = (chunk[0] as u32) << 16
            | (chunk.get(1).copied().unwrap_or(0) as u32) << 8
            | chunk.get(2).copied().unwrap_or(0) as u32;
        out.push(TABLE[(n >> 18) as usize & 63] as char);
        out.push(TABLE[(n >> 12) as usize & 63] as char);
        out.push(if chunk.len() > 1 {
            TABLE[(n >> 6) as usize & 63] as char
        } else {
            '='
        });
        out.push(if chunk.len() > 2 {
            TABLE[n as usize & 63] as char
        } else {
            '='
        });
    }
    out
}

/// What a tool call produced: text, or an image with a caption.
enum ToolOut {
    Text(String),
    Image { png: Vec<u8>, caption: String },
}

impl From<String> for ToolOut {
    fn from(text: String) -> Self {
        ToolOut::Text(text)
    }
}

/// The master from above as a picture: grey by height, red where the
/// bit leaves material, blue where the master is deeper than it reaches,
/// light grey where there is no material.
fn duplicator_map(report: &ok_brep::DuplicateReport) -> ok_render::Image {
    use ok_render::Rgb;
    let f = &report.field;
    let scale = (800 / f.cols.max(f.rows)).max(1);
    let (w, h) = (f.cols * scale, f.rows * scale);
    let mut image = ok_render::Image::new(w, h, Rgb(235, 235, 235));
    let span = (f.top - f.floor).max(1e-9);
    for j in 0..f.rows {
        for i in 0..f.cols {
            let k = j * f.cols + i;
            let Some(height) = f.heights[k] else { continue };
            let g = (60.0 + 190.0 * (height - f.floor) / span).round() as u8;
            let mut c = Rgb(g, g, g);
            if report.residual[k] > ok_brep::RESIDUAL_TOLERANCE {
                c = Rgb(220, 60, 50);
            } else if f.top - height > report.bit.reach + 1e-9 {
                c = Rgb(60, 90, 220);
            }
            for dy in 0..scale {
                for dx in 0..scale {
                    image.set(i * scale + dx, (f.rows - 1 - j) * scale + dy, c);
                }
            }
        }
    }
    image
}

/// The `flipbook` tool: frames of flat shapes written as an animated
/// GIF, and any of its frames as a PNG.
fn flipbook(args: &Value) -> Result<String, String> {
    use ok_render::flipbook::{Book, Frame, Shape};
    let path = args
        .get("path")
        .and_then(|p| p.as_str())
        .ok_or("flipbook needs path: where to write the GIF")?;
    let colour = |v: &Value, what: &str| -> Result<ok_render::Rgb, String> {
        let bad = || format!("{what} is a colour like \"#1f4fd8\"");
        let hex = v
            .as_str()
            .and_then(|t| t.strip_prefix('#'))
            .filter(|h| h.len() == 6)
            .ok_or_else(bad)?;
        let n = u32::from_str_radix(hex, 16).map_err(|_| bad())?;
        Ok(ok_render::Rgb((n >> 16) as u8, (n >> 8) as u8, n as u8))
    };
    let view: Vec<f64> = args
        .get("view")
        .and_then(|v| v.as_array())
        .map(|a| a.iter().filter_map(|x| x.as_f64()).collect())
        .unwrap_or_default();
    let view: [f64; 4] = view.try_into().map_err(|_| {
        "flipbook needs view: [x0, y0, x1, y1], what a frame shows, in the shapes' units, y up"
    })?;
    let whole = |k: &str, d: u64| args.get(k).and_then(|v| v.as_u64()).unwrap_or(d);
    let width = whole("width", 640) as usize;
    let height = whole("height", width as u64) as usize;
    let every = whole("ms", 80) as u32;
    let shape = |v: &Value, frame: usize| -> Result<Shape, String> {
        let points: Vec<(f64, f64)> = v
            .get("points")
            .and_then(|p| p.as_array())
            .map(|a| {
                a.iter()
                    .filter_map(|q| Some((q.get(0)?.as_f64()?, q.get(1)?.as_f64()?)))
                    .filter(|q| q.0.is_finite() && q.1.is_finite())
                    .collect()
            })
            .unwrap_or_default();
        let given = v
            .get("points")
            .and_then(|p| p.as_array())
            .map_or(0, |a| a.len());
        if points.is_empty() || points.len() != given {
            return Err(format!(
                "frame {frame}: a shape's points are [[x, y], ...], at least one, all numbers"
            ));
        }
        let fill = v.get("fill").filter(|f| !f.is_null());
        let stroke = v.get("stroke").filter(|f| !f.is_null());
        if fill.is_none() && stroke.is_none() {
            return Err(format!(
                "frame {frame}: a shape with neither fill nor stroke draws nothing"
            ));
        }
        Ok(Shape {
            points,
            fill: fill.map(|f| colour(f, "fill")).transpose()?,
            stroke: stroke.map(|f| colour(f, "stroke")).transpose()?,
            width: v.get("width").and_then(|w| w.as_f64()).unwrap_or(1.5),
            closed: v.get("closed").and_then(|c| c.as_bool()).unwrap_or(true),
            still: v.get("still").and_then(|c| c.as_bool()).unwrap_or(false),
        })
    };
    let shapes = |v: Option<&Value>, frame: usize| -> Result<Vec<Shape>, String> {
        match v.and_then(|l| l.as_array()) {
            Some(list) => list.iter().map(|s| shape(s, frame)).collect(),
            None => Ok(Vec::new()),
        }
    };
    let mut frames = Vec::new();
    for (n, f) in args
        .get("frames")
        .and_then(|f| f.as_array())
        .ok_or("flipbook needs frames: [{keep?, draw?, ms?}, ...]")?
        .iter()
        .enumerate()
    {
        frames.push(Frame {
            keep: shapes(f.get("keep"), n)?,
            draw: shapes(f.get("draw"), n)?,
            ms: f
                .get("ms")
                .and_then(|m| m.as_u64())
                .map_or(every, |m| m as u32),
            turn: f.get("turn").and_then(|t| t.as_f64()).unwrap_or(0.0),
            about: match f.get("about") {
                Some(a) => (|| Some((a.get(0)?.as_f64()?, a.get(1)?.as_f64()?)))()
                    .ok_or_else(|| format!("frame {n}: about is [x, y]"))?,
                None => (0.0, 0.0),
            },
        });
    }
    let book = Book {
        width,
        height,
        view,
        background: match args.get("background") {
            Some(b) => colour(b, "background")?,
            None => ok_render::Rgb(255, 255, 255),
        },
        frames,
        repeat: args.get("repeat").and_then(|r| r.as_bool()).unwrap_or(true),
    };
    let mut stills: Vec<(usize, String)> = Vec::new();
    for s in args
        .get("stills")
        .and_then(|s| s.as_array())
        .into_iter()
        .flatten()
    {
        let frame = s.get("frame").and_then(|f| f.as_u64());
        let to = s.get("path").and_then(|p| p.as_str());
        match (frame, to) {
            (Some(frame), Some(to)) if (frame as usize) < book.frames.len() => {
                stills.push((frame as usize, to.to_string()))
            }
            _ => {
                return Err(format!(
                    "a still is {{frame, path}}, the frame one of the book's {}",
                    book.frames.len()
                ))
            }
        }
    }
    let bytes = ok_render::flipbook::gif_each(&book, |n, image| {
        for (_, to) in stills.iter().filter(|s| s.0 == n) {
            std::fs::write(to, ok_render::to_png(image))
                .map_err(|e| format!("could not write {to}: {e}"))?;
        }
        Ok(())
    })?;
    std::fs::write(path, &bytes).map_err(|e| format!("could not write {path}: {e}"))?;
    let seconds: f64 = book
        .frames
        .iter()
        .map(|f| f.ms.max(20) as f64 / 1000.0)
        .sum();
    Ok(format!(
        "wrote {} bytes of GIF to {path}: {} x {}, {} frames, {seconds:.1} s{}{}",
        bytes.len(),
        book.width,
        book.height,
        book.frames.len(),
        if book.repeat { ", repeating" } else { "" },
        if stills.is_empty() {
            String::new()
        } else {
            format!("; {} stills as PNG", stills.len())
        }
    ))
}

fn tabs_of(doc: &ok_model::Document) -> Value {
    Value::Array(
        doc.tabs
            .iter()
            .map(|t| json!({ "id": t.id.0, "name": t.name(), "kind": t.kind_name() }))
            .collect(),
    )
}

fn pick_tab(doc: &ok_model::Document, tab: Option<u32>) -> Result<ok_model::TabId, String> {
    match tab {
        Some(t) => {
            let id = ok_model::TabId(t);
            doc.tab(id).map(|_| id).ok_or_else(|| format!("no tab {t}"))
        }
        None => doc
            .tabs
            .first()
            .map(|t| t.id)
            .ok_or_else(|| "document has no tabs".into()),
    }
}

fn safe_name(name: &str) -> String {
    let s: String = name
        .chars()
        .map(|c| {
            if c.is_alphanumeric() || c == '-' || c == '_' {
                c
            } else {
                '-'
            }
        })
        .collect();
    if s.is_empty() {
        "document".into()
    } else {
        s
    }
}

// ---------------------------------------------------------------------------
// The MCP server

struct Server {
    backend: Backend,
    /// The document tools act on when a call names none.
    current: Option<String>,
}

const DOC_OPS: &[&str] = &[
    "add_part_studio",
    "add_assembly",
    "rename_tab",
    "delete_tab",
    "insert_tab",
    "rename_document",
    "set_drawing_dimensions",
    "studio",
    "assembly",
    "replace_document",
];
const ASSEMBLY_OPS: &[&str] = &[
    "add_instance",
    "remove_instance",
    "set_instance",
    "add_mate",
    "set_mate",
    "remove_mate",
    "restore",
];

impl Server {
    fn new((backend, current): (Backend, Option<String>)) -> Server {
        let current = current.or_else(|| match &backend {
            Backend::Local { path, .. } => Some(path.display().to_string()),
            Backend::Server { .. } => None,
        });
        Server { backend, current }
    }

    /// Handles one JSON-RPC line; notifications get no response.
    fn handle_line(&mut self, line: &str) -> Option<String> {
        let request: Value = match serde_json::from_str(line) {
            Ok(v) => v,
            Err(e) => {
                return Some(
                    json!({ "jsonrpc": "2.0", "id": null, "error": { "code": -32700, "message": format!("parse error: {e}") } })
                        .to_string(),
                )
            }
        };
        let id = request.get("id").cloned();
        let method = request.get("method").and_then(|m| m.as_str()).unwrap_or("");
        let params = request.get("params").cloned().unwrap_or(json!({}));
        let result = self.dispatch(method, &params);
        let id = id?; // a notification
        let response = match result {
            Ok(v) => json!({ "jsonrpc": "2.0", "id": id, "result": v }),
            Err((code, message)) => {
                json!({ "jsonrpc": "2.0", "id": id, "error": { "code": code, "message": message } })
            }
        };
        Some(response.to_string())
    }

    fn dispatch(&mut self, method: &str, params: &Value) -> Result<Value, (i64, String)> {
        match method {
            "initialize" => Ok(json!({
                "protocolVersion": PROTOCOL,
                "capabilities": { "tools": {}, "resources": {} },
                "serverInfo": { "name": "offkilter", "version": env!("CARGO_PKG_VERSION") },
                "instructions": "Parametric CAD. Call offkilter_reference first to learn the op format, then create_document, apply ops in small batches, and read the report between steps; faces are named by the references the report lists."
            })),
            "ping" => Ok(json!({})),
            "notifications/initialized" | "notifications/cancelled" => Ok(Value::Null),
            "tools/list" => Ok(json!({ "tools": tool_list() })),
            "tools/call" => {
                let name = params.get("name").and_then(|n| n.as_str()).unwrap_or("");
                let args = params.get("arguments").cloned().unwrap_or(json!({}));
                Ok(match self.call_tool(name, &args) {
                    Ok(ToolOut::Text(text)) => {
                        json!({ "content": [{ "type": "text", "text": text }] })
                    }
                    Ok(ToolOut::Image { png, caption }) => json!({ "content": [
                        { "type": "image", "data": base64(&png), "mimeType": "image/png" },
                        { "type": "text", "text": caption }
                    ] }),
                    Err(e) => {
                        json!({ "content": [{ "type": "text", "text": e }], "isError": true })
                    }
                })
            }
            "resources/list" => Ok(json!({ "resources": [{
                "uri": "offkilter://reference/ops",
                "name": "offkilter op reference",
                "mimeType": "text/markdown",
                "description": "How to write document ops: envelopes, feature and sketch ops, references."
            }] })),
            "resources/read" => {
                let uri = params.get("uri").and_then(|u| u.as_str()).unwrap_or("");
                if uri == "offkilter://reference/ops" {
                    Ok(
                        json!({ "contents": [{ "uri": uri, "mimeType": "text/markdown", "text": REFERENCE }] }),
                    )
                } else {
                    Err((-32602, format!("unknown resource {uri}")))
                }
            }
            "prompts/list" => Ok(json!({ "prompts": [] })),
            other => Err((-32601, format!("method not found: {other}"))),
        }
    }

    fn doc_id(&self, args: &Value) -> Result<String, String> {
        args.get("doc")
            .and_then(|d| d.as_str())
            .map(str::to_string)
            .or_else(|| self.current.clone())
            .ok_or_else(|| {
                "no document: call create_document or open_document first, or pass doc".into()
            })
    }

    fn call_tool(&mut self, name: &str, args: &Value) -> Result<ToolOut, String> {
        self.call_tool_inner(name, args)
    }

    fn call_tool_inner(&mut self, name: &str, args: &Value) -> Result<ToolOut, String> {
        let tab = args.get("tab").and_then(|t| t.as_u64()).map(|t| t as u32);
        if name == "screenshot" {
            let id = self.doc_id(args)?;
            let text = |key: &str| args.get(key).and_then(|v| v.as_str()).unwrap_or("");
            let size = |key: &str, default: usize| {
                args.get(key)
                    .and_then(|v| v.as_u64())
                    .map(|v| v as usize)
                    .unwrap_or(default)
            };
            let options = ok_render::Options {
                width: size("width", 640),
                height: size("height", 480),
                view: ok_render::View::parse(text("view"))?,
                section: match text("section") {
                    "" => None,
                    s => Some(ok_render::Section::parse(s)?),
                },
                fit: match text("fit") {
                    "" => None,
                    s => Some(ok_render::parse_fit(s)?),
                },
                ..ok_render::Options::default()
            };
            let png = self.backend.screenshot(&id, tab, &options)?;
            let mut caption = format!(
                "{} view of the tab, {}x{}{}{}",
                view_name(options.view),
                options.width,
                options.height,
                options
                    .section
                    .as_ref()
                    .map(|s| format!(", sectioned at {}", section_name(s)))
                    .unwrap_or_default(),
                options
                    .fit
                    .as_ref()
                    .map(|f| format!(", fitted to {}", ok_render::fit_name(f)))
                    .unwrap_or_default()
            );
            if let Some(path) = args.get("path").and_then(|p| p.as_str()) {
                std::fs::write(path, &png).map_err(|e| format!("could not write {path}: {e}"))?;
                caption.push_str(&format!("; written to {path}"));
            }
            return Ok(ToolOut::Image { png, caption });
        }
        if name == "duplicator_check" {
            let id = self.doc_id(args)?;
            let mut doc = self.backend.document(&id)?;
            let tab = pick_tab(&doc, tab)?;
            let diameter = args
                .get("bit")
                .and_then(|b| b.as_f64())
                .ok_or("duplicator_check needs bit: the bit's diameter in mm")?;
            let shape = match args.get("shape").and_then(|s| s.as_str()).unwrap_or("flat") {
                "flat" => ok_brep::BitShape::Flat,
                "ball" => ok_brep::BitShape::Ball,
                other => return Err(format!("shape is flat or ball, not {other}")),
            };
            let bit = ok_brep::Bit {
                diameter,
                reach: args
                    .get("reach")
                    .and_then(|r| r.as_f64())
                    .unwrap_or(3.0 * diameter),
                shape,
            };
            let pitch = args.get("pitch").and_then(|p| p.as_f64());
            let kind = doc.tab(tab).map(|t| t.kind_name()).ok_or("no such tab")?;
            let bodies = if kind == "assembly" {
                doc.regenerate_assembly(tab)
                    .map_err(|e| e.to_string())?
                    .bodies
            } else {
                doc.regenerate_studio(tab, None)
                    .map_err(|e| e.to_string())?
                    .bodies
            };
            let wanted = args.get("body").and_then(|b| match b {
                Value::String(s) => Some(s.clone()),
                Value::Number(n) => Some(n.to_string()),
                _ => None,
            });
            let body = match &wanted {
                None if bodies.len() == 1 => &bodies[0],
                None => {
                    return Err(format!(
                        "the tab has {} bodies; name one with body: {}",
                        bodies.len(),
                        bodies
                            .iter()
                            .map(|b| b.name.as_str())
                            .collect::<Vec<_>>()
                            .join(", ")
                    ))
                }
                Some(w) => bodies
                    .iter()
                    .find(|b| &b.name == w)
                    .or_else(|| w.parse::<usize>().ok().and_then(|i| bodies.get(i)))
                    .ok_or_else(|| format!("no body {w} on the tab"))?,
            };
            let report = ok_brep::duplicate_check(&body.solid, &bit, pitch)?;
            let png = ok_render::to_png(&duplicator_map(&report));
            let shape_name = match shape {
                ok_brep::BitShape::Flat => "flat",
                ok_brep::BitShape::Ball => "ball-nose",
            };
            let mut caption = format!(
                "{}: sampled {}x{} cells of {:.2} mm from above; its top surface spans {:.1} mm of height, the master {:.0} mm3. With a {} mm {shape_name} bit reaching {} mm: {}",
                body.name,
                report.field.cols,
                report.field.rows,
                report.field.pitch,
                report.depth_max,
                report.volume,
                bit.diameter,
                bit.reach,
                if report.problems.is_empty() {
                    format!(
                        "the copy would be the master (the bit leaves at most {:.2} mm in any corner, the copy's volume is within {:.1} % of the master's).",
                        report.residual_max,
                        100.0 * (report.copy_volume - report.volume).abs() / report.volume.max(1e-9)
                    )
                } else {
                    report.problems.join("; ") + "."
                }
            );
            caption.push_str(" The picture is the master from above, light where high, red where the bit cannot reach in, blue where it is too deep.");
            if let Some(path) = args.get("path").and_then(|p| p.as_str()) {
                std::fs::write(path, &png).map_err(|e| format!("could not write {path}: {e}"))?;
                caption.push_str(&format!(" Written to {path}."));
            }
            return Ok(ToolOut::Image { png, caption });
        }
        if name == "range_of_motion" {
            let id = self.doc_id(args)?;
            let mut doc = self.backend.document(&id)?;
            let tab = pick_tab(&doc, tab)?;
            let asm = doc
                .assembly(tab)
                .map_err(|_| "range_of_motion needs an assembly tab".to_string())?
                .clone();
            let mate_named = |name: &str| -> Result<&ok_model::Mate, String> {
                asm.mates.iter().find(|m| m.name == name).ok_or_else(|| {
                    format!(
                        "no mate {name:?} on the tab; its mates are {}",
                        asm.mates
                            .iter()
                            .map(|m| format!("{:?}", m.name))
                            .collect::<Vec<_>>()
                            .join(", ")
                    )
                })
            };
            // A position: a number for the one `mate` (an angle in degrees
            // for a revolute, cylindrical or ball mate, an offset in mm for
            // a slider or planar one), or an object of mate name to value,
            // a value being a number or {angle, offset}.
            let default_mate = args.get("mate").and_then(|m| m.as_str());
            let free_value = |m: &ok_model::Mate, v: f64| -> (f64, f64) {
                match m.kind {
                    ok_model::MateKind::Slider | ok_model::MateKind::Planar => (m.angle, v),
                    _ => (v, m.offset),
                }
            };
            let unit = |m: &ok_model::Mate| match m.kind {
                ok_model::MateKind::Slider | ok_model::MateKind::Planar => " mm",
                _ => "°",
            };
            let list = args
                .get("positions")
                .and_then(|p| p.as_array())
                .ok_or("range_of_motion needs positions: a list of mate values")?;
            let mut positions: Vec<ok_sheet::Position> = Vec::new();
            for p in list {
                let mut sets = Vec::new();
                let mut caption = Vec::new();
                if let Some(v) = p.as_f64() {
                    let name = default_mate.ok_or(
                        "a bare number as a position needs `mate` to say which mate it sets",
                    )?;
                    let m = mate_named(name)?;
                    let (angle, offset) = free_value(m, v);
                    sets.push((m.id, angle, offset));
                    caption.push(format!("{name} {v}{}", unit(m)));
                } else if let Some(obj) = p.as_object() {
                    for (name, v) in obj {
                        if name == "label" {
                            continue;
                        }
                        let m = mate_named(name)?;
                        let (angle, offset) = if let Some(v) = v.as_f64() {
                            free_value(m, v)
                        } else {
                            (
                                v.get("angle").and_then(|a| a.as_f64()).unwrap_or(m.angle),
                                v.get("offset").and_then(|o| o.as_f64()).unwrap_or(m.offset),
                            )
                        };
                        sets.push((m.id, angle, offset));
                        caption.push(match v.as_f64() {
                            Some(v) => format!("{name} {v}{}", unit(m)),
                            None => format!("{name} {angle}° {offset} mm"),
                        });
                    }
                } else {
                    return Err(
                        "each position is a number or an object of mate name to value".into(),
                    );
                }
                let label = p
                    .get("label")
                    .and_then(|l| l.as_str())
                    .map(str::to_string)
                    .unwrap_or_else(|| caption.join(", "));
                positions.push((label, sets));
            }
            if positions.is_empty() {
                return Err("positions is empty".into());
            }
            let view = args.get("view").and_then(|v| v.as_str()).unwrap_or("front");
            let labels: Vec<&str> = positions.iter().map(|(l, _)| l.as_str()).collect();
            let format = args.get("format").and_then(|f| f.as_str()).unwrap_or("png");
            let path = args.get("path").and_then(|p| p.as_str());
            match format {
                "pdf" => {
                    let path = path.ok_or("format pdf needs path: where to write the sheet")?;
                    let opts = ok_sheet::Options {
                        sheet: ok_sheet::SheetSize::parse(
                            args.get("sheet").and_then(|s| s.as_str()).unwrap_or(""),
                        )?,
                        note: args
                            .get("note")
                            .and_then(|n| n.as_str())
                            .unwrap_or("")
                            .to_string(),
                        parts: false,
                        ..ok_sheet::Options::default()
                    };
                    let pdf = ok_sheet::motion_pdf(&mut doc, tab, view, &positions, &opts)?;
                    std::fs::write(path, &pdf)
                        .map_err(|e| format!("could not write {path}: {e}"))?;
                    return Ok(ToolOut::Text(format!(
                        "wrote {} bytes of PDF to {path}: the {} view at {} positions, captioned {}",
                        pdf.len(),
                        view,
                        positions.len(),
                        labels.join("; ")
                    )));
                }
                "png" => {
                    let size = |key: &str, default: usize| {
                        args.get(key)
                            .and_then(|v| v.as_u64())
                            .map(|v| v as usize)
                            .unwrap_or(default)
                    };
                    let options = ok_render::Options {
                        width: size("width", 480),
                        height: size("height", 360),
                        view: ok_render::View::parse(view)?,
                        ..ok_render::Options::default()
                    };
                    let sets: Vec<Vec<(ok_model::MateId, f64, f64)>> =
                        positions.iter().map(|(_, s)| s.clone()).collect();
                    let image = ok_render::motion(&mut doc, tab, &sets, &options)?;
                    let png = ok_render::to_png(&image);
                    let mut caption = format!(
                        "{} view at {} positions, left to right: {}; each frame {}x{}, all fitted to the same box so the fixed parts stay put",
                        view_name(options.view),
                        positions.len(),
                        labels.join("; "),
                        options.width,
                        options.height
                    );
                    if let Some(path) = path {
                        std::fs::write(path, &png)
                            .map_err(|e| format!("could not write {path}: {e}"))?;
                        caption.push_str(&format!("; written to {path}"));
                    }
                    return Ok(ToolOut::Image { png, caption });
                }
                other => return Err(format!("unknown format {other:?}: png or pdf")),
            }
        }
        if name == "measure_photo" {
            let path = args
                .get("path")
                .and_then(|p| p.as_str())
                .ok_or("measure_photo needs path: the photograph")?;
            let size = args
                .get("sheet")
                .and_then(|s| s.as_str())
                .map(ok_photo::SheetSize::parse)
                .transpose()?;
            let reference = args
                .get("reference")
                .and_then(|s| s.as_str())
                .map(ok_photo::Reference::parse)
                .transpose()?;
            let bytes = std::fs::read(path).map_err(|e| format!("could not read {path}: {e}"))?;
            let m = ok_photo::measure(&bytes, size, reference.as_ref())?;
            let mut caption = match (&m.field, m.sheet) {
                (Some(fr), _) => format!(
                    "Measuring field: {} of the {} marks that read fitted ({:.2} mm per photo pixel, fit {:.1} px rms), covering field millimetres ({:.0}, {:.0}) to ({:.0}, {:.0}). Rectified at {} px/mm, the field's origin at pixel ({:.0}, {:.0}) of the returned picture (which may lie outside it), x right, y up; the grid drawn is 10 mm, heavier every 50, read marks crossed in blue, marks not read in grey.\n",
                    fr.marks_used,
                    fr.marks_read,
                    m.mm_per_pixel,
                    m.residual,
                    fr.bounds[0],
                    fr.bounds[1],
                    fr.bounds[2],
                    fr.bounds[3],
                    m.picture_scale,
                    m.picture_origin[0],
                    m.picture_origin[1]
                ),
                (None, Some(size)) => format!(
                    "{} sheet ({}): the four marks found ({:.2} mm per photo pixel, fit {:.1} px). Rectified at {} px/mm, the origin mark at pixel ({:.0}, {:.0}), x right, y up; the grid drawn is 10 mm, heavier every 50.\n",
                    size.name(),
                    if m.sheet_read {
                        "read from the dots by the origin mark"
                    } else {
                        "as given; no size code seen"
                    },
                    m.mm_per_pixel,
                    m.residual,
                    m.picture_scale,
                    m.picture_origin[0],
                    m.picture_origin[1]
                ),
                (None, None) => format!(
                    "No sheet marks: a flat scan, measured from the rule alone at {:.4} mm per pixel. The frame is the picture's own, origin at its bottom-left corner at pixel ({:.0}, {:.0}) of the returned picture, x right, y up; the grid drawn is 10 mm, heavier every 50.\n",
                    m.mm_per_pixel, m.picture_origin[0], m.picture_origin[1]
                ),
            };
            if let Some(r) = &m.rule {
                caption.push_str(&format!(
                    "Rule: {} ticks over {:.0} mm read at {:.3} px/mm; the millimetre edge was {}.\n",
                    r.ticks, r.length, r.px_per_mm, r.edge
                ));
            }
            if let Some(dpi) = m.dpi {
                caption.push_str(&format!("The file claims {dpi:.0} dpi.\n"));
            }
            for w in &m.warnings {
                caption.push_str(&format!("Warning: {w}.\n"));
            }
            match &m.calibration {
                Some(c) => caption.push_str(&format!(
                    "Reference: {} at ({:.0}, {:.0}) measured {:.2} mm for {:.2}, so the sheet was printed at {:.1} %; every size below is corrected by that, and the drawn grid is true millimetres.\n",
                    c.reference,
                    (c.bbox[0] + c.bbox[2]) / 2.0,
                    (c.bbox[1] + c.bbox[3]) / 2.0,
                    c.measured,
                    c.nominal,
                    c.factor * 100.0
                )),
                None if m.sheet.is_some() || m.field.is_some() => caption.push_str(
                    "No reference given: sizes trust the print being at 100 % (check the sheet's 100 mm bar), or name one with reference.\n",
                ),
                None => {}
            }
            if m.parts.is_empty() {
                caption.push_str("Nothing dark enough to be a part lies on the grid.\n");
            }
            for (k, p) in m.parts.iter().enumerate() {
                let [x0, y0, x1, y1] = p.bbox;
                caption.push_str(&format!(
                    "Part {}: {:.1} x {:.1} mm, from ({:.1}, {:.1}) to ({:.1}, {:.1}), area {:.0} mm2, centroid ({:.1}, {:.1}), outline of {} points",
                    k + 1,
                    x1 - x0,
                    y1 - y0,
                    x0,
                    y0,
                    x1,
                    y1,
                    p.area,
                    p.centroid[0],
                    p.centroid[1],
                    p.outline.len()
                ));
                if p.circularity > 0.85 {
                    caption.push_str(&format!("; round, {:.1} mm across", p.diameter));
                }
                let lines = p
                    .edges
                    .iter()
                    .filter(|e| matches!(e, ok_photo::Edge::Line { .. }))
                    .count();
                let arcs: Vec<String> = p
                    .edges
                    .iter()
                    .filter_map(|e| match e {
                        ok_photo::Edge::Arc { radius, .. } => Some(format!("R{radius:.1}")),
                        _ => None,
                    })
                    .collect();
                match p.edges.as_slice() {
                    [ok_photo::Edge::Circle { centre, radius }] => caption.push_str(&format!(
                        "; fits a circle R{:.2} at ({:.1}, {:.1})",
                        radius, centre[0], centre[1]
                    )),
                    [] => {}
                    _ => caption.push_str(&format!(
                        "; fits {lines} straight edge{} and {} arc{}{}",
                        if lines == 1 { "" } else { "s" },
                        arcs.len(),
                        if arcs.len() == 1 { "" } else { "s" },
                        if arcs.is_empty() {
                            String::new()
                        } else {
                            format!(" ({})", arcs.join(", "))
                        }
                    )),
                }
                for h in &p.holes {
                    caption.push_str(&format!(
                        "; hole {:.1} mm across at ({:.1}, {:.1}){}",
                        h.diameter,
                        h.centre[0],
                        h.centre[1],
                        if h.circularity > 0.85 { ", round" } else { "" }
                    ));
                }
                caption.push('\n');
            }
            caption.push_str("These are top-face silhouettes; anything with height is shifted by parallax unless the camera looked straight down. For a size that matters, ask for a caliper reading and name the part and feature as this picture shows them.");
            if let Some(out) = args.get("out").and_then(|p| p.as_str()) {
                std::fs::write(out, &m.picture)
                    .map_err(|e| format!("could not write {out}: {e}"))?;
                caption.push_str(&format!("\nRectified picture written to {out}."));
            }
            if args
                .get("sketch")
                .and_then(|v| v.as_bool())
                .unwrap_or(false)
            {
                let id = self.doc_id(args)?;
                let doc = self.backend.document(&id)?;
                let tab = pick_tab(&doc, tab)?;
                let studio = |op: Value| json!({ "type": "studio", "tab": tab.0, "op": op });
                let made = self.backend.apply(
                    &id,
                    vec![studio(json!({
                        "type": "add_sketch",
                        "plane": { "type": "standard", "base": "top", "offset": 0 },
                        "name": "Photo outlines"
                    }))],
                )?;
                let sketch = made
                    .pointer("/results/0/studio/feature")
                    .and_then(|v| v.as_u64())
                    .ok_or("the sketch was not created")?;
                let mut ops = Vec::new();
                let v = |p: &[f64; 2]| json!({ "x": p[0], "y": p[1] });
                for p in &m.parts {
                    // The fitted edges when there are any (lines, arcs, or
                    // the one circle a round part is); else the polygon.
                    if !p.edges.is_empty() {
                        for e in &p.edges {
                            let op = match e {
                                ok_photo::Edge::Line { a, b } => {
                                    json!({ "type": "add_line", "a": v(a), "b": v(b) })
                                }
                                ok_photo::Edge::Arc {
                                    centre,
                                    start,
                                    end,
                                    ccw,
                                    ..
                                } => {
                                    // The sketch's arcs run counter-clockwise.
                                    let (s, e) = if *ccw { (start, end) } else { (end, start) };
                                    json!({ "type": "add_arc", "center": v(centre), "start": v(s), "end": v(e) })
                                }
                                ok_photo::Edge::Circle { centre, radius } => {
                                    json!({ "type": "add_circle", "center": v(centre), "radius": radius })
                                }
                            };
                            ops.push(studio(json!({ "type": "sketch", "id": sketch, "op": op })));
                        }
                    } else if p.circularity > 0.85 {
                        ops.push(studio(json!({ "type": "sketch", "id": sketch, "op": {
                            "type": "add_circle",
                            "center": { "x": p.centroid[0], "y": p.centroid[1] },
                            "radius": p.diameter / 2.0
                        }})));
                    } else {
                        let n = p.outline.len();
                        for (i, a) in p.outline.iter().enumerate() {
                            let b = p.outline[(i + 1) % n];
                            ops.push(studio(json!({ "type": "sketch", "id": sketch, "op": {
                                "type": "add_line",
                                "a": { "x": a[0], "y": a[1] },
                                "b": { "x": b[0], "y": b[1] }
                            }})));
                        }
                    }
                    for h in &p.holes {
                        ops.push(studio(json!({ "type": "sketch", "id": sketch, "op": {
                            "type": "add_circle",
                            "center": { "x": h.centre[0], "y": h.centre[1] },
                            "radius": h.diameter / 2.0
                        }})));
                    }
                }
                let count = ops.len();
                self.backend.apply(&id, ops)?;
                caption.push_str(&format!(
                    "\nSketch feature {sketch} on tab {} of the document holds the outlines: {count} lines, arcs and circles in sheet millimetres.",
                    tab.0
                ));
            }
            return Ok(ToolOut::Image {
                png: m.picture,
                caption,
            });
        }
        Ok(ToolOut::Text(match name {
            "offkilter_reference" => Ok(REFERENCE.to_string()),
            "flipbook" => flipbook(args),
            "measuring_sheet" => {
                let path = args
                    .get("path")
                    .and_then(|p| p.as_str())
                    .ok_or("measuring_sheet needs path: where to write the PDF")?;
                let size = ok_photo::SheetSize::parse(
                    args.get("sheet")
                        .and_then(|s| s.as_str())
                        .unwrap_or("Letter"),
                )?;
                if let Some(tiles) = args.get("tiles").and_then(|t| t.as_str()) {
                    let field = ok_photo::Field::parse(size, tiles)?;
                    let pdf = ok_photo::field_pdf(&field);
                    std::fs::write(path, &pdf)
                        .map_err(|e| format!("could not write {path}: {e}"))?;
                    let b = field.bounds();
                    Ok(format!(
                        "wrote the {} measuring field to {path}: {} pages, one tile each. Print them at 100 % (the bar on each is 100 mm), cut each tile along its dashed lines and lay it over the tile to its left and the tile below with its marks on theirs, and tape: a sheet {:.0} x {:.0} mm with {} x {} marks 50 mm apart, each mark's dots saying where it is. Lay parts on it, photograph it with at least four marks in view in two columns and two rows (parts may cover marks; the corners need not be in the picture), then measure_photo. The double-ringed mark is the origin, x right, y up.",
                        field.name(),
                        field.nx * field.ny,
                        b[2] - b[0],
                        b[3] - b[1],
                        field.columns(),
                        field.rows()
                    ))
                } else {
                    let pdf = ok_photo::sheet_pdf(size);
                    std::fs::write(path, &pdf)
                        .map_err(|e| format!("could not write {path}: {e}"))?;
                    let (lx, ly) = ok_photo::span(size);
                    Ok(format!(
                    "wrote the {} measuring sheet to {path}: print at 100 % (the bar on it is 100 mm), lay parts on the grid, photograph it straight down with all four corner marks in the picture, then measure_photo. The marks are {lx:.0} x {ly:.0} mm apart; the double-ringed one is the origin, and the dots beside it tell measure_photo which sheet this is.",
                    size.name()
                ))
                }
            }
            "spectre_tile" => {
                let num = |k: &str, d: f64| args.get(k).and_then(|v| v.as_f64()).unwrap_or(d);
                let edge = args
                    .get("edge")
                    .and_then(|v| v.as_f64())
                    .ok_or("spectre_tile needs edge: the tile's edge length in mm")?;
                let curve = match args
                    .get("curve")
                    .and_then(|c| c.as_str())
                    .unwrap_or("cubic")
                {
                    "cubic" => ok_sketch::spectre::Curve::Cubic,
                    "arc" => ok_sketch::spectre::Curve::Arc,
                    "ogee" => ok_sketch::spectre::Curve::Ogee,
                    "hex" => ok_sketch::spectre::Curve::Hex,
                    "ellipse" => ok_sketch::spectre::Curve::Ellipse,
                    other => {
                        return Err(format!(
                            "curve is cubic, arc, ogee, hex or ellipse, not {other}"
                        ))
                    }
                };
                let params = ok_sketch::spectre::Params {
                    width: 1.0,
                    height: 1.0,
                    edge,
                    gap: num("gap", 0.0),
                    curve,
                    bulge: num("bulge", ok_sketch::spectre::KAPLAN_BULGE),
                    bit: num("bit", 0.0),
                    shift: ok_math::Vec2::ZERO,
                    angle: 0.0,
                    scrap: 0.0,
                    scheme: Default::default(),
                    seed: 0,
                    rips: Vec::new(),
                    whole: false,
                    prisms: Vec::new(),
                };
                let m = ok_sketch::spectre::master(&params, num("round", 0.0), 10f64.to_radians())?;
                let outline: Vec<[f64; 2]> = m.outline.iter().map(|q| [q.x, q.y]).collect();
                Ok(json!({
                    "outline": outline,
                    "radius": m.radius,
                    "across": 2.0 * m.radius,
                    "area": m.area,
                    "tile_area": ok_sketch::spectre::TILE_AREA * edge * edge,
                })
                .to_string())
            }
            "spectre_layout" => {
                // add_spectre's own arguments, read by the feature's own
                // deserializer so the two cannot drift apart; the plane
                // and the thickness mean nothing flat.
                let mut feature = args.clone();
                let map = feature
                    .as_object_mut()
                    .ok_or("spectre_layout takes add_spectre's arguments as an object")?;
                for key in ["width", "height", "edge"] {
                    if !map.get(key).is_some_and(|v| v.is_number()) {
                        return Err(format!("spectre_layout needs {key}, in mm"));
                    }
                }
                map.entry("plane")
                    .or_insert(json!({ "type": "standard", "base": "top", "offset": 0 }));
                map.entry("thickness").or_insert(json!(1.0));
                let facet = map
                    .remove("facet")
                    .and_then(|v| v.as_f64())
                    .unwrap_or(ok_model::Settings::default().facet_angle);
                let feature: ok_model::SpectreFeature =
                    serde_json::from_value(feature).map_err(|e| format!("spectre_layout: {e}"))?;
                let params = feature.params();
                let opts = ok_model::Settings { facet_angle: facet }.profile_options();
                let patch = ok_sketch::spectre::build(&params, opts.arc_segment_angle)?;
                // Everything in the board's millimetres, its corner the origin,
                // whether or not the tiles are kept whole.
                let origin = patch.board.0;
                let split = !params.prisms.is_empty() || !params.rips.is_empty();
                // A piece the board's edge has cut has points on that edge.
                let cut = |o: &[ok_math::Vec2]| {
                    !params.whole
                        && o.iter().any(|q| {
                            let (x, y) = (q.x - origin.x, q.y - origin.y);
                            x.abs() < 1e-9
                                || y.abs() < 1e-9
                                || (x - params.width).abs() < 1e-9
                                || (y - params.height).abs() < 1e-9
                        })
                };
                let area_of = |o: &[ok_math::Vec2]| {
                    0.5 * (0..o.len())
                        .map(|i| {
                            let (a, b) = (o[i], o[(i + 1) % o.len()]);
                            a.x * b.y - b.x * a.y
                        })
                        .sum::<f64>()
                };
                let (mut lo, mut hi) = ([f64::INFINITY; 2], [f64::NEG_INFINITY; 2]);
                let pieces: Vec<Value> = patch
                    .pieces
                    .iter()
                    .enumerate()
                    .map(|(k, piece)| {
                        let outline: Vec<[f64; 2]> = piece
                            .outline
                            .iter()
                            .map(|q| [q.x - origin.x, q.y - origin.y])
                            .collect();
                        for q in &outline {
                            lo = [lo[0].min(q[0]), lo[1].min(q[1])];
                            hi = [hi[0].max(q[0]), hi[1].max(q[1])];
                        }
                        let area = area_of(&piece.outline);
                        let mut v = json!({
                            "index": k,
                            "tile": piece.tile,
                            "wood": piece.wood,
                            "mystic": piece.mystic,
                            "area": area,
                            "outline": outline,
                        });
                        if let Some(xf) = patch.frames.get(piece.tile as usize) {
                            v["at"] = json!([xf[2] - origin.x, xf[5] - origin.y]);
                            v["turn"] = json!(xf[3].atan2(xf[0]).to_degrees());
                            v["mirrored"] = json!(xf[0] * xf[4] - xf[1] * xf[3] < 0.0);
                        }
                        if let Some(prism) = piece.prism {
                            v["prism"] = json!(prism);
                        }
                        if let Some(profile) = piece.profile {
                            v["profile"] = json!(profile);
                        }
                        if !split {
                            v["whole"] = json!(!cut(&piece.outline));
                        }
                        v
                    })
                    .collect();
                Ok(json!({
                    "board": [params.width, params.height],
                    "box": [lo, hi],
                    "tiles": patch.tiles,
                    "depth": patch.depth,
                    "pieces": pieces,
                })
                .to_string())
            }
            "spectre_prisms" => {
                let num = |k: &str, d: f64| args.get(k).and_then(|v| v.as_f64()).unwrap_or(d);
                let edge = args
                    .get("edge")
                    .and_then(|v| v.as_f64())
                    .ok_or("spectre_prisms needs edge: the tile's edge length in mm")?;
                let curve = match args.get("curve").and_then(|c| c.as_str()).unwrap_or("arc") {
                    "cubic" => ok_sketch::spectre::Curve::Cubic,
                    "arc" => ok_sketch::spectre::Curve::Arc,
                    "ogee" => ok_sketch::spectre::Curve::Ogee,
                    other => return Err(format!("curve is cubic, arc or ogee, not {other}")),
                };
                let bulge = num(
                    "bulge",
                    match curve {
                        ok_sketch::spectre::Curve::Ogee => 0.103_553,
                        ok_sketch::spectre::Curve::Cubic => ok_sketch::spectre::KAPLAN_BULGE,
                        _ => 0.267_3,
                    },
                );
                let facet = 10f64.to_radians();
                use ok_sketch::spectre::prisms;
                let cuts: Vec<prisms::Cut> = match args.get("cuts") {
                    Some(v) => serde_json::from_value(v.clone())
                        .map_err(|e| format!("cuts: {e}; pairs of [x, y] points in tile units"))?,
                    None => Vec::new(),
                };
                let dec = if cuts.is_empty() {
                    prisms::search(curve, bulge, facet)?
                } else {
                    prisms::decompose(curve, bulge, &cuts, facet)?
                };
                let params = ok_sketch::spectre::Params {
                    width: 1.0,
                    height: 1.0,
                    edge,
                    gap: num("gap", 0.0),
                    curve,
                    bulge,
                    bit: num("bit", 0.0),
                    shift: ok_math::Vec2::ZERO,
                    angle: 0.0,
                    scrap: 0.0,
                    scheme: Default::default(),
                    seed: 0,
                    rips: Vec::new(),
                    whole: false,
                    prisms: Vec::new(),
                };
                // The eroded tile in the master's frame, split along the
                // glue lines: the stick profiles, the gap taken off the
                // outside faces only.
                let m = ok_sketch::spectre::master(&params, 0.0, facet)?;
                let to_m = |q: ok_math::Vec2| q * edge - m.centre;
                let segs: Vec<prisms::Cut> =
                    dec.cuts.iter().map(|c| [to_m(c[0]), to_m(c[1])]).collect();
                let placed: Vec<Vec<ok_math::Vec2>> = dec
                    .prisms
                    .iter()
                    .map(|p| p.curved.iter().map(|q| to_m(*q)).collect())
                    .collect();
                let parts = prisms::split_piece(&m.outline, &segs, &placed);
                let pts = |v: &[ok_math::Vec2]| -> Vec<[f64; 2]> {
                    v.iter().map(|q| [q.x, q.y]).collect()
                };
                let prisms_json: Vec<Value> = dec
                    .prisms
                    .iter()
                    .enumerate()
                    .map(|(i, p)| {
                        let profile: Vec<Vec<[f64; 2]>> = parts.iter().filter(|(j, _)| *j == i).map(|(_, o)| pts(o)).collect();
                        json!({
                            "index": i,
                            "shape": p.shape,
                            "outline": pts(&p.outline.iter().map(|q| to_m(*q)).collect::<Vec<_>>()),
                            "curved": pts(&p.curved.iter().map(|q| to_m(*q)).collect::<Vec<_>>()),
                            "profile": profile,
                            "faces": p.faces.iter().map(|f| json!({ "length": f.len * edge, "kind": f.kind, "whole": f.whole })).collect::<Vec<_>>(),
                            "corners": p.corners,
                            "convex": p.convex,
                            "shoulders": p.shoulders,
                            "bump_split": p.bump_split,
                            "flute_split": p.flute_split,
                            "area": p.area * edge * edge,
                        })
                    })
                    .collect();
                let r = dec.radius * edge;
                // A bump is a roundover of the arc's radius on a gable at
                // theta, in two passes from 45 to 90 degrees (one pass at
                // the quarter circle); a half-round bullnose's body past
                // the arc would bite a 120 degree corner.
                let bits = match curve {
                    ok_sketch::spectre::Curve::Ogee => format!("one ogee bit of radius {r:.2} mm, two tangent arcs and no flats, cuts every edge"),
                    _ if (dec.theta - 45.0).abs() < 0.5 => format!("a roundover of radius {r:.2} mm in one pass on a 45 degree gable, and a core box of diameter {:.2} mm", 2.0 * r),
                    _ if dec.theta > 45.0 && dec.theta <= 90.0 + 1e-6 => format!("a roundover of radius {r:.2} mm in two passes on a {:.1} degree gable, and a core box of diameter {:.2} mm (not a bullnose: its body past the arc bites a corner over {:.0} degrees)", dec.theta, 2.0 * r, 180.0 - (2.0f64.sqrt() * (dec.theta.to_radians() / 2.0).tan()).atan().to_degrees()),
                    _ => format!("a cutter ground to the arc: a roundover of radius {r:.2} mm would run past the arc's far end under 45 degrees"),
                };
                Ok(json!({
                    "edge": edge,
                    "curve": curve,
                    "bulge": bulge,
                    "gap": params.gap,
                    "theta": dec.theta,
                    "limit": dec.limit,
                    "radius": r,
                    "bits": bits,
                    "clean": dec.clean,
                    "cuts": dec.cuts.iter().map(|c| [[c[0].x, c[0].y], [c[1].x, c[1].y]]).collect::<Vec<_>>(),
                    "prisms": prisms_json,
                    "shapes": dec.shapes,
                    "tile_area": ok_sketch::spectre::TILE_AREA * edge * edge,
                    "master_area": m.area,
                    "across": 2.0 * m.radius,
                })
                .to_string())
            }
            "fit_faces" => {
                let num = |k: &str, d: f64| args.get(k).and_then(|v| v.as_f64()).unwrap_or(d);
                let path: std::path::PathBuf = match (
                    args.get("ply").and_then(|v| v.as_str()),
                    args.get("scan").and_then(|v| v.as_str()),
                ) {
                    (Some(ply), _) => ply.into(),
                    (None, Some(dir)) => {
                        let d = std::path::Path::new(dir);
                        if d.join("merged.ply").exists() {
                            d.join("merged.ply")
                        } else {
                            d.join("scan.ply")
                        }
                    }
                    (None, None) => {
                        return Err("fit_faces needs scan (a directory from scan_turntable or merge_scans) or ply (a point cloud file)".into())
                    }
                };
                let text = std::fs::read_to_string(&path)
                    .map_err(|e| format!("could not read {}: {e}", path.display()))?;
                let points = ok_photo::scan::read_ply(&text)?;
                let opts = ok_photo::faces::FaceOptions {
                    tol: num("tol", 0.5),
                    angle: num("angle", 12.0),
                    min_points: num("min_points", 15.0).max(4.0) as usize,
                    table: args.get("table").and_then(|v| v.as_bool()).unwrap_or(true),
                };
                let fit = ok_photo::faces::fit_faces(&points, &opts);
                if let Some(out_dir) = args.get("out").and_then(|p| p.as_str()) {
                    std::fs::create_dir_all(out_dir)
                        .map_err(|e| format!("could not make {out_dir}: {e}"))?;
                    let out = std::path::Path::new(out_dir).join("faces.json");
                    std::fs::write(&out, serde_json::to_string_pretty(&fit).unwrap())
                        .map_err(|e| format!("could not write {}: {e}", out.display()))?;
                }
                let scanned = fit.planes.iter().filter(|p| !p.from_table).count();
                let mut text =
                    format!(
                    "{} plane{} fitted ({scanned} scanned{}), {:.0} % of the {} points on them.",
                    fit.planes.len(),
                    if fit.planes.len() == 1 { "" } else { "s" },
                    if fit.planes.len() > scanned { ", plus the table" } else { "" },
                    100.0 * fit.planar,
                    points.len()
                );
                for (k, p) in fit.planes.iter().enumerate() {
                    text.push_str(&format!(
                        " Plane {k}: normal ({:.3}, {:.3}, {:.3}), offset {:.2}, {} points, rms {:.3} mm{}.",
                        p.normal[0], p.normal[1], p.normal[2], p.offset, p.points, p.rms,
                        if p.from_table { ", the table" } else { "" }
                    ));
                }
                match &fit.polyhedron {
                    Some(poly) => {
                        let mut ds: Vec<f64> = poly.edges.iter().map(|e| e.dihedral).collect();
                        ds.sort_by(f64::total_cmp);
                        let mut ls: Vec<f64> = poly.edges.iter().map(|e| e.length).collect();
                        ls.sort_by(f64::total_cmp);
                        text.push_str(&format!(
                            " They close a solid: {} faces, {} edges, {} corners, volume {:.1} cm3, area {:.0} mm2; dihedral angles {:.1} to {:.1} degrees, edges {:.1} to {:.1} mm.",
                            poly.faces.len(), poly.edges.len(), poly.vertices.len(), poly.volume / 1000.0, poly.area,
                            ds[0], ds[ds.len() - 1], ls[0], ls[ls.len() - 1]
                        ));
                        if args.get("doc").is_some() || args.get("tab").is_some() || args.get("name").is_some() {
                            let id = self.doc_id(args)?;
                            let doc = self.backend.document(&id)?;
                            let tab_id = pick_tab(&doc, tab)?;
                            let name = args
                                .get("name")
                                .and_then(|n| n.as_str())
                                .unwrap_or("Scanned faces");
                            let (v, t) = poly.triangles();
                            let ops = vec![json!({ "type": "studio", "tab": tab_id.0, "op": {
                                "type": "add_mesh",
                                "vertices": v.iter().map(|p| json!({ "x": p[0], "y": p[1], "z": p[2] })).collect::<Vec<_>>(),
                                "triangles": t,
                                "name": name,
                            } })];
                            let outcome = self.backend.apply(&id, ops)?;
                            text.push_str(&format!(" Added `{name}` to tab {} as a body with one planar face per plane.", tab_id.0));
                            if let Some(e) = outcome.get("error").and_then(|e| e.as_str()) {
                                text.push_str(&format!("\nERROR: {e}"));
                            }
                            match self.backend.report(&id, Some(tab_id.0)) {
                                Ok(r) => {
                                    text.push('\n');
                                    text.push_str(&summarize(&r));
                                }
                                Err(e) => text.push_str(&format!("\nreport failed: {e}\n")),
                            }
                        }
                    }
                    None => text.push_str(" They do not close a solid; the object is not a convex polyhedron, or faces are missing (scan it in another pose and merge)."),
                }
                for w in &fit.warnings {
                    text.push_str(&format!(" Warning: {w}."));
                }
                if args.get("out").and_then(|p| p.as_str()).is_some() {
                    text.push_str(" Wrote faces.json.");
                }
                Ok(text)
            }
            "merge_scans" => {
                let out_dir = args
                    .get("out")
                    .and_then(|p| p.as_str())
                    .ok_or("merge_scans needs out: a directory to write merged.stl, merged.ply and merged.json into")?;
                let list = args
                    .get("scans")
                    .and_then(|v| v.as_array())
                    .ok_or("merge_scans needs scans: a list of {dir, placed}, each dir holding a scan.ply from scan_turntable")?;
                if list.len() < 2 {
                    return Err("merge_scans needs two or more scans".into());
                }
                let num = |k: &str, d: f64| args.get(k).and_then(|v| v.as_f64()).unwrap_or(d);
                let mut scans = Vec::new();
                for (k, item) in list.iter().enumerate() {
                    let dir = item
                        .get("dir")
                        .and_then(|v| v.as_str())
                        .ok_or(format!("scans[{k}] needs dir"))?;
                    let placed = match item.get("placed").and_then(|v| v.as_str()) {
                        Some(p) => p,
                        None if k == 0 => "same",
                        None => return Err(format!("scans[{k}] needs placed: how the object was put down between this scan and the first: same (only the camera or laser moved), moved, upside down, or on its side")),
                    };
                    let placement = ok_photo::register::Placement::parse(placed)?;
                    let path = std::path::Path::new(dir).join("scan.ply");
                    let text = std::fs::read_to_string(&path)
                        .map_err(|e| format!("could not read {}: {e}", path.display()))?;
                    let points = ok_photo::scan::read_ply(&text)?;
                    scans.push((points, placement));
                }
                let (cloud, regs) = ok_photo::register::merge(&scans)?;
                let sectors = num("sectors", 36.0).max(3.0) as usize;
                let m = ok_photo::scan::cloud_mesh(&cloud, sectors, 0.0, num("bin", 1.0))?;
                std::fs::create_dir_all(out_dir)
                    .map_err(|e| format!("could not make {out_dir}: {e}"))?;
                let out = std::path::Path::new(out_dir);
                let write = |name: &str, bytes: &[u8]| {
                    std::fs::write(out.join(name), bytes)
                        .map_err(|e| format!("could not write {}: {e}", out.join(name).display()))
                };
                let mut mesh = ok_mesh::TriMesh::new();
                let v3 = |p: [f64; 3]| ok_math::Vec3::new(p[0], p[1], p[2]);
                for t in &m.triangles {
                    mesh.push_triangle(v3(t[0]), v3(t[1]), v3(t[2]));
                }
                write(
                    "merged.stl",
                    &ok_mesh::to_stl(&[mesh], "offkilter merged turntable scans"),
                )?;
                write("merged.ply", ok_photo::scan::ply(&cloud).as_bytes())?;
                let mut bounds = [f64::MAX, f64::MAX, f64::MAX, f64::MIN, f64::MIN, f64::MIN];
                for p in &cloud {
                    for a in 0..3 {
                        bounds[a] = bounds[a].min(p[a]);
                        bounds[3 + a] = bounds[3 + a].max(p[a]);
                    }
                }
                let mut warnings: Vec<String> = Vec::new();
                for (k, r) in regs.iter().enumerate() {
                    if r.residual > 1.0 {
                        warnings.push(format!("scan {} registered to {:.1} mm, which is loose: the object may have been placed differently from `{}`, or changed shape", k + 1, r.residual, r.placement.name()));
                    }
                    if r.overlap < 0.3 {
                        warnings.push(format!("scan {} shares only {:.0} % of its points with the rest: little overlap to register on", k + 1, 100.0 * r.overlap));
                    }
                }
                let cells = m.measured.iter().map(|r| r.len()).sum::<usize>().max(1);
                let filled =
                    m.measured.iter().flatten().filter(|x| !**x).count() as f64 / cells as f64;
                let report = serde_json::json!({
                    "scans": list.len(),
                    "centre": m.centre,
                    "filled": filled,
                    "registrations": regs,
                    "point_count": cloud.len(),
                    "triangle_count": m.triangles.len(),
                    "sectors": sectors,
                    "bounds": bounds,
                    "volume": m.volume,
                    "warnings": warnings,
                });
                write(
                    "merged.json",
                    serde_json::to_string_pretty(&report).unwrap().as_bytes(),
                )?;
                let mut text = format!(
                    "Merged {} scans into {} points and {} triangles, {:.1} x {:.1} x {:.1} mm from ({:.1}, {:.1}, {:.1}), volume {:.1} cm3.",
                    list.len(),
                    cloud.len(),
                    m.triangles.len(),
                    bounds[3] - bounds[0],
                    bounds[4] - bounds[1],
                    bounds[5] - bounds[2],
                    bounds[0],
                    bounds[1],
                    bounds[2],
                    m.volume / 1000.0
                );
                for (k, r) in regs.iter().enumerate() {
                    text.push_str(&format!(
                        " Scan {} ({}) registered to {:.2} mm median with {:.0} % of its points on the rest, turned {:.1} degrees.",
                        k + 1,
                        r.placement.name(),
                        r.residual,
                        100.0 * r.overlap,
                        r.transform.angle()
                    ));
                }
                text.push_str(&format!(
                    " Wrote merged.stl, merged.ply and merged.json to {out_dir}."
                ));
                for w in &warnings {
                    text.push_str(&format!(" Warning: {w}."));
                }
                Ok(text)
            }
            "scan_turntable" => {
                let out_dir = args
                    .get("out")
                    .and_then(|p| p.as_str())
                    .ok_or("scan_turntable needs out: a directory to write scan.stl, scan.ply, scan.json and scan-frame.png into")?;
                std::fs::create_dir_all(out_dir)
                    .map_err(|e| format!("could not make {out_dir}: {e}"))?;
                let num = |k: &str, d: f64| args.get(k).and_then(|v| v.as_f64()).unwrap_or(d);
                let frame_dir: std::path::PathBuf = match (
                    args.get("video").and_then(|v| v.as_str()),
                    args.get("frames").and_then(|v| v.as_str()),
                ) {
                    (Some(video), _) => {
                        // Frames out of the video with ffmpeg, `fps` per second of it.
                        let dir = std::path::Path::new(out_dir).join("frames");
                        let _ = std::fs::remove_dir_all(&dir);
                        std::fs::create_dir_all(&dir)
                            .map_err(|e| format!("could not make {}: {e}", dir.display()))?;
                        let fps = num("fps", 2.0);
                        let status = std::process::Command::new("ffmpeg")
                            .args([
                                "-loglevel",
                                "error",
                                "-i",
                                video,
                                "-vf",
                                &format!("fps={fps}"),
                                &format!("{}/%04d.png", dir.display()),
                            ])
                            .status()
                            .map_err(|e| format!("ffmpeg could not run ({e}): install it, or extract the frames yourself and pass them as `frames`, a directory of PNG or JPEG files"))?;
                        if !status.success() {
                            return Err(format!("ffmpeg could not read {video}"));
                        }
                        dir
                    }
                    (None, Some(frames)) => std::path::PathBuf::from(frames),
                    (None, None) => {
                        return Err("scan_turntable needs video (a file ffmpeg can read) or frames (a directory of PNG or JPEG files, in order)".into())
                    }
                };
                let mut names: Vec<std::path::PathBuf> = std::fs::read_dir(&frame_dir)
                    .map_err(|e| format!("could not read {}: {e}", frame_dir.display()))?
                    .filter_map(|e| e.ok().map(|e| e.path()))
                    .filter(|p| {
                        matches!(
                            p.extension()
                                .and_then(|e| e.to_str())
                                .map(|e| e.to_lowercase())
                                .as_deref(),
                            Some("png" | "jpg" | "jpeg")
                        )
                    })
                    .collect();
                names.sort();
                let every = num("every", 1.0).max(1.0) as usize;
                let mut frames = Vec::new();
                for (k, name) in names.iter().enumerate() {
                    if k % every != 0 {
                        continue;
                    }
                    let bytes = std::fs::read(name)
                        .map_err(|e| format!("could not read {}: {e}", name.display()))?;
                    frames.push(ok_photo::decode(&bytes)?);
                }
                if frames.is_empty() {
                    return Err(format!("no frames in {}", frame_dir.display()));
                }
                let opts = ok_photo::scan::ScanOptions {
                    laser_min: num("laser_min", 12.0),
                    min_height: num("min_height", 1.5),
                    bin: num("bin", 1.0),
                };
                let s = ok_photo::scan::scan(&frames, &opts)?;
                let mut mesh = ok_mesh::TriMesh::new();
                let v3 = |p: [f64; 3]| ok_math::Vec3::new(p[0], p[1], p[2]);
                for t in &s.triangles {
                    mesh.push_triangle(v3(t[0]), v3(t[1]), v3(t[2]));
                }
                let out = std::path::Path::new(out_dir);
                let write = |name: &str, bytes: &[u8]| {
                    std::fs::write(out.join(name), bytes)
                        .map_err(|e| format!("could not write {}: {e}", out.join(name).display()))
                };
                write(
                    "scan.stl",
                    &ok_mesh::to_stl(&[mesh], "offkilter turntable scan"),
                )?;
                write("scan.ply", ok_photo::scan::ply(&s.points).as_bytes())?;
                write(
                    "scan.json",
                    serde_json::to_string_pretty(&s).unwrap().as_bytes(),
                )?;
                write("scan-frame.png", &s.picture)?;
                let mut text = format!(
                    "Scanned {} of {} frames: focal length {:.0} px; the laser's plane {:.1} degrees off the camera's axis, fitted to the line on the paper to {:.2} mm rms over {} pixels, its line passing {:.1} mm from the turntable's axis at field ({:.1}, {:.1}). {} points, {} triangles, {:.1} x {:.1} x {:.1} mm from ({:.1}, {:.1}, {:.1}), volume {:.1} cm3. Wrote scan.stl (the mesh), scan.ply (the points), scan.json (the frames and figures) and scan-frame.png (the first frame, the line on the paper in yellow, on the object in red, the marks crossed) to {out_dir}. `import` the STL into a tab to measure against it.",
                    s.frames_used,
                    s.frames.len(),
                    s.focal,
                    s.laser_angle,
                    s.laser_fit,
                    s.laser_points,
                    s.aim,
                    s.axis[0],
                    s.axis[1],
                    s.point_count,
                    s.triangle_count,
                    s.bounds[3] - s.bounds[0],
                    s.bounds[4] - s.bounds[1],
                    s.bounds[5] - s.bounds[2],
                    s.bounds[0],
                    s.bounds[1],
                    s.bounds[2],
                    s.volume / 1000.0
                );
                for w in &s.warnings {
                    text.push_str(&format!("\nWarning: {w}."));
                }
                let skipped: Vec<String> = s
                    .frames
                    .iter()
                    .filter_map(|f| f.skipped.as_ref().map(|r| format!("{} ({r})", f.index)))
                    .collect();
                if !skipped.is_empty() {
                    text.push_str(&format!("\nFrames left out: {}.", skipped.join(", ")));
                }
                Ok(text)
            }
            "spectre_sticks" => {
                let num = |k: &str, d: f64| args.get(k).and_then(|v| v.as_f64()).unwrap_or(d);
                let d = ok_sketch::spectre::sticks::Settings::default();
                let curve = match args.get("curve").and_then(|c| c.as_str()).unwrap_or("arc") {
                    "cubic" => ok_sketch::spectre::Curve::Cubic,
                    "arc" => ok_sketch::spectre::Curve::Arc,
                    "ogee" => ok_sketch::spectre::Curve::Ogee,
                    other => return Err(format!("curve is cubic, arc or ogee, not {other}")),
                };
                let cuts: Vec<ok_sketch::spectre::prisms::Cut> = match args.get("cuts") {
                    Some(v) => serde_json::from_value(v.clone())
                        .map_err(|e| format!("cuts: {e}; pairs of [x, y] points in tile units"))?,
                    None => Vec::new(),
                };
                let settings = ok_sketch::spectre::sticks::Settings {
                    curve,
                    bulge: num("bulge", d.bulge),
                    cuts,
                    edge: num("edge", d.edge),
                    gap: num("gap", d.gap),
                    kerf: num("kerf", d.kerf),
                    floor: num("floor", d.floor),
                    margin: num("margin", d.margin),
                    shoulder: num("shoulder", d.shoulder),
                };
                let p = ok_sketch::spectre::sticks::plan(&settings)?;
                let mut v = serde_json::to_value(&p).map_err(|e| e.to_string())?;
                points_as_pairs(&mut v);
                Ok(v.to_string())
            }
            "spectre_mosaic" => {
                use ok_sketch::spectre::{self, mosaic};
                let num = |k: &str, d: f64| args.get(k).and_then(|v| v.as_f64()).unwrap_or(d);
                let pair = |k: &str| -> Result<Option<Vec2>, String> {
                    match args.get(k) {
                        None => Ok(None),
                        Some(v) => {
                            let a = v
                                .as_array()
                                .filter(|a| a.len() == 2)
                                .ok_or(format!("{k} is [x, y]"))?;
                            Ok(Some(Vec2::new(
                                a[0].as_f64().ok_or(format!("{k} is [x, y]"))?,
                                a[1].as_f64().ok_or(format!("{k} is [x, y]"))?,
                            )))
                        }
                    }
                };
                let edge = num("edge", 10.56);
                let (gap, inner, min) = (num("gap", 1.5), num("inner", 0.7), num("min", 1.0));
                let scheme: spectre::Scheme = match args.get("scheme") {
                    Some(v) => {
                        serde_json::from_value(v.clone()).map_err(|e| format!("scheme: {e}"))?
                    }
                    None => spectre::Scheme::default(),
                };
                let params = spectre::Params {
                    width: num("width", 101.6),
                    height: num("height", 101.6),
                    edge,
                    gap,
                    curve: spectre::Curve::Hex,
                    bulge: spectre::HEX_BULGE,
                    bit: 0.0,
                    shift: pair("shift")?.unwrap_or(Vec2::ZERO),
                    angle: num("angle", 0.0),
                    scrap: 0.0,
                    scheme,
                    seed: num("seed", 0.0) as u32,
                    rips: Vec::new(),
                    whole: true,
                    prisms: Vec::new(),
                };
                let (bar, backing, draft, plate_t, wall, seat, margin, sink) = (
                    num("bar", 10.0),
                    num("backing", 5.0),
                    num("draft", 1.0),
                    num("plate", 4.0),
                    3.0,
                    2.5,
                    num("margin", 6.0),
                    0.5,
                );
                let patch = spectre::build(&params, 10f64.to_radians())?;
                // The sticks to cover the tile with: the default four, or a
                // list of names, e.g. "triangle,half".
                let shapes: Vec<mosaic::Shape> = match args.get("shapes").and_then(|v| v.as_str()) {
                    None => mosaic::Shape::DEFAULT.to_vec(),
                    Some(list) => list
                        .split(',')
                        .map(|n| {
                            mosaic::Shape::ALL
                                .iter()
                                .copied()
                                .find(|s| s.name() == n.trim())
                                .ok_or_else(|| format!("shapes: {} is not triangle, half, small, trapezoid or quarter", n.trim()))
                        })
                        .collect::<Result<_, _>>()?,
                };
                let m = mosaic::mosaic_with(
                    &shapes,
                    num("rounds", 6000.0) as u32,
                    num("search_seed", 1.0) as u64,
                );
                let laid = mosaic::lay(&patch, &m, gap, inner, min);
                let index =
                    |s: mosaic::Shape| mosaic::Shape::ALL.iter().position(|x| *x == s).unwrap();
                let mut counts = [0usize; mosaic::Shape::ALL.len()];
                for l in &laid {
                    counts[index(l.shape)] += 1;
                }
                let tiles = patch
                    .pieces
                    .iter()
                    .map(|p| p.tile)
                    .collect::<std::collections::HashSet<_>>()
                    .len();
                let (mut lo, mut hi) = (
                    Vec2::new(f64::INFINITY, f64::INFINITY),
                    Vec2::new(f64::NEG_INFINITY, f64::NEG_INFINITY),
                );
                for l in &laid {
                    for q in &l.outline {
                        lo = Vec2::new(lo.x.min(q.x), lo.y.min(q.y));
                        hi = Vec2::new(hi.x.max(q.x), hi.y.max(q.y));
                    }
                }
                if laid.is_empty() {
                    return Err(
                        "no piece survives the gaps and min: narrower gaps or a smaller min".into(),
                    );
                }
                let plate = (
                    lo - Vec2::new(margin, margin),
                    hi + Vec2::new(margin, margin),
                );
                // The positive: the plate with every piece a bar standing on
                // it, sunk half a millimetre in, tapering by the draft.
                let mut positive = vec![block(plate.0, plate.1, -plate_t, 0.0)];
                let taper = bar * draft.to_radians().tan();
                for l in &laid {
                    let top = inset(&l.outline, taper);
                    let top = if top.len() == l.outline.len() {
                        top
                    } else {
                        l.outline.clone()
                    };
                    positive.push(frustum(&l.outline, &top, -sink, bar));
                }
                // The box the silicone is poured in, which backs it after:
                // the plate rests on its rim, the bars reach down to the
                // backing's depth above its floor.
                let floor = 3.0;
                let cavity = (
                    plate.0 + Vec2::new(seat, seat),
                    plate.1 - Vec2::new(seat, seat),
                );
                let outer = (
                    cavity.0 - Vec2::new(wall, wall),
                    cavity.1 + Vec2::new(wall, wall),
                );
                let top = floor + backing + bar;
                let tray = vec![
                    block(outer.0, outer.1, 0.0, floor),
                    block(outer.0, Vec2::new(cavity.0.x, outer.1.y), 0.0, top),
                    block(Vec2::new(cavity.1.x, outer.0.y), outer.1, 0.0, top),
                    block(
                        Vec2::new(cavity.0.x, outer.0.y),
                        Vec2::new(cavity.1.x, cavity.0.y),
                        0.0,
                        top,
                    ),
                    block(
                        Vec2::new(cavity.0.x, cavity.1.y),
                        Vec2::new(cavity.1.x, outer.1.y),
                        0.0,
                        top,
                    ),
                ];
                let mut files = Vec::new();
                if let Some(out) = args.get("out").and_then(|v| v.as_str()) {
                    std::fs::create_dir_all(out)
                        .map_err(|e| format!("could not make {out}: {e}"))?;
                    for (name, meshes) in [("positive.stl", &positive), ("box.stl", &tray)] {
                        let path = std::path::Path::new(out).join(name);
                        std::fs::write(&path, ok_mesh::to_stl(meshes, "offkilter spectre mosaic"))
                            .map_err(|e| format!("could not write {}: {e}", path.display()))?;
                        files.push(path.display().to_string());
                    }
                }
                let sides = |s: mosaic::Shape| -> Vec<f64> {
                    let e = edge;
                    match s {
                        mosaic::Shape::Triangle => vec![e / 2.0, e / 2.0, e / 2.0],
                        mosaic::Shape::Half => vec![e / 4.0, e * 3f64.sqrt() / 4.0, e / 2.0],
                        mosaic::Shape::Small => vec![e / 8.0, e * 3f64.sqrt() / 8.0, e / 4.0],
                        mosaic::Shape::Trapezoid => {
                            vec![e / 8.0, e * 3f64.sqrt() / 8.0, e / 4.0, e / 4.0]
                        }
                        mosaic::Shape::Quarter => vec![e / 4.0, e / 4.0, e / 4.0],
                    }
                };
                let shapes: serde_json::Map<String, Value> = mosaic::Shape::ALL
                    .iter()
                    .enumerate()
                    .map(|(i, s)| {
                        (
                            s.name().to_string(),
                            json!({ "sides": sides(*s), "area": s.area() * edge * edge, "per_tile": m.counts[i], "count": counts[i] }),
                        )
                    })
                    .collect();
                let mut v = json!({
                    "edge": edge,
                    "board": [patch.board.0, patch.board.1],
                    "tiles": tiles,
                    "gap": gap,
                    "inner": inner,
                    "min": min,
                    "tile": m,
                    "pieces": laid,
                    "shapes": shapes,
                    "sticks": laid.len(),
                    "dropped": m.pieces.len() * tiles - laid.len(),
                    "plate": [plate.0, plate.1],
                    "bar": bar,
                    "backing": backing,
                    "draft": draft,
                    "box": [outer.0, outer.1, top],
                    "files": files,
                });
                points_as_pairs(&mut v);
                Ok(v.to_string())
            }
            "spectre_saw" => {
                let num = |k: &str, d: f64| args.get(k).and_then(|v| v.as_f64()).unwrap_or(d);
                let edge = args
                    .get("edge")
                    .and_then(|v| v.as_f64())
                    .ok_or("spectre_saw needs edge: the tile's edge length in mm")?;
                let d = ok_sketch::spectre::saw::Settings::default();
                let settings = ok_sketch::spectre::saw::Settings {
                    edge,
                    gap: num("gap", d.gap),
                    kerf: num("kerf", d.kerf),
                    margin: num("margin", d.margin),
                    floor: num("floor", d.floor),
                    bias: num("bias", d.bias),
                };
                let p = ok_sketch::spectre::saw::program(&settings)?;
                let mut v = serde_json::to_value(&p).map_err(|e| e.to_string())?;
                points_as_pairs(&mut v);
                Ok(v.to_string())
            }
            "list_documents" => {
                let list = self.backend.list()?;
                Ok(serde_json::to_string_pretty(&list).unwrap_or_default())
            }
            "create_document" => {
                let name = args
                    .get("name")
                    .and_then(|n| n.as_str())
                    .unwrap_or("Untitled");
                let (id, meta) = self.backend.create(name)?;
                self.current = Some(id.clone());
                let mut out = json!({ "doc": id, "tabs": [{ "id": 1, "name": "Part Studio 1", "kind": "part_studio" }], "meta": meta });
                if let Some(url) = self.backend.url(&id) {
                    out["url"] = Value::String(url);
                }
                Ok(serde_json::to_string_pretty(&out).unwrap_or_default())
            }
            "open_document" => {
                let id = args
                    .get("doc")
                    .and_then(|d| d.as_str())
                    .ok_or("open_document needs doc")?
                    .to_string();
                let doc = self.backend.document(&id)?;
                self.current = Some(id.clone());
                let mut out = json!({ "doc": id, "name": doc.name, "tabs": tabs_of(&doc) });
                if let Some(url) = self.backend.url(&id) {
                    out["url"] = Value::String(url);
                }
                Ok(serde_json::to_string_pretty(&out).unwrap_or_default())
            }
            "report" => {
                let id = self.doc_id(args)?;
                let report = self.backend.report(&id, tab)?;
                let detail = args
                    .get("detail")
                    .and_then(|d| d.as_str())
                    .unwrap_or("summary");
                if detail == "full" {
                    serde_json::to_string_pretty(&report).map_err(|e| e.to_string())
                } else {
                    Ok(summarize(&report))
                }
            }
            "apply" => {
                let id = self.doc_id(args)?;
                let ops = args
                    .get("ops")
                    .and_then(|o| o.as_array())
                    .cloned()
                    .ok_or("apply needs ops: an array of ops")?;
                let mut doc = self.backend.document(&id)?;
                let default_tab = pick_tab(&doc, tab)?;
                // Face references a model writes from the summary name a
                // piece by number; the report knows each piece's
                // neighbours, which let the reference follow the piece
                // through later edits, so they are attached here.
                let neighbours: Neighbours = doc
                    .describe(default_tab)
                    .map(|r| {
                        r.bodies
                            .iter()
                            .flat_map(|b| b.faces.iter())
                            .map(|f| {
                                let r = f.reference;
                                ((r.feature.0, r.local, r.part.unwrap_or(0)), r.near)
                            })
                            .collect()
                    })
                    .unwrap_or_default();
                let wrapped: Vec<Value> = ops
                    .into_iter()
                    .map(|op| {
                        let mut op = wrap_op(op, default_tab, &doc);
                        attach_neighbours(&mut op, &neighbours);
                        op
                    })
                    .collect();
                let outcome = self.backend.apply(&id, wrapped)?;
                let mut text = String::new();
                let results = outcome
                    .get("results")
                    .and_then(|r| r.as_array())
                    .cloned()
                    .unwrap_or_default();
                for (i, r) in results.iter().enumerate() {
                    let mut made = Vec::new();
                    if let Some(f) = r.pointer("/studio/feature").and_then(|v| v.as_u64()) {
                        made.push(format!("feature {f}"));
                    }
                    if let Some(e) = r.pointer("/studio/entities").and_then(|v| v.as_array()) {
                        if !e.is_empty() {
                            made.push(format!(
                                "entities {}",
                                e.iter()
                                    .map(|x| x.to_string())
                                    .collect::<Vec<_>>()
                                    .join(",")
                            ));
                        }
                    }
                    if let Some(c) = r.pointer("/studio/constraint").and_then(|v| v.as_u64()) {
                        made.push(format!("constraint {c}"));
                    }
                    if made.is_empty() {
                        if let Some(t) = r.get("tab").and_then(|v| v.as_u64()) {
                            made.push(format!("tab {t}"));
                        }
                    }
                    if let Some(x) = r.get("instance").and_then(|v| v.as_u64()) {
                        made.push(format!("instance {x}"));
                    }
                    if let Some(m) = r.get("mate").and_then(|v| v.as_u64()) {
                        made.push(format!("mate {m}"));
                    }
                    text.push_str(&format!(
                        "op {i}: ok{}\n",
                        if made.is_empty() {
                            String::new()
                        } else {
                            format!(" ({})", made.join(", "))
                        }
                    ));
                }
                if let Some(e) = outcome.get("error").and_then(|e| e.as_str()) {
                    text.push_str(&format!("ERROR: {e}\n"));
                }
                // What the document looks like now, so mistakes show at once.
                match self.backend.report(&id, Some(default_tab.0)) {
                    Ok(report) => {
                        text.push('\n');
                        text.push_str(&summarize(&report));
                    }
                    Err(e) => text.push_str(&format!("\nreport failed: {e}\n")),
                }
                Ok(text)
            }
            "import" => {
                let id = self.doc_id(args)?;
                let path = args
                    .get("path")
                    .and_then(|p| p.as_str())
                    .ok_or("import needs path: an STL, OBJ or STEP file")?;
                let bytes =
                    std::fs::read(path).map_err(|e| format!("could not read {path}: {e}"))?;
                let stem = std::path::Path::new(path)
                    .file_stem()
                    .map(|s| s.to_string_lossy().to_string())
                    .unwrap_or_else(|| "Import".into());
                let ext = std::path::Path::new(path)
                    .extension()
                    .map(|e| e.to_string_lossy().to_lowercase())
                    .unwrap_or_default();
                let name = args
                    .get("name")
                    .and_then(|n| n.as_str())
                    .map(str::to_string);
                // (name, vertices, triangles) per body.
                let bodies: Vec<(String, Vec<ok_math::Vec3>, Vec<[u32; 3]>)> = match ext.as_str() {
                    "stl" => {
                        let m = ok_mesh::from_stl(&bytes)?;
                        vec![(name.clone().unwrap_or(stem), m.vertices, m.triangles)]
                    }
                    "obj" => {
                        let m = ok_mesh::from_obj(&String::from_utf8_lossy(&bytes))?;
                        vec![(name.clone().unwrap_or(stem), m.vertices, m.triangles)]
                    }
                    "step" | "stp" => ok_step::read_step(&String::from_utf8_lossy(&bytes))?
                        .into_iter()
                        .map(|b| (b.name, b.vertices, b.triangles))
                        .collect(),
                    other => {
                        return Err(format!(
                            "unknown file type .{other}; use .stl, .obj, .step or .stp"
                        ))
                    }
                };
                let doc = self.backend.document(&id)?;
                let tab_id = pick_tab(&doc, tab)?;
                let ops: Vec<Value> = bodies
                    .iter()
                    .map(|(n, v, t)| {
                        json!({ "type": "studio", "tab": tab_id.0, "op": {
                            "type": "add_mesh",
                            "vertices": v.iter().map(|p| json!({ "x": p.x, "y": p.y, "z": p.z })).collect::<Vec<_>>(),
                            "triangles": t,
                            "name": n,
                        } })
                    })
                    .collect();
                let outcome = self.backend.apply(&id, ops)?;
                let mut text = format!(
                    "imported {} bod{} from {path}: {}",
                    bodies.len(),
                    if bodies.len() == 1 { "y" } else { "ies" },
                    bodies
                        .iter()
                        .map(|(n, v, t)| format!(
                            "{n} ({} vertices, {} triangles)",
                            v.len(),
                            t.len()
                        ))
                        .collect::<Vec<_>>()
                        .join(", ")
                );
                if let Some(e) = outcome.get("error").and_then(|e| e.as_str()) {
                    text.push_str(&format!("\nERROR: {e}"));
                }
                match self.backend.report(&id, Some(tab_id.0)) {
                    Ok(r) => {
                        text.push('\n');
                        text.push_str(&summarize(&r));
                    }
                    Err(e) => text.push_str(&format!("\nreport failed: {e}\n")),
                }
                Ok(text)
            }
            "export" => {
                let id = self.doc_id(args)?;
                let format = args
                    .get("format")
                    .and_then(|f| f.as_str())
                    .unwrap_or("stl")
                    .to_lowercase();
                let path = args
                    .get("path")
                    .and_then(|p| p.as_str())
                    .map(str::to_string)
                    .unwrap_or_else(|| format!("offkilter-export.{format}"));
                let view = ok_render::View::parse(
                    args.get("view").and_then(|v| v.as_str()).unwrap_or("top"),
                )?;
                let hidden = args
                    .get("hidden")
                    .and_then(|h| h.as_bool())
                    .unwrap_or(false);
                let body = args.get("body").and_then(|b| match b {
                    Value::String(s) => Some(s.clone()),
                    Value::Number(n) => Some(n.to_string()),
                    _ => None,
                });
                let mut sheet = ok_sheet::Options {
                    sheet: ok_sheet::SheetSize::parse(
                        args.get("sheet").and_then(|s| s.as_str()).unwrap_or(""),
                    )?,
                    parts: args.get("parts").and_then(|p| p.as_bool()).unwrap_or(true),
                    note: args
                        .get("note")
                        .and_then(|n| n.as_str())
                        .unwrap_or("")
                        .to_string(),
                    hidden: args.get("hidden").and_then(|h| h.as_bool()),
                    explode: args.get("explode").and_then(|e| e.as_f64()).unwrap_or(0.0),
                    window: match args.get("window").and_then(|w| w.as_str()).unwrap_or("") {
                        "" => None,
                        w => Some(ok_sheet::parse_box(w)?),
                    },
                    scale: args
                        .get("scale")
                        .and_then(|s| s.as_f64())
                        .filter(|s| *s > 0.0),
                    ..ok_sheet::Options::default()
                };
                match args.get("views") {
                    Some(Value::Array(list)) => {
                        sheet.views = list
                            .iter()
                            .filter_map(|v| v.as_str())
                            .map(sheet_view_name)
                            .collect();
                    }
                    Some(Value::String(s)) => {
                        sheet.views = s
                            .split(',')
                            .map(sheet_view_name)
                            .filter(|v| !v.is_empty())
                            .collect();
                    }
                    _ => {}
                }
                if sheet.views.is_empty() {
                    return Err("views must name at least one of front, top, right, iso, section, section-side".into());
                }
                let bytes = self.backend.export(
                    &id,
                    tab,
                    &format,
                    view,
                    hidden,
                    body.as_deref(),
                    &sheet,
                )?;
                std::fs::write(&path, &bytes)
                    .map_err(|e| format!("could not write {path}: {e}"))?;
                Ok(format!(
                    "wrote {} bytes of {} to {path}{}",
                    bytes.len(),
                    format.to_uppercase(),
                    if format == "dxf" {
                        format!(" (view {}, 1:1 mm)", view_name(view))
                    } else if format == "pdf" {
                        format!(
                            " ({} sheet, views {}{})",
                            sheet.sheet.name(),
                            sheet.views.join(", "),
                            sheet
                                .window
                                .as_ref()
                                .map(|w| format!(", window {}", ok_sheet::box_name(w)))
                                .unwrap_or_default()
                        )
                    } else {
                        String::new()
                    }
                ))
            }
            "document_url" => {
                let id = self.doc_id(args)?;
                self.backend
                    .url(&id)
                    .ok_or_else(|| "no server: the document is a local file".into())
            }
            other => Err(format!("unknown tool {other}")),
        }?))
    }
}

/// Puts the envelope on an op that lacks one: studio ops and sketch ops
/// go to the tab given (or the first part studio), assembly ops to the
/// tab given (or the first assembly).
fn wrap_op(op: Value, default_tab: ok_model::TabId, doc: &ok_model::Document) -> Value {
    let kind = op.get("type").and_then(|t| t.as_str()).unwrap_or("");
    if DOC_OPS.contains(&kind) {
        return op;
    }
    if ASSEMBLY_OPS.contains(&kind) {
        let tab = if doc.tab(default_tab).map(|t| t.kind_name()) == Some("assembly") {
            default_tab
        } else {
            doc.tabs
                .iter()
                .find(|t| t.kind_name() == "assembly")
                .map(|t| t.id)
                .unwrap_or(default_tab)
        };
        return json!({ "type": "assembly", "tab": tab.0, "op": op });
    }
    let tab = if doc.tab(default_tab).map(|t| t.kind_name()) == Some("part_studio") {
        default_tab
    } else {
        doc.tabs
            .iter()
            .find(|t| t.kind_name() == "part_studio")
            .map(|t| t.id)
            .unwrap_or(default_tab)
    };
    json!({ "type": "studio", "tab": tab.0, "op": op })
}

fn v3(v: &ok_math::Vec3) -> String {
    format!("({:.3}, {:.3}, {:.3})", v.x, v.y, v.z)
}

/// A compact, readable account of a report: features and errors, sketch
/// state, bodies with their faces and cylinders.
fn summarize(r: &ok_model::TabReport) -> String {
    let mut s = String::new();
    s.push_str(&format!(
        "Tab {} \"{}\" ({}): {}\n",
        r.tab.0,
        r.name,
        r.kind,
        if r.ok { "ok" } else { "ERRORS" }
    ));
    for e in &r.errors {
        s.push_str(&format!("  error: {e}\n"));
    }
    if !r.features.is_empty() {
        s.push_str("Features:\n");
        for f in &r.features {
            s.push_str(&format!(
                "  {} {} [{}]{}{}{}\n",
                f.id.0,
                f.name,
                f.kind,
                if f.suppressed { " suppressed" } else { "" },
                f.value.map(|v| format!(" = {v}")).unwrap_or_default(),
                f.error
                    .as_ref()
                    .map(|e| format!(" ERROR: {e}"))
                    .unwrap_or_default()
            ));
        }
    }
    for sk in &r.sketches {
        let entities = sk.entities.as_array().map(|a| a.len()).unwrap_or(0);
        let constraints = sk.constraints.as_array().map(|a| a.len()).unwrap_or(0);
        s.push_str(&format!(
            "Sketch {} \"{}\": {} entities, {} constraints, {:?}, dof {}, {} closed region{}\n",
            sk.feature.0,
            sk.name,
            entities,
            constraints,
            sk.solve.status,
            sk.solve.dof,
            sk.regions,
            if sk.regions == 1 { "" } else { "s" }
        ));
        if let Some(list) = sk.entities.as_array() {
            for e in list.iter().take(60) {
                let id = e.get("id").and_then(|v| v.as_u64()).unwrap_or(0);
                let kind = e.get("type").and_then(|v| v.as_str()).unwrap_or("?");
                let detail = match kind {
                    "point" => e
                        .get("pos")
                        .map(|p| format!(" at ({}, {})", p["x"], p["y"]))
                        .unwrap_or_default(),
                    "line" => format!(" points {} -> {}", e["start"], e["end"]),
                    "circle" => format!(" centre point {} r {}", e["center"], e["radius"]),
                    "arc" => format!(
                        " centre {} from {} to {}",
                        e["center"], e["start"], e["end"]
                    ),
                    _ => String::new(),
                };
                s.push_str(&format!("    entity {id} {kind}{detail}\n"));
            }
            if list.len() > 60 {
                s.push_str(&format!("    … {} more (detail: full)\n", list.len() - 60));
            }
        }
    }
    if !r.variables.is_empty() {
        s.push_str(&format!(
            "Variables: {}\n",
            r.variables
                .iter()
                .map(|(k, v)| format!("#{k} = {v}"))
                .collect::<Vec<_>>()
                .join(", ")
        ));
    }
    for b in &r.bodies {
        s.push_str(&format!(
            "Body {} \"{}\" (from feature {}): volume {:.3} mm³, area {:.3} mm², bounds {}{}\n",
            b.index,
            b.name,
            b.source.0,
            b.volume,
            b.area,
            b.bounds
                .map(|(lo, hi)| format!("{} to {}", v3(&lo), v3(&hi)))
                .unwrap_or_else(|| "none".into()),
            b.material
                .as_ref()
                .map(|m| format!(", material {}", m.name))
                .unwrap_or_default()
        ));
        for f in &b.faces {
            s.push_str(&format!(
                "  face ref {{feature: {}, local: {}, part: {}}} {} normal {} centre {} area {:.3}{}\n",
                f.reference.feature.0,
                f.reference.local,
                f.reference.part.unwrap_or(0),
                f.surface,
                v3(&f.normal),
                v3(&f.centroid),
                f.area,
                f.facets.map(|n| format!(" ({n} facets)")).unwrap_or_default()
            ));
        }
        for c in &b.cylinders {
            s.push_str(&format!(
                "  cylinder {} r {:.3} axis {} through {} ref {{feature: {}, local: {}, part: {}}}\n",
                if c.hole { "hole" } else { "boss" },
                c.radius,
                v3(&c.axis),
                v3(&c.origin),
                c.reference.feature.0,
                c.reference.local,
                c.reference.part.unwrap_or(0)
            ));
        }
    }
    for i in &r.instances {
        s.push_str(&format!(
            "Instance {} \"{}\" of tab {} body {}{}{}{}\n",
            i.id.0,
            i.name,
            i.studio.0,
            i.body,
            if i.fixed { " (fixed)" } else { "" },
            i.placed
                .map(|p| format!(" at {} rotated {}", v3(&p.position), v3(&p.rotation)))
                .unwrap_or_default(),
            i.error
                .as_ref()
                .map(|e| format!(" ERROR: {e}"))
                .unwrap_or_default()
        ));
    }
    for m in &r.mates {
        s.push_str(&format!(
            "Mate {} \"{}\" {:?} angle {} offset {}{}\n",
            m.id.0,
            m.name,
            m.kind,
            m.angle,
            m.offset,
            m.error
                .as_ref()
                .map(|e| format!(" ERROR: {e}"))
                .unwrap_or_default()
        ));
    }
    s
}

fn tool_list() -> Value {
    let doc_prop = json!({ "type": "string", "description": "Document id (server) or path (local); defaults to the current document." });
    let tab_prop =
        json!({ "type": "integer", "description": "Tab id; defaults to the first tab." });
    json!([
        {
            "name": "offkilter_reference",
            "description": "The op reference: how to write sketch, feature and assembly ops, the envelopes, and how faces and edges are referenced. Read it before building anything.",
            "inputSchema": { "type": "object", "properties": {} }
        },
        {
            "name": "list_documents",
            "description": "Lists the documents on the server (or the local file).",
            "inputSchema": { "type": "object", "properties": {} }
        },
        {
            "name": "create_document",
            "description": "Creates a new document with one part studio (tab 1) and makes it current. Returns its id and, on a server, the browser URL.",
            "inputSchema": { "type": "object", "properties": { "name": { "type": "string" } }, "required": ["name"] }
        },
        {
            "name": "open_document",
            "description": "Makes an existing document current and lists its tabs.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop }, "required": ["doc"] }
        },
        {
            "name": "report",
            "description": "Regenerates a tab and reports it: features with ids and errors, sketches with solver state and entity ids, bodies with volume, bounds and every face's reference (for sketches on faces, holes, fillets, shells). detail 'full' returns the raw JSON with all sketch entities and constraints.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop, "tab": tab_prop, "detail": { "type": "string", "enum": ["summary", "full"] } } }
        },
        {
            "name": "apply",
            "description": "Applies ops in order (see offkilter_reference). Bare studio, sketch and assembly ops are wrapped for the tab. Stops at the first failing op, keeps the earlier ones, and returns each op's result (new feature and entity ids) followed by the tab's report.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop, "tab": tab_prop, "ops": { "type": "array", "items": { "type": "object" } } }, "required": ["ops"] }
        },
        {
            "name": "screenshot",
            "description": "A PNG of the tab's bodies from a standard view (top, front, right, iso) or an x,y,z eye direction, rendered without a browser; optionally sectioned by an axis-aligned plane (section 'z:10' keeps z >= 10, 'z:10:flip' the other side, cut faces hatched; the iso eye looks from +x, -y, +z, so a section at x:0 or z:0 shows the kept half's outside and 'x:0:flip' or 'z:0:flip' its cut faces, while y:0 shows the cut faces and 'y:0:flip' the outside). fit 'x0,y0,z0,x1,y1,z1' (mm) fits the view to that box instead of to the bodies: a detail window on one corner of a large assembly, the rest running off the frame. Look at it after building something to check it is what was meant. width and height default to 640x480; path also writes the file.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop, "tab": tab_prop, "view": { "type": "string" }, "section": { "type": "string" }, "fit": { "type": "string" }, "width": { "type": "integer" }, "height": { "type": "integer" }, "path": { "type": "string" } } }
        },
        {
            "name": "import",
            "description": "Imports an STL, OBJ or STEP (.step/.stp) file from a path as mesh bodies of the tab: STEP solids come in faceted (planes and cylinders; other surfaces are refused by name), scaled to millimetres. Returns the tab's report.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop, "tab": tab_prop, "path": { "type": "string" }, "name": { "type": "string", "description": "Body name (STL and OBJ; STEP bodies keep their own names)." } }, "required": ["path"] }
        },
        {
            "name": "range_of_motion",
            "description": "A mechanism drawn at several positions of its mates: the assembly tab (doc, tab) resolved with the mates set to each position and drawn side by side, so a lift shows lowest, working and highest, or an arm level, half up and fully up. `positions` is a list: a bare number sets `mate` (degrees for a revolute, cylindrical or ball mate, millimetres of offset for a slider or planar one), or an object of mate name to value (a number, or {angle, offset}) sets several mates at once; an object may carry `label` for its caption. `view` is front (default), top, right, iso or x,y,z. `format` png (default) returns one strip, every frame fitted to the same box so the fixed parts stay put, `width` x `height` each; `format` pdf writes a sheet with the view at each position captioned, on `sheet` (A4 default), `note` on the title block. `path` writes the file. Read the tab's report for the mate names and their current angle and offset; the positions are absolute values of those.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop, "tab": tab_prop, "mate": { "type": "string" }, "positions": { "type": "array", "items": {} }, "view": { "type": "string" }, "format": { "type": "string", "enum": ["png", "pdf"] }, "path": { "type": "string" }, "width": { "type": "integer" }, "height": { "type": "integer" }, "sheet": { "type": "string" }, "note": { "type": "string" } }, "required": ["positions"] }
        },
        {
            "name": "duplicator_check",
            "description": "Whether a body can be copied on a duplicator (a pilot tracing it from above, a bit of the same shape cutting beside it), for a master meant to be printed and copied in wood: samples the body's top surface from above as a height field, rolls the bit over it to get the surface the bit can leave, and reports what the copy would miss: material under overhangs the pilot never sees (undercuts), concave corners tighter than the bit, and depths beyond the bit's reach. `bit` is the diameter in mm; `reach` how far below the body's highest point it can cut (three diameters unless given); `shape` flat (default) or ball; `body` names one body of the tab (or its index) when it has several; `pitch` the sample spacing (a quarter of the bit unless given). Returns a picture of the master from above (light where high, red where the bit cannot reach in, blue where too deep), with the findings as its caption; `path` writes the picture.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop, "tab": tab_prop, "body": { "type": "string" }, "bit": { "type": "number" }, "reach": { "type": "number" }, "shape": { "type": "string", "enum": ["flat", "ball"] }, "pitch": { "type": "number" }, "path": { "type": "string" } }, "required": ["bit"] }
        },
        {
            "name": "spectre_tile",
            "description": "One Spectre tile as the pieces of a top are routed, for a master to print and copy, or a sample piece: the curved tile at `edge` mm (`curve` cubic, arc or ogee, `bulge` as add_spectre's), its four inside corners filleted to `bit` (the bit's diameter; the fillet is what a bit leaves in a notch), eroded by half of `gap`, the ten convex corners left sharp or, with `round` (a radius, mm; half the bit for the knobs template-routed pieces have), all rounded to it. Returns JSON: `outline` (counter-clockwise points, mm, centred on the smallest circle round the tile), `radius` and `across` (that circle: a blank has to be at least `across`), `area` and `tile_area`. No document is needed.",
            "inputSchema": { "type": "object", "properties": { "edge": { "type": "number" }, "curve": { "type": "string", "enum": ["cubic", "arc", "ogee"] }, "bulge": { "type": "number" }, "bit": { "type": "number" }, "gap": { "type": "number" }, "round": { "type": "number" } }, "required": ["edge"] }
        },
        {
            "name": "spectre_layout",
            "description": "A Spectre tiling over a board as flat outlines, no solids and no document: what add_spectre's design layout would make into bodies, in a fraction of a second for hundreds of tiles, for a plan, a pattern or a count. Takes add_spectre's own arguments (`width`, `height` and `edge` in mm, then `gap`, `curve`, `bulge`, `bit`, `shift`, `angle`, `scrap`, `scheme`, `seed`, `whole`, `prisms`, `rips`; `plane` and `thickness` are ignored) and `facet`, the degrees per straight piece of a curve (5, a document's own). Returns JSON, every coordinate in the board's millimetres with the board's corner at the origin, also when `whole` keeps the tiles the board reaches uncut and they stand past its edges: `board` [width, height], `box` (the pieces' own bounds, [[x0, y0], [x1, y1]]), `tiles` (how many the board reaches) and `pieces`, piece `index` being body `index` + 1 of the feature, each with its `tile`, `wood` (0 light, 1 dark, 2 third, 3 fourth), `mystic`, `area`, counter-clockwise `outline`, the tile's placement (`at`, where the tile's first vertex lies, `turn`, the degrees anticlockwise its first edge is turned, in steps of 30, and `mirrored`, which is the patch's hand and the same for every tile of it: no tile of a Spectre tiling is turned over) and `whole` (false for a piece the board's edge has cut; not given with `prisms` or `rips`, whose pieces are parts of tiles).",
            "inputSchema": { "type": "object", "properties": { "width": { "type": "number" }, "height": { "type": "number" }, "edge": { "type": "number" }, "gap": { "type": "number" }, "curve": { "type": "string", "enum": ["cubic", "arc", "ogee", "hex", "ellipse"] }, "bulge": { "type": "number" }, "bit": { "type": "number" }, "shift": { "type": "object" }, "angle": { "type": "number" }, "scrap": { "type": "number" }, "scheme": { "type": "string" }, "seed": { "type": "integer" }, "whole": { "type": "boolean" }, "facet": { "type": "number" } }, "required": ["width", "height", "edge"] }
        },
        {
            "name": "spectre_prisms",
            "description": "The curvy Spectre as convex prisms, for a tile stick glued up from sticks a table saw rips and a router table curves, then sliced into pieces. The straight tile is cut by `cuts` (pairs of [x, y] in tile units, vertex 0 at the origin, vertex 1 at [1, 0]; the web app's panel draws the grid they snap to), or, without `cuts`, by the fewest cuts that satisfy the curve: every prism convex, and at every corner where a convex arc ends the prism no wider than 180 less the arc's end angle, or the bullnose's (or the gable's roundover's) shoulder would take the next face; a flute, cut by a core box bit, asks nothing. `curve` arc (default, with `bulge` 0.2673: five sixteenths of a circle, a 1/4 in bullnose and 1/2 in core box at a 10.56 mm edge, five prisms; 0.2071 is the quarter circle, the same bits at 8.98 mm, four prisms) or ogee (an S of two arcs on every edge, one bit for all, `bulge` 0.1036 for quarter circles). Returns JSON: `theta`, `limit`, `radius` (mm), `bits`, `clean`, `cuts`, and `prisms`, each with its straight `outline` and `curved` outline (mm, in the same frame as spectre_tile's outline), its `profile` (the eroded tile split along the glue lines: the stick's section with half of `gap` off its outside faces), `faces` (length mm, kind bump/flute/ogee/glue, whole), `corners`, `convex`, `shoulders`, `bump_split`, `flute_split`, `area` and `shape` (congruence class, mirror images alike); `shapes` lists the prisms of each class. No document is needed.",
            "inputSchema": { "type": "object", "properties": { "edge": { "type": "number" }, "curve": { "type": "string", "enum": ["cubic", "arc", "ogee"] }, "bulge": { "type": "number" }, "gap": { "type": "number" }, "bit": { "type": "number" }, "cuts": { "type": "array", "items": { "type": "array", "items": { "type": "array", "items": { "type": "number" } } } } }, "required": ["edge"] }
        },
        {
            "name": "scan_turntable",
            "description": "Scans an object on the measuring field turning on a lazy Susan under a phone and a line laser fixed to each other: from a video (`video`, frames taken with ffmpeg at `fps` per second, 2 by default) or a directory of frames (`frames`, PNG or JPEG in order, every `every`th used). Each frame's marks give the camera's pose; the green laser line on the paper, straight, with the turntable's axis the camera's centres circle about, gives the laser's plane; each pixel of the line on the object is a ray meeting that plane, put into the field's frame, which turns with the object. Writes scan.stl (profiles stitched into a mesh), scan.ply (the points), scan.json and scan-frame.png into `out`. Shoot it dim with the phone's exposure locked so the line is the brightest thing, the laser's vertical line aimed through the turntable's centre and 30 to 45 degrees round from the camera, the camera a little above the object's middle, and the field's marks in view all the way round. `laser_min` (12) is the least green a pixel is ever taken as the line at (the frame's own ridges set a higher bar), `bin` (1 mm) the profile resampling, `min_height` (1.5 mm) what counts as the table.",
            "inputSchema": { "type": "object", "properties": { "video": { "type": "string" }, "frames": { "type": "string" }, "out": { "type": "string" }, "fps": { "type": "number" }, "every": { "type": "integer" }, "laser_min": { "type": "number" }, "bin": { "type": "number" }, "min_height": { "type": "number" } }, "required": ["out"] }
        },
        {
            "name": "merge_scans",
            "description": "Merges turntable scans of one object taken in different poses into one point cloud and mesh. A scan sees nothing under an overhang steeper than the camera's height above the table (the underside of a lip, the waist under a bulge), so scan the object again upside down or on its side, or with the camera higher, and merge. `scans` is a list of {dir, placed}: each dir holds a scan.ply from scan_turntable, and `placed` says how the object was put down between that scan and the first: `same` (not touched; only the camera or laser moved), `moved` (set down again the same way up, anywhere, turned any amount), `upside down` (turned over, then set down anywhere), or `on its side` (rolled a quarter turn onto a side). Each scan after the first is registered onto the rest by iterative closest point from seeds the placement gives, and the answer says how closely (median mm) and what share of its points lie on the rest; a loose fit means the placement was not what was said. Writes merged.stl (the cloud meshed about its own centre line in `sectors` of azimuth, 36 by default, and `bin` mm height bins), merged.ply and merged.json into `out`. The mesh takes the object to be one a horizontal ray from its centre line leaves once at every height: anything convex, most things that stand; not a torus.",
            "inputSchema": { "type": "object", "properties": { "scans": { "type": "array", "items": { "type": "object", "properties": { "dir": { "type": "string" }, "placed": { "type": "string", "description": "same, moved, upside down, or on its side" } }, "required": ["dir"] } }, "out": { "type": "string" }, "sectors": { "type": "number" }, "bin": { "type": "number" } }, "required": ["scans", "out"] }
        },
        {
            "name": "fit_faces",
            "description": "Fits flat faces to a turntable scan's point cloud and, where they close, builds the solid they bound: the cloud is segmented into planar patches by growing over points whose normals agree, each patch gets a least-squares plane (good to a few hundredths of a millimetre through hundreds of points), and the planes' half-spaces are intersected into a convex solid whose edges and corners are exact plane intersections. A scanned cube comes back as a cube with six faces, not a chamfered mesh. `scan` is a directory from scan_turntable or merge_scans (its scan.ply or merged.ply), or `ply` a point cloud file. The table the object stood on is never seen from above, so its plane (z = 0) is supplied when the cloud reaches it (`table: false` to leave it out, as for a cloud merged from two poses that saw the bottom). `tol` (0.5 mm) is how far a point may lie from a plane and belong, `angle` (12 degrees) how far its normal may lean, `min_points` (15) the smallest patch. Reports every plane (normal, offset, points, rms) and, when they close, the faces, edges with their dihedral angles and lengths, corners and volume; writes faces.json into `out` when given. With `doc`, `tab` or `name`, adds the solid to the tab as a body with one planar face per plane, which the report then names like any other part. Curved objects fit few or no planes and do not close; a convex polyhedron scanned in one pose closes with the table, and one scanned in two poses and merged closes on its own.",
            "inputSchema": { "type": "object", "properties": { "scan": { "type": "string" }, "ply": { "type": "string" }, "out": { "type": "string" }, "tol": { "type": "number" }, "angle": { "type": "number" }, "min_points": { "type": "number" }, "table": { "type": "boolean" }, "doc": doc_prop, "tab": tab_prop, "name": { "type": "string" } } }
        },
        {
            "name": "spectre_sticks",
            "description": "How the curvy Spectre's prisms are cut as sticks, one per prism: a plan for a table saw whose blade stands at 90 degrees for good, with a cradle per cut on a one-sided sled, and for a router table with a cradle per pass. The tile's bumps and flutes are arcs of one radius, so a flute is one pass of a core box bit of that radius and a bump two passes of a roundover of it on a gable (two flats at the arc's end angle theta to the chord, tangent to the arc at its ends, meeting at a ridge over the apex): with a gable face standing against the fence and the bit's arc starting at the face's foot, the roundover sweeps a quarter circle past the apex, its shoulder slits off the ridge, and the second pass from the other flat finishes the arc. That wants theta between 45 (the quarter circle, one pass) and 90 degrees; a half-round bullnose will not do, its body past the arc bites a 120 degree corner. Takes `edge` (mm), `curve` (arc), `bulge` (0.2673, five sixteenths of a circle), `cuts` (the glue lines in tile units, else the fewest the search finds), `gap` (0.2: the flutes are cut this much deeper than the bumps stand, the clearance between pieces, since bits of one radius mate tight), `kerf` (3.175), `floor` (4, the thinnest cassette floor), `margin` (2, blank past the section) and `shoulder` (3, the roundover's flat past its arc). Every stick is sawn first, every face a through rip (the section is convex): the blank's datum is the prism's longest glue line, and each other face is a cut with the stick turned so the face stands vertical on the blade's near side (`turn`, `shift`, `bed`, `top`: the blade at one `height` over the plate for every cut of every stick), the stock `before` and `after`, the `offcuts`, and the `lower` and `upper` envelopes a cassette's base and lid are the negatives of. Then the router passes: a flute with the chord down over the bit's axis (`height` the depth), a bump with the gable face in x 0, the bit on its left, its foot at the top where the roundover's arc starts under the bearing (`height`), the second pass with the stick end for end (`mirrored`), each with its `before`, `after`, `offcuts` and envelopes for the cradle. Returns JSON: `theta`, `radius`, `sagitta`, `flute_depth`, `ridge`, `bits`, `height` and `sticks`, each with its `prism`, `shape`, `datum`, sawn `section` and `faces` (glue, chord, gable), `blank`, `saw`, `router`, `finished`, `target` (the prism's curved outline) and `off` (how far the finished section is from it, mm2). No document is needed. See `examples/spectre-sticks/`.",
            "inputSchema": { "type": "object", "properties": { "edge": { "type": "number" }, "curve": { "type": "string", "enum": ["arc"] }, "bulge": { "type": "number" }, "cuts": { "type": "array", "items": { "type": "array", "items": { "type": "array", "items": { "type": "number" } } } }, "gap": { "type": "number" }, "kerf": { "type": "number" }, "floor": { "type": "number" }, "margin": { "type": "number" }, "shoulder": { "type": "number" } } }
        },
        {
            "name": "spectre_mosaic",
            "description": "A lid of the hex-edged Spectre as a bundle of sawn triangular sticks, and the mold that holds the bundle at the pattern. With half a hexagon on every edge (`curve` hex) every corner of the tile lies on the triangular lattice of half-edge triangles, so a tile is built from four sticks and no curve is routed: the lattice triangle (equilateral, side half an edge), its half (30-60-90), the half of the quarter triangle, and the trapezoid a half leaves when that small half comes off its apex. The tile's edges fall into two lattice families in three runs each, with offsets that do not agree, so the cover is a search over the six lattices (greedy, then ruin-and-recreate for `rounds` from `search_seed`, repeatable) that reaches 99.4 % of the tile, the slivers along the seams left to the resin. Takes the board (`width`, `height`, mm, 101.6 each), `edge` (10.56), `gap` between tiles (1.5: the line that shows the pieces), `inner` between a tile's sticks (0.7: the texture), `min` (1.0: a stick narrower than this after the gaps is dropped and becomes resin), `shapes` (the sticks to cover with, a list of names: the default `triangle,half,small,trapezoid` reaches 99.4 %, `triangle,half` 97.7 % in 87 sticks with the rest in slivers under 1.6 mm wide, and `quarter`, the triangle at half the side, is a fifth), `shift`, `angle`, `scheme` and `seed` as `add_spectre`, and for the mold `bar`, the bars' height (10), `backing` of silicone under their tips (5), `draft` degrees (1), `plate` thickness (4), `margin` of plate past the sticks (6). Every tile the board reaches is kept whole, as a glue-up blank trimmed after. With `out`, writes `positive.stl` (the plate with a bar per stick: pour silicone over it in the box and the silicone is a comb with a slot per stick) and `box.stl` (the tray the silicone is poured in, whose rim the plate rests on, and which backs the comb after). Returns JSON: `tile` (the one tile's cover: `pieces` in edge units, `coverage`, `counts`), `pieces` (every stick on the lid: `tile`, `wood`, `shape`, `outline` mm), `shapes` (sides mm, area, per tile and in all), `sticks`, `dropped`, `tiles`, `board`, `plate`, `box` and `files`. No document is needed. See `examples/spectre-mosaic/`.",
            "inputSchema": { "type": "object", "properties": { "width": { "type": "number" }, "height": { "type": "number" }, "edge": { "type": "number" }, "gap": { "type": "number" }, "inner": { "type": "number" }, "min": { "type": "number" }, "shapes": { "type": "string" }, "shift": { "type": "array", "items": { "type": "number" } }, "angle": { "type": "number" }, "scheme": { "type": "string" }, "seed": { "type": "number" }, "rounds": { "type": "number" }, "search_seed": { "type": "number" }, "bar": { "type": "number" }, "backing": { "type": "number" }, "draft": { "type": "number" }, "plate": { "type": "number" }, "margin": { "type": "number" }, "out": { "type": "string" } } }
        },
        {
            "name": "spectre_saw",
            "description": "The straight Spectre as a stick on a table saw, for a stack of blanks cut to the tile as one prism: the tile at `edge` mm eroded by half of `gap`, in a blank planed to the tile's thickness between its two parallel faces and ripped to its width (three faces made), and the ten rips that make the rest, two through and four pairs of rabbets at the inside corners, simulated in order with the blade's `kerf`. Each cut is a cassette on a sled with the blade at one height: the stick turned so the face stands vertical with the open end down (`turn`, `shift`), the blade's near face at x 0, the floor (`bed`) putting the corner at the blade's top (`top`, the same for every cut, `height`), the stock `before` and `after`, the `offcuts`, and `held`, the stock with open kerfs filled, with its `lower` and `upper` envelopes the cassette's base and lid are the negatives of. `margin` is the blank past the notched end, `floor` the thinnest bed, `bias` how far past the corner a rabbet is aimed (short leaves a sliver; past nicks the far face a kerf wide under the gap). Returns JSON with the blank (`width`, `thickness`), `cuts`, `height`, and `left` and `nicked`, the tile's area the cuts leave or take. No document is needed. See `examples/spectre-saw/`.",
            "inputSchema": { "type": "object", "properties": { "edge": { "type": "number" }, "gap": { "type": "number" }, "kerf": { "type": "number" }, "margin": { "type": "number" }, "floor": { "type": "number" }, "bias": { "type": "number" } }, "required": ["edge"] }
        },
        {
            "name": "flipbook",
            "description": "Writes a flat animation as an animated GIF: frames of filled and outlined polygons, for showing a thing being made step by step (the passes of a cut, the order of an assembly, a mechanism's positions drawn in section). `view` [x0, y0, x1, y1] is what a frame shows, in the shapes' own units with y up, scaled the same both ways and centred. Each frame has `keep`, shapes painted onto the page itself, there in that frame and every later one, and `draw`, shapes painted over it for that frame only: keep what has been done, draw what is being done. A shape is {points: [[x, y], ...], fill?, stroke?, width?, closed?}: colours are \"#rrggbb\", opaque, painted in order (fill something with the background's colour to rub it out); `width` is the outline's in pixels (1.5), and `closed: false` leaves a polyline open. A frame's `turn` shows it turned that many degrees anticlockwise about `about` ([x, y]; the origin): the page as kept so far and all the frame's shapes but those marked `still: true`, which is how work that turns under a tool that does not is drawn; what was kept is painted afresh at each new turn, not a picture of it turned. `ms` is every frame's time, or a frame's own. Only what changes between frames is written, so hundreds of frames of small changes make a small file. `stills` [{frame, path}] also writes those frames as PNGs, to look at or to put in a page.",
            "inputSchema": { "type": "object", "properties": { "path": { "type": "string" }, "width": { "type": "integer", "description": "pixels; 640 by default" }, "height": { "type": "integer", "description": "pixels; the width by default" }, "view": { "type": "array", "items": { "type": "number" }, "description": "x0, y0, x1, y1" }, "background": { "type": "string", "description": "#rrggbb; white by default" }, "ms": { "type": "integer", "description": "milliseconds a frame; 80 by default" }, "repeat": { "type": "boolean", "description": "true by default" }, "frames": { "type": "array", "items": { "type": "object", "properties": { "keep": { "type": "array" }, "draw": { "type": "array" }, "ms": { "type": "integer" }, "turn": { "type": "number", "description": "degrees anticlockwise" }, "about": { "type": "array", "items": { "type": "number" } } } } }, "stills": { "type": "array", "items": { "type": "object", "properties": { "frame": { "type": "integer" }, "path": { "type": "string" } } } } }, "required": ["path", "view", "frames"] }
        },
        {
            "name": "measuring_sheet",
            "description": "Writes the printable measuring sheet as a PDF: a light 10 mm grid with four bullseye marks in the corners (the origin's double-ringed, with dots beside it that encode the sheet size) and a 100 mm bar to check the print. Print it at 100 %, lay parts on it, photograph it straight down with all four marks in view, and measure_photo reads sizes off the picture. With `tiles` (\"2x2\", \"1x1\", \"3x2\"), a measuring field instead: a page per tile that cut and tape into one big sheet carrying a lattice of marks 50 mm apart, each mark's dots saying where it is, so a photograph needs any four marks rather than the corners, and parts may lie across marks. Prefer the field for anything bigger than a hand, for a turntable, or when parts will cover the corners; \"1x1\" is a single page with the same marks.",
            "inputSchema": { "type": "object", "properties": { "path": { "type": "string" }, "sheet": { "type": "string", "description": "Letter (default), A4, A3, A2 or Tabloid" }, "tiles": { "type": "string", "description": "Tiles across by up for a measuring field, like 2x2; absent for the single classic sheet" } }, "required": ["path"] }
        },
        {
            "name": "measure_photo",
            "description": "Measures a photograph (JPEG or PNG) of parts lying on the printed measuring sheet or field: finds the marks (a field needs any four of its coded marks, in two columns and two rows; the classic sheet all four corners), squares the picture up onto the sheet's millimetres, and reports every dark shape on the grid as a part with its bounding box, area, centroid, outline and any holes (with their diameters), all in millimetres from the origin mark, x right, y up. Returns the squared-up picture with the grid and the parts drawn on it, so a feature can be named by where it sits; `out` also writes that picture. Good to a fraction of a millimetre on flat things photographed straight down; heights shift edges by parallax, so ask for a caliper reading for anything that matters and use the picture to say which. `sketch: true` adds a sketch on the current document's tab (doc, tab) with the outlines as lines and the holes as circles, ready to extrude. The sheet size is read from the dots by the origin mark; `sheet` is the fallback for a print without them. A print is rarely exactly 100 %: `reference` names a thing of known size on the sheet, and the print scale is read from it and every size corrected: 'rule' for a steel rule with millimetre graduations (its ticks are read; an inch edge is told apart), 'bars 10' for a forensic photo scale with alternating 10 mm black and white bars, 'disc 24.26' or a US coin by name (quarter, nickel, dime, penny) for a round object. A phone picture in which the sheet fills the frame resolves the ticks. With 'rule' the sheet is optional: a flatbed scan of parts and a rule, no sheet, is measured in the picture's own frame (origin bottom-left).",
            "inputSchema": { "type": "object", "properties": { "path": { "type": "string" }, "sheet": { "type": "string", "description": "Fallback when the picture carries no size code: A4, A3, A2, Letter or Tabloid" }, "reference": { "type": "string", "description": "A known size in the picture: 'rule' (a steel rule's mm graduations; works without the sheet in a flat scan), 'bars <mm>' (a photo scale's alternating blocks), 'disc <mm>', or quarter, nickel, dime, penny" }, "out": { "type": "string" }, "sketch": { "type": "boolean" }, "doc": doc_prop, "tab": tab_prop }, "required": ["path"] }
        },
        {
            "name": "export",
            "description": "Writes a tab's bodies as STL or STEP to a file path; or as DXF: the bodies' visible edges seen from `view` (top by default; the same names as screenshot) at 1:1 in millimetres, a template to print or a profile to cut, `hidden: true` adding hidden lines dashed on their own layer; or as PDF (`scale` forces the drawing scale, 1 for a template to print at 100 %, refused when the views do not fit the sheet): a shop drawing sheet with the `views` (front, top, right, iso by default; also section, a cut parallel to the front view, and section-side, parallel to the right view, each taking @<mm> for where the cut goes, through the middle otherwise: cut faces hatched, SECTION A-A captioned, the cutting plane traced with arrows on the top view; and '<view> of <names>', e.g. 'right of lug' or 'front of rib 1; rib 2': a standard view of only the bodies whose names contain one of the ;-separated texts, drawn alone and captioned) laid out third angle on `sheet` (A4 by default; A3, A2, Letter, Tabloid) at the largest standard scale that fits, overall dimensions, and on a sheet of one part hidden lines dashed and diameter callouts for holes seen end-on; on an assembly a balloon per item (on the isometric view, or the sheet's only standard view when it has no isometric) and a parts list (`parts: false` to leave them off), where a sub-assembly instance is one item with its own sheet on its own tab; `hidden` forces hidden lines on or off (on, a section also shows what lies behind its cut, dashed); `window` 'x0,y0,z0,x1,y1,z1' (mm) is a detail window: every view is clipped to that box and framed by it, so one corner of a large assembly comes out at a scale that reads; `note` goes on the title block. `body` (a body's name or index from the report) writes that one body alone to STL or STEP, for a part to print.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop, "tab": tab_prop, "format": { "type": "string", "enum": ["stl", "step", "dxf", "pdf"] }, "path": { "type": "string" }, "view": { "type": "string" }, "hidden": { "type": "boolean" }, "body": { "type": "string" }, "views": { "type": "array", "items": { "type": "string" } }, "sheet": { "type": "string" }, "scale": { "type": "number" }, "parts": { "type": "boolean" }, "note": { "type": "string" }, "explode": { "type": "number" }, "window": { "type": "string" } }, "required": ["format", "path"] }
        },
        {
            "name": "document_url",
            "description": "The browser URL of the document on the server, where a person sees every applied op live.",
            "inputSchema": { "type": "object", "properties": { "doc": doc_prop } }
        }
    ])
}

#[cfg(test)]
mod tests {
    #[test]
    fn view_names_keep_the_case_of_the_bodies_after_of() {
        assert_eq!(super::sheet_view_name(" Front "), "front");
        assert_eq!(
            super::sheet_view_name("Section-Side@12.5"),
            "section-side@12.5"
        );
        assert_eq!(
            super::sheet_view_name("Right of panel B / lug_1; panel B / bushing 1"),
            "right of panel B / lug_1; panel B / bushing 1"
        );
    }

    use super::*;

    fn local_server(dir: &std::path::Path) -> Server {
        let path = dir.join("part.okpart");
        let (backend, current) =
            Backend::from_args(&["--file".into(), path.display().to_string()]).unwrap();
        Server::new((backend, current))
    }

    fn call(server: &mut Server, id: u64, method: &str, params: Value) -> Value {
        let line =
            json!({ "jsonrpc": "2.0", "id": id, "method": method, "params": params }).to_string();
        serde_json::from_str(&server.handle_line(&line).unwrap()).unwrap()
    }

    fn tool_text(server: &mut Server, name: &str, args: Value) -> (bool, String) {
        let r = call(
            server,
            1,
            "tools/call",
            json!({ "name": name, "arguments": args }),
        );
        let err = r["result"]["isError"].as_bool().unwrap_or(false);
        (
            err,
            r["result"]["content"][0]["text"]
                .as_str()
                .unwrap()
                .to_string(),
        )
    }

    #[test]
    fn a_model_builds_a_part_through_the_tools() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let init = call(
            &mut server,
            1,
            "initialize",
            json!({ "protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": { "name": "test", "version": "0" } }),
        );
        assert_eq!(init["result"]["protocolVersion"], PROTOCOL);
        assert!(server
            .handle_line(
                &json!({ "jsonrpc": "2.0", "method": "notifications/initialized" }).to_string()
            )
            .is_none());
        let tools = call(&mut server, 2, "tools/list", json!({}));
        let names: Vec<&str> = tools["result"]["tools"]
            .as_array()
            .unwrap()
            .iter()
            .map(|t| t["name"].as_str().unwrap())
            .collect();
        assert!(names.contains(&"apply") && names.contains(&"report") && names.contains(&"export"));
        let (err, reference) = tool_text(&mut server, "offkilter_reference", json!({}));
        assert!(!err && reference.contains("add_extrude"));
        let (err, created) =
            tool_text(&mut server, "create_document", json!({ "name": "Bracket" }));
        assert!(!err, "{created}");
        assert!(created.contains("Bracket.okpart"));
        // Bare ops are wrapped for the first tab; results name what they made.
        let (err, applied) = tool_text(
            &mut server,
            "apply",
            json!({ "ops": [
            { "type": "add_sketch", "plane": { "type": "standard", "base": "top", "offset": 0 }, "name": "Base" },
            { "type": "sketch", "id": 1, "op": { "type": "add_rectangle", "a": { "x": 0, "y": 0 }, "b": { "x": 40, "y": 20 } } },
            { "type": "add_extrude", "sketch": 1, "depth": 5, "name": "Plate" }
        ] }),
        );
        assert!(!err, "{applied}");
        assert!(applied.contains("op 0: ok (feature 1)"), "{applied}");
        assert!(applied.contains("op 2: ok (feature 2)"), "{applied}");
        assert!(applied.contains("volume 4000.000"), "{applied}");
        assert!(
            applied.contains("face ref {feature: 2, local: 1, part: 0}"),
            "{applied}"
        );
        // A hole on the top face, through all: the report shows the cylinder.
        let (err, applied) = tool_text(
            &mut server,
            "apply",
            json!({ "ops": [
            { "type": "add_sketch", "plane": { "type": "face", "face": { "feature": 2, "local": 1, "part": 0 }, "offset": 0 }, "name": "Centres" },
            { "type": "sketch", "id": 3, "op": { "type": "add_point", "pos": { "x": 20, "y": 10 } } },
            { "type": "add_hole", "sketch": 3, "diameter": 6, "through_all": true, "name": "Hole" }
        ] }),
        );
        assert!(!err, "{applied}");
        assert!(applied.contains("cylinder hole r 3.000"), "{applied}");
        // A bad op stops the batch and says which one; the earlier ones stay.
        let (err, applied) = tool_text(
            &mut server,
            "apply",
            json!({ "ops": [
            { "type": "add_variable", "name": "w", "expression": "40" },
            { "type": "delete_feature", "id": 99 }
        ] }),
        );
        assert!(!err, "{applied}");
        assert!(applied.contains("ERROR: op 1 failed"), "{applied}");
        assert!(applied.contains("#w = 40"), "{applied}");
        let (err, report) = tool_text(&mut server, "report", json!({ "detail": "full" }));
        assert!(!err);
        let full: Value = serde_json::from_str(&report).unwrap();
        assert_eq!(full["features"].as_array().unwrap().len(), 5);
        let stl = dir.join("out.stl");
        let (err, exported) = tool_text(
            &mut server,
            "export",
            json!({ "format": "stl", "path": stl.display().to_string() }),
        );
        assert!(!err && exported.starts_with("wrote "), "{exported}");
        assert!(std::fs::metadata(&stl).unwrap().len() > 84);
        let shot = dir.join("shot.png");
        let r = call(
            &mut server,
            7,
            "tools/call",
            json!({ "name": "screenshot", "arguments": { "view": "iso", "section": "z:2", "width": 96, "height": 64, "path": shot.display().to_string() } }),
        );
        let content = r["result"]["content"].as_array().unwrap();
        assert_eq!(content[0]["type"], "image");
        assert_eq!(content[0]["mimeType"], "image/png");
        assert!(
            content[1]["text"].as_str().unwrap().contains("iso view"),
            "{}",
            r
        );
        let png = std::fs::read(&shot).unwrap();
        let image = ok_render::from_png(&png).unwrap();
        assert_eq!((image.width, image.height), (96, 64));
        assert_eq!(base64(&png[..4]), "iVBORw==");
        assert_eq!(base64(&png), content[0]["data"].as_str().unwrap());
        let (err, text) = tool_text(&mut server, "screenshot", json!({ "view": "sideways" }));
        assert!(err && text.contains("unknown view"), "{text}");
        let r = call(
            &mut server,
            8,
            "tools/call",
            json!({ "name": "screenshot", "arguments": { "view": "top", "fit": "0,0,0,5,5,5", "width": 32, "height": 32 } }),
        );
        assert!(
            r["result"]["content"][1]["text"]
                .as_str()
                .unwrap()
                .contains("fitted to 0,0,0,5,5,5"),
            "{r}"
        );
        let (err, text) = tool_text(&mut server, "screenshot", json!({ "fit": "1,2" }));
        assert!(err && text.contains("x0,y0,z0,x1,y1,z1"), "{text}");
        let step = dir.join("out.step");
        let (err, _) = tool_text(
            &mut server,
            "export",
            json!({ "format": "step", "path": step.display().to_string() }),
        );
        assert!(!err);
        assert!(std::fs::read_to_string(&step)
            .unwrap()
            .contains("MANIFOLD_SOLID_BREP"));
        // The plate from above as a DXF: four edges and the hole's circle.
        let dxf = dir.join("plan.dxf");
        let (err, text) = tool_text(
            &mut server,
            "export",
            json!({ "format": "dxf", "view": "top", "path": dxf.display().to_string() }),
        );
        assert!(!err && text.contains("view top"), "{text}");
        let plan = std::fs::read_to_string(&dxf).unwrap();
        assert_eq!(plan.matches("\nLINE\n").count(), 4, "{plan}");
        assert_eq!(plan.matches("\nCIRCLE\n").count(), 1, "{plan}");
        let (err, text) = tool_text(
            &mut server,
            "export",
            json!({ "format": "dxf", "view": "behind", "path": dxf.display().to_string() }),
        );
        assert!(err && text.contains("unknown view"), "{text}");
        // A shop drawing sheet: the plate's sizes and its hole called out.
        let pdf = dir.join("sheet.pdf");
        let (err, text) = tool_text(
            &mut server,
            "export",
            json!({ "format": "pdf", "views": ["front", "top"], "sheet": "Letter", "note": "checked", "path": pdf.display().to_string() }),
        );
        assert!(
            !err && text.contains("Letter sheet, views front, top"),
            "{text}"
        );
        let sheet = std::fs::read(&pdf).unwrap();
        assert!(sheet.starts_with(b"%PDF-1.4"));
        let sheet = ok_sheet::pdf::inflated(&sheet);
        assert!(
            sheet.contains("\\330") && sheet.contains("(checked \\267 offkilter) Tj"),
            "{sheet}"
        );
        let (err, text) = tool_text(
            &mut server,
            "export",
            json!({ "format": "pdf", "sheet": "b5", "path": pdf.display().to_string() }),
        );
        assert!(err && text.contains("unknown sheet"), "{text}");
        // The sketch on the plate's top face was written with a bare
        // reference; the document stores it with the piece's neighbours.
        let stored = ok_model::Document::from_json(
            &std::fs::read_to_string(dir.join("Bracket.okpart")).unwrap(),
        )
        .unwrap();
        let on_face = stored
            .studio(ok_model::TabId(1))
            .unwrap()
            .features()
            .iter()
            .find_map(|f| match &f.kind {
                ok_model::FeatureKind::Sketch(sf) => match &sf.plane {
                    ok_model::PlaneRef::Face { face, .. } => Some(*face),
                    _ => None,
                },
                _ => None,
            })
            .expect("a sketch on a face");
        assert!(on_face.has_near(), "neighbours attached: {on_face:?}");
        // The exported STEP imports back as a mesh body of its own.
        let (err, imported) = tool_text(
            &mut server,
            "import",
            json!({ "path": step.display().to_string() }),
        );
        assert!(
            !err && imported.starts_with("imported 1 body"),
            "{imported}"
        );
        assert!(imported.contains("Part 1 ("), "{imported}");
        let (err, text) = tool_text(&mut server, "import", json!({ "path": "/nonexistent.stl" }));
        assert!(err && text.contains("could not read"), "{text}");
        // The file on disk carries everything.
        let text = std::fs::read_to_string(dir.join("Bracket.okpart")).unwrap();
        assert_eq!(
            ok_model::Document::from_json(&text)
                .unwrap()
                .studio(ok_model::TabId(1))
                .unwrap()
                .features()
                .len(),
            6,
            "five features and the imported mesh"
        );
        let unknown = call(&mut server, 9, "no/such", json!({}));
        assert_eq!(unknown["error"]["code"], -32601);
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn the_spectre_tile_comes_back_centred_with_its_circle() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-tile-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let (err, text) = tool_text(
            &mut server,
            "spectre_tile",
            json!({ "edge": 9.0, "curve": "arc", "bulge": 0.3, "bit": 4.7625, "gap": 0.7 }),
        );
        assert!(!err, "{text}");
        let v: Value = serde_json::from_str(&text).unwrap();
        let outline = v["outline"].as_array().unwrap();
        assert!(outline.len() > 50, "{}", outline.len());
        let radius = v["radius"].as_f64().unwrap();
        assert!(radius > 20.0 && radius < 25.0, "{radius}");
        assert!((v["across"].as_f64().unwrap() - 2.0 * radius).abs() < 1e-9);
        let far = outline
            .iter()
            .map(|q| (q[0].as_f64().unwrap().powi(2) + q[1].as_f64().unwrap().powi(2)).sqrt())
            .fold(0.0, f64::max);
        assert!((far - radius).abs() < 1e-6, "{far} vs {radius}");
        let area = v["area"].as_f64().unwrap();
        let tile = v["tile_area"].as_f64().unwrap();
        assert!(area > 0.9 * tile && area < tile, "{area} of {tile}");
        let (err, text) = tool_text(
            &mut server,
            "spectre_tile",
            json!({ "edge": 8.0, "bit": 4.7625 }),
        );
        assert!(err && text.contains("tightest radius"), "{text}");
        let (err, text) = tool_text(&mut server, "spectre_tile", json!({ "curve": "arc" }));
        assert!(err && text.contains("needs edge"), "{text}");
        let _ = std::fs::remove_dir_all(&dir);
    }

    /// The flat layout is the feature's: the same pieces as add_spectre
    /// makes bodies of, piece for body, with no document touched; whole
    /// tiles stand past the board and are all one area (to the
    /// rounding of twelve ways of faceting the one curve); clipped, the
    /// pieces fill the board less the gaps and none passes its edge.
    #[test]
    fn the_spectre_layout_is_the_features_pieces_flat() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-layout-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let base = json!({ "width": 95.25, "height": 95.25, "edge": 9.0, "gap": 0.7,
            "curve": "ellipse", "bulge": 0.4, "bit": 3.175 });
        let with = |whole: bool| {
            let mut a = base.clone();
            a["whole"] = json!(whole);
            a
        };
        let (err, text) = tool_text(&mut server, "spectre_layout", with(true));
        assert!(!err, "{text}");
        let whole: Value = serde_json::from_str(&text).unwrap();
        let pieces = whole["pieces"].as_array().unwrap();
        assert_eq!(pieces.len(), 25);
        assert_eq!(whole["tiles"], 25);
        let areas: Vec<f64> = pieces.iter().map(|p| p["area"].as_f64().unwrap()).collect();
        for a in &areas {
            assert!(
                (a - areas[0]).abs() < 2e-3 * areas[0],
                "{a} vs {}",
                areas[0]
            );
        }
        assert!(pieces.iter().all(|p| p["whole"] == true));
        // The tiles stand past the board on every side, in its millimetres.
        let b = &whole["box"];
        assert!(b[0][0].as_f64().unwrap() < -5.0 && b[0][1].as_f64().unwrap() < -5.0);
        assert!(b[1][0].as_f64().unwrap() > 100.0 && b[1][1].as_f64().unwrap() > 100.0);
        // Twelve ways round and one hand.
        for p in pieces {
            let turn = p["turn"].as_f64().unwrap();
            assert!((turn / 30.0 - (turn / 30.0).round()).abs() < 1e-6, "{turn}");
            assert_eq!(p["mirrored"], pieces[0]["mirrored"]);
        }
        let (err, text) = tool_text(&mut server, "spectre_layout", with(false));
        assert!(!err, "{text}");
        let cut: Value = serde_json::from_str(&text).unwrap();
        let cut_pieces = cut["pieces"].as_array().unwrap();
        let wood: f64 = cut_pieces.iter().map(|p| p["area"].as_f64().unwrap()).sum();
        assert!(
            wood > 0.8 * 95.25 * 95.25 && wood < 0.92 * 95.25 * 95.25,
            "{wood}"
        );
        for p in cut_pieces {
            for q in p["outline"].as_array().unwrap() {
                let (x, y) = (q[0].as_f64().unwrap(), q[1].as_f64().unwrap());
                assert!((-1e-9..=95.25 + 1e-9).contains(&x) && (-1e-9..=95.25 + 1e-9).contains(&y));
            }
        }
        // A whole piece of the clipped board is the same tile, in the same
        // place, as in the layout that keeps them all whole.
        let inner: Vec<&Value> = cut_pieces.iter().filter(|p| p["whole"] == true).collect();
        assert!(!inner.is_empty() && inner.len() < cut_pieces.len());
        for p in &inner {
            let twin = pieces
                .iter()
                .find(|w| w["tile"] == p["tile"])
                .expect("the tile is in the whole layout");
            let (a, b) = (&p["outline"][0], &twin["outline"][0]);
            assert!((a[0].as_f64().unwrap() - b[0].as_f64().unwrap()).abs() < 1e-9);
            assert!((a[1].as_f64().unwrap() - b[1].as_f64().unwrap()).abs() < 1e-9);
            assert!((p["area"].as_f64().unwrap() - areas[0]).abs() < 2e-3 * areas[0]);
        }
        // And the same pieces as the feature's bodies: one body a piece, its top the piece's area.
        tool_text(&mut server, "create_document", json!({ "name": "layout" }));
        let mut op = with(false);
        op["type"] = json!("add_spectre");
        op["plane"] = json!({ "type": "standard", "base": "top", "offset": 0 });
        op["thickness"] = json!(2.0);
        let (err, text) = tool_text(&mut server, "apply", json!({ "ops": [op] }));
        assert!(!err, "{text}");
        let (err, text) = tool_text(&mut server, "report", json!({ "detail": "full" }));
        assert!(!err, "{text}");
        let start = text.find('{').unwrap();
        let report: Value = serde_json::from_str(&text[start..]).unwrap();
        let bodies = report["bodies"].as_array().unwrap();
        assert_eq!(bodies.len(), cut_pieces.len());
        for (body, piece) in bodies.iter().zip(cut_pieces) {
            let volume = body["volume"].as_f64().unwrap();
            let area = piece["area"].as_f64().unwrap();
            assert!(
                (volume / 2.0 - area).abs() < 1e-6 * area,
                "{volume} vs {area}"
            );
        }
        let (err, text) = tool_text(&mut server, "spectre_layout", json!({ "edge": 9.0 }));
        assert!(err && text.contains("needs width"), "{text}");
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn the_spectre_prisms_tool_finds_the_five_prisms_of_five_sixteenths_of_a_circle() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-prisms-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let (err, text) = tool_text(
            &mut server,
            "spectre_prisms",
            json!({ "edge": 10.56, "curve": "arc", "bulge": 0.2673, "gap": 0.7 }),
        );
        assert!(!err, "{text}");
        let v: Value = serde_json::from_str(&text).unwrap();
        let prisms = v["prisms"].as_array().unwrap();
        assert_eq!(prisms.len(), 5);
        assert_eq!(v["clean"], true);
        assert!(
            (v["radius"].as_f64().unwrap() - 6.35).abs() < 0.02,
            "{}",
            v["radius"]
        );
        assert!((v["limit"].as_f64().unwrap() - 124.0).abs() < 0.5);
        // the stick profiles together are the eroded tile
        let area = |pts: &[Value]| -> f64 {
            let n = pts.len();
            (0..n)
                .map(|i| {
                    let (a, b) = (&pts[i], &pts[(i + 1) % n]);
                    a[0].as_f64().unwrap() * b[1].as_f64().unwrap()
                        - b[0].as_f64().unwrap() * a[1].as_f64().unwrap()
                })
                .sum::<f64>()
                / 2.0
        };
        let profiles: f64 = prisms
            .iter()
            .flat_map(|p| p["profile"].as_array().unwrap().iter())
            .map(|o| area(o.as_array().unwrap()).abs())
            .sum();
        assert!(
            (profiles - v["master_area"].as_f64().unwrap()).abs() < 0.5,
            "{profiles} vs {}",
            v["master_area"]
        );
        assert!(prisms
            .iter()
            .all(|p| p["shoulders"] == true && p["convex"] == true));
        // the same cuts given back read the same
        let (err, text) = tool_text(
            &mut server,
            "spectre_prisms",
            json!({ "edge": 10.56, "bulge": 0.2673, "cuts": v["cuts"] }),
        );
        assert!(!err, "{text}");
        let w: Value = serde_json::from_str(&text).unwrap();
        assert_eq!(w["prisms"].as_array().unwrap().len(), 5);
        // the ogee's quarter-circle S
        let (err, text) = tool_text(
            &mut server,
            "spectre_prisms",
            json!({ "edge": 11.3, "curve": "ogee" }),
        );
        assert!(!err, "{text}");
        let o: Value = serde_json::from_str(&text).unwrap();
        assert_eq!(o["prisms"].as_array().unwrap().len(), 5);
        assert!(o["bits"].as_str().unwrap().contains("ogee"));
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn the_spectre_sticks_plan_comes_back_with_five_sticks() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-sticks-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let (err, text) = tool_text(&mut server, "spectre_sticks", json!({}));
        assert!(!err, "{text}");
        let v: Value = serde_json::from_str(&text).unwrap();
        let sticks = v["sticks"].as_array().unwrap();
        assert_eq!(sticks.len(), 5);
        assert!((v["radius"].as_f64().unwrap() - 6.35).abs() < 0.02);
        assert!(v["bits"].as_str().unwrap().contains("roundover"));
        let first = &sticks[0];
        assert!(first["saw"].as_array().unwrap().len() >= 3);
        assert!(first["saw"][0]["before"][0].is_array());
        assert_eq!(first["router"][0]["kind"], "flute");
        let (err, text) = tool_text(&mut server, "spectre_sticks", json!({ "bulge": 0.15 }));
        assert!(err && text.contains("45"), "{text}");
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn the_spectre_saw_program_comes_back_with_its_ten_cuts() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-saw-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let (err, text) = tool_text(
            &mut server,
            "spectre_saw",
            json!({ "edge": 9.0, "gap": 0.7, "kerf": 3.175 }),
        );
        assert!(!err, "{text}");
        let v: Value = serde_json::from_str(&text).unwrap();
        let cuts = v["cuts"].as_array().unwrap();
        assert_eq!(cuts.len(), 10);
        assert_eq!(cuts[0]["kind"], "through");
        assert_eq!(cuts[2]["kind"], "rabbet");
        assert_eq!(cuts[2]["corner"], 1);
        assert!(cuts[0]["before"][0].is_array());
        assert!(cuts[0]["shift"].is_array());
        assert!(v["height"].as_f64().unwrap() > 40.0);
        assert!(v["left"].as_f64().unwrap() < 1e-6);
        assert!(v["thickness"].as_f64().unwrap() > 36.0);
        let (err, text) = tool_text(
            &mut server,
            "spectre_saw",
            json!({ "edge": 9.0, "bias": -1.0 }),
        );
        assert!(err && text.contains("bias"), "{text}");
        let (err, text) = tool_text(&mut server, "spectre_saw", json!({}));
        assert!(err && text.contains("needs edge"), "{text}");
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn the_measuring_field_is_printed_as_tiles_and_a_photograph_of_it_read() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-field-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let (err, created) = tool_text(&mut server, "create_document", json!({ "name": "Field" }));
        assert!(!err, "{created}");
        let pdf = dir.join("field.pdf");
        let (err, text) = tool_text(
            &mut server,
            "measuring_sheet",
            json!({ "path": pdf.display().to_string(), "tiles": "2x2" }),
        );
        assert!(
            !err && text.contains("Letter 2x2 measuring field") && text.contains("4 pages"),
            "{text}"
        );
        assert!(text.contains("467 x 354 mm with 9 x 7 marks"), "{text}");
        let sheet = ok_sheet::pdf::inflated(&std::fs::read(&pdf).unwrap());
        assert!(sheet.contains("/Count 4") && sheet.contains("tile 3 of 4, column 1 row 2"));
        let (err, text) = tool_text(
            &mut server,
            "measuring_sheet",
            json!({ "path": pdf.display().to_string(), "tiles": "4x1" }),
        );
        assert!(err && text.contains("count to 16"), "{text}");
        // A photograph of the middle of the field with a plate across a mark.
        let field = ok_photo::Field::new(ok_photo::SheetSize::Letter, 2, 2).unwrap();
        let raster = ok_photo::field_image(
            &field,
            5.0,
            &ok_photo::Scene {
                rects: vec![[70.0, 85.0, 134.0, 123.0]],
                discs: vec![[227.0, 172.0, 12.5]],
                holes: vec![
                    [77.0, 104.0, 3.25],
                    [127.0, 104.0, 3.25],
                    [227.0, 172.0, 5.0],
                ],
                ..ok_photo::Scene::default()
            },
        );
        let scan = ok_photo::photograph(
            &raster,
            [
                [-300.0, -500.0],
                [2500.0, -300.0],
                [2300.0, 1900.0],
                [-100.0, 2100.0],
            ],
            2000,
            1500,
        );
        let photo = dir.join("field-scan.png");
        std::fs::write(&photo, ok_render::to_png(&scan)).unwrap();
        let r = call(
            &mut server,
            3,
            "tools/call",
            json!({ "name": "measure_photo", "arguments": { "path": photo.display().to_string() } }),
        );
        assert_eq!(r["result"]["isError"], Value::Null, "{r}");
        let content = r["result"]["content"].as_array().unwrap();
        let caption = content[1]["text"].as_str().unwrap();
        assert!(caption.starts_with("Measuring field: "), "{caption}");
        assert!(caption.contains("marks that read fitted"), "{caption}");
        assert!(caption.contains("Part 1: 64.0 x 38.0 mm"), "{caption}");
        assert!(caption.contains("round, 25.0 mm across"), "{caption}");
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn a_flip_book_is_written_as_a_gif_and_its_stills_as_pngs() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-flipbook-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let (gif, png) = (dir.join("made.gif"), dir.join("last.png"));
        // a blank, a cut taken out of it and kept, and the next cut shown over it
        let square =
            |x: f64, y: f64, s: f64| json!([[x, y], [x + s, y], [x + s, y + s], [x, y + s]]);
        let book = json!({
            "path": gif.display().to_string(), "width": 120, "view": [0, 0, 60, 60], "ms": 50,
            "frames": [
                { "keep": [{ "points": square(10.0, 10.0, 40.0), "fill": "#e2be8a" }], "ms": 400 },
                { "draw": [{ "points": square(10.0, 10.0, 10.0), "fill": "#1f4fd8" }] },
                { "keep": [{ "points": square(10.0, 10.0, 10.0), "fill": "#ffffff" }],
                  "draw": [{ "points": square(40.0, 40.0, 10.0), "fill": "#1f4fd8" },
                           { "points": square(10.0, 10.0, 10.0), "stroke": "#8fa7ec", "width": 2 }] },
                {}
            ],
            "stills": [{ "frame": 3, "path": png.display().to_string() }]
        });
        let (err, text) = tool_text(&mut server, "flipbook", book.clone());
        assert!(
            !err && text.contains("120 x 120, 4 frames") && text.contains("1 stills"),
            "{text}"
        );
        let mut seen = Vec::new();
        let (w, h, n) =
            ok_render::flipbook::read_gif(&std::fs::read(&gif).unwrap(), |_, image, ms| {
                // the blank's middle, the first cut's place, the second cut's place
                seen.push((
                    image.pixel(60, 60),
                    image.pixel(30, 90),
                    image.pixel(90, 30),
                    ms,
                ));
            })
            .unwrap();
        assert_eq!((w, h, n), (120, 120, 4));
        let (tan, blue, white) = (
            ok_render::Rgb(0xe2, 0xbe, 0x8a),
            ok_render::Rgb(0x1f, 0x4f, 0xd8),
            ok_render::Rgb(255, 255, 255),
        );
        assert_eq!(
            seen,
            vec![
                (tan, tan, tan, 400),
                (tan, blue, tan, 50),
                (tan, white, blue, 50),
                (tan, white, tan, 50)
            ]
        );
        // the still is the last frame: what is kept, and nothing that was only drawn
        let last = ok_render::from_png(&std::fs::read(&png).unwrap()).unwrap();
        assert_eq!(
            (last.pixel(60, 60), last.pixel(30, 90), last.pixel(90, 30)),
            (tan, white, tan)
        );
        // what is left of the blank is its 40 x 40 less one 10 x 10, at two pixels to a unit
        let left = last
            .data
            .chunks_exact(3)
            .filter(|c| c == &[0xe2, 0xbe, 0x8a])
            .count();
        assert_eq!(left, 4 * (1600 - 100));
        // The same blank and cut with the second frame turned half round about the blank's middle: the cut that was
        // rubbed out of one corner is in the opposite corner, and a shape marked still has not moved.
        let turned = json!({
            "path": gif.display().to_string(), "width": 120, "view": [0, 0, 60, 60],
            "frames": [
                { "keep": [{ "points": square(10.0, 10.0, 40.0), "fill": "#e2be8a" }, { "points": square(10.0, 10.0, 10.0), "fill": "#ffffff" }] },
                { "turn": 180, "about": [30, 30], "draw": [{ "points": square(0.0, 0.0, 6.0), "fill": "#1f4fd8", "still": true }] }
            ]
        });
        let (err, text) = tool_text(&mut server, "flipbook", turned);
        assert!(!err && text.contains("2 frames"), "{text}");
        let mut corners = Vec::new();
        ok_render::flipbook::read_gif(&std::fs::read(&gif).unwrap(), |_, image, _| {
            // (15, 15), (45, 45) and (3, 3) in the book's units
            corners.push((
                image.pixel(30, 90),
                image.pixel(90, 30),
                image.pixel(6, 114),
            ));
        })
        .unwrap();
        assert_eq!(corners, vec![(white, tan, white), (tan, white, blue)]);
        for (change, says) in [
            (json!({ "view": [0, 0, 60] }), "view"),
            (
                json!({ "frames": [{ "turn": 90, "about": [1] }] }),
                "about is [x, y]",
            ),
            (
                json!({ "frames": [{ "draw": [{ "points": [[0, 0], [1, 1]] }] }] }),
                "neither fill nor stroke",
            ),
            (
                json!({ "frames": [{ "draw": [{ "points": [[0, 0], [1, 1]], "fill": "tan" }] }] }),
                "#1f4fd8",
            ),
            (
                json!({ "stills": [{ "frame": 9, "path": "x.png" }] }),
                "one of the book's 4",
            ),
        ] {
            let mut bad = book.clone();
            for (k, v) in change.as_object().unwrap() {
                bad[k] = v.clone();
            }
            let (err, text) = tool_text(&mut server, "flipbook", bad);
            assert!(err && text.contains(says), "{text}");
        }
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn the_measuring_sheet_is_printed_and_a_photograph_of_it_read() {
        let dir = std::env::temp_dir().join(format!("ok-mcp-photo-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let mut server = local_server(&dir);
        let (err, created) = tool_text(&mut server, "create_document", json!({ "name": "Scan" }));
        assert!(!err, "{created}");
        let pdf = dir.join("sheet.pdf");
        let (err, text) = tool_text(
            &mut server,
            "measuring_sheet",
            json!({ "path": pdf.display().to_string(), "sheet": "Letter" }),
        );
        assert!(!err && text.contains("Letter measuring sheet"), "{text}");
        assert!(text.contains("229 x 166 mm apart"), "{text}");
        let sheet = ok_sheet::pdf::inflated(&std::fs::read(&pdf).unwrap());
        assert!(sheet.starts_with("%PDF-1.4") && sheet.contains("the bar below is 100 mm"));
        let (err, text) = tool_text(
            &mut server,
            "measuring_sheet",
            json!({ "path": "/nonexistent/x.pdf", "sheet": "b5" }),
        );
        assert!(err && text.contains("unknown sheet"), "{text}");
        // A scan of the sheet with a 50 x 30 plate (8 mm hole) and a 20 mm disc on it.
        let scan = ok_photo::sheet_image(
            ok_photo::SheetSize::Letter,
            5.0,
            &ok_photo::Scene {
                rects: vec![[40.0, 40.0, 90.0, 70.0]],
                discs: vec![[150.0, 100.0, 10.0]],
                holes: vec![[65.0, 55.0, 4.0]],
                print: 0.98,
                ..ok_photo::Scene::default()
            }
            .bars(120.0, 130.0, 10.0, 4),
        );
        let photo = dir.join("scan.png");
        std::fs::write(&photo, ok_render::to_png(&scan)).unwrap();
        let out = dir.join("measured.png");
        let r = call(
            &mut server,
            3,
            "tools/call",
            json!({ "name": "measure_photo", "arguments": {
                "path": photo.display().to_string(), "reference": "bars 10",
                "out": out.display().to_string(), "sketch": true } }),
        );
        assert_eq!(r["result"]["isError"], Value::Null, "{r}");
        let content = r["result"]["content"].as_array().unwrap();
        assert_eq!(content[0]["type"], "image");
        let caption = content[1]["text"].as_str().unwrap();
        assert!(
            caption.contains("Letter sheet (read from the dots by the origin mark)"),
            "{caption}"
        );
        assert!(
            caption.contains("Reference: a scale with 10 mm bars at (155, 132)")
                && caption.contains("printed at 98."),
            "{caption}"
        );
        assert!(
            caption.contains("Part 1: 50.") && caption.contains("from (40.0, "),
            "{caption}"
        );
        assert!(
            caption.contains("hole 8.0 mm across at (65.") && caption.contains(", round"),
            "{caption}"
        );
        assert!(
            caption.contains("Part 2: 20.0 x ") && caption.contains("centroid (150."),
            "{caption}"
        );
        assert!(caption.contains("; round, 20.0 mm across"), "{caption}");
        assert!(caption.contains("Sketch feature 1 on tab 1"), "{caption}");
        assert!(
            caption.contains("Rectified picture written to"),
            "{caption}"
        );
        let picture = ok_render::from_png(&std::fs::read(&out).unwrap()).unwrap();
        // The picture spans the marks in true millimetres: 98 % of nominal.
        let (lx, ly) = ok_photo::span(ok_photo::SheetSize::Letter);
        let near = |got: usize, want: f64| (got as f64 - want).abs() <= 3.0;
        assert!(
            near(picture.width, (lx * 0.98 + 30.0) * 4.0)
                && near(picture.height, (ly * 0.98 + 30.0) * 4.0),
            "{} x {}",
            picture.width,
            picture.height
        );
        // The outlines became a sketch: the plate's four lines, its hole, and the disc.
        let (err, report) = tool_text(&mut server, "report", json!({ "detail": "full" }));
        assert!(!err, "{report}");
        let full: Value = serde_json::from_str(&report).unwrap();
        let sketch = &full["sketches"][0];
        let kinds: Vec<&str> = sketch["entities"]
            .as_array()
            .unwrap()
            .iter()
            .filter_map(|e| e["type"].as_str())
            .collect();
        assert_eq!(
            kinds.iter().filter(|k| **k == "line").count(),
            4,
            "{sketch}"
        );
        assert_eq!(
            kinds.iter().filter(|k| **k == "circle").count(),
            2,
            "{sketch}"
        );
        assert_eq!(sketch["regions"], 3, "{sketch}");
        let blank = dir.join("blank.png");
        std::fs::write(
            &blank,
            ok_render::to_png(&ok_render::Image::new(
                300,
                200,
                ok_render::Rgb(255, 255, 255),
            )),
        )
        .unwrap();
        let (err, text) = tool_text(
            &mut server,
            "measure_photo",
            json!({ "path": blank.display().to_string() }),
        );
        assert!(err && text.contains("origin mark"), "{text}");
        let (err, text) = tool_text(
            &mut server,
            "measure_photo",
            json!({ "path": photo.display().to_string(), "reference": "tape" }),
        );
        assert!(err && text.contains("reference"), "{text}");
        // A flatbed scan with no sheet: a rule alone gives the scale.
        let scan = ok_photo::scan_image(
            120.0,
            80.0,
            300.0 / 25.4,
            &ok_photo::Scene {
                rects: vec![[10.0, 10.0, 40.0, 30.0]],
                rule: Some((10.0, 45.0, 100.0, 0.0)),
                ..ok_photo::Scene::default()
            },
        );
        let flat = dir.join("flat.png");
        std::fs::write(&flat, ok_render::to_png(&scan)).unwrap();
        let r = call(
            &mut server,
            4,
            "tools/call",
            json!({ "name": "measure_photo", "arguments": {
                "path": flat.display().to_string(), "reference": "rule" } }),
        );
        let caption = r["result"]["content"][1]["text"].as_str().unwrap();
        assert!(caption.contains("No sheet marks: a flat scan"), "{caption}");
        assert!(
            caption.contains("Rule: 101 ticks over 100 mm read at 11.81"),
            "{caption}"
        );
        assert!(
            caption.contains("Part 1: 30.0 x 20.") && caption.contains("from (10.0, "),
            "{caption}"
        );
        assert!(
            !caption.contains("Part 2"),
            "the rule is not a part: {caption}"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }
}

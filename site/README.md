# seekingabsurdity.com

The owner's site, served by GitHub Pages from this repository. It is
static: `build.py` copies `static/` and renders each paper from the
Markdown that lives beside its work, and the `Site` workflow
(`.github/workflows/pages.yml`) publishes the result on every push to
`main` that touches it.

```sh
pip install markdown
python3 site/build.py /tmp/site && python3 -m http.server -d /tmp/site
```

## Adding a piece

1. Add an entry to `PIECES` in `build.py`: its address (`slug`), the
   Markdown it is rendered from, a one-line description, and the name
   of its film if it has one. Pictures the Markdown refers to are
   copied with it.
2. Add it to the list in `static/index.html`, newest first.
3. Add the Markdown's path to `paths` in the workflow, so that editing
   the paper republishes it.

## Films

A film is too big to commit. It is an asset of the GitHub release
tagged `site-media`, under the name its piece gives in `PIECES`
(`worm-algebra.mp4`); a `.jpg` of the same name beside it is the still
shown before it plays. The workflow downloads the release's assets and
runs again whenever the release is edited. A piece whose film is not
there is published without it.

## One-time setup

- Repository Settings, Pages: Source "GitHub Actions"; Custom domain
  `seekingabsurdity.com`; "Enforce HTTPS" once the certificate is
  issued.
- DNS, at the registrar (Squarespace): four `A` records for the host
  `@`, to 185.199.108.153, 185.199.109.153, 185.199.110.153 and
  185.199.111.153, and a `CNAME` for `www` to `jcrigby.github.io`.
  Remove the registrar's own parking records for `@` and `www`.

The domain is set in the repository's settings and not by a `CNAME`
file: Pages ignores that file when a workflow does the publishing.

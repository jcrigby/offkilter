#!/usr/bin/env python3
"""Build seekingabsurdity.com into a directory of static files.

    python3 site/build.py <out-dir> [--media <dir>]

`static/` is copied as it is: the home page, the stylesheet, the 404
page. Each entry of PIECES is a paper kept as Markdown beside the work
it describes; it is rendered through `paper.html`, and the pictures it
refers to are copied beside it. A film is too big to commit, so it is
looked for in the media directory under the piece's `film` name (the
Pages workflow fills that directory from the `site-media` release) and
the page is built without it when it is not there.

Needs the `markdown` package and nothing else.
"""

import argparse
import html
import re
import shutil
from pathlib import Path

import markdown

SITE = Path(__file__).resolve().parent
REPO = SITE.parent
GITHUB = "https://github.com/jcrigby/offkilter/tree/main/"

PIECES = [
    {
        "slug": "worm-algebra",
        "source": "examples/puzzle-lock/worm-algebra.md",
        "description": "On mechanisms that push and will not be pushed, "
        "with eight theorems, one figure, one mango, and no applications.",
        "film": "worm-algebra.mp4",
        "film_caption": "The film of the paper. Five minutes, read in "
        "English by a German voice.",
    },
]

FILM = """<figure class="film">
<video controls preload="metadata" playsinline{poster} src="/media/{film}"></video>
<figcaption>{caption}</figcaption>
</figure>
"""


def build_piece(piece, out, media):
    source = REPO / piece["source"]
    text = source.read_text(encoding="utf-8")
    title = re.match(r"# (.+)", text).group(1).strip()
    body = markdown.markdown(text, extensions=["tables", "toc"])

    dest = out / piece["slug"]
    dest.mkdir(parents=True, exist_ok=True)

    # Pictures are named relative to the paper; keep them so.
    for src in re.findall(r'<img[^>]* src="([^"]+)"', body):
        if "://" in src or src.startswith("/"):
            continue
        picture = (source.parent / src).resolve()
        if REPO not in picture.parents:
            raise SystemExit(f"{piece['source']}: {src} is outside the checkout")
        (dest / src).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(picture, dest / src)

    film = ""
    name = piece.get("film")
    if name and media and (media / name).is_file():
        (out / "media").mkdir(exist_ok=True)
        shutil.copyfile(media / name, out / "media" / name)
        poster = ""
        still = Path(name).with_suffix(".jpg").name
        if (media / still).is_file():
            shutil.copyfile(media / still, out / "media" / still)
            poster = f' poster="/media/{still}"'
        film = FILM.format(
            film=name, poster=poster, caption=html.escape(piece["film_caption"])
        )
    elif name:
        print(f"  no {name} in the media directory: {piece['slug']} is built without its film")

    # The film goes under the title and its subtitle, above the abstract.
    head, sep, rest = body.partition("<h2")
    body = head + film + sep + rest

    page = (SITE / "paper.html").read_text(encoding="utf-8")
    for key, value in {
        "title": html.escape(title),
        "description": html.escape(piece["description"], quote=True),
        "slug": piece["slug"],
        "source_url": GITHUB + str(Path(piece["source"]).parent),
        "body": body,
    }.items():
        page = page.replace("{{" + key + "}}", value)
    (dest / "index.html").write_text(page, encoding="utf-8")
    print(f"  {piece['slug']}/ from {piece['source']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out", type=Path)
    parser.add_argument("--media", type=Path)
    args = parser.parse_args()

    shutil.copytree(SITE / "static", args.out, dirs_exist_ok=True)
    (args.out / ".nojekyll").touch()
    for piece in PIECES:
        build_piece(piece, args.out, args.media)


if __name__ == "__main__":
    main()

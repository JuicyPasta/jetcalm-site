"""Copy Jetcalm's pages from the pages repository into a site of their own.

usage: python mirror.py <checkout of juicypasta.github.io> <out folder>

The pages are written and built in JuicyPasta/juicypasta.github.io, under
jetcalm/, and are also served at https://juicypasta.github.io/jetcalm/, where
the apps and the store listings point for support and privacy. This puts the
same files at the root of https://jetcalm.app/:

  * every file of jetcalm/ is copied as it is, except the tests (test/ folders);
  * in text files, the pages' address on the old host becomes the new one
    (canonical links, hreflang, og: tags, JSON-LD), so a page that still names
    the old host there is right here. The data feed's address
    (.../jetcalm-data/...) is another thing and is left alone;
  * the pages in STAYS keep the old host as their canonical address: the
    stores link to them there;
  * sitemap.xml lists the Jetcalm pages of the source sitemap at the new
    address, robots.txt points to it, and the IndexNow key file of the source
    is copied so the new host can be announced with the same key.

Nothing is fetched and nothing is decided here: what the source has is what
the site gets. If a page would go out without a canonical link, or with one
that is not its own address here, nothing should be published.
"""
import re
import shutil
import sys
from pathlib import Path

OLD = "https://juicypasta.github.io/jetcalm"
NEW = "https://jetcalm.app"
# the pages' own address, with or without a path after it; never "jetcalm-data", the feed
PAGES = re.compile(re.escape(OLD) + r"(?![-\w])(/?)")
TEXT = {".html", ".xml", ".json", ".js", ".mjs", ".css", ".txt", ".webmanifest", ".svg"}
# canonical at the old host (the App Store and Google Play listings link to it there)
STAYS = {"privacy.html"}
CANONICAL = re.compile(r'<link rel="canonical" href="([^"]*)">')
KEY_FILE = re.compile(r"[0-9a-f]{32}\.txt")


def rewrite(text):
    """The pages' old address -> the new one: `.../jetcalm/x` -> `.../x`, and the address alone -> the site's root."""
    return PAGES.sub(NEW + "/", text)


def address(rel):
    """Where a file of the site is served: `de/flugangst/index.html` -> `https://jetcalm.app/de/flugangst/`."""
    path = rel.as_posix()
    if path == "index.html":
        path = ""
    elif path.endswith("/index.html"):
        path = path[: -len("index.html")]
    return f"{NEW}/{path}"


def sitemap(source_xml):
    """The <url> entries of the source sitemap that are Jetcalm's, at the new address (the pages in STAYS left out)."""
    urls = re.findall(r"<url>\s*<loc>(.*?)</loc>(?:\s*<lastmod>(.*?)</lastmod>)?\s*</url>", source_xml, flags=re.S)
    stay = {f"{NEW}/{name}" for name in STAYS}
    rows, seen = [], set()
    for loc, lastmod in urls:
        if not (PAGES.match(loc) or loc.startswith(NEW + "/")):
            continue
        new = rewrite(loc)
        if new in stay or new in seen:
            continue
        seen.add(new)
        rows.append(f"  <url><loc>{new}</loc>" + (f"<lastmod>{lastmod}</lastmod>" if lastmod else "") + "</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n"), len(rows)


def check(out):
    """Every page names its own address here as canonical (the old host's for STAYS). Returns what is wrong."""
    wrong = []
    for f in sorted(out.rglob("*.html")):
        rel = f.relative_to(out)
        found = CANONICAL.findall(f.read_text(encoding="utf-8"))
        want = f"{OLD}/{rel.as_posix()}" if rel.as_posix() in STAYS else address(rel)
        if found != [want]:
            wrong.append(f"{rel}: canonical {found or 'missing'}, should be {want}")
    return wrong


def mirror(source, out):
    source, out = Path(source), Path(out)
    pages = source / "jetcalm"
    if not (pages / "index.html").is_file():
        raise SystemExit(f"{pages}/index.html is not there: nothing is written")
    if out.exists():
        shutil.rmtree(out)
    files = changed = 0
    for f in sorted(p for p in pages.rglob("*") if p.is_file()):
        rel = f.relative_to(pages)
        if any(part.startswith(".") for part in rel.parts) or "test" in rel.parts[:-1]:
            continue
        to = out / rel
        to.parent.mkdir(parents=True, exist_ok=True)
        files += 1
        if f.suffix.lower() in TEXT and rel.as_posix() not in STAYS:
            text = f.read_text(encoding="utf-8")
            new = rewrite(text)
            changed += new != text
            to.write_text(new, encoding="utf-8")
        else:
            shutil.copyfile(f, to)
    xml, n = sitemap((source / "sitemap.xml").read_text(encoding="utf-8")) if (source / "sitemap.xml").is_file() else ("", 0)
    if n:
        (out / "sitemap.xml").write_text(xml, encoding="utf-8")
        (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {NEW}/sitemap.xml\n", encoding="utf-8")
    for key in sorted(source.glob("*.txt")):
        if KEY_FILE.fullmatch(key.name) and key.read_text(encoding="utf-8").strip() == key.stem:
            shutil.copyfile(key, out / key.name)
    (out / ".nojekyll").write_text("")
    wrong = check(out)
    if wrong:
        shutil.rmtree(out)
        raise SystemExit("nothing should be published:\n  " + "\n  ".join(wrong))
    return files, changed, n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    files, changed, n = mirror(sys.argv[1], sys.argv[2])
    print(f"{files} files, {changed} with the address rewritten, {n} pages in the sitemap")

"""mirror.py: the pages' address is rewritten, the feed's is not, privacy keeps the old host, the sitemap is Jetcalm's alone."""
import pytest

import mirror

OLD = "https://juicypasta.github.io/jetcalm"


def page(canonical, more=""):
    return f'<link rel="canonical" href="{canonical}">{more}'


def test_the_pages_address_becomes_the_new_one():
    assert mirror.rewrite(f'<link rel="canonical" href="{OLD}/">') == '<link rel="canonical" href="https://jetcalm.app/">'
    assert mirror.rewrite(f'hreflang="de" href="{OLD}/de/flugangst/"') == 'hreflang="de" href="https://jetcalm.app/de/flugangst/"'
    assert mirror.rewrite(f'"url":"{OLD}"') == '"url":"https://jetcalm.app/"'
    assert mirror.rewrite(f"{OLD}/icon.png") == "https://jetcalm.app/icon.png"
    assert mirror.rewrite(f"{OLD}/turbulence-forecast/?from=JFK&to=LHR") == "https://jetcalm.app/turbulence-forecast/?from=JFK&to=LHR"


def test_the_feed_and_other_sites_are_left_alone():
    for same in ["https://juicypasta.github.io/jetcalm-data/v1/", "https://juicypasta.github.io/jetcalm-data/flights/v1/",
                 "https://juicypasta.github.io/jetcalmx/", "https://juicypasta.github.io/latecup/",
                 "https://juicypasta.github.io/", "https://example.com/jetcalm/", "https://jetcalm.app/turbulence-map/",
                 "https://raw.githubusercontent.com/JuicyPasta/jetcalm-data/main/reports/latest.json",
                 "https://apps.apple.com/app/id6838153728?ct=web-forecast&amp;mt=8"]:
        assert mirror.rewrite(same) == same


def test_where_a_file_is_served():
    from pathlib import Path
    assert mirror.address(Path("index.html")) == "https://jetcalm.app/"
    assert mirror.address(Path("de/flugangst/index.html")) == "https://jetcalm.app/de/flugangst/"
    assert mirror.address(Path("privacy.html")) == "https://jetcalm.app/privacy.html"


def source(tmp_path):
    src = tmp_path / "src"
    (src / "jetcalm" / "turbulence-forecast" / "test").mkdir(parents=True)
    (src / "jetcalm" / "de" / "flugangst").mkdir(parents=True)
    # one page still names the old host, one already names the new one: both are right on the site
    (src / "jetcalm" / "index.html").write_text(page(f"{OLD}/", '<a href="privacy.html">Privacy</a>'))
    (src / "jetcalm" / "turbulence-forecast" / "index.html").write_text(
        page("https://jetcalm.app/turbulence-forecast/", '<script type="module" src="app.js"></script>'))
    (src / "jetcalm" / "de" / "flugangst" / "index.html").write_text(
        page(f"{OLD}/de/flugangst/", f'<meta property="og:image" content="{OLD}/icon.png">'))
    (src / "jetcalm" / "privacy.html").write_text(page(f"{OLD}/privacy.html", "<code>juicypasta.github.io/jetcalm-data</code>"))
    (src / "jetcalm" / "turbulence-forecast" / "app.js").write_text("const DATA_BASE = 'https://juicypasta.github.io/jetcalm-data/v1/';")
    (src / "jetcalm" / "turbulence-forecast" / "test" / "link.test.mjs").write_text("// a test, not a page")
    (src / "jetcalm" / "icon.png").write_bytes(b"\x89PNG\r\n")
    (src / "0123456789abcdef0123456789abcdef.txt").write_text("0123456789abcdef0123456789abcdef\n")
    (src / "notes.txt").write_text("not a key")
    (src / "sitemap.xml").write_text(
        "<urlset>\n  <url><loc>https://juicypasta.github.io/</loc><lastmod>2026-11-27</lastmod></url>\n"
        "  <url><loc>https://juicypasta.github.io/latecup/</loc></url>\n"
        f"  <url><loc>{OLD}/</loc><lastmod>2026-11-30</lastmod></url>\n"
        f"  <url><loc>{OLD}/turbulence-forecast/</loc><lastmod>2026-11-30</lastmod></url>\n"
        f"  <url><loc>{OLD}/de/flugangst/</loc></url>\n"
        f"  <url><loc>{OLD}/privacy.html</loc></url>\n</urlset>\n")
    return src


def test_a_folder_is_copied_with_its_sitemap(tmp_path):
    src, out = source(tmp_path), tmp_path / "out"
    files, changed, pages = mirror.mirror(src, out)
    assert (files, changed, pages) == (6, 2, 3)
    assert (out / "index.html").read_text().startswith('<link rel="canonical" href="https://jetcalm.app/">')
    assert 'href="https://jetcalm.app/turbulence-forecast/"' in (out / "turbulence-forecast" / "index.html").read_text()
    german = (out / "de" / "flugangst" / "index.html").read_text()
    assert 'href="https://jetcalm.app/de/flugangst/"' in german and 'content="https://jetcalm.app/icon.png"' in german
    assert "jetcalm-data/v1/" in (out / "turbulence-forecast" / "app.js").read_text()
    assert (out / "icon.png").read_bytes() == b"\x89PNG\r\n"
    assert not (out / "turbulence-forecast" / "test").exists()
    sm = (out / "sitemap.xml").read_text()
    assert "<loc>https://jetcalm.app/</loc><lastmod>2026-11-30</lastmod>" in sm
    assert "<loc>https://jetcalm.app/de/flugangst/</loc>" in sm
    assert "latecup" not in sm and "juicypasta" not in sm and "privacy" not in sm
    assert "Sitemap: https://jetcalm.app/sitemap.xml" in (out / "robots.txt").read_text()
    assert (out / "0123456789abcdef0123456789abcdef.txt").read_text().strip() == "0123456789abcdef0123456789abcdef"
    assert not (out / "notes.txt").exists()
    assert (out / ".nojekyll").exists()


def test_privacy_keeps_the_address_the_stores_link_to(tmp_path):
    src, out = source(tmp_path), tmp_path / "out"
    mirror.mirror(src, out)
    assert (out / "privacy.html").read_text() == (src / "jetcalm" / "privacy.html").read_text()
    assert f'<link rel="canonical" href="{OLD}/privacy.html">' in (out / "privacy.html").read_text()


def test_a_sitemap_that_already_names_the_new_host(tmp_path):
    xml, n = mirror.sitemap(
        "<urlset><url><loc>https://jetcalm.app/turbulence-map/</loc></url>"
        f"<url><loc>{OLD}/turbulence-map/</loc></url><url><loc>https://jetcalm.app/privacy.html</loc></url></urlset>")
    assert n == 1 and xml.count("<loc>https://jetcalm.app/turbulence-map/</loc>") == 1


@pytest.mark.parametrize("broken", [
    "<title>no canonical at all</title>",
    page("https://jetcalm.app/turbulence-map/"),          # another page's address
    page("https://juicypasta.github.io/latecup/"),         # another site's
    page("https://jetcalm.app/turbulence-forecast/") * 2,  # two of them
])
def test_a_page_without_its_own_canonical_stops_the_run(tmp_path, broken):
    src, out = source(tmp_path), tmp_path / "out"
    (src / "jetcalm" / "turbulence-forecast" / "index.html").write_text(broken)
    with pytest.raises(SystemExit) as stop:
        mirror.mirror(src, out)
    assert "turbulence-forecast/index.html" in str(stop.value)
    assert not out.exists()


def test_privacy_must_not_name_the_new_host(tmp_path):
    src, out = source(tmp_path), tmp_path / "out"
    (src / "jetcalm" / "privacy.html").write_text(page("https://jetcalm.app/privacy.html"))
    with pytest.raises(SystemExit):
        mirror.mirror(src, out)


def test_nothing_is_written_when_the_pages_are_not_there(tmp_path):
    (tmp_path / "src").mkdir()
    with pytest.raises(SystemExit) as stop:
        mirror.mirror(tmp_path / "src", tmp_path / "out")
    assert "nothing is written" in str(stop.value)
    assert not (tmp_path / "out").exists()


# The pages' copies at the old host send visitors to jetcalm.app with a marked block in <head>
# (juicypasta.github.io's _tools/jetcalm-pages/redirect.mjs writes it). Here the block must go:
# a page on jetcalm.app that sends people to jetcalm.app never stops loading.
REDIRECT = ('<!-- old-host-redirect -->\n'
            '<meta http-equiv="refresh" content="0; url=https://jetcalm.app/turbulence-forecast/">\n'
            "<script>location.replace('https://jetcalm.app/turbulence-forecast/' + location.search + location.hash)</script>\n"
            '<!-- /old-host-redirect -->\n')


def test_the_old_hosts_redirect_is_taken_out(tmp_path):
    src, out = source(tmp_path), tmp_path / "out"
    head = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
    rest = page("https://jetcalm.app/turbulence-forecast/", '\n<script type="module" src="app.js"></script>\n</head>\n')
    (src / "jetcalm" / "turbulence-forecast" / "index.html").write_text(head + REDIRECT + rest)
    mirror.mirror(src, out)
    assert (out / "turbulence-forecast" / "index.html").read_text() == head + rest


@pytest.mark.parametrize("left", [
    '<meta http-equiv="refresh" content="0; url=https://jetcalm.app/turbulence-forecast/">',  # outside the block
    '<META HTTP-EQUIV="Refresh" CONTENT="0;URL=https://jetcalm.app/">',
    '<meta http-equiv=refresh content="0; url=https://jetcalm.app/">',
    "<script>location.replace('https://jetcalm.app/turbulence-forecast/' + location.search)</script>",
    '<script>window.location.href = "https://jetcalm.app/"</script>',
    REDIRECT.replace("<!-- /old-host-redirect -->\n", ""),  # a block that never ends is not taken out
])
def test_a_page_that_would_redirect_stops_the_run(tmp_path, left):
    src, out = source(tmp_path), tmp_path / "out"
    (src / "jetcalm" / "turbulence-forecast" / "index.html").write_text(page("https://jetcalm.app/turbulence-forecast/", left))
    with pytest.raises(SystemExit) as stop:
        mirror.mirror(src, out)
    assert "turbulence-forecast/index.html" in str(stop.value) and "redirect" in str(stop.value)
    assert not out.exists()


def test_a_script_that_would_redirect_stops_the_run(tmp_path):
    src, out = source(tmp_path), tmp_path / "out"
    (src / "jetcalm" / "turbulence-forecast" / "app.js").write_text("location.assign('https://jetcalm.app/');")
    with pytest.raises(SystemExit) as stop:
        mirror.mirror(src, out)
    assert "turbulence-forecast/app.js" in str(stop.value)
    assert not out.exists()

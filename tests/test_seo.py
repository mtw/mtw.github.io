"""Structured data, sitemap, and robots invariants of the production build.

The JSON-LD in pelican-theme/templates/_ldjson.html is hand-written JSON, and the sitemap
plugin builds its own XML; nothing else would notice a stray comma, a duplicate <loc>, or a
lastmod with a bogus timezone offset.
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import urlparse

import pytest

from tests.site_test_utils import build_site

REPO_ROOT = Path(__file__).resolve().parents[1]

SITEURL = "https://michaelwolfinger.com"
LDJSON_RE = re.compile(r'<script type="?application/ld\+json"?>(.*?)</script>', re.S)
LASTMOD_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:00)$")


@pytest.fixture(scope="module")
def output_dir(tmp_path_factory) -> Path:
    return build_site(tmp_path_factory.mktemp("seo"), "publishconf.py")


def _html_pages(output_dir: Path) -> list[Path]:
    """Real pages: not the 404 page, the services stub, or a redirect stub."""
    return sorted(p for p in output_dir.rglob("*.html")
                  if p.name != "404.html" and "services" not in p.parts
                  and "http-equiv=\"refresh\"" not in p.read_text(encoding="utf-8"))


def _graph(page: Path) -> list[dict]:
    blocks = LDJSON_RE.findall(page.read_text(encoding="utf-8"))
    assert blocks, f"{page}: no JSON-LD"
    nodes = []
    for block in blocks:
        data = json.loads(block)  # raises on malformed JSON
        nodes.extend(data.get("@graph", [data]))
    return nodes


def _types(node: dict) -> set[str]:
    t = node.get("@type", [])
    return set(t if isinstance(t, list) else [t])



def _source_citation_fields() -> dict:
    """{DOI: {"journal": …, "paper_title": …}} read from the post sources.

    docutils reads a field body that begins with a single letter and a period as an
    enumerated list, so ":journal: J. Mol. Biol." can reach the template as "Mol. Biol.";
    plugins/mtw_meta.py restores the raw line and this is what checks that it did.
    """
    fields = {}
    for post in (REPO_ROOT / "content" / "blog").glob("*.rst"):
        text = post.read_text(encoding="utf-8")
        doi = re.search(r"^:doi:\s*(\S+)$", text, re.M)
        if not doi:
            continue
        entry = fields.setdefault(doi.group(1), {"journal": set(), "paper_title": set()})
        for key in ("journal", "paper_title"):
            value = re.search(r"^:%s:\s*(.+?)\s*$" % key, text, re.M)
            if value:
                entry[key].add(value.group(1))
    return fields


def test_every_page_has_valid_jsonld_with_one_person(output_dir):
    persons = set()
    for page in _html_pages(output_dir):
        nodes = _graph(page)
        types = set().union(*(_types(n) for n in nodes))
        assert "WebSite" in types and "Person" in types, f"{page}: {types}"
        for node in nodes:
            for key in ("url", "@id"):
                value = node.get(key)
                if isinstance(value, str) and not value.startswith(("https://doi.org/", "https://rnaforecast.com")):
                    assert value.startswith(SITEURL), f"{page}: relative {key} {value}"
        persons.add(json.dumps(next(n for n in nodes if "Person" in _types(n)), sort_keys=True))
    assert len(persons) == 1, "Person node differs between pages"


def test_paper_posts_carry_scholarly_article_with_doi(output_dir):
    sources = _source_citation_fields()
    posts = [p for p in sorted((output_dir / "blog").glob("20*/*/index.html"))
             if "http-equiv=\"refresh\"" not in p.read_text(encoding="utf-8")]   # not the redirect stubs
    assert posts
    with_doi = 0
    for post in posts:
        nodes = _graph(post)
        posting = next(n for n in nodes if "BlogPosting" in _types(n))
        for key in ("headline", "datePublished", "dateModified", "image", "author", "mainEntityOfPage"):
            assert posting.get(key), f"{post}: BlogPosting lacks {key}"
        scholarly = [n for n in nodes if "ScholarlyArticle" in _types(n)]
        if scholarly:
            with_doi += 1
            doi = scholarly[0]["identifier"]["value"]
            assert doi.startswith("10."), doi
            assert scholarly[0]["@id"] == f"https://doi.org/{doi}"
            assert posting["about"]["@id"] == scholarly[0]["@id"]
            assert isinstance(scholarly[0]["author"], list) and len(scholarly[0]["author"]) >= 1
            assert scholarly[0]["isPartOf"]["name"] and re.match(r"^\d{4}$", scholarly[0]["datePublished"])
            # the headline belongs to the paper, not to the post: it is the title the page cites
            assert scholarly[0]["headline"] in html.unescape(post.read_text(encoding="utf-8")), (
                f"{post}: ScholarlyArticle headline is not the cited paper title")
            source = sources.get(doi, {})
            assert scholarly[0]["headline"] in source.get("paper_title", set()), (
                f"{post}: headline {scholarly[0]['headline']!r} is not the :paper_title: of {doi}")
            assert scholarly[0]["isPartOf"]["name"] in source.get("journal", set()), (
                f"{post}: journal {scholarly[0]['isPartOf']['name']!r} is not the :journal: of {doi}")
    assert with_doi >= 50, with_doi


def test_publications_page_lists_papers(output_dir):
    nodes = _graph(output_dir / "publications" / "index.html")
    item_list = next(n for n in nodes if "ItemList" in _types(n))
    items = item_list["itemListElement"]
    assert item_list["numberOfItems"] == len(items) >= 50
    assert [i["position"] for i in items] == list(range(1, len(items) + 1))
    assert all(i["item"]["@id"].startswith("https://doi.org/10.") for i in items)


def test_talks_and_posters_are_presentation_lists(output_dir):
    for path, minimum in (("presentations", 15), ("posters", 20)):
        nodes = _graph(output_dir / "publications" / path / "index.html")
        item_list = next(n for n in nodes if "ItemList" in _types(n))
        items = item_list["itemListElement"]
        assert len(items) >= minimum, (path, len(items))
        for entry in items:
            doc = entry["item"]
            assert doc["@type"] == "PresentationDigitalDocument" and doc["name"] and doc["contentLocation"]["address"]
            assert re.match(r"^\d{4}-\d{2}(-\d{2})?$", doc["datePublished"]), doc
            if "url" in doc:
                assert doc["url"].startswith(SITEURL) and (output_dir / doc["url"][len(SITEURL) + 1:]).is_file(), doc["url"]


def test_llms_full_lists_papers_and_talks(output_dir):
    text = (output_dir / "llms-full.txt").read_text(encoding="utf-8")
    for heading in ("## Publications", "## Talks and Presentations", "## Posters", "## Writing"):
        assert heading in text, heading
    assert text.count("https://doi.org/10.") >= 60
    assert text.count("\n- ") >= 90


def _sitemap_urls(output_dir: Path) -> list[tuple[str, str]]:
    xml = (output_dir / "sitemap.xml").read_text(encoding="utf-8")
    return re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml)


def test_sitemap_is_sane(output_dir):
    entries = _sitemap_urls(output_dir)
    urls = [u for u, _ in entries]
    assert len(urls) == len(set(urls)), "duplicate <loc> in sitemap"
    assert f"{SITEURL}/blog/" in urls, "blog index missing from sitemap"
    assert f"{SITEURL}/" in urls
    for url, lastmod in entries:
        assert url.startswith(SITEURL + "/"), url
        path = urlparse(url).path
        target = output_dir / path.lstrip("/")
        if path.endswith("/"):
            target = target / "index.html"
        assert target.is_file(), f"sitemap lists {url} but no file exists"
        assert LASTMOD_RE.match(lastmod), f"{url}: bad lastmod {lastmod}"
    for excluded in ("/blog/category/", "/publications/papers/", "/services/", "/404"):
        assert not any(excluded in u for u in urls), f"{excluded} must not be in the sitemap"


def test_sitemap_does_not_list_robots_disallowed_urls(output_dir):
    robots = (output_dir / "robots.txt").read_text(encoding="utf-8")
    prefixes = [line.split(":", 1)[1].strip().rstrip("*") for line in robots.splitlines() if line.lower().startswith("disallow:")]
    assert prefixes
    for url, _ in _sitemap_urls(output_dir):
        path = urlparse(url).path
        assert not any(path.startswith(p) for p in prefixes), f"{url} is in the sitemap but disallowed in robots.txt"


def test_noindex_and_auxiliary_files(output_dir):
    stub = (output_dir / "404.html").read_text(encoding="utf-8")
    assert "noindex" in stub and "/publications/" in stub
    for index_copy in sorted((output_dir / "blog").glob("index[0-9]*.html")):
        html = index_copy.read_text(encoding="utf-8")
        assert "noindex" in html and f'{SITEURL}/blog/' in html, index_copy
    assert (output_dir / "llms.txt").read_text(encoding="utf-8").startswith("# Michael T. Wolfinger")
    manifest = json.loads((output_dir / "site.webmanifest").read_text(encoding="utf-8"))
    for icon in manifest["icons"]:
        assert (output_dir / icon["src"].lstrip("/")).is_file(), icon
    assert (output_dir / "static" / "apple-touch-icon.png").is_file()


def _meta(html: str, name: str) -> str | None:
    m = re.search(r'<meta[^>]*name="?' + name + r'"?[^>]*>', html)
    if not m:
        return None
    c = re.search(r'content="([^"]*)"', m.group(0)) or re.search(r"content=([^\s>]+)", m.group(0))
    return c.group(1) if c else None


def test_titles_and_descriptions(output_dir):
    titles, descriptions = {}, {}
    for page in _html_pages(output_dir):
        html = page.read_text(encoding="utf-8")
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
        assert title and title not in titles, f"{page}: duplicate/empty title ({titles.get(title)})"
        titles[title] = page
        desc = _meta(html, "description")
        assert desc and 50 <= len(desc) <= 160, f"{page}: description of {len(desc or '')} chars"
        assert desc not in descriptions, f"{page}: description duplicates {descriptions.get(desc)}"
        descriptions[desc] = page


def test_figure_images_carry_dimensions_and_lazy_loading(output_dir):
    checked = 0
    for post in sorted((output_dir / "blog").glob("20*/*/index.html")):
        imgs = re.findall(r"<img\b[^>]*>", post.read_text(encoding="utf-8"))
        if len(imgs) < 2:
            continue
        checked += 1
        assert all("width=" in i and "height=" in i for i in imgs), (post, imgs)
        assert "loading=lazy" in imgs[-1] and "loading=" not in imgs[0], (post, imgs)
    assert checked >= 1


def test_fonts_are_self_hosted(output_dir):
    css = (output_dir / "static" / "m-mtw.css").read_text(encoding="utf-8")
    fonts = set(re.findall(r"url\((fonts/[^)]+\.woff2)\)", css))
    assert len(fonts) >= 6
    for font in fonts:
        assert (output_dir / "static" / font).is_file(), font
    for page in list(output_dir.rglob("*.html")) + [output_dir / "static" / "m-mtw.css"]:
        assert "fonts.googleapis.com" not in page.read_text(encoding="utf-8"), page
        assert "fonts.gstatic.com" not in page.read_text(encoding="utf-8"), page


def test_analytics_are_consent_gated(output_dir):
    """No Google request before consent: gtag.js is never a static <script src>, the banner
    and the privacy page exist, and the footer offers a way to change the choice."""
    for page in output_dir.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        assert not re.search(r"<script[^>]*src=[\"']?https://www\.googletagmanager\.com", html), page
    home = (output_dir / "index.html").read_text(encoding="utf-8")
    assert "mtw-consent" in home and 'id=cookie-settings' in home.replace('"', "")
    assert "#cookie-settings" in home and "/datenschutz/" in home
    privacy = (output_dir / "datenschutz" / "index.html").read_text(encoding="utf-8")
    assert "Google Analytics" in privacy and "Datenschutzbehörde" in privacy


# The Cloudflare CSP allows the one inline script by its sha256. The hash is of the
# minified script, so any edit to it, or to the minifier, invalidates the policy. Keep this
# value and the Cloudflare rule in step: when this test fails because the script changed on
# purpose, paste the printed hash into the rule, then update the constant.
CSP_SCRIPT_HASH = "sha256-WFgWuZN3NhuN5SgQg++cPSocFgLUlVOncdI2VcnGW/M="


def _inline_script(html_text: str) -> str:
    scripts = [
        m.group(1)
        for m in re.finditer(r"<script(?![^>]*\ssrc=)[^>]*>(.*?)</script>", html_text, re.S)
        if "ld+json" not in m.group(0)[:60]
    ]
    assert len(scripts) == 1, f"expected one executable inline script, found {len(scripts)}"
    return scripts[0]


def test_the_consent_script_still_matches_the_hash_the_csp_allows(output_dir):
    import base64
    import hashlib

    script = _inline_script((output_dir / "index.html").read_text(encoding="utf-8"))
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    assert f"sha256-{digest}" == CSP_SCRIPT_HASH, (
        "the inline script changed, so the Cloudflare CSP no longer allows it. "
        f"New hash: sha256-{digest}"
    )


def test_reading_depth_is_reported_only_after_consent(output_dir):
    """The quarter-mark scroll events must sit inside load(), which runs only on acceptance."""
    template = (REPO_ROOT / "pelican-theme" / "templates" / "base.html").read_text(encoding="utf-8")
    assert "function depth()" in template, "the reading-depth tracker is gone"
    for mark in (25, 50, 75):
        assert f"'scroll_'+m" in template, "scroll events are no longer sent per mark"
    assert template.index("depth();") > template.index("function load()"), (
        "depth() must be called from load(), i.e. only after the visitor accepted"
    )
    home = (output_dir / "index.html").read_text(encoding="utf-8")
    assert "scroll_" in home and "addEventListener(`scroll`" in home.replace('"', "`")


def test_section_depth_is_reported_only_after_consent(output_dir):
    """Section events carry the heading ordinal and run only for consenting visitors.

    The ordinal is comparable between articles only while the selector counts the
    article's own sections: the feedback aside and an injected paper abstract must stay
    out, or every later heading on those pages would report under the wrong number."""
    template = (REPO_ROOT / "pelican-theme" / "templates" / "base.html").read_text(encoding="utf-8")
    assert "function sections()" in template, "the section-depth tracker is gone"
    assert "'section_'+(n<10?'0'+n:n)" in template, "section events no longer carry the ordinal"
    assert ".article-body section:not(.paper-abstract)>h2" in template, \
        "the selector no longer counts the article's own sections only"
    assert template.index("sections();") > template.index("function load()"), \
        "sections() must be called from load(), i.e. only after the visitor accepted"
    home = (output_dir / "index.html").read_text(encoding="utf-8")
    assert "section_" in home and "IntersectionObserver" in home


def test_global_privacy_control_outranks_a_stored_acceptance(output_dir):
    """A visitor who accepted earlier and later turns GPC on must not get the Google tag.
    The consent script therefore has to honour GPC before it acts on the stored choice.
    Checked in the template, because the publish step rewrites the minified branches."""
    template = (REPO_ROOT / "pelican-theme" / "templates" / "base.html").read_text(encoding="utf-8")
    gpc = template.find("navigator.globalPrivacyControl===true")
    load = template.find("if(c===true)load()")
    assert gpc != -1, "the consent script no longer branches on Global Privacy Control"
    # The branch has to leave before the stored choice is read. Matching the whole
    # statement rather than one spelling of it: the body gained a cookie clean-up on
    # 2026-12-04 and a literal match on ")return" broke on a change that kept the
    # behaviour intact.
    assert re.search(r"globalPrivacyControl===true\)\s*\{?[^}]*return", template), (
        "the consent script no longer returns early on Global Privacy Control")
    assert load != -1, "consent script shape changed; update this test"
    assert gpc < load, "the stored choice is acted on before Global Privacy Control is honoured"
    assert "globalPrivacyControl" in (output_dir / "index.html").read_text(encoding="utf-8")


def test_redirects_exist_and_point_at_live_targets(output_dir):
    import importlib.util
    spec = importlib.util.spec_from_file_location("pelicanconf", Path(__file__).resolve().parents[1] / "pelicanconf.py")
    conf = importlib.util.module_from_spec(spec); spec.loader.exec_module(conf)
    assert len(conf.REDIRECTS) >= 30
    for old, target in conf.REDIRECTS.items():
        stub = output_dir / old.lstrip("/")
        stub = stub / "index.html" if old.endswith("/") else stub
        html = stub.read_text(encoding="utf-8")
        assert "noindex" in html and "http-equiv=\"refresh\"" in html, old
        if target.startswith("/"):
            t = output_dir / target.lstrip("/")
            t = t / "index.html" if target.endswith("/") else t
            assert t.is_file(), f"{old} -> {target} does not exist"
            assert SITEURL + target in html, old
        else:
            assert target in html, old


def test_commercial_pages_stay_hidden(output_dir):
    # AGENTS.md: a personal academic site with no commercial offer; /services/ is only a redirect.
    for old_page in ("services", "services/workshops", "consulting"):
        stub = (output_dir / old_page / "index.html").read_text(encoding="utf-8")
        assert "noindex" in stub and "http-equiv=\"refresh\"" in stub and "rnaforecast.com" in stub, old_page
        assert "hello@" not in stub and len(stub) < 1000, old_page   # a bare redirect, no content
    for page in output_dir.rglob("*.html"):
        assert "hello@rnaforecast.com" not in page.read_text(encoding="utf-8"), page


PAPER_REF_RE = re.compile(
    r'<p class="?paper-ref"?>\s*(?P<lead>Published as|Preprint:)\s*'
    r'<a href="?(?P<doi>https://doi\.org/[^\s">]+)"?\s*>\s*<em>(?P<title>.*?)</em>\s*</a>'
    r'(?:\s*,\s*<em>(?P<journal>.*?)</em>)?\s*(?P<year>\d{4})\s*\.\s*</p>', re.S)
CITATION_RE = re.compile(r'<section id="?citation"?>.*?<blockquote>\s*<p>(?P<body>.*?)</p>', re.S)
DOI_LINK_RE = re.compile(r'<a class="?doi"?\s+href="?(?P<url>https://doi\.org/[^\s">]+)"?', re.S)


def _plain(fragment: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragment))).strip()


def test_published_as_line_and_citation_name_the_same_paper(output_dir):
    """The line under the lede and the citation block at the foot of a paper post are
    built from different sources (the metadata and the hand-written line block), so they
    can drift apart. DOI, title, journal and year have to agree."""
    checked, problems = 0, []
    for post in sorted((output_dir / "blog").glob("20*/*/index.html")):
        page = post.read_text(encoding="utf-8")
        ref = PAPER_REF_RE.search(page)
        if not ref:
            continue
        name = "/".join(post.parts[-3:-1])
        citation = CITATION_RE.search(page)
        if not citation:
            problems.append(f"{name}: a 'Published as' line but no citation block")
            continue
        checked += 1
        lines = re.split(r"<br\s*/?>", citation.group("body"))
        # the line that carries the journal: the one with an italic name and a year
        data = next((l for l in lines if re.search(r"<em>.*?</em>", l, re.S)
                     and re.search(r"\(\d{4}\)", l)), None)
        title = re.search(r"<a [^>]*>(.*?)</a>", lines[0], re.S)
        if data is None or title is None:
            problems.append(f"{name}: the citation block has no title or no journal line")
            continue
        doi = DOI_LINK_RE.search(citation.group("body"))
        cited = {
            "doi": doi.group("url") if doi else None,
            "title": _plain(title.group(1)),
            "journal": _plain(re.search(r"<em>(.*?)</em>", data, re.S).group(1)),
            "year": (re.findall(r"\((\d{4})\)", data) or [None])[-1],
        }
        shown = {
            "doi": ref.group("doi"),
            "title": _plain(ref.group("title")),
            "journal": _plain(ref.group("journal") or ""),
            "year": ref.group("year"),
        }
        for key in ("doi", "title", "journal", "year"):
            if shown[key] != cited[key]:
                problems.append(f"{name}: {key} {shown[key]!r} in the line, {cited[key]!r} in the citation")
    assert checked >= 45, f"only {checked} posts carried a 'Published as' line"
    assert not problems, "\n".join(problems)


def test_quoted_abstract_is_attributed_to_the_paper(output_dir):
    """The abstract is the publisher's text, reproduced verbatim. It has to be rendered as
    a quotation that cites the DOI, and it belongs to the ScholarlyArticle node (the paper),
    not to the BlogPosting node (the post), so that it is not read as the post's own text."""
    checked = 0
    for post in sorted((output_dir / "blog").glob("20*/*/index.html")):
        page = post.read_text(encoding="utf-8")
        # not a plain substring test: the consent script names the class too, in the
        # selector that keeps the quoted abstract out of the section-depth ordinals
        if not re.search(r'<section class="?paper-abstract"?>', page):
            continue
        checked += 1
        block = re.search(r'<section class="?paper-abstract"?>\s*<h2>Abstract of the paper</h2>'
                          r'\s*<blockquote(?P<attrs>[^>]*)>(?P<body>.*?)</blockquote>', page, re.S)
        assert block, f"{post}: the quoted abstract is not in the expected shape"
        quote, _, footer = block.group("body").partition("<footer>")
        nodes = _graph(post)
        scholarly = next((n for n in nodes if "ScholarlyArticle" in _types(n)), None)
        assert scholarly, f"{post}: a quoted abstract without a ScholarlyArticle node"
        assert scholarly["@id"] in block.group("attrs"), \
            f"{post}: the blockquote does not cite {scholarly['@id']}"
        assert scholarly["@id"] in footer, f"{post}: the quotation does not name its source"
        squeeze = lambda text: re.sub(r"\s+", "", text or "")
        assert squeeze(scholarly.get("abstract")) == squeeze(_plain(quote)), \
            f"{post}: the ScholarlyArticle abstract is not the quoted text"
        posting = next(n for n in nodes if "BlogPosting" in _types(n))
        assert "abstract" not in posting, f"{post}: the post node claims the paper's abstract"
    assert checked >= 50, f"only {checked} posts quote an abstract"


# --- Content-Security-Policy -------------------------------------------------------------
# The consent gate is the only inline script the site runs, and the CSP served from the
# edge (Cloudflare, Rules → Transform Rules, "csp report-only") allows it by the SHA-256 of
# its exact bytes. If the script or the minifier changes, the hash changes, and with an
# enforcing policy the consent banner would stop working on the live site. This pins the
# hash so the change is noticed here first.
CONSENT_SCRIPT_SHA256 = "sha256-WFgWuZN3NhuN5SgQg++cPSocFgLUlVOncdI2VcnGW/M="
INLINE_SCRIPT_RE = re.compile(r"<script(?P<attrs>[^>]*)>(?P<body>.*?)</script>", re.S)


def _inline_script_hashes(page: Path) -> set[str]:
    import base64
    import hashlib
    hashes = set()
    for m in INLINE_SCRIPT_RE.finditer(page.read_text(encoding="utf-8")):
        if "src=" in m.group("attrs") or "ld+json" in m.group("attrs"):
            continue
        digest = hashlib.sha256(m.group("body").encode("utf-8")).digest()
        hashes.add("sha256-" + base64.b64encode(digest).decode())
    return hashes


def test_the_only_inline_script_is_the_consent_gate_with_the_pinned_hash(output_dir):
    seen = set()
    for page in _html_pages(output_dir):
        hashes = _inline_script_hashes(page)
        assert len(hashes) <= 1, f"{page}: more than one inline script ({len(hashes)})"
        seen |= hashes
    assert seen == {CONSENT_SCRIPT_SHA256}, (
        f"inline script hash is {sorted(seen)}, pinned {CONSENT_SCRIPT_SHA256}. The consent "
        "script changed: update the Content-Security-Policy rule in Cloudflare for "
        "michaelwolfinger.com with the new hash, then the constant here.")

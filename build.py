#!/usr/bin/env python3
"""Builds itrans.site into public/: the landing, privacy and support pages in Spanish, Galician and English.

The words live in content/: <language>.json for the landing page and the shared parts, and
<language>/privacy.html and <language>/support.html for those pages' text. The images in
public/assets/ come from scripts/make-assets.sh. Python 3 only, no packages.

    python3 build.py          # writes the pages
    python3 build.py --check  # fails if public/ isn't what the content makes, for CI or before a commit
"""

import hashlib
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
PUBLIC = ROOT / "public"

SITE = "https://itrans.site"
APP_ID = "1071707442"
APP_STORE = f"https://apps.apple.com/app/id{APP_ID}"
SUPPORT_EMAIL = "support@itrans.site"
COPYRIGHT = "© 2026 Marcos Gonzalez"
THEME_COLOR = "#0A3A5C"
LANGUAGES = ["es", "gl", "en"]
DEFAULT_LANGUAGE = "es"
SHORT_NAMES = {"en": "EN", "es": "ES", "gl": "GL"}
# Each page's path below the language's folder; the Spanish pages sit at the root.
PAGES = {"home": "", "privacy": "privacy/", "support": "support/"}


def url_path(language, page):
    prefix = "" if language == DEFAULT_LANGUAGE else f"{language}/"
    return f"/{prefix}{PAGES[page]}"


def asset_version(*names):
    """A short hash of the files, added to their URLs so browsers fetch them again when they change."""
    digest = hashlib.sha256()
    for name in names:
        digest.update((PUBLIC / "assets" / name).read_bytes())
    return digest.hexdigest()[:10]


def e(text):
    return html.escape(text, quote=True)


def head(t, language, page, title, description, css_version):
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{other}" href="{SITE}{url_path(other, page)}">' for other in LANGUAGES
    )
    canonical = f"{SITE}{url_path(language, page)}"
    return f"""<!DOCTYPE html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{canonical}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{SITE}{url_path(DEFAULT_LANGUAGE, page)}">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta name="theme-color" content="{THEME_COLOR}">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="website">
<meta property="og:site_name" content="iTrans-Coruña">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/assets/preview-{language}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{t['og_locale']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/AtkinsonHyperlegibleNext-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/AtkinsonHyperlegibleNext-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={css_version}">
</head>"""


def top_bar(t, language, page):
    links = []
    for other in LANGUAGES:
        current = ' aria-current="true"' if other == language else ""
        name = json.loads((CONTENT / f"{other}.json").read_text())["language_name"]
        links.append(
            f'<a href="{url_path(other, page)}" hreflang="{other}" lang="{other}"{current}>'
            f'<span aria-hidden="true">{SHORT_NAMES[other]}</span><span class="visually-hidden">{e(name)}</span></a>'
        )
    return f"""<a class="skip" href="#content">{e(t['skip'])}</a>
<div class="bar">
  <a class="brand" href="{url_path(language, 'home')}" aria-label="{e(t['home_label'])}">
    <img src="/assets/icon.png" alt="" width="36" height="36">
    <span>iTrans-Coruña</span>
  </a>
  <nav class="links" aria-label="{e(t['nav_label'])}">
    <a href="{url_path(language, 'support')}"{' aria-current="page"' if page == 'support' else ''}>{e(t['support'])}</a>
    <a href="{url_path(language, 'privacy')}"{' aria-current="page"' if page == 'privacy' else ''}>{e(t['privacy'])}</a>
  </nav>
  <nav class="languages" aria-label="{e(t['language_label'])}">
    {''.join(links)}
  </nav>
</div>"""


def download(t, with_qr):
    badge = (
        f'<a class="badge" href="{APP_STORE}">'
        f'<img src="/assets/badges/{t["badge"]}" alt="{e(t["badge_alt"])}" width="180" height="60"></a>'
    )
    qr = ""
    if with_qr:
        qr = f"""<figure class="qr">
      <img src="/assets/qr-download.svg" alt="{e(t['qr_alt'])}" width="112" height="112">
      <figcaption>{e(t['qr_caption'])}</figcaption>
    </figure>"""
    return f"""<div class="download">
    {badge}
    {qr}
  </div>
  <p class="price">{e(t['price_note'])}</p>"""


def shot(language, name, alt, loading="lazy"):
    return (
        f'<img class="screen" src="/assets/screens/{language}/{name}.webp" alt="{e(alt)}" '
        f'width="640" height="1391" loading="{loading}" decoding="async">'
    )


def footer(t, language):
    return f"""<footer class="footer">
  <div class="wrap">
    <nav aria-label="{e(t['nav_label'])}">
      <a href="{url_path(language, 'support')}">{e(t['support'])}</a>
      <a href="{url_path(language, 'privacy')}">{e(t['privacy'])}</a>
      <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>
    </nav>
    <p>{e(t['independent'])}</p>
    <p>{e(t['trademarks'])}</p>
    <p>{COPYRIGHT}</p>
  </div>
</footer>"""


def home(t, language, css_version):
    features = []
    for index, feature in enumerate(t["features"]):
        points = "\n".join(f"<li>{e(point)}</li>" for point in feature["points"])
        note = f'<p class="note">{e(feature["note"])}</p>' if feature.get("note") else ""
        shots = "\n".join(shot(language, name, alt) for name, alt in feature["shots"])
        side = " flip" if index % 2 else ""
        features.append(f"""<section class="feature{side}" aria-labelledby="feature-{index}">
  <div class="feature-text">
    <p class="label">{e(feature['label'])}</p>
    <h2 id="feature-{index}">{e(feature['heading'])}</h2>
    <ul>
{points}
    </ul>
    {note}
  </div>
  <div class="screens">
{shots}
  </div>
</section>""")
    everyone = "\n".join(
        f'<li><strong>{e(title)}</strong><span>{e(text)}</span></li>' for title, text in t["everyone"]
    )
    hero_shot = shot(language, "02-board", t["hero_alt"], loading="eager")
    return f"""{head(t, language, 'home', t['title'], t['description'], css_version)}
<body class="home">
<header class="masthead">
{top_bar(t, language, 'home')}
<div class="hero wrap">
  <div class="hero-text">
    <p class="eyebrow"><span class="live" aria-hidden="true"></span>{e(t['eyebrow'])}</p>
    <h1>{e(t['headline'])}</h1>
    <p class="lead">{e(t['lead'])}</p>
    {download(t, with_qr=True)}
  </div>
  <div class="hero-screen">
    {hero_shot}
  </div>
</div>
</header>
<main id="content" class="wrap">
{''.join(features)}
<section class="everyone" aria-labelledby="everyone">
  <p class="label">{e(t['everyone_label'])}</p>
  <h2 id="everyone">{e(t['everyone_heading'])}</h2>
  <ul>
{everyone}
  </ul>
  <p class="note">{e(t['times_note'])}</p>
</section>
</main>
<section class="cta" aria-labelledby="cta">
  <div class="wrap">
    <h2 id="cta">{e(t['cta_heading'])}</h2>
    <p class="lead">{e(t['cta_text'])}</p>
    {download(t, with_qr=True)}
  </div>
</section>
{footer(t, language)}
</body>
</html>
"""


def text_page(t, language, page, css_version):
    body = (CONTENT / language / f"{page}.html").read_text()
    body = body.replace("{{privacy}}", url_path(language, "privacy"))
    return f"""{head(t, language, page, t[f'{page}_title'], t[f'{page}_description'], css_version)}
<body class="page">
<header class="masthead">
{top_bar(t, language, page)}
</header>
<main id="content" class="wrap prose">
{body}</main>
{footer(t, language)}
</body>
</html>
"""


def not_found(css_version):
    """One 404 page for every language: it can't know which one the visitor wanted."""
    t = json.loads((CONTENT / f"{DEFAULT_LANGUAGE}.json").read_text())
    blocks = []
    for language in LANGUAGES:
        other = json.loads((CONTENT / f"{language}.json").read_text())
        blocks.append(f"""<section lang="{language}">
  <h1>{e(other['not_found_title'])}</h1>
  <p>{e(other['not_found_text'])} <a href="{url_path(language, 'home')}">{e(other['not_found_link'])}</a></p>
</section>""")
    page = head(t, DEFAULT_LANGUAGE, "home", "iTrans-Coruña · 404", t["description"], css_version)
    page = page.replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"')
    return f"""{page}
<body class="page">
<header class="masthead">
{top_bar(t, DEFAULT_LANGUAGE, 'home')}
</header>
<main id="content" class="wrap prose not-found">
{''.join(blocks)}
</main>
{footer(t, DEFAULT_LANGUAGE)}
</body>
</html>
"""


def sitemap():
    entries = []
    for page in PAGES:
        for language in LANGUAGES:
            links = "".join(
                f'<xhtml:link rel="alternate" hreflang="{other}" href="{SITE}{url_path(other, page)}"/>'
                for other in LANGUAGES
            )
            entries.append(f"<url><loc>{SITE}{url_path(language, page)}</loc>{links}</url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )


def outputs():
    css_version = asset_version("site.css")
    files = {}
    for language in LANGUAGES:
        t = json.loads((CONTENT / f"{language}.json").read_text())
        files[f"{url_path(language, 'home')}index.html"] = home(t, language, css_version)
        for page in ("privacy", "support"):
            files[f"{url_path(language, page)}index.html"] = text_page(t, language, page, css_version)
    files["/404.html"] = not_found(css_version)
    files["/sitemap.xml"] = sitemap()
    files["/robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n"
    files["/_redirects"] = (
        "# The QR code and short links open the app's App Store page.\n"
        f"/get {APP_STORE} 302\n"
        f"/app {APP_STORE} 302\n"
        "# Spanish moved from /es/ to the root: links shared before keep working.\n"
        "/es / 301\n"
        "/es/* /:splat 301\n"
    )
    return files


def main():
    check = "--check" in sys.argv
    stale = []
    for path, text in outputs().items():
        target = PUBLIC / path.lstrip("/")
        if check:
            if not target.exists() or target.read_text() != text:
                stale.append(path)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    if stale:
        print("public/ is out of date, run python3 build.py:\n  " + "\n  ".join(stale))
        sys.exit(1)
    print("public/ is up to date" if check else "Built public/")


if __name__ == "__main__":
    main()

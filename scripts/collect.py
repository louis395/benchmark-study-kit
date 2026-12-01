"""Fetch each company's key pages and save the raw HTML plus the visible text.

Usage:
  python3 scripts/collect.py acme globex     # these companies
  python3 scripts/collect.py --all           # every company in sample.csv
  python3 scripts/collect.py acme --refetch  # fetch again, replacing what's saved

Pages come from study/pages.csv. For each page with a wayback_years value, the
script also saves the Wayback Machine snapshot closest to that many years ago,
which is how a rubric can check that something has been stable over time.

What it saves, per company, in data/<slug>/:
  raw/<label>.html      the page exactly as served
  pages/<label>.md      the visible text, title, and meta description
  pages/index.json      what was fetched, when, the status, and any warnings

It respects robots.txt, waits between requests, and never logs in.
Set STUDY_USER_AGENT to change the user agent it sends.
"""
import argparse
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

from common import DATA, fail, load_pages, load_sample

USER_AGENT = os.environ.get(
    "STUDY_USER_AGENT",
    "Mozilla/5.0 (compatible; BenchmarkStudyKit/1.0; research use)",
)
MIN_WORDS = 200
SKIP_TAGS = {"script", "style", "noscript", "svg", "template", "iframe"}
BLOCK_TAGS = {
    "p", "div", "section", "article", "header", "footer", "nav", "main", "aside",
    "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "br", "tr", "td", "th",
    "table", "blockquote", "figcaption", "button", "form", "label", "dt", "dd",
}
META_KEYS = ("description", "og:title", "og:description", "twitter:description")


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip = 0
        self.in_title = False
        self.title = ""
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag in SKIP_TAGS:
            self.skip += 1
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key in META_KEYS and a.get("content", "").strip():
                self.meta.setdefault(key, a["content"].strip())
        elif tag == "img" and a.get("alt", "").strip() and not self.skip:
            self.parts.append(f" [image: {a['alt'].strip()}] ")
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1
        elif tag == "title":
            self.in_title = False
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif not self.skip:
            self.parts.append(data)

    def text(self):
        lines = [re.sub(r"\s+", " ", line).strip() for line in "".join(self.parts).split("\n")]
        out = []
        for line in lines:
            if line or (out and out[-1]):
                out.append(line)
        return "\n".join(out).strip()


def fetch(url, timeout=25):
    """Return (status, final_url, body, error)."""
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(8_000_000)
            charset = r.headers.get_content_charset() or "utf-8"
            return r.status, r.geturl(), body.decode(charset, errors="replace"), None
    except urllib.error.HTTPError as e:
        return e.code, url, "", f"HTTP {e.code}"
    except Exception as e:  # network errors, timeouts, bad certificates
        return None, url, "", f"{type(e).__name__}: {e}"


_robots = {}


def robots_allows(url):
    parts = urllib.parse.urlparse(url)
    base = f"{parts.scheme}://{parts.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url(base + "/robots.txt")
        try:
            rp.read()
        except Exception:
            rp = None
        _robots[base] = rp
    rp = _robots[base]
    return True if rp is None else rp.can_fetch(USER_AGENT, url)


def wayback_url(url, years):
    """The raw Wayback snapshot closest to `years` ago, or None."""
    when = datetime.now(timezone.utc) - timedelta(days=round(365 * years))
    api = "https://archive.org/wayback/available?" + urllib.parse.urlencode(
        {"url": url, "timestamp": when.strftime("%Y%m%d")})
    status, _, body, _ = fetch(api)
    if status != 200:
        return None, None
    try:
        snap = json.loads(body).get("archived_snapshots", {}).get("closest") or {}
    except json.JSONDecodeError:
        return None, None
    if not snap.get("available"):
        return None, None
    ts = snap["timestamp"]
    return f"https://web.archive.org/web/{ts}id_/{url}", ts


def save_page(slug_dir, label, url, source, snapshot=None):
    captured = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entry = {"label": label, "url": url, "source": source, "snapshot": snapshot,
             "captured": captured, "status": None, "final_url": None, "words": 0,
             "file": None, "warnings": []}
    if not robots_allows(url):
        entry["warnings"].append("blocked by robots.txt, not fetched")
        return entry
    status, final_url, html, error = fetch(url)
    entry.update(status=status, final_url=final_url)
    if error:
        entry["warnings"].append(error)
    if status != 200 or not html:
        return entry

    (slug_dir / "raw").mkdir(parents=True, exist_ok=True)
    (slug_dir / "raw" / f"{label}.html").write_text(html, encoding="utf-8")

    parser = TextExtractor()
    try:
        parser.feed(html)
    except Exception as e:
        entry["warnings"].append(f"could not parse HTML: {e}")
    body = parser.text()
    words = len(body.split())
    entry["words"] = words
    if words < MIN_WORDS:
        entry["warnings"].append(f"only {words} words: the page may need JavaScript or may be blocked")
    if source == "live" and urllib.parse.urlparse(final_url).netloc != urllib.parse.urlparse(url).netloc:
        entry["warnings"].append(f"redirected to another domain: {final_url}")

    header = [f"# {label}", "",
              f"captured: {captured} | url: {url} | final url: {final_url} | status: {status} | "
              f"source: {source}{' ' + snapshot if snapshot else ''}", ""]
    if parser.title.strip():
        header.append(f"Title: {' '.join(parser.title.split())}")
    for key in META_KEYS:
        if key in parser.meta:
            header.append(f"Meta {key}: {parser.meta[key]}")
    md = "\n".join(header) + "\n\n" + body + "\n"
    out = slug_dir / "pages" / f"{label}.md"
    out.write_text(md, encoding="utf-8")
    entry["file"] = str(out.relative_to(slug_dir.parent.parent))
    return entry


def page_url(website, path):
    if path.startswith(("http://", "https://")):
        return path
    return website.rstrip("/") + "/" + path.strip().lstrip("/")


def main():
    ap = argparse.ArgumentParser(description="Fetch each company's key pages.")
    ap.add_argument("slugs", nargs="*", help="company slugs from sample.csv")
    ap.add_argument("--all", action="store_true", help="every company in sample.csv")
    ap.add_argument("--refetch", action="store_true", help="fetch again even if pages exist")
    ap.add_argument("--delay", type=float, default=1.5, help="seconds between requests")
    args = ap.parse_args()

    sample = {r["slug"].strip(): r for r in load_sample()}
    slugs = list(sample) if args.all else [s.strip(" ,") for s in args.slugs if s.strip(" ,")]
    if not slugs:
        fail("name at least one slug, or use --all")
    unknown = [s for s in slugs if s not in sample]
    if unknown:
        fail(f"not in sample.csv: {', '.join(unknown)}")
    pages = load_pages()

    for slug in slugs:
        slug_dir = DATA / slug
        index_path = slug_dir / "pages" / "index.json"
        if index_path.exists() and not args.refetch:
            print(f"{slug}: already collected, skipping (use --refetch to replace)")
            continue
        (slug_dir / "pages").mkdir(parents=True, exist_ok=True)
        for old in (slug_dir / "pages").glob("*.md"):
            old.unlink()
        website = sample[slug]["website"].strip()
        index = []
        for page in pages:
            label = page["label"].strip()
            url = page_url(website, page["path"].strip())
            index.append(save_page(slug_dir, label, url, "live"))
            time.sleep(args.delay)
            years = (page.get("wayback_years") or "").strip()
            if years:
                snap_url, ts = wayback_url(url, float(years))
                time.sleep(args.delay)
                wlabel = f"{label}-wayback"
                if snap_url:
                    index.append(save_page(slug_dir, wlabel, snap_url, "wayback", ts))
                    time.sleep(args.delay)
                else:
                    index.append({"label": wlabel, "url": url, "source": "wayback", "snapshot": None,
                                  "captured": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                  "status": None, "final_url": None, "words": 0, "file": None,
                                  "warnings": [f"no Wayback snapshot near {years} years ago"]})
        index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")
        saved = sum(1 for e in index if e["file"])
        warned = [f"{e['label']}: {'; '.join(e['warnings'])}" for e in index if e["warnings"]]
        print(f"{slug}: saved {saved} of {len(index)} pages")
        for w in warned:
            print(f"  warning, {w}")


if __name__ == "__main__":
    main()

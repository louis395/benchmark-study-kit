"""Shared helpers for the Benchmark Study Kit scripts.

Standard library only. Python 3.9 or newer.
"""
import csv
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "study"
DATA = ROOT / "data"

VALID_SCORES = (0, 1, 2, 3)
MAX_SCORE = 3
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
ID_RE = re.compile(r"^[a-z0-9_]+$")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


class Invalid:
    """Marker for a score that isn't 0, 1, 2, 3, or n/a."""

    def __repr__(self):
        return "INVALID"


INVALID = Invalid()


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def read_text(path):
    return Path(path).read_text(encoding="utf-8")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def load_sample():
    return read_csv(STUDY / "sample.csv")


def load_pages():
    return read_csv(STUDY / "pages.csv")


def load_config():
    path = STUDY / "study.json"
    if not path.exists():
        return {}
    return json.loads(read_text(path))


# ---------- rubric ----------

def rubric_text():
    return read_text(STUDY / "rubric.md")


def rubric_sha(text=None):
    text = text if text is not None else rubric_text()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def rubric_version(text=None):
    text = text if text is not None else rubric_text()
    m = re.search(r"\*\*Version:\*\*\s*(\S+)", text)
    return m.group(1) if m else None


def _score_rows(block):
    """Rows of a 0 to 3 table: {score: definition}."""
    rows = {}
    for line in block.splitlines():
        m = re.match(r"^\|\s*\**\s*([0-3])\s*\**\s*\|\s*([^|]*)\|", line)
        if m:
            rows[int(m.group(1))] = m.group(2).strip()
    return rows


def rubric_shared_scale(text=None):
    """The 0 to 3 table under the '## Scale' heading, if any."""
    text = text if text is not None else rubric_text()
    m = re.search(r"(?ms)^##\s+Scale\s*$(.*?)(?=^##\s)", text + "\n## end\n")
    return _score_rows(m.group(1)) if m else {}


def rubric_dimensions(text=None):
    """Every '### ' section that has an '**ID:**' line.

    Returns a list of dicts: id, name, rows (its own 0 to 3 table), shared.
    """
    text = text if text is not None else rubric_text()
    dims = []
    for part in re.split(r"(?m)^###\s+", text)[1:]:
        m = re.search(r"\*\*ID:\*\*\s*`?([^\s`]+)`?", part)
        if not m:
            continue
        dims.append({
            "id": m.group(1),
            "name": part.splitlines()[0].strip(),
            "rows": _score_rows(part),
            "shared": bool(re.search(r"\*\*Scale:\*\*\s*shared", part, re.I)),
        })
    return dims


def rubric_ids():
    return [d["id"] for d in rubric_dimensions()]


# ---------- scores ----------

def as_score(value):
    """0 to 3 as an int, None for n/a, INVALID for anything else."""
    if isinstance(value, bool):
        return INVALID
    if isinstance(value, int):
        return value if value in VALID_SCORES else INVALID
    if isinstance(value, float) and value.is_integer():
        return as_score(int(value))
    if isinstance(value, str):
        s = value.strip().lower()
        if s in ("n/a", "na"):
            return None
        if s.isdigit():
            return as_score(int(s))
    if value is None:
        return None
    return INVALID


def score_label(score):
    return "n/a" if score is None else str(score)


# ---------- text ----------

_PUNCT = str.maketrans({
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u00ab": '"', "\u00bb": '"',
    "\u00a0": " ", "\u2013": "-", "\u2014": "-", "\u2026": "...",
})


def norm(text):
    """Normalise text so a quote matches the page despite curly quotes or markdown."""
    s = unicodedata.normalize("NFKC", text).translate(_PUNCT)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"[*_`#>|]", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


# ---------- company state ----------

def company_dir(slug):
    return DATA / slug


def done_state(slug, version=None, sha=None):
    """'done', 'stale' (rubric changed since), or 'pending'."""
    marker = company_dir(slug) / "done.json"
    if not marker.exists():
        return "pending"
    info = json.loads(read_text(marker))
    version = version if version is not None else rubric_version()
    sha = sha if sha is not None else rubric_sha()
    if info.get("rubric_version") != version or info.get("rubric_sha") != sha:
        return "stale"
    return "done"


def evidence_files(slug):
    """Page text and screenshots for one company, as paths relative to the repo root."""
    d = company_dir(slug)
    files = sorted((d / "pages").glob("*.md")) if (d / "pages").exists() else []
    shots = []
    if (d / "screenshots").exists():
        shots = sorted(p for p in (d / "screenshots").iterdir()
                       if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"))
    return [str(p.relative_to(ROOT)) for p in files + shots]

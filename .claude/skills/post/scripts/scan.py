#!/usr/bin/env python3
"""Mechanical Voice scan for the /post Pipeline.

Usage:
  python .claude/skills/post/scripts/scan.py draft  content/posts/<slug>.md
  python .claude/skills/post/scripts/scan.py teaser work/<slug>/teaser.md --post content/posts/<slug>.md
  python .claude/skills/post/scripts/scan.py brief  work/<slug>/brief.md

draft and teaser also run the fact checks against work/<slug>/brief.md and
outline.md. brief checks the Research brief against research-log.md and the
hook's research-calls.jsonl in the same folder.

Flags only. Never modifies a file. Exit 0 when the scan ran, 2 on bad
arguments or a missing file. Standard library only (Python 3.10+).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from log_call import blocked_host, privacy_problem  # noqa: E402  (same rules as the hook)

ROOT = Path(__file__).resolve().parents[4]   # scripts → post → skills → .claude → repo
OWN_HOST = "oliverblms.github.io"

# ---------------------------------------------------------------- word lists

BANNED_WORDS = [
    "delve", "tapestry", "testament", "intricate", "meticulous", "meticulously",
    "pivotal", "crucial", "vibrant", "realm", "interplay", "underscore",
    "showcase", "foster", "bolster", "garner", "enduring", "multifaceted",
    "camaraderie", "palpable", "solace", "unravel", "amidst", "seamless",
    "empower", "groundbreaking", "renowned", "profound", "nestled",
]

STIFF_SWAPS = {
    "utilize": "use", "utilise": "use", "attempt": "try", "authored": "wrote",
    "initiate": "start", "facilitate": "help",
}

CHECK_USAGE = ["landscape", "quietly", "steady", "rich",
               "leverage", "robust", "streamline", "transform"]

US_SPELLINGS = {
    "color": "colour", "behavior": "behaviour", "favorite": "favourite",
    "honor": "honour", "labor": "labour", "neighbor": "neighbour",
    "center": "centre", "theater": "theatre", "artifact": "artefact",
    "catalog": "catalogue", "defense": "defence", "gray": "grey",
    "traveled": "travelled", "traveling": "travelling", "modeling": "modelling",
    "modeled": "modelled", "labeled": "labelled", "labeling": "labelling",
    "canceled": "cancelled", "canceling": "cancelling", "analyze": "analyse",
    "organize": "organise", "organization": "organisation",
    "prioritize": "prioritise", "realize": "realise", "recognize": "recognise",
    "standardize": "standardise", "optimize": "optimise",
    "optimization": "optimisation", "summarize": "summarise",
    "emphasize": "emphasise", "apologize": "apologise", "visualize": "visualise",
    "humor": "humour", "flavor": "flavour", "rumor": "rumour",
    "fulfill": "fulfil", "enroll": "enrol", "judgment": "judgement",
}
# Flagged as "check usage": British keeps them in some senses.
US_CHECK = {
    "meter": "metre (unit)", "dialog": "dialogue (not in software UI)",
    "license": "licence (noun)", "program": "programme (not software)",
}
ZE_ALLOW = ("size", "prize", "seiz", "capsiz", "baize", "maize", "bronze",
            "citize", "denize", "frieze", "assize", "ooze")

PHRASES = [
    # significance and dodging "is"
    ("serves as", "significance claim / dodging *is*", "is"),
    ("stands as", "significance claim / dodging *is*", "is"),
    ("a testament to", "significance claim", None),
    ("plays a crucial role", "significance claim", None),
    ("crucial role", "significance claim (author's leak)", None),
    ("pivotal role", "significance claim", None),
    ("vital role", "significance claim", None),
    ("highlights the importance of", "significance claim", None),
    ("marks a shift", "significance claim", None),
    ("sets the stage for", "significance claim", None),
    ("set the stage for", "significance claim", None),
    ("in today's fast-paced world", "significance claim", None),
    ("evolving landscape", "significance claim", None),
    ("in the heart of", "promotional", None),
    ("a diverse array of", "promotional", None),
    ("commitment to", "promotional", None),
    ("valuable insights", "promotional", None),
    ("resonate with", "promotional", None),
    # vague sources and hedges
    ("experts say", "vague source", None),
    ("many believe", "vague source", None),
    ("studies show", "vague source", None),
    ("based on available information", "hedge about sources", None),
    ("while details are limited", "hedge about sources", None),
    # chatbot talk
    ("certainly", "chatbot talk", None),
    ("great question", "chatbot talk", None),
    ("i hope this helps", "chatbot talk", None),
    ("let me know", "chatbot talk", None),
    ("here's a", "chatbot talk", None),
    # stale metaphors and corporate idioms
    ("double-edged sword", "stale metaphor", None),
    ("game-changer", "corporate idiom", None),
    ("game changer", "corporate idiom", None),
    ("elephant in the room", "stale metaphor", None),
    ("move the needle", "corporate idiom", None),
    ("low-hanging fruit", "corporate idiom", None),
    ("bring value to the table", "corporate idiom (author's leak)", None),
    ("earns its keep", "stale metaphor", None),
    # wordy
    ("in order to", "wordy", "to"),
    ("going forward", "wordy", None),
]
WORDY_DECISION = re.compile(r"\b(?:make|makes|made|making) a decision\b", re.I)

SENTENCE_STARTS = ["Additionally", "Moreover", "Furthermore", "Notably"]
CLOSER_STARTS = ["In summary", "In conclusion", "Overall", "Ultimately",
                 "In the end", "In an era where", "Have you ever wondered"]
ING_TAIL = re.compile(
    r",\s*(highlighting|underscoring|ensuring|reflecting|contributing to|fostering|"
    r"enhancing|showcasing|emphasizing|emphasising)\b", re.I)
CONTRAST = [
    re.compile(r"\bnot just\b.+?\bbut\b", re.I),
    re.compile(r"\bit'?s not\b.+?\bit'?s\b", re.I),
    re.compile(r"\bnot\b.+?\bbut\b", re.I),
]
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿\U0001F1E6-\U0001F1FF️]")
BOLD = re.compile(r"\*\*[^*\n]+\*\*|__[^_\n]+__")
LINK_URL = re.compile(r"\]\([^)]*\)")
BARE_URL = re.compile(r"https?://\S+")
SENT_SPLIT = re.compile(r"(?<=[.?!])[\"'”’)\]]*\s+")

TEASER_OPENERS = ["have you ever", "ever felt", "imagine"]
TEASER_BAIT = [
    (re.compile(r"\byou won'?t believe\b", re.I), "you won't believe"),
    (re.compile(r"\bcomment(s|ed|ing)?\b", re.I), "comment"),
    (re.compile(r"\bagree\?", re.I), "agree?"),
    (re.compile(r"\blink in (the )?comments\b", re.I), "link in comments"),
    (re.compile(r"\bthoughts\?", re.I), "thoughts?"),
]


def forms(word: str) -> list[str]:
    """A word plus its simple inflections (-s, -es, -ed, -d, -ing, -ly)."""
    out = {word, word + "s", word + "es", word + "ed", word + "d", word + "ing", word + "ly"}
    if word.endswith("e"):
        out |= {word[:-1] + "ing", word[:-1] + "ation", word[:-1] + "ations"}
    if word.endswith("ize") or word.endswith("ise"):
        out |= {word[:-1] + "ation", word[:-1] + "ations"}
    return sorted(out, key=len, reverse=True)


def word_re(word: str) -> re.Pattern:
    return re.compile(r"\b(?:" + "|".join(re.escape(f) for f in forms(word)) + r")\b", re.I)


BANNED_RE = [(w, word_re(w)) for w in BANNED_WORDS]
SWAP_RE = [(w, s, word_re(w)) for w, s in STIFF_SWAPS.items()]
USAGE_RE = [(w, word_re(w)) for w in CHECK_USAGE]
US_RE = [(w, s, word_re(w)) for w, s in sorted(US_SPELLINGS.items(), key=lambda kv: -len(kv[0]))]
USCHECK_RE = [(w, s, word_re(w)) for w, s in US_CHECK.items()]
ZE_RE = re.compile(r"\b[a-z]+(?:ize|izes|ized|izing|ization|izations|yze|yzes|yzed|yzing)\b", re.I)
PHRASE_RE = [(p, why, swap, re.compile(r"(?<!\w)" + re.escape(p) + r"(?!\w)", re.I))
             for p, why, swap in PHRASES]


# ---------------------------------------------------------------- parsing

def read_file(path: str) -> list[str]:
    p = Path(path)
    if not p.is_file():
        print(f"scan.py: file not found: {path}", file=sys.stderr)
        sys.exit(2)
    return p.read_text(encoding="utf-8").splitlines()


def split_frontmatter(lines: list[str]) -> tuple[dict, dict, int]:
    """Return (fields, field line numbers, index of first body line)."""
    fields, where = {}, {}
    if not lines or lines[0].strip() != "---":
        return fields, where, 0
    for i in range(1, len(lines)):
        line = lines[i]
        if line.strip() == "---":
            return fields, where, i + 1
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val[:1] in "\"'" and val[-1:] == val[:1] and len(val) >= 2:
                val = val[1:-1]
            else:
                val = re.sub(r"\s+#.*$", "", val).strip()
            fields[key] = val
            where[key] = i + 1
    return fields, where, len(lines)


def prose(text: str) -> str:
    """Text for word matching: link URLs and bare URLs removed, curly apostrophes plain."""
    text = LINK_URL.sub("]", text)
    text = BARE_URL.sub(" ", text)
    return text.replace("’", "'").replace("‘", "'")


def sentences(text: str) -> list[str]:
    return [s for s in SENT_SPLIT.split(text.strip()) if s.strip()]


def paragraphs(rows: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Group (line number, text) rows into (first line, joined text) paragraphs."""
    out, cur, start = [], [], 0
    for n, t in rows:
        if t.strip():
            if not cur:
                start = n
            cur.append(t.strip())
        elif cur:
            out.append((start, " ".join(cur)))
            cur = []
    if cur:
        out.append((start, " ".join(cur)))
    return out


# ---------------------------------------------------------------- checks

class Report:
    def __init__(self, parts: list[str]):
        self.parts = parts
        self.flags: dict[str, list[str]] = {p: [] for p in parts}
        self.notes: list[str] = []
        self.stats: list[str] = []
        self._seen: set = set()

    def add(self, part: str, line: int, rule: str, text: str, swap: str | None = None):
        key = (part, line, rule, text.lower())
        if key in self._seen:
            return
        self._seen.add(key)
        where = f" L{line}" if line else ""
        entry = f'- {part}{where}: {rule}: "{text}"' if text else f"- {part}{where}: {rule}"
        if swap:
            entry += f" ({swap})"
        self.flags[part].append(entry)

    def print(self):
        for s in self.stats:
            print(s)
        if self.stats:
            print()
        total = sum(len(v) for v in self.flags.values())
        for n in self.notes:
            print(f"Note: {n}")
        if self.notes:
            print()
        if total == 0:
            print("No flags.")
            return
        for part in self.parts:
            if self.flags[part]:
                print(f"## {part}")
                print("\n".join(self.flags[part]))
                print()
        counts = ", ".join(f"{p} {len(self.flags[p])}" for p in self.parts)
        print(f"Flags: {total} ({counts})")


def _line_no(entry: str) -> int:
    m = re.search(r" L(\d+):", entry)
    return int(m.group(1)) if m else 0


def line_checks(rep: Report, part: str, n: int, raw: str):
    """Word, phrase and formatting checks on one line of reader-facing text."""
    text = prose(raw)
    for w, rx in BANNED_RE:
        for m in rx.finditer(text):
            rep.add(part, n, "banned word", m.group(0))
    for w, s, rx in SWAP_RE:
        for m in rx.finditer(text):
            rep.add(part, n, "stiff word", m.group(0), f"{w} → {s}")
    for w, rx in USAGE_RE:
        for m in rx.finditer(text):
            rep.add(part, n, "check usage", m.group(0))
    for p, why, swap, rx in PHRASE_RE:
        for m in rx.finditer(text):
            rep.add(part, n, f"banned phrase ({why})", m.group(0), f"{p} → {swap}" if swap else None)
    for m in WORDY_DECISION.finditer(text):
        rep.add(part, n, "banned phrase (wordy)", m.group(0), "make a decision → decide")
    for m in ING_TAIL.finditer(text):
        rep.add(part, n, "comment-style -ing tail", m.group(0).lstrip(", "))
    # spelling
    us_hits = set()
    for w, s, rx in US_RE:
        for m in rx.finditer(text):
            if m.group(0).lower() in us_hits:
                continue
            us_hits.add(m.group(0).lower())
            rep.add(part, n, "US spelling", m.group(0), f"{w} → {s}")
    for w, s, rx in USCHECK_RE:
        for m in rx.finditer(text):
            us_hits.add(m.group(0).lower())
            rep.add(part, n, "US spelling? check usage", m.group(0), f"{w} → {s}")
    for m in ZE_RE.finditer(text):
        word = m.group(0)
        low = word.lower()
        if low in us_hits or any(a in low for a in ZE_ALLOW):
            continue
        rep.add(part, n, "check British -ise", word)
    # formatting (raw text)
    for m in BOLD.finditer(raw):
        rep.add(part, n, "bold", m.group(0))
    for m in EMOJI.finditer(raw):
        rep.add(part, n, "emoji", m.group(0))
    if "—" in raw:
        rep.add(part, n, "em dash", _around(raw, raw.index("—")))
    body = BARE_URL.sub(" ", LINK_URL.sub("]", raw))
    if re.search(r"\s--\s", body) or (re.search(r"---", body) and body.strip().strip("-")):
        idx = body.find("--")
        rep.add(part, n, "em dash (-- or ---)", _around(body, idx))


def _around(s: str, i: int, width: int = 30) -> str:
    return s[max(0, i - width): i + width].strip()


def sentence_checks(rep: Report, part: str, paras: list[tuple[int, str]]):
    """Long sentences, sentence starts, contrast pairs (one is allowed: noted, not flagged)."""
    contrast: list[tuple[int, str]] = []
    for start, ptext in paras:
        for s in sentences(prose(ptext)):
            words = s.split()
            if len(words) > 25:
                rep.add(part, start, f"long sentence ({len(words)} words)", " ".join(words[:8]) + " …")
            for w in SENTENCE_STARTS:
                if re.match(rf"{w}\b", s):
                    rep.add(part, start, "banned sentence start", w)
            for w in CLOSER_STARTS:
                if re.match(rf"{re.escape(w)}\b", s, re.I):
                    rep.add(part, start, "closer or warm-up", w)
            if any(rx.search(s) for rx in CONTRAST):
                contrast.append((start, " ".join(words[:10]) + (" …" if len(words) > 10 else "")))
    if len(contrast) == 1:
        n, t = contrast[0]
        rep.notes.append(f'{part} L{n}: one contrast pair ("{t}"): allowed only if it carries the main point')
    elif len(contrast) > 1:
        for n, t in contrast:
            rep.add(part, n, f"contrast pair ({len(contrast)} in total, at most one allowed)", t)


# ---------------------------------------------------------------- modes

def scan_draft(path: str):
    lines = read_file(path)
    fm, where, body_at = split_frontmatter(lines)
    rep = Report(["Frontmatter", "Title", "Summary", "Body", "Facts"])

    for key in ("title", "slug", "date", "summary"):
        if not fm.get(key):
            rep.add("Frontmatter", where.get(key, 1), "missing or empty field", key)
    if "draft" not in fm:
        rep.add("Frontmatter", 1, "missing field", "draft")
    elif fm["draft"] != "true":
        rep.add("Frontmatter", where["draft"], "draft is not true", f"draft: {fm['draft']}")
    if fm.get("slug") and fm["slug"] != Path(path).stem:
        rep.add("Frontmatter", where["slug"], "slug differs from file name", fm["slug"])

    title, summary = fm.get("title", ""), fm.get("summary", "")
    if title:
        tl = where["title"]
        line_checks(rep, "Title", tl, title)
        if "!" in title:
            rep.add("Title", tl, "exclamation mark", title)
        caps = [w for w in title.split()[1:]
                if w[:1].isupper() and not re.match(r"^I('|’|$)", w)]
        if len(caps) > 1:
            rep.add("Title", tl, "check sentence case", " ".join(caps))
    if summary:
        line_checks(rep, "Summary", where["summary"], summary)
        if len(sentences(summary)) > 1:
            rep.add("Summary", where["summary"], "more than one sentence", summary)

    rows = [(i + 1, lines[i]) for i in range(body_at, len(lines))]
    for n, raw in rows:
        if not raw.strip():
            continue
        line_checks(rep, "Body", n, raw)
        if re.match(r"^#{1,6}\s", raw):
            rep.add("Body", n, "heading in a Post", raw.strip())
        if "<!--more-->" in raw:
            rep.add("Body", n, "<!--more--> overrides the summary field", "<!--more-->")
        if "[wording unverified]" in raw:
            rep.add("Body", n, "quote not checked yet", "[wording unverified]")

    paras = paragraphs(rows)
    words = sum(len(prose(t).split()) for _, t in paras)
    rep.stats.append(f"Words: {words}. Paragraphs: {len(paras)}.")
    if words > 600:
        rep.add("Body", rows[0][0] if rows else 1, "over the 600-word hard limit", f"{words} words")
    elif words < 250 or words > 500:
        rep.add("Body", rows[0][0] if rows else 1, "outside 250–500 words", f"{words} words")
    if not 3 <= len(paras) <= 7:
        rep.add("Body", rows[0][0] if rows else 1, "paragraph count outside 3–7", f"{len(paras)} paragraphs")
    for start, ptext in paras:
        if re.match(r"^#{1,6}\s|^[-*]\s|^\d+\.\s", ptext):
            continue
        k = len(sentences(ptext))
        if k > 4:
            rep.add("Body", start, f"paragraph over 4 sentences ({k})", ptext[:40] + " …")

    sentence_checks(rep, "Body", paras)
    fact_checks_draft(rep, Path(path).stem, rows, paras)
    rep.print()


def scan_teaser(path: str, post: str | None):
    lines = read_file(path)
    fm, _, body_at = split_frontmatter(lines)
    rep = Report(["Teaser"])
    rows = [(i + 1, lines[i]) for i in range(body_at, len(lines))]
    while rows and not rows[-1][1].strip():
        rows.pop()
    if not rows:
        rep.add("Teaser", body_at + 1, "empty Teaser", "")
        rep.print()
        return

    link_n, link_line = rows[-1]
    text_rows = rows[:-1]
    m = re.search(r"(https?://\S+)\s*$", link_line)
    if not m:
        rep.add("Teaser", link_n, "no URL on the last line", link_line.strip())
    elif fm.get("url") and m.group(1) != fm["url"]:
        rep.add("Teaser", link_n, "last-line URL differs from the frontmatter url", f"{m.group(1)} vs {fm['url']}")
    elif not fm.get("url"):
        rep.add("Teaser", 1, "missing url: in frontmatter", "")

    for n, raw in text_rows:
        if raw.strip():
            line_checks(rep, "Teaser", n, raw)
            for h in re.finditer(r"(?<![\w&/])#[A-Za-z]\w*", raw):
                rep.add("Teaser", n, "hashtag", h.group(0))
            for rx, _ in TEASER_BAIT:
                for b in rx.finditer(raw):
                    rep.add("Teaser", n, "bait phrase", b.group(0))

    teaser_text = "\n".join(t for _, t in text_rows).strip()
    paras = paragraphs(text_rows)
    sents = sentences(prose(" ".join(t for _, t in paras)))
    first = sents[0] if sents else ""
    first_line = paras[0][0] if paras else body_at + 1
    rep.stats.append(f"First sentence: {len(first)} chars. Teaser: {len(teaser_text)} chars without the link line.")
    if len(first) > 140:
        rep.add("Teaser", first_line, f"first sentence over 140 characters ({len(first)})", first[:50] + " …")
    if len(teaser_text) > 400:
        rep.add("Teaser", first_line, f"over 400 characters without the link line ({len(teaser_text)})", "")
    if len(sents) >= 2 and sents[0].rstrip().endswith("?") and sents[1].rstrip().endswith("?"):
        rep.add("Teaser", first_line, "two questions in a row at the start", sents[1])
    for o in TEASER_OPENERS:
        if first.lower().startswith(o):
            rep.add("Teaser", first_line, "warm-up opener", first[:40])

    if post:
        pfm, _, _ = split_frontmatter(read_file(post))
        tw = _words(teaser_text)
        for label in ("title", "summary"):
            src = _words(pfm.get(label, ""))
            grams = {tuple(src[i:i + 6]) for i in range(len(src) - 5)}
            hits = [i for i in range(len(tw) - 5) if tuple(tw[i:i + 6]) in grams]
            for run in _runs(hits):
                rep.add("Teaser", first_line, f"copies the Post {label}",
                        " ".join(tw[run[0]:run[-1] + 6]))
        fact_checks_teaser(rep, teaser_text, first_line, post)

    sentence_checks(rep, "Teaser", paras)
    rep.print()


def _words(s: str) -> list[str]:
    return [w for w in re.sub(r"[^\w\s']", " ", s.lower().replace("’", "'")).split() if w]


def _runs(idx: list[int]) -> list[list[int]]:
    runs: list[list[int]] = []
    for i in idx:
        if runs and i == runs[-1][-1] + 1:
            runs[-1].append(i)
        else:
            runs.append([i])
    return runs


# ---------------------------------------------------------------- facts: shared parsing

MD_LINK = re.compile(r"\[[^\]]*\]\((\S+?)\)")
FIGURE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)*%?")
KFACT = re.compile(r"^-\s+(K\d+)\s+\(([^)]*)\)\s+(.*)$")
KID = re.compile(r"\bK\d+\b")
STATUSES = ("confirmed", "abstract only")


def norm_url(url: str) -> str:
    """Compare URLs without fragment, trailing slash or trailing punctuation."""
    url = url.strip().strip("<>").rstrip(".,;")
    try:
        p = urlsplit(url)
    except ValueError:
        return url
    path = p.path.rstrip("/")
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), path, p.query, ""))


def md_sections(lines: list[str], start: int, level: str = "## ") -> dict[str, list[tuple[int, str]]]:
    """Split lines into {heading: [(line number, text)]} on headings of one level."""
    out: dict[str, list[tuple[int, str]]] = {}
    cur = None
    for i in range(start, len(lines)):
        line = lines[i]
        if line.startswith(level):
            cur = line[len(level):].strip()
            out[cur] = []
        elif cur is not None:
            out[cur].append((i + 1, line))
    return out


def figures(text: str) -> list[str]:
    """Numbers in prose worth checking: skip bare single digits ("three teams" style counts)."""
    out = []
    for m in FIGURE.finditer(prose(text)):
        f = m.group(0)
        if re.fullmatch(r"\d", f):
            continue
        out.append(f)
    return out


def has_figure(fig: str, pool: str) -> bool:
    digits = fig.rstrip("%")
    return re.search(r"(?<![\d.,])" + re.escape(digits) + r"(?![\d])", pool) is not None


class Brief:
    """The parts of work/<slug>/brief.md the checks need."""

    def __init__(self, path: Path):
        self.path = path
        self.lines = path.read_text(encoding="utf-8").splitlines()
        self.fm, self.where, body = split_frontmatter(self.lines)
        self.sec = md_sections(self.lines, body)
        self.facts: dict[str, dict] = {}
        for n, t in self.sec.get("Key facts", []):
            m = KFACT.match(t.strip())
            if m:
                self.facts[m.group(1)] = {"line": n, "status": m.group(2).strip(),
                                          "text": m.group(3), "urls": MD_LINK.findall(m.group(3))}
        self.fact_urls = {norm_url(u) for f in self.facts.values() for u in f["urls"]}
        self.unconfirmed_urls = {norm_url(u) for _, t in self.sec.get("Unconfirmed", [])
                                 for u in MD_LINK.findall(t)}
        self.fact_pool = " ".join(prose(f["text"]) for f in self.facts.values())

    @property
    def new_rules(self) -> bool:
        return "log" in self.fm


def load_brief(slug: str) -> tuple[Brief | None, str | None]:
    path = ROOT / "work" / slug / "brief.md"
    if not path.is_file():
        return None, "No brief: fact checks skipped"
    b = Brief(path)
    if not b.new_rules:
        return None, "Brief predates the research rules (no log: field): fact checks skipped"
    return b, None


def body_links(rows: list[tuple[int, str]]) -> list[tuple[int, str]]:
    out = []
    for n, raw in rows:
        for u in MD_LINK.findall(raw):
            out.append((n, u))
    return out


def para_of(line: int, paras: list[tuple[int, str]]) -> int:
    idx = 0
    for i, (start, _) in enumerate(paras, 1):
        if start <= line:
            idx = i
    return idx


def fact_checks_draft(rep: Report, slug: str, rows: list[tuple[int, str]], paras: list[tuple[int, str]]):
    brief, why = load_brief(slug)
    if not brief:
        rep.notes.append(why)
        return
    links = body_links(rows)
    linked = set()
    for n, url in links:
        if not url.startswith(("http://", "https://")):
            continue  # relative link: the author's own site
        if (urlsplit(url).hostname or "").lower() == OWN_HOST:
            continue
        u = norm_url(url)
        linked.add(u)
        p = para_of(n, paras)
        if u in brief.fact_urls:
            continue
        if u in brief.unconfirmed_urls:
            rep.add("Facts", n, f"Links: unconfirmed source (paragraph {p})", url)
        else:
            rep.add("Facts", n, f"Links: not in brief (paragraph {p})", url)
    outline = ROOT / "work" / slug / "outline.md"
    if outline.is_file():
        olines = outline.read_text(encoding="utf-8").splitlines()
        _, _, ob = split_frontmatter(olines)
        for n, t in md_sections(olines, ob).get("Links to use inline", []):
            kid = KID.search(t)
            for u in MD_LINK.findall(t):
                if norm_url(u) not in linked:
                    rep.add("Facts", 0, "Coverage: planned in the Outline but not linked",
                            f"{kid.group(0) if kid else '?'} {u}")
    for start, ptext in paras:
        for f in figures(ptext):
            if not has_figure(f, brief.fact_pool):
                rep.add("Facts", start, "Numbers: check, figure in no Key fact", f)


def fact_checks_teaser(rep: Report, teaser_text: str, first_line: int, post: str):
    plines = read_file(post)
    _, _, pb = split_frontmatter(plines)
    post_body = prose("\n".join(plines[pb:]))
    for f in figures(teaser_text):
        if not has_figure(f, post_body):
            rep.add("Teaser", first_line, "figure not in the Post", f)


# ---------------------------------------------------------------- brief mode

LIMITS = {"brief": (15, 20, 20), "redo": (10, 20, 20), "add-fact": (2, 2, 3)}  # soft searches, hard searches, fetches


def read_log(path: Path) -> tuple[list[str], set[str], set[str], set[str]]:
    """Return (queries, page URLs, K ids marked used, all text) from research-log.md."""
    queries, urls, used = [], set(), set()
    if not path.is_file():
        return queries, urls, used, set()
    part = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            part = line[4:].strip().lower()
            continue
        if line.startswith("## "):
            part = None
            continue
        m = re.match(r"^\s*\d+\.\s+(.*)$", line)
        if m and part == "searches":
            q = re.split(r"\s+(?:→|->)\s+", m.group(1), maxsplit=1)[0].strip()
            if len(q) >= 2 and q[0] in "\"“" and q[-1] in "\"”":
                q = q[1:-1]
            queries.append(q.strip())
        elif m and part == "pages":
            u = m.group(1).strip().strip("<>")
            if u.startswith("http"):
                urls.add(norm_url(u.split()[0]))
        for g in re.finditer(r"used\s*(?:→|->)\s*((?:K\d+[\s,]*)+)", line):
            used |= set(KID.findall(g.group(1)))
    return queries, urls, used, {"exists"}


def read_calls(path: Path) -> tuple[list[dict], list[dict], list[str]]:
    """Return (all calls, calls of the latest run with its header first, error lines)."""
    calls, runs, errors = [], [], []
    if not path.is_file():
        return calls, runs, errors
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            errors.append(line[:80])
            continue
        if "run" in rec:
            runs.append([rec])
        elif "error" in rec:
            errors.append(rec["error"])
        else:
            calls.append(rec)
            if not runs:
                runs.append([{"run": 1, "mode": "brief"}])
            runs[-1].append(rec)
    return calls, runs, errors


def scan_brief(path: str):
    read_file(path)  # exits 2 if missing
    b = Brief(Path(path))
    folder = Path(path).parent
    rep = Report(["Grounding", "Conciseness", "Relevance", "Budget", "Privacy"])

    if not b.new_rules:
        rep.add("Grounding", b.where.get("stage", 1), "brief predates the research rules (no log: field): redo it", "")
    # Grounding: the brief itself
    q_log, log_urls, used, log_ok = read_log(folder / "research-log.md")
    if not log_ok:
        rep.add("Grounding", 0, "research-log.md is missing", "")
    for kid, f in b.facts.items():
        if f["status"] not in STATUSES:
            rep.add("Grounding", f["line"], f"{kid} has status \"{f['status']}\"; only confirmed or abstract only", "")
        if not f["urls"]:
            rep.add("Grounding", f["line"], f"{kid} has no source URL", "")
        if f["text"].count('under "') < len(f["urls"]):
            rep.add("Grounding", f["line"], f"{kid} lacks a locator (under \"…\") for each source", "")
        if log_ok and kid not in used:
            rep.add("Grounding", f["line"], f"{kid} has no log entry", "")
    # Grounding: raw calls against the log
    calls, runs, errors = read_calls(folder / "research-calls.jsonl")
    for e in errors:
        rep.add("Grounding", 0, "hook error line", e)
    if not calls:
        if q_log or log_urls:
            rep.add("Grounding", 0, "No raw call list: the hook didn't run", "")
    else:
        q_raw = {c.get("query", "").strip() for c in calls if c.get("tool") == "WebSearch"}
        u_raw = {norm_url(c.get("url", "")) for c in calls if c.get("tool") == "WebFetch"}
        q_logset = set(q_log)
        for q in sorted(q_raw - q_logset):
            rep.add("Grounding", 0, "search not in the log", q)
        for u in sorted(u_raw - log_urls):
            rep.add("Grounding", 0, "fetch not in the log", u)
        for q in sorted(q_logset - q_raw):
            rep.add("Grounding", 0, "log search with no raw call", q)
        for u in sorted(log_urls - u_raw):
            rep.add("Grounding", 0, "log page with no raw call", u)

    # Conciseness
    sources = [n for n, t in b.sec.get("Sources", []) if t.strip().startswith("-") and MD_LINK.search(t)]
    if not 3 <= len(sources) <= 6:
        rep.add("Conciseness", sources[0] if sources else 0, f"{len(sources)} sources, not 3–6", "")
    quotes = [(n, t) for n, t in b.sec.get("Quotes", []) if t.strip().startswith('- "')]
    if len(quotes) > 2:
        rep.add("Conciseness", quotes[0][0], f"{len(quotes)} quotes, at most 2", "")
    for n, t in quotes:
        m = re.match(r'^\s*-\s+"(.*)"', t.split("[wording unverified]")[0].rstrip())
        if m and len(m.group(1)) > 125:
            rep.add("Conciseness", n, f"quote over 125 characters ({len(m.group(1))})", m.group(1)[:40] + " …")
        if "[wording unverified]" not in t:
            rep.add("Conciseness", n, "quote without [wording unverified]", "")
    angles = md_sections([t for _, t in b.sec.get("Angles", [])], 0, "### ")
    if not 2 <= len(angles) <= 3:
        rep.add("Conciseness", 0, f"{len(angles)} angles, not 2–3", "")
    for kid, f in b.facts.items():
        before = f["text"].split("[")[0]
        if len(sentences(before)) > 1:
            rep.add("Conciseness", f["line"], f"{kid} is more than one sentence", before[:40] + " …")

    # Relevance
    cited = set()
    for name, alines in angles.items():
        for _, t in alines:
            if t.strip().lower().startswith("- backing"):
                ids = set(KID.findall(t))
                cited |= ids
                for k in sorted(ids - set(b.facts)):
                    rep.add("Relevance", 0, f"angle \"{name[:40]}\" cites {k}, which isn't a Key fact", "")
    for kid, f in b.facts.items():
        if kid not in cited:
            rep.add("Relevance", f["line"], f"{kid} backs no angle", "")

    # Budget: the latest run
    if runs:
        head, run_calls = runs[-1][0], runs[-1][1:]
        mode = head.get("mode", "brief")
        soft, hard, fmax = LIMITS.get(mode, LIMITS["brief"])
        ns = sum(1 for c in run_calls if c.get("tool") == "WebSearch")
        nf = sum(1 for c in run_calls if c.get("tool") == "WebFetch")
        rep.stats.append(f"Run {head.get('run', '?')} ({mode}): {ns} searches, {nf} fetches.")
        if ns > hard:
            rep.add("Budget", 0, f"{ns} searches: over the hard stop of {hard}", "")
        elif ns > soft:
            rep.add("Budget", 0, f"{ns} searches: over {soft}", "")
        if nf > fmax:
            rep.add("Budget", 0, f"{nf} fetches: over {fmax}", "")
        # frontmatter counts belong to the latest brief or redo run
        main = next((r for r in reversed(runs) if r[0].get("mode") in ("brief", "redo")), None)
        if main:
            ms = sum(1 for c in main[1:] if c.get("tool") == "WebSearch")
            mf = sum(1 for c in main[1:] if c.get("tool") == "WebFetch")
            for key, real in (("searches_used", ms), ("fetches_used", mf)):
                val = b.fm.get(key, "")
                if val.isdigit() and int(val) != real:
                    rep.add("Budget", b.where.get(key, 0), f"{key} is {val}, the raw list has {real}", "")

    # Privacy
    for c in calls:
        what = c.get("query") or c.get("url", "")
        if c.get("decision") == "deny":
            rep.notes.append(f"denied {c.get('tool')}: {what} ({c.get('reason', '')})")
            continue
        for field in ("query", "url", "prompt"):
            why = privacy_problem(str(c.get(field, "")))
            if why:
                rep.add("Privacy", 0, f"{c.get('tool')} {field} {why}", what)
        if c.get("tool") == "WebFetch" and blocked_host(c.get("url", "")):
            rep.add("Privacy", 0, "fetch to a blocked library", c.get("url", ""))

    # The researcher's verdict against this scan
    for n, t in b.sec.get("Quality", []):
        m = re.match(r"^\s*-\s+(Grounding|Conciseness|Relevance):\s*(ok|weak)", t)
        if m and m.group(2) == "ok" and rep.flags[m.group(1)]:
            rep.add(m.group(1), n, f"Quality says {m.group(1)} ok; scan disagrees", "")

    rep.print()


def main():
    ap = argparse.ArgumentParser(description="Scan a Draft, a Teaser or a Research brief. Flags only.")
    ap.add_argument("mode", choices=["draft", "teaser", "brief"])
    ap.add_argument("path")
    ap.add_argument("--post", help="the Post file, for the Teaser's copy check")
    try:
        args = ap.parse_args()
    except SystemExit:
        sys.exit(2)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    if args.mode == "draft":
        scan_draft(args.path)
    elif args.mode == "brief":
        scan_brief(args.path)
    else:
        scan_teaser(args.path, args.post)
    sys.exit(0)


if __name__ == "__main__":
    main()

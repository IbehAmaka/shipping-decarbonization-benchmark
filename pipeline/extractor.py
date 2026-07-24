"""Indicator extraction.

For each LLM indicator we send the candidate report pages (each labelled with
its page number) to Claude and ask for a strict JSON object containing the
extracted value, a 0-3 score against the rubric anchors, and a verbatim quote +
page for the citation. We then VERIFY the quote actually appears in the report.

Verification is deliberately robust: sustainability-report PDFs routinely break
naive matching with hyphenated line breaks ("emis-\nsions"), subscripts
("CO2" written with a subscript 2), en-dashes, smart quotes and non-breaking
spaces. The matcher normalises all of that and falls back to high token overlap,
so a *real* quote is not falsely flagged. Only genuinely unfindable quotes are
flagged and score-capped. The model's raw score is retained as `model_score` so
a false cap can be undone by reverify.py without a re-extraction.

`page` is the PDF's physical page index (used for citation verification).
`page_folio` is the printed page number shown on that page, when the model can
read it — a best-effort convenience for human auditors, not a scored value.

Set ANTHROPIC_API_KEY to run for real, or pass mock=True for a deterministic
dry run that exercises the whole pipeline with no API calls or PDFs.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata

SYSTEM = (
    "You are an ESG disclosure analyst extracting a single indicator from a "
    "shipping company's sustainability report. You are rigorous and never invent "
    "figures. If the indicator is not disclosed in the provided pages, you say so."
)

PROMPT = """Indicator: {name}
Definition / what counts: score this indicator 0-3 using these anchors:
0 = {a0}
1 = {a1}
2 = {a2}
3 = {a3}

Below are candidate pages from {company}'s sustainability report. Each page is
tagged [PAGE n]. Use ONLY this text.

{pages}

Return ONLY a JSON object, no prose, no markdown fences:
{{
  "disclosed": true/false,
  "value": <number or short string or null>,
  "unit": <string or null>,
  "page": <the [PAGE n] integer your evidence came from, or null>,
  "page_folio": <the printed page number shown on that page, or null>,
  "quote_snippet": <a VERBATIM span (<=25 words) copied exactly from that page, or null>,
  "score": <integer 0-3>,
  "score_justification": <one sentence>
}}
Rules: quote_snippet must be copied word-for-word from one of the pages above.
If not disclosed, set disclosed=false, value/page/quote null, score 0."""

RETRY_SUFFIX = "\n\nYour previous reply was not valid JSON. Return ONLY the JSON object, nothing else."

TOKEN_OVERLAP_THRESHOLD = 0.8


# --- robust text matching --------------------------------------------------

def collapse(text):
    """Continuous alphanumeric form: NFKC, lowercase, drop EVERYTHING that is not
    a-z/0-9 (spaces, newlines, hyphens, subscripts, dashes, quotes). This makes
    'well-to-\nwake', 'well-to-wake', 'gCO2/MJ' and 'g CO2 / MJ' all identical,
    so line-break hyphenation and special characters can't cause false misses."""
    if not text:
        return ""
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", str(text)).lower())


def normalize(text):
    """Token form (space-separated) for the overlap fallback."""
    if not text:
        return ""
    text = re.sub(r"-\s*\n\s*", "", str(text))
    text = unicodedata.normalize("NFKC", text).lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def match_quote(quote, pages):
    """Return (verified, matched_page). Collapsed-string substring on any page
    first (robust to spacing/hyphens/subscripts), then a token-overlap fallback.
    matched_page corrects a mislabelled citation."""
    qc = collapse(quote)
    if not qc:
        return False, None

    for pg in pages:
        if qc in collapse(pg["text"]):
            return True, pg["page"]

    qtokens = normalize(quote).split()
    if qtokens:
        best_ratio, best_page = 0.0, None
        for pg in pages:
            ptokens = set(normalize(pg["text"]).split())
            ratio = sum(1 for t in qtokens if t in ptokens) / len(qtokens)
            if ratio > best_ratio:
                best_ratio, best_page = ratio, pg["page"]
        if best_ratio >= TOKEN_OVERLAP_THRESHOLD:
            return True, best_page

    return False, None


# --- JSON parsing ----------------------------------------------------------

def parse_json(text):
    """Forgiving parse: strip fences, grab first {...}, drop trailing commas."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise json.JSONDecodeError("no JSON object found", text, 0)
    block = re.sub(r",\s*([}\]])", r"\1", m.group(0))
    return json.loads(block)


# --- extraction ------------------------------------------------------------

def _mock_result(company, indicator):
    seed = int(hashlib.md5(f"{company}:{indicator['id']}".encode()).hexdigest(), 16)
    score = seed % 4
    return {
        "indicator": indicator["id"], "disclosed": score > 0,
        "value": f"mock-{score}" if score else None, "unit": None,
        "page": (seed % 90) + 1 if score else None, "page_folio": None,
        "quote_snippet": None, "score": score, "model_score": score,
        "score_justification": "MOCK MODE - deterministic stub, not a real extraction.",
        "citation_verified": False, "flags": ["mock"],
    }


def _empty(indicator, justification, flag):
    return {"indicator": indicator["id"], "disclosed": False, "value": None,
            "unit": None, "page": None, "page_folio": None, "quote_snippet": None,
            "score": 0, "model_score": 0, "score_justification": justification,
            "citation_verified": False, "flags": [flag]}


def _call_and_parse(client, model, prompt, max_attempts=2):
    """Call the model and parse JSON, retrying once with a firmer instruction if
    the first reply is unparseable."""
    last_error = None
    for attempt in range(max_attempts):
        content = prompt if attempt == 0 else prompt + RETRY_SUFFIX
        msg = client.messages.create(
            model=model, max_tokens=600, system=SYSTEM,
            messages=[{"role": "user", "content": content}],
        )
        raw = "".join(b.text for b in msg.content if getattr(b, "type", None) == "text")
        try:
            return parse_json(raw)
        except json.JSONDecodeError as e:
            last_error = e
    raise last_error


def extract_indicator(company, indicator, candidate_pages, model, mock=False):
    if mock:
        return _mock_result(company, indicator)

    if not candidate_pages:
        return _empty(indicator, "No candidate pages matched this indicator's keywords.",
                      "no_candidate_pages")

    from anthropic import Anthropic

    client = Anthropic()
    pages_blob = "\n\n".join(f"[PAGE {pg['page']}]\n{pg['text']}" for pg in candidate_pages)
    a = indicator["anchors"]
    prompt = PROMPT.format(name=indicator["name"], company=company, pages=pages_blob,
                           a0=a["0"], a1=a["1"], a2=a["2"], a3=a["3"])

    try:
        data = _call_and_parse(client, model, prompt)
    except json.JSONDecodeError:
        return _empty(indicator, "Extractor returned unparseable JSON after retry.", "parse_error")

    flags = []
    verified, matched_page = match_quote(data.get("quote_snippet"), candidate_pages)
    model_score = int(data.get("score", 0) or 0)
    score = model_score
    if data.get("disclosed") and not verified:
        flags.append("unverified_citation")
        score = min(score, 1)

    return {
        "indicator": indicator["id"],
        "disclosed": bool(data.get("disclosed")),
        "value": data.get("value"),
        "unit": data.get("unit"),
        "page": matched_page if (verified and matched_page) else data.get("page"),
        "page_folio": data.get("page_folio"),
        "quote_snippet": data.get("quote_snippet"),
        "score": score,
        "model_score": model_score,
        "score_justification": data.get("score_justification", ""),
        "citation_verified": verified,
        "flags": flags,
    }

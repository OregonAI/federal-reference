#!/usr/bin/env python3
"""Tests for the whole-publication NIST intake (#42): FIPS 140 and SP 800-63.

    python3 src/check_nist_publications.py

Run in CI (`generated` job). Same shape as check_nist_controls.py: plain assertions, mostly
NEGATIVE ones (a citation to a withdrawn revision must not be answered by another revision's
text), each written and watched FAIL before the code that satisfies it existed.

EXPECTED VALUES COME FROM THE SOURCE, NOT FROM THE CODE. Every literal below was read off the
NIST PDF or NIST's own publication page (the page of record is named in each manifest entry),
never recomputed by the ingester: a test that derives its expectation from the function under
test passes by construction.
"""
from __future__ import annotations

import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

FAILS: list[str] = []


def check(desc: str, ok: bool, detail: str = "") -> None:
    print(f"  {'ok  ' if ok else 'FAIL'}  {desc}")
    if not ok:
        FAILS.append(f"{desc}{': ' + detail if detail else ''}")


def load(doc_id: str) -> tuple[dict, str] | None:
    path = ROOT / "instruments" / f"{doc_id}.md"
    if not path.is_file():
        return None
    _, head, body = path.read_text(encoding="utf-8").split("---", 2)
    return yaml.safe_load(head), body


# What the PDFs and NIST's pages say, transcribed by hand (see the module docstring).
#   id: (citation, version, amended_on, status, printed phrases that must be in the body,
#        phrases the reproduction basis must record)
HELD = {
    "fips-140-3": dict(
        citation="FIPS 140-3", version="140-3", amended_on="2019-03-22", status="current",
        url="https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.140-3.pdf",
        body=["FIPS PUB 140-3", "ISO/IEC 19790:2012(E)", "NIST SP 800-140C"],
        basis=["17 U.S.C. § 105", "ISO/IEC 19790", "NOT reproduced"]),
    "fips-140-2": dict(
        citation="FIPS 140-2", version="140-2", amended_on="2002-12-03", status="superseded",
        url="https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.140-2.pdf",
        body=["FIPS PUB 140-2", "CHANGE NOTICES (12-03-2002)", "Zeroization"],
        basis=["17 U.S.C. § 105", "Common Criteria"]),
    "nist-sp-800-63-4": dict(
        citation="NIST SP 800-63-4", version="Rev. 4", amended_on=None, status="current",
        url="https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63-4.pdf",
        body=["NIST SP 800-63-4", "Digital Identity Guidelines", "Supersedes NIST SP 800-63-3"],
        basis=["17 U.S.C. § 105", "not subject to copyright in the United States"]),
    "nist-sp-800-63a-4": dict(
        citation="NIST SP 800-63A-4", version="Rev. 4", amended_on=None, status="current",
        url="https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63a-4.pdf",
        body=["NIST SP 800-63A-4", "Identity Proofing and Enrollment"],
        basis=["17 U.S.C. § 105", "not subject to copyright in the United States"]),
}


def test_held_publications() -> None:
    for did, want in HELD.items():
        got = load(did)
        check(f"{did}: a document exists", got is not None)
        if got is None:
            continue
        fm, body = got
        check(f"{did}: kind, issuer and doc_type", fm.get("instrument_kind") == "nist_publication"
              and fm.get("issuing_body") == "National Institute of Standards and Technology"
              and fm.get("doc_type") == "federal_instrument", str(fm.get("instrument_kind")))
        check(f"{did}: records its version ({want['version']})", fm.get("version") == want["version"],
              str(fm.get("version")))
        check(f"{did}: citation is {want['citation']!r}", fm.get("citation") == want["citation"],
              str(fm.get("citation")))
        check(f"{did}: amended_on is the date the held text prints", fm.get("amended_on") == want["amended_on"],
              str(fm.get("amended_on")))
        check(f"{did}: status {want['status']}", fm.get("status") == want["status"], str(fm.get("status")))
        check(f"{did}: source is NIST's own publisher host", fm.get("source_url") == want["url"],
              str(fm.get("source_url")))
        check(f"{did}: verbatim, and the reproduction basis is recorded per document",
              fm.get("content_mode") == "verbatim"
              and all(p in str(fm.get("reproduction_basis")) for p in want["basis"]),
              str(fm.get("reproduction_basis"))[:200])
        check(f"{did}: never verified by an agent", fm.get("last_verified") == "" and fm.get("verified_by") == "")
        full = body.split("## Full text", 1)[-1]
        check(f"{did}: the full text carries the printed identity",
              all(p in full for p in want["body"]),
              str([p for p in want["body"] if p not in full]))
        check(f"{did}: not described as CURRENT text (a dated edition, AGENTS.md rule 3)",
              "CURRENT text" not in body.split("## Full text", 1)[0])
        check(f"{did}: a whole publication, not held in part",
              "Held in part" not in body.split("## Full text", 1)[0])


def test_split_word_second_pass() -> None:
    """pypdf splits words inside FIPS 140-2's 2003 text layer (3,386 of them), and the counting
    rule of repair_split_words() leaves ~26 where poppler read a word pypdf also produced whole
    elsewhere on the page (`i n`). The second pass joins two adjacent fragments ONLY when neither
    is a word poppler read on that page and their concatenation is one -- the same criterion
    check_extraction.split_word_problems() applies (a second check, not an independent one)."""
    from ingest_instruments import repair_split_words as _repair

    def repair_split_words(py, pop):
        return _repair(py, pop, fragments=True)

    # Balanced counts: poppler read ONE `in` on the page and pypdf produced one whole `in` (a
    # different word, glued by poppler) plus the split `i n`, so the counting rule has nothing
    # unmatched to join and the split survives.
    py = [["modules i n which keys are used", "x in"]]
    pop = [["modules in which keys are used", "x"]]
    got = repair_split_words(py, pop)[0]
    check("a fragment pair neither of which poppler read, whose join it read, is rejoined",
          got[0] == "modules in which keys are used", got[0])
    check("with the pass off (SP 800-53's engine) the same split is left exactly as pypdf had it",
          _repair(py, pop)[0] == py[0], str(_repair(py, pop)[0]))
    check("a fragment that is itself a word poppler read is not joined to its neighbour",
          repair_split_words([["rate o f x", "of"]], [["rate o f x", "of"]])[0] == ["rate o f x", "of"])
    check("one fragment is enough when the other is a word elsewhere on the page (`a n` -> `an`)",
          repair_split_words([["using a n unevaluated system", "an"]],
                             [["using an unevaluated system", "a"]])[0][0]
          == "using an unevaluated system")
    # SP 800-63A-4's glossary: pypdf breaks a word across two lines (`authentic` / `ation events`).
    check("a word broken across two lines is rejoined when poppler reads it whole on the page",
          repair_split_words([["to communicate authentic", "ation events and attributes to an RP.", "next"]],
                             [["to communicate authentication events and attributes to an RP.", "next"]])[0]
          == ["to communicate authentication events and attributes to an RP.", "next"])
    check("a fragment before a line-end hyphen is rejoined when poppler reads the whole compound",
          repair_split_words([["a metal or plastic pr oduction-", "grade enclosure"]],
                             [["a metal or plastic production-grade enclosure"]])[0]
          == ["a metal or plastic production-grade enclosure"])
    check("two lines whose edge words are both real words are never joined",
          repair_split_words([["the rate of", "ten percent"]], [["the rate of ten percent often"]])[0]
          == ["the rate of", "ten percent"])
    check("a typographic ligature glyph is written as its letters, so `verification` is searchable",
          repair_split_words([["identity proo\ufb01ng and veri\ufb01cation, \ufb02ow, o\ufb03ce"]],
                             [["identity proofing and verification, flow, office"]])[0]
          == ["identity proofing and verification, flow, office"])
    check("a single stray letter with no joined word on the page is left alone",
          repair_split_words([["see Fig u re"]], [["see Fig ure"]])[0] == ["see Fig ure"])


def test_whole_publication_split_check() -> None:
    """check_extraction's split-word check was written for SP 800-53's catalog window. A
    publication held whole is checked over every page it holds."""
    import check_extraction as ce

    raw = ROOT / "_meta" / "snapshots" / "fips-140-2.pdf"
    plain = ce.split_words_in(raw, "pypdf")
    check("FIPS 140-2 read with plain pypdf has thousands of split words (why it opts into poppler)",
          len(plain) > 3000, str(len(plain)))
    fixed = ce.split_words_in(raw, "pypdf+pdftotext+joins")
    check("the same publication read through the repaired engine has none", fixed == [], str(fixed[:3]))
    check("held_split_words() reports a whole publication that opted in and is clean as None",
          ce.held_split_words(raw, "pypdf+pdftotext+joins", whole=True) is None)


def test_resolution() -> None:
    """The REAL resolver over the REAL held documents. Mostly refusals: the dangerous answer is
    the plausible wrong one (140-3 text handed back for a 140-2 citation, 63-4 text handed back
    for the 63-3 that IRS Pub 1075 and 6 CFR 37 cite)."""
    from corpus_toolkit import config as cfg
    from corpus_toolkit.mcp.framework import CorpusFramework

    fw = CorpusFramework(cfg.load("_meta/corpus.yml"))
    fw.search_corpus = lambda *a, **k: []

    def resolve(c: str):
        r = fw.resolve_citation(c)
        return [m["id"] for m in r.get("matches", [])], (r.get("note") or "")

    # --- FIPS 140
    for c, want in (("FIPS PUB 140-3 Level 2 overall, Level 3 physical", ["fips-140-3"]),
                    ("references: NIST FIPS PUB 140-3; and nothing else", ["fips-140-3"]),
                    ("FIPS 140-2", ["fips-140-2"]),
                    ("encryption product that is FIPS 140 -2 certi fied", ["fips-140-2"]),
                    ("Attribution: FIPS 140 \u2013 2, Security Requirements for Cryptographic Modules", ["fips-140-2"])):
        ids, note = resolve(c)
        check(f"{c!r} resolves to exactly {want}", ids == want, f"{ids} {note}")
    ids, note = resolve("FIPS 140-2")
    check("a FIPS 140-2 citation is answered by 140-2 and the note says it is superseded by 140-3",
          "superseded" in note.lower() and "FIPS 140-3" in note, note)
    ids, note = resolve("FIPS 140-1")
    check("FIPS 140-1 (1994) is not held and is not answered by 140-2 or 140-3",
          ids == [] and "140-1" in note and "not held" in note.lower(), f"{ids} {note}")
    ids, note = resolve("FIPS 140 Level 1 requirements")
    check("a citation naming no edition returns both held editions and says which is in force",
          ids == ["fips-140-3", "fips-140-2"] and "no edition" in note.lower() and "in force" in note, f"{ids} {note}")
    ids, note = resolve("FIPS 197, Advanced Encryption Standard")
    check("another FIPS is not answered by FIPS 140", not any(i.startswith("fips-140") for i in ids), f"{ids}")

    # --- SP 800-63
    for c, want in (("NIST SP 800-63-4", ["nist-sp-800-63-4"]),
                    ("NIST Special Publications 800-63-4 Digital Identity Guidelines", ["nist-sp-800-63-4"]),
                    ("SP 800-63A-4, Identity Proofing", ["nist-sp-800-63a-4"])):
        ids, note = resolve(c)
        check(f"{c!r} resolves to exactly {want}", ids == want, f"{ids} {note}")
    for c in ("NIST SP 800-63-3", "NIST SP 800-63-3, Sections 4.3, 6.2", "SP 800-63-3A", "NIST SP 800-63A-3",
              "NIST Special Publication 800-63-3, Revision 3, Digital Identity Guidelines (including "
              "sub-parts 800-63-3A, 800-63-3B and 800-63-3C), June 2017"):
        ids, note = resolve(c)
        check(f"{c[:60]!r}: the withdrawn 800-63-3 is NOT answered by 800-63-4 text",
              ids == [] and "not held" in note.lower() and "withdrawn" in note.lower()
              and "August 1, 2025" in note and "doi.org/10.6028/NIST.SP.800-63" in note, f"{ids} {note}")
    for c in ("NIST SP 800-63B-4", "NIST SP 800-63C-4"):
        ids, note = resolve(c)
        check(f"{c}: published by NIST, not held, and the note says why and where to read it",
              ids == [] and "not held" in note.lower() and "ISO/IEC 9241-11" in note
              and "docs/adr/0008" in note and "doi.org/10.6028/NIST.SP.800-63" in note, f"{ids} {note}")
    ids, note = resolve("NIST SP 800-63B, Section 5.1.1.2, Memorized Secret Verifiers")
    check("an unversioned volume the corpus does not hold resolves to nothing, naming 63B-4 as unheld",
          ids == [] and "800-63B" in note and "not held" in note.lower(), f"{ids} {note}")
    # S1 (review of #42, supervisor's ruling; the owner may reverse it): a citation naming NO
    # edition of SP 800-63 is refused. Every held citer predates -4 (July 2025), so -4 is not
    # what any of them cited, and answering with it is the substitution the corpus refuses.
    for c in ("NIST SP 800-63 defines three Authenticator Assurance Levels",
              "NIST SP 800-63A for identity proofing"):
        ids, note = resolve(c)
        vol = "A" if "800-63A" in c else ""
        check(f"{c!r}: no edition named, so nothing is returned (not answered with -4)",
              ids == [], f"{ids} {note}")
        check(f"{c!r}: the note names the held -4 edition and says the citer's edition is not stated",
              f"nist-sp-800-63{vol.lower()}-4" in note and "not stated" in note.lower()
              and "not returned" in note.lower(), note)
    ids, note = resolve("NIST SP 800-53 Rev. 5 AC-2")
    check("an SP 800-53 citation is not caught by the 800-63 or FIPS 140 schemes",
          ids == ["nist-sp-800-53-r5.ac-2"], f"{ids} {note}")


# The real citation, as ARC-AMPE prints it (instruments/arc-ampe.md, the reference list). It names
# -3 twice, once as "800-63-3" and once in the csrc address (".../sp/800-63/3/final"); it was
# answered with -4 before the review of #42.
ARC_AMPE_800_63 = ("NIST SP 800-63-3, Digital Identity Guidelines, March 2, 2020, available at:\n"
                   "https://csrc.nist.gov/publications/detail/sp/800-63/3/final.")
# Every other way a citer writes revision 3 (or an edition this resolver cannot read): the
# review of #42 found each one answered with -4. U+2011 is a non-breaking hyphen, U+2013 an en dash.
REV3_FORMS = (
    "NIST SP 800-63 Revision 3",
    "SP 800-63, Revision 3",
    "800-63 rev. 3",
    "800-63 rev 3",
    "NIST Special Publication 800-63, Revision 3",
    "NIST SP 800-63\u20133",
    "800\u201163\u20113",
    "NIST SP 800-63\u20103",
    "NIST SP 800-63A Revision 3",
    "NIST SP 800-63B, Rev. 3",
    "https://csrc.nist.gov/publications/detail/sp/800-63/3/final.",
    "https://csrc.nist.gov/pubs/sp/800/63/3/final, NIST SP 800-63/3/",
    ARC_AMPE_800_63,
)
UNREADABLE_SUFFIXES = ("NIST SP 800-63-33", "NIST SP 800-63-x", "SP 800-63-3x", "NIST SP 800-63.3",
                       "NIST SP 800-63A-pre", "NIST SP 800-63-4-draft")


def test_revision_3_in_every_form() -> None:
    """M2 (review of #42): a citation that names revision 3 in ANY form is refused by name and
    never answered with -4; a suffix the grammar cannot read refuses instead of degrading to
    "no edition". Each string below was answered with nist-sp-800-63-4 before the fix."""
    from corpus_toolkit import config as cfg
    from corpus_toolkit.mcp.framework import CorpusFramework
    from federal_ids import candidates

    arc = (ROOT / "instruments" / "arc-ampe.md").read_text(encoding="utf-8")
    flat = " ".join(arc.split())
    check("the fixture is the real ARC-AMPE citation (it is in the held document, line-wrapped)",
          " ".join(ARC_AMPE_800_63.split()) in flat)

    fw = CorpusFramework(cfg.load("_meta/corpus.yml"))
    fw.search_corpus = lambda *a, **k: []

    for c in REV3_FORMS:
        r = fw.resolve_citation(c)
        ids, note = [m["id"] for m in r.get("matches", [])], (r.get("note") or "")
        check(f"{c[:50]!r}: refused by name, never answered with -4",
              ids == [] and "800-63" in note and "not held" in note.lower() and "-3" in note
              and "withdrawn" in note.lower(), f"{ids} {note[:160]}")
        got = candidates(c)
        check(f"{c[:50]!r}: derives the -3 id (absent from the index: a correct miss), never -4",
              not any(i.startswith("nist-sp-800-63") and i.endswith("-4") for i in got)
              and any(i.startswith("nist-sp-800-63") and i.endswith("-3") for i in got), str(got))
    for c in UNREADABLE_SUFFIXES:
        r = fw.resolve_citation(c)
        ids, note = [m["id"] for m in r.get("matches", [])], (r.get("note") or "")
        check(f"{c!r}: an edition suffix that cannot be read refuses, it does not become 'no edition'",
              ids == [] and "cannot be read" in note.lower() and "not returned" in note.lower(), f"{ids} {note[:160]}")
        check(f"{c!r}: derives no SP 800-63 id", not any(i.startswith("nist-sp-800-63") for i in candidates(c)),
              str(candidates(c)))
    # The forms that DO name -4 still resolve, so the new forms did not make the grammar refuse the held ones.
    for c, want in (("NIST SP 800-63 Revision 4", ["nist-sp-800-63-4"]),
                    ("NIST SP 800-63\u20134", ["nist-sp-800-63-4"]),
                    ("https://pages.nist.gov/800-63-4/", ["nist-sp-800-63-4"]),
                    ("NIST SP 800-63A rev. 4", ["nist-sp-800-63a-4"])):
        r = fw.resolve_citation(c)
        check(f"{c!r}: names -4 and resolves to {want}", [m["id"] for m in r.get("matches", [])] == want,
              str(r.get("matches")) + (r.get("note") or ""))


def test_mixed_strings() -> None:
    """S6 (review of #42): one string can name two standards, or two editions of one. Every named
    thing gets its own answer; none is dropped because another came first."""
    from corpus_toolkit import config as cfg
    from corpus_toolkit.mcp.framework import CorpusFramework
    from federal_ids import candidates

    fw = CorpusFramework(cfg.load("_meta/corpus.yml"))
    fw.search_corpus = lambda *a, **k: []

    def resolve(c: str):
        r = fw.resolve_citation(c)
        return [m["id"] for m in r.get("matches", [])], (r.get("note") or "")

    for c, want in (("NIST SP 800-63-4 and FIPS 140-2", ["fips-140-2", "nist-sp-800-63-4"]),
                    ("FIPS 140-3 and NIST SP 800-63A-4", ["fips-140-3", "nist-sp-800-63a-4"]),
                    ("NIST SP 800-63-3 and FIPS 140-2", ["fips-140-2", "nist-sp-800-63-3"]),
                    ("FIPS 140-2 or 140-3", ["fips-140-2", "fips-140-3"]),
                    ("FIPS 140-3, 140-2", ["fips-140-3", "fips-140-2"]),
                    ("FIPS 140-2 and FIPS PUB 140-3", ["fips-140-2", "fips-140-3"]),
                    ("NIST SP 800-63-4 or SP 800-63A-4", ["nist-sp-800-63-4", "nist-sp-800-63a-4"])):
        got = candidates(c)
        check(f"{c!r}: derives every id named, {want}", sorted(got) == sorted(want), str(got))
    for c, want in (("NIST SP 800-63-4 and FIPS 140-2", {"fips-140-2", "nist-sp-800-63-4"}),
                    ("FIPS 140-2 or 140-3", {"fips-140-2", "fips-140-3"}),
                    ("FIPS 140-3 and NIST SP 800-63A-4", {"fips-140-3", "nist-sp-800-63a-4"}),
                    ("NIST SP 800-63-4 or SP 800-63A-4", {"nist-sp-800-63-4", "nist-sp-800-63a-4"})):
        ids, note = resolve(c)
        check(f"{c!r}: resolves to both answers", set(ids) == want and len(ids) == len(want), f"{ids} {note[:120]}")
    ids, note = resolve("NIST SP 800-63-3 and FIPS 140-2")
    check("a held edition and a refused one in one string: the held one is returned, the refusal is said",
          ids == ["fips-140-2"] and "800-63-3" in note and "not held" in note.lower(), f"{ids} {note[:200]}")
    ids, note = resolve("NIST SP 800-63-3 or SP 800-63A-4")
    check("the second of two 800-63 citations is not dropped (-3 refused by name, 63A-4 returned)",
          ids == ["nist-sp-800-63a-4"] and "800-63-3" in note and "not held" in note.lower(), f"{ids} {note[:200]}")
    ids, note = resolve("FIPS 140-1 or 140-2")
    check("an unheld edition beside a held one: held returned, 140-1 refused by name",
          ids == ["fips-140-2"] and "140-1" in note and "not held" in note.lower(), f"{ids} {note[:200]}")

def test_cover_and_title_pages_are_kept() -> None:
    """S2 (review of #42): furniture learning treated the running header `NIST SP 800-63-4` /
    `Digital Identity Guidelines` as furniture and stripped it from the cover and title page too,
    so the full text opened "NIST Special Publication / David Temoshok" with no publication number
    or title. A manifest entry may name `cover_pages`: those leading pages are never stripped."""
    import ingest_instruments as ii

    pages = [["NIST Special Publication", "NIST SP 1-1", "Guidelines", "A. Author"]]
    pages += [["NIST SP 1-1 July 2025", "Guidelines", f"body {n}", "NIST SP 1-1", "Guidelines", str(n)]
              for n in range(2, 7)]
    orig = ii.pdf_pages
    ii.pdf_pages = lambda path, engine="pypdf": pages
    try:
        plain = ii.extract_pdf(pathlib.Path("x.pdf"))[0].splitlines()
        kept = ii.extract_pdf(pathlib.Path("x.pdf"), cover_pages=1)[0].splitlines()
    finally:
        ii.pdf_pages = orig
    check("without cover_pages the furniture rule strips the cover (the behaviour SP 800-53 keeps)",
          plain[:2] == ["NIST Special Publication", "A. Author"], str(plain[:4]))
    check("with cover_pages the cover keeps its publication number and title",
          kept[:4] == ["NIST Special Publication", "NIST SP 1-1", "Guidelines", "A. Author"], str(kept[:5]))
    check("the same furniture is still stripped from every later page",
          [l for l in kept[4:] if l in ("NIST SP 1-1", "Guidelines")] == [], str(kept[4:]))

    for did, ident in (("nist-sp-800-63-4", "NIST SP 800-63-4"), ("nist-sp-800-63a-4", "NIST SP 800-63A-4")):
        fm, body = load(did)
        full = body.split("## Full text", 1)[-1].strip().splitlines()
        check(f"{did}: the full text opens with the printed cover (series, publication number, title)",
              full[:3] == ["NIST Special Publication", ident, "Digital Identity Guidelines"], str(full[:4]))
        check(f"{did}: the title page that follows keeps them too (both pages print them)",
              full[:40].count(ident) >= 2 and full[:40].count("Digital Identity Guidelines") >= 2, str(full[:40]))
        check(f"{did}: the note says exactly what is removed (running headers and page numbers)",
              "running header" in body.split("## Full text", 1)[0] and "page numbers" in body.split("## Full text", 1)[0]
              and "Everything the PDF" not in body.split("## Full text", 1)[0])


def test_recorded_statements_are_true() -> None:
    """M1, S3, S4, S5, N2 (review of #42): what the documents record about themselves must be
    true of the PDFs. Expected values were read off the committed PDFs with pdftotext."""
    # M1: both held SP 800-63 publications carry ONE attributed ISO/IEC 9241-11 definition in the
    # glossary (63-4 PDF page 93, 63A-4 PDF page 113), so neither basis may say it quotes none.
    for did, page in (("nist-sp-800-63-4", "93"), ("nist-sp-800-63a-4", "113")):
        fm, body = load(did)
        glance = body.split("## Full text", 1)[0]
        for where, text in (("frontmatter", str(fm.get("reproduction_basis"))), ("At a glance", glance)):
            check(f"{did} {where}: does not say it quotes no definition or passage",
                  "quotes no definition" not in text and "no definition or passage" not in text)
            check(f"{did} {where}: records the attributed ISO/IEC 9241-11 glossary definition and its page",
                  "ISO/IEC 9241-11" in text and "usability" in text and f"page {page}" in text
                  and "OPEN FOR THE OWNER" in text, text[:80])
            check(f"{did} {where}: records the licensing statement the PDF links as NOT read",
                  "CROSSMARK-POLICY" in text and "not read" in text.lower(), text[:80])
    # M1: FIPS 140-2's four Common Criteria definitions, quoted with their pages, in the same question.
    fm, body = load("fips-140-2")
    basis = str(fm.get("reproduction_basis"))
    for term, page in (("Protection Profile: an implementation-independent set of security requirements for "
                        "a category of Targets of Evaluation (TOEs) that meet specific consumer needs.", "15"),
                       ("Target of Evaluation (TOE): an information technology product or system and associated "
                        "administrator and user guidance documentation that is the subject of an evaluation.", "16"),
                       ("TOE Security Functions (TSF): used in the Common Criteria, a set of the TOE consisting of "
                        "all hardware, software, and firmware that must be relied upon for the correct enforcement "
                        "of the TOE Security Policy.", "16"),
                       ("TOE Security Policy (TSP): used in the Common Criteria, a set of rules that regulate how "
                        "assets are managed, protected, and distributed within a Target of Evaluation.", "16")):
        check(f"fips-140-2 basis quotes {term[:30]!r}... with PDF page {page}",
              " ".join(basis.split()).count(term) == 1 and f"page {page}" in basis.split(term, 1)[-1][:40], term[:30])
    # S3: the poker-test formula is held in the extraction's order; a curator note says so, with the page.
    notes = body.split("## Full text", 1)[0].split("## Curator notes", 1)
    check("fips-140-2: a Curator notes section precedes the full text and names the poker-test formula's page",
          len(notes) == 2 and "poker" in notes[1] and "PDF page 65" in notes[1]
          and "reading order" in notes[1], str(notes[-1][:200]))
    check("fips-140-2: the formula is not retyped as mirrored text (the full text is the extraction as it is)",
          "16/5000" in body.split("## Full text", 1)[1] and "X = (16/5000)" not in body)
    # S5: one count of CJIS's FIPS 140-2 references, and how it was counted.
    import re as _re
    for path in ("_meta/source-manifest.yml", "instruments/fips-140-2.md"):
        t = (ROOT / path).read_text(encoding="utf-8")
        head = t.split("## Full text", 1)[0]
        check(f"{path}: CJIS's FIPS 140-2 references are counted once, as 25, and not as 29",
              not _re.search(r"140-2[^.]{0,80}\b29\b|\b29\b[^.]{0,40}140-2", head), "")
    # N2: the 800-63-4 PDFs print an ERB approval date, not a publication day.
    t = (ROOT / "_meta" / "source-manifest.yml").read_text(encoding="utf-8")
    check("manifest: records the ERB approval dates, not 'no day'", "2025-04-28" in t and "2025-05-30" in t
          and 'and no day' not in t)


def test_federal_ids() -> None:
    """The cross-corpus contract: a sibling derives an id from the citation string alone, and
    check_citations.py requires every held document's id to be derivable from its own citation.
    An edition not held derives an id that is simply absent from the index (a correct miss)."""
    from federal_ids import candidates

    for c, want in (("FIPS 140-3", ["fips-140-3"]), ("FIPS PUB 140-3 Level 2", ["fips-140-3"]),
                    ("NIST FIPS PUB 140-3", ["fips-140-3"]), ("FIPS 140-2", ["fips-140-2"]),
                    ("FIPS 140 -2 certified", ["fips-140-2"]), ("FIPS 140 \u2013 2", ["fips-140-2"]),
                    ("FIPS 140-1", ["fips-140-1"]),
                    ("NIST SP 800-63-4", ["nist-sp-800-63-4"]),
                    ("NIST Special Publications 800-63-4 Digital Identity Guidelines", ["nist-sp-800-63-4"]),
                    ("NIST SP 800-63A-4", ["nist-sp-800-63a-4"]), ("SP 800-63b-4", ["nist-sp-800-63b-4"]),
                    ("NIST SP 800-63-3", ["nist-sp-800-63-3"]), ("NIST SP 800-63-3A", ["nist-sp-800-63a-3"]),
                    ("800-63C-3", ["nist-sp-800-63c-3"])):
        got = candidates(c)
        check(f"{c!r} derives {want}", got == want, str(got))
    for c in ("FIPS 140", "FIPS 140 Level 1", "NIST SP 800-63", "NIST SP 800-63A", "NIST SP 800-63B",
              "FIPS 197", "FIPS 1400", "NIST SP 800-630", "SP 800-63Bsup1"):
        got = candidates(c)
        check(f"{c!r} derives nothing (no edition named, or not these publications)",
              not any(i.startswith(("fips-140", "nist-sp-800-63")) for i in got), str(got))
    check("an SP 800-53 citation naming FIPS 140-3 afterwards still derives the 800-53 control only",
          candidates("NIST SP 800-53 Rev. 5 AC-2 and FIPS 140-3 SC-13") == ["nist-sp-800-53-r5.ac-2"])


def main() -> int:
    test_federal_ids()
    test_cover_and_title_pages_are_kept()
    test_resolution()
    test_revision_3_in_every_form()
    test_mixed_strings()
    test_whole_publication_split_check()
    test_split_word_second_pass()
    test_held_publications()
    test_recorded_statements_are_true()
    print()
    if FAILS:
        print(f"FAILED: {len(FAILS)} assertion(s):\n  " + "\n  ".join(FAILS), file=sys.stderr)
        return 1
    print("NIST whole-publication intake checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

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
import re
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
        superseded_by="fips-140-3",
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
    # Owner decision 2026-12-11: all eight SP 800-63 publications held whole. Revision 3 was
    # withdrawn by NIST on 2025-08-01 and is held as superseded (the FIPS 140-2 precedent); the
    # four PDFs print "includes updates as of 03-02-2020" (csrc's `upd2`), which is `amended_on`.
    "nist-sp-800-63-3": dict(
        citation="NIST SP 800-63-3", version="Rev. 3 (includes updates as of 03-02-2020)",
        amended_on="2020-03-02", status="superseded", superseded_by="nist-sp-800-63-4",
        url="https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63-3.pdf",
        body=["Withdrawn NIST Technical Series Publication", "NIST Special Publication 800-63-3",
              "INCLUDES UPDATES AS OF 03-02-2020"],
        basis=["17 U.S.C. § 105", "not subject to copyright in the United States"]),
    "nist-sp-800-63a-3": dict(
        citation="NIST SP 800-63A (Revision 3)", version="Rev. 3 (includes updates as of 03-02-2020)",
        amended_on="2020-03-02", status="superseded", superseded_by="nist-sp-800-63a-4",
        url="https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63a.pdf",
        body=["Withdrawn NIST Technical Series Publication", "NIST Special Publication 800-63A",
              "Enrollment and Identity Proofing", "INCLUDES UPDATES AS OF 03-02-2020"],
        basis=["17 U.S.C. § 105", "not subject to copyright in the United States"]),
    "nist-sp-800-63b-3": dict(
        citation="NIST SP 800-63B (Revision 3)", version="Rev. 3 (includes updates as of 03-02-2020)",
        amended_on="2020-03-02", status="superseded", superseded_by="nist-sp-800-63b-4",
        url="https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63b.pdf",
        body=["Withdrawn NIST Technical Series Publication", "NIST Special Publication 800-63B",
              "Authentication and Lifecycle Management", "INCLUDES UPDATES AS OF 03-02-2020"],
        basis=["17 U.S.C. § 105", "not subject to copyright in the United States"]),
    "nist-sp-800-63c-3": dict(
        citation="NIST SP 800-63C (Revision 3)", version="Rev. 3 (includes updates as of 03-02-2020)",
        amended_on="2020-03-02", status="superseded", superseded_by="nist-sp-800-63c-4",
        url="https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63c.pdf",
        body=["Withdrawn NIST Technical Series Publication", "NIST Special Publication 800-63C",
              "Federation and Assertions", "INCLUDES UPDATES AS OF 03-02-2020"],
        basis=["17 U.S.C. § 105", "not subject to copyright in the United States"]),
    "nist-sp-800-63b-4": dict(
        citation="NIST SP 800-63B-4", version="Rev. 4", amended_on=None, status="current",
        url="https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63b-4.pdf",
        body=["NIST SP 800-63B-4", "Authentication and Authenticator Management"],
        basis=["17 U.S.C. § 105", "not subject to copyright in the United States"]),
    "nist-sp-800-63c-4": dict(
        citation="NIST SP 800-63C-4", version="Rev. 4", amended_on=None, status="current",
        url="https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63c-4.pdf",
        body=["NIST SP 800-63C-4", "Federation and Assertions"],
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
        check(f"{did}: superseded_by is {want.get('superseded_by')}",
              fm.get("superseded_by") == want.get("superseded_by"), str(fm.get("superseded_by")))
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
        check(f"{did}: carries the courtesy line NIST's licensing statement asks for",
              "Republished courtesy of the National Institute of Standards and Technology"
              in " ".join(body.split("## Full text", 1)[0].split()))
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

    # --- SP 800-63: all eight publications are held (owner decision 2026-12-11), so a citation
    # naming an edition resolves to THAT edition's document, and never to the other edition's.
    for c, want in (("NIST SP 800-63-4", ["nist-sp-800-63-4"]),
                    ("NIST Special Publications 800-63-4 Digital Identity Guidelines", ["nist-sp-800-63-4"]),
                    ("SP 800-63A-4, Identity Proofing", ["nist-sp-800-63a-4"]),
                    ("NIST SP 800-63B-4", ["nist-sp-800-63b-4"]),
                    ("NIST SP 800-63C-4", ["nist-sp-800-63c-4"]),
                    ("NIST SP 800-63-3", ["nist-sp-800-63-3"]),
                    ("NIST SP 800-63-3, Sections 4.3, 6.2", ["nist-sp-800-63-3"]),
                    ("SP 800-63-3A", ["nist-sp-800-63a-3"]),
                    ("NIST SP 800-63A-3", ["nist-sp-800-63a-3"]),
                    ("NIST SP 800-63B-3", ["nist-sp-800-63b-3"]),
                    ("NIST SP 800-63-3C", ["nist-sp-800-63c-3"]),
                    ("NIST SP 800-63B (Revision 3), Section 5.1.1.2", ["nist-sp-800-63b-3"]),
                    ("NIST Special Publication 800-63-3, Revision 3, Digital Identity Guidelines (including "
                     "sub-parts 800-63-3A, 800-63-3B and 800-63-3C), June 2017",
                     ["nist-sp-800-63-3", "nist-sp-800-63a-3", "nist-sp-800-63b-3", "nist-sp-800-63c-3"])):
        ids, note = resolve(c)
        check(f"{c[:60]!r} resolves to exactly {want}", sorted(ids) == sorted(want), f"{ids} {note}")
    for c, vol in (("NIST SP 800-63-3", ""), ("NIST SP 800-63A-3", "a"), ("NIST SP 800-63B-3", "b"),
                   ("NIST SP 800-63C-3", "c")):
        ids, note = resolve(c)
        check(f"{c}: the withdrawn revision 3 is answered by revision 3's own text, never by -4",
              ids == [f"nist-sp-800-63{vol}-3"] and not any(i.endswith("-4") for i in ids), f"{ids} {note}")
        check(f"{c}: the note says NIST withdrew it on August 1, 2025 and names the -4 successor, and that "
              "the text returned is the withdrawn one",
              "withdrawn" in note.lower() and "August 1, 2025" in note and f"nist-sp-800-63{vol}-4" in note
              and "not the text now in force" in note, note)
    for c in ("NIST SP 800-63-4", "NIST SP 800-63B-4"):
        ids, note = resolve(c)
        check(f"{c}: an edition in force is answered without a withdrawal note", "withdrawn" not in note.lower(), note)
    # S3 (second review of #42): the note names BOTH incorporating rules and the printing each incorporates,
    # says the held 2020 printing differs and that NIST's Errata table marks changes as "Substantive", and
    # says the incorporated printings are not held. Per volume: 6 CFR 37.4 names the base (June 2017) and
    # 63B (updates as of December. 1, 2017); 49 CFR 580.3 names the suite (June 2017).
    for c, who in (("NIST SP 800-63-3", "base"), ("NIST SP 800-63A-3", "a"), ("NIST SP 800-63B-3", "b"),
                   ("NIST SP 800-63C-3", "c")):
        ids, note = resolve(c)
        flat = " ".join(note.split())
        check(f"{c}: the note names 6 CFR 37.4(g)(11) and (g)(12) with the printing each incorporates",
              "6 CFR 37.4(g)(11)" in flat and "6 CFR 37.4(g)(12)" in flat
              and "June 2017 (including updates as of December. 1, 2017)" in flat and "12/01/2017" in flat, flat)
        check(f"{c}: the note names 49 CFR 580.3 and its June 2017 printing (06/22/2017), and its Federal Register sentence",
              "49 CFR 580.3" in flat and "(including sub-parts 800-63-3A, 800-63-3B and 800-63-3C), June 2017" in flat
              and "06/22/2017" in flat and "NHTSA must publish a document in the Federal Register" in flat, flat)
        check(f"{c}: the note says the held 03-02-2020 printing MAY differ, that NIST's Errata table marks changes "
              "as \"Substantive\", and that no earlier printing is held (NIST's pages linked no PDF, as read on "
              "2026-12-11)",
              "03-02-2020" in flat and "earlier printing" in flat and "may differ" in flat and '"Substantive"' in flat
              and "not held" in flat and "linked no PDF" in flat and "as read on 2026-12-11" in flat
              and "links no PDF" not in flat and "differs from the printings" not in flat, flat)
        # MF1: "June 2017" read as the original printing is an inference, with the other reading.
        check(f"{c}: the note states the reading of \"June 2017\" as an inference, with the opposite reading, and "
              "says the text returned MAY not be the incorporated text",
              "is an inference" in flat and "the rule may mean any printing NIST dates June 2017" in flat
              and "may not be the text the rules incorporate" in flat
              and "is not the incorporated text" not in flat and "(NIST's original printing, 06/22/2017)" not in flat
              and "(the 06/22/2017 printing)" not in flat, flat)
        # MF2: (g)(12) is refused as naming no edition; it is NOT answered with the held printing.
        check(f"{c}: the note says 6 CFR 37.4(g)(12) as the rule writes it names no revision and is refused as naming "
              "no edition, and does not say a citation naming an earlier printing is answered with the held printing",
              "6 CFR 37.4(g)(12) names no revision" in flat and "refused" in flat
              and "a citation naming an earlier printing is answered with the printing held" not in flat, flat)
        check(f"{c}: the note does not claim csrc offers no earlier printing", "offers no earlier" not in flat, flat)
    ids, note = resolve("NIST SP 800-63B (Revision 3), NIST Special Publication: Digital Identity Guidelines "
                        "Authentication and Lifecycle Management, June 2017 (including updates as of December. 1, 2017)")
    check("a citation of revision 3 that names an EARLIER printing (6 CFR 37.4's wording, with the revision "
          "added) is answered with the one printing held, and the note says which printing that is (03-02-2020)",
          ids == ["nist-sp-800-63b-3"] and "03-02-2020" in note and "earlier printing" in note, f"{ids} {note}")
    # 6 CFR 37.4 itself writes `NIST SP 800-63B ... June 2017 (including updates as of December. 1, 2017)`
    # and names NO revision, so under the no-edition rule (S1, unchanged) it is refused with both held
    # editions named; the date is not read as an edition.
    ids, note = resolve("NIST SP 800-63B, NIST Special Publication: Digital Identity Guidelines Authentication "
                        "and Lifecycle Management, June 2017 (including updates as of December. 1, 2017)")
    check("6 CFR 37.4(g)(12)'s own wording names no revision: refused with both held editions named, and "
          "NOT answered with the held printing (third review of #42, MF2)",
          ids == [] and "nist-sp-800-63b-3" in note and "nist-sp-800-63b-4" in note
          and "nist-sp-800-63b-3-" not in note and "not stated" in note.lower(), f"{ids} {note[:100]}")
    ids, note = resolve("NIST SP 800-63B, NIST Special Publication: Digital Identity Guidelines Authentication "
                        "and Lifecycle Management, June 2017")
    check("6 CFR 37.4's wording without the update date is refused the same way", ids == [], f"{ids} {note[:100]}")
    ids, note = resolve("NIST SP 800-63-5")
    check("an edition NIST has not published is not answered by any held edition",
          ids == [] and "800-63-5" in note and "not held" in note.lower(), f"{ids} {note}")
    # S1 (review of #42, supervisor's ruling; the owner may reverse it, and the report recommends
    # how): a citation naming NO edition of SP 800-63 is refused, with a note that names BOTH held
    # editions of the volume and says the citer's edition is not stated. Every held citer predates
    # -4 (July 2025), so answering with -4 is the substitution the corpus refuses; both are held now,
    # and which one a requirement meant is the citer's date, which this resolver cannot see.
    for c, vol in (("NIST SP 800-63 defines three Authenticator Assurance Levels", ""),
                   ("NIST SP 800-63A for identity proofing", "a"),
                   ("NIST SP 800-63B, Section 5.1.1.2, Memorized Secret Verifiers", "b"),
                   ("NIST SP 800-63C federation assertions", "c")):
        ids, note = resolve(c)
        check(f"{c!r}: no edition named, so nothing is returned (not answered with -3 or -4)", ids == [], f"{ids} {note}")
        check(f"{c!r}: the note names both held editions and says the citer's edition is not stated",
              f"nist-sp-800-63{vol}-3" in note and f"nist-sp-800-63{vol}-4" in note
              and "not stated" in note.lower() and "nothing is returned" in note.lower(), note)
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
    ("NIST SP 800-63 Revision 3", "nist-sp-800-63-3"),
    ("SP 800-63, Revision 3", "nist-sp-800-63-3"),
    ("800-63 rev. 3", "nist-sp-800-63-3"),
    ("800-63 rev 3", "nist-sp-800-63-3"),
    ("NIST Special Publication 800-63, Revision 3", "nist-sp-800-63-3"),
    ("NIST SP 800-63\u20133", "nist-sp-800-63-3"),
    ("800\u201163\u20113", "nist-sp-800-63-3"),
    ("NIST SP 800-63\u20103", "nist-sp-800-63-3"),
    ("NIST SP 800-63A Revision 3", "nist-sp-800-63a-3"),
    ("NIST SP 800-63B, Rev. 3", "nist-sp-800-63b-3"),
    ("https://csrc.nist.gov/publications/detail/sp/800-63/3/final.", "nist-sp-800-63-3"),
    ("https://csrc.nist.gov/pubs/sp/800/63/3/final, NIST SP 800-63/3/", "nist-sp-800-63-3"),
    (ARC_AMPE_800_63, "nist-sp-800-63-3"),
)
UNREADABLE_SUFFIXES = ("NIST SP 800-63-33", "NIST SP 800-63-x", "SP 800-63-3x", "NIST SP 800-63.3",
                       "NIST SP 800-63A-pre", "NIST SP 800-63-4-draft")


def test_revision_3_in_every_form() -> None:
    """M2 (review of #42): a citation that names revision 3 in ANY form is never answered with -4
    (it was refused by name while revision 3 was not held; since the owner's decision of 2026-12-11
    it is answered by revision 3's own document); a suffix the grammar cannot read refuses instead of
    degrading to "no edition". Each string below was answered with nist-sp-800-63-4 before the review."""
    from corpus_toolkit import config as cfg
    from corpus_toolkit.mcp.framework import CorpusFramework
    from federal_ids import candidates

    arc = (ROOT / "instruments" / "arc-ampe.md").read_text(encoding="utf-8")
    flat = " ".join(arc.split())
    check("the fixture is the real ARC-AMPE citation (it is in the held document, line-wrapped)",
          " ".join(ARC_AMPE_800_63.split()) in flat)

    fw = CorpusFramework(cfg.load("_meta/corpus.yml"))
    fw.search_corpus = lambda *a, **k: []

    for c, want in REV3_FORMS:
        r = fw.resolve_citation(c)
        ids, note = [m["id"] for m in r.get("matches", [])], (r.get("note") or "")
        check(f"{c[:50]!r}: answered by revision 3's own document {want}, never by -4",
              ids == [want] and "withdrawn" in note.lower() and "August 1, 2025" in note, f"{ids} {note[:160]}")
        got = candidates(c)
        check(f"{c[:50]!r}: derives the -3 id, never -4",
              got == [want], str(got))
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


def test_earlier_revisions_were_published_but_are_not_held() -> None:
    """M2 (second review of #42): NIST DID publish SP 800-63-1 and 800-63-2 (the held 800-63-3 says it
    supersedes 800-63-2 and lists 800-63-1 in its section 2.5.1; CJIS SP 6.1 cites `[NIST SP 800-63-1]`).
    The resolver refuses them because this corpus does not hold them, and it must not say NIST never
    published them."""
    from corpus_toolkit import config as cfg
    from corpus_toolkit.mcp.framework import CorpusFramework

    fw = CorpusFramework(cfg.load("_meta/corpus.yml"))
    fw.search_corpus = lambda *a, **k: []
    r3 = " ".join((ROOT / "instruments" / "nist-sp-800-63-3.md").read_text(encoding="utf-8").split())
    check("the held 800-63-3 itself says it supersedes 800-63-2 and lists 800-63-1",
          "This publication supersedes NIST Special Publication 800-63-2." in r3 and "2.5.1 SP 800-63-1" in r3)
    cjis = " ".join((ROOT / "instruments" / "cjis-sp-6-1.md").read_text(encoding="utf-8").split())
    check("a held citer (CJIS SP 6.1) names 800-63-1", "[NIST SP 800\u201363\u20131]" in cjis)
    for c, rev in (("[NIST SP 800\u201363\u20131] Electronic Authentication Guideline", "1"),
                   ("NIST SP 800-63-1", "1"), ("NIST SP 800-63-2", "2"), ("NIST SP 800-63 Revision 2", "2"),
                   ("NIST SP 800-63B-5", "5")):
        r = fw.resolve_citation(c)
        note = " ".join((r.get("note") or "").split())
        low = note.lower()
        check(f"{c[:40]!r}: refused as not held, with no match", not r.get("matches") and "not held" in low, note[:160])
        check(f"{c[:40]!r}: the note names what the corpus holds (revisions 3 and 4)",
              "this corpus holds revisions 3 and 4" in low, note[:200])
        check(f"{c[:40]!r}: the note never says NIST published only revisions 3 and 4, or that the revision "
              "is not an edition",
              "nist published" not in low and "not an edition" not in low and "knows" not in low, note[:200])
    adr = " ".join((ROOT / "docs" / "adr" / "0008-fips-140-and-sp-800-63.md").read_text(encoding="utf-8").split())
    check("ADR-0008 does not say an SP 800-63 revision other than 3 or 4 is not an edition NIST published",
          "is not an edition NIST published" not in adr and "NIST also published 800-63-1 and 800-63-2" in adr
          and "this corpus holds revisions 3 and 4" in adr)


# Pages of NIST's own that the bases and notes quote. The repo keeps a page it relies on as the raw
# bytes under _meta/snapshots/ (documents are derived from snapshots, CONTEXT "Snapshot") and records
# where and when it was read in _meta/nist-pages-read.yml, which names each page's sha256 (the way
# _meta/nist-sp-800-53-r5-release-5-2-0.yml records the 800-53 listing page's hash). Each entry below
# lists a sentence that must be in the held page: what the basis quotes is what the repo holds.
PAGES_READ = {
    "nist-licensing-technical-series": [
        "Works authored by NIST employees are not subject to Copyright protection within the United States; foreign rights are reserved.",
        "the public is granted the non-exclusive, perpetual, paid-up, royalty-free, worldwide right to reprint works in all formats including print, electronically, and online",
        "Some works published by NIST may have been written by third parties and may be subject to copyright protection."],
    "nist-licensing-statements": [
        "Works authored by NIST employees are not subject to Copyright protection within the United States; foreign rights are reserved.",
        "Author/editor (Publication Year), Title, Series and Publication Identifier, Publisher, Persistent Identifier (PID) or URL (Access date)",
        "Please use the recommended citation format below followed by \u201cRepublished courtesy of the National Institute of Standards and Technology.\u201d"],
    "nist-csrc-sp-800-63-3-upd2": ["Withdrawn on August 01, 2025", "Superseded by SP 800-63-4",
                                   "Supersedes: SP 800-63-3 (12/01/2017)",
                                   "https://doi.org/10.6028/NIST.SP.800-63-3"],
    "nist-csrc-sp-800-63a-upd2": ["Withdrawn on August 01, 2025", "Supersedes: SP 800-63A (12/01/2017)",
                                  "https://doi.org/10.6028/NIST.SP.800-63a"],
    "nist-csrc-sp-800-63b-upd2": ["Withdrawn on August 01, 2025", "Supersedes: SP 800-63B (12/01/2017)",
                                  "https://doi.org/10.6028/NIST.SP.800-63b"],
    "nist-csrc-sp-800-63c-upd2": ["Withdrawn on August 01, 2025", "Supersedes: SP 800-63C (12/01/2017)",
                                  "https://doi.org/10.6028/NIST.SP.800-63c"],
    # The printings 6 CFR 37.4 and 49 CFR 580.3 name. NIST lists each; neither page links a PDF or a DOI.
    "nist-csrc-sp-800-63b-upd1": ["Withdrawn on March 02, 2020", "includes updates as of 12-01-2017",
                                  "Supersedes: SP 800-63B (06/22/2017)"],
    "nist-csrc-sp-800-63-3-upd1": ["Withdrawn on March 02, 2020", "includes updates as of 12-01-2017",
                                   "Supersedes: SP 800-63-3 (06/22/2017)"],
    "nist-csrc-sp-800-63-3-final": ["Withdrawn on December 01, 2017", "Date Published: June 2017",
                                    "No Download Available"],
    "nist-csrc-sp-800-63a-upd1": ["Withdrawn on March 02, 2020", "includes updates as of 12-01-2017",
                                  "Supersedes: SP 800-63A (06/22/2017)", "No Download Available"],
    "nist-csrc-sp-800-63c-upd1": ["Withdrawn on March 02, 2020", "includes updates as of 12-01-2017",
                                  "Supersedes: SP 800-63C (06/22/2017)"],
    "nist-csrc-sp-800-63a-final": ["Withdrawn on December 01, 2017", "Date Published: June 2017",
                                   "Supersedes: SP 800-63-2 (08/29/2013)", "No Download Available"],
    "nist-csrc-sp-800-63b-final": ["Withdrawn on December 01, 2017", "Date Published: June 2017",
                                   "Supersedes: SP 800-63-2 (08/29/2013)", "No Download Available"],
    "nist-csrc-sp-800-63c-final": ["Withdrawn on December 01, 2017", "Date Published: June 2017",
                                   "Supersedes: SP 800-63-2 (08/29/2013)", "No Download Available"],
}
# The eight earlier printings NIST lists (12/01/2017 and 06/22/2017, for the base and each volume). Their
# pages list no PDF and no DOI, so no earlier printing is held: there is no address to fetch it from.
EARLIER_PRINTING_PAGES = tuple(k for k in PAGES_READ if k.endswith(("-upd1", "-final")))


# Third fix pass of #42: GitHub push protection refused the two raw licensing pages because the site's own
# page-configuration script element embeds a third-party access token. They are held as the page's
# readable text only; the sha256 of the raw bytes as fetched stays recorded, labelled as bytes not held.
# The token is never written down anywhere: the key it sits under is named only by this constant.
_TOKEN_KEY = "mapbox_" + "access_token"
TEXT_ONLY_PAGES = {
    "nist-licensing-technical-series": "78378123ebd2fe92c73e92eae6c03a1e0fc18a4cb8c4b90f5e126f1825b7f3c6",
    "nist-licensing-statements": "1ddb7634ea631ba2a36bd40a620e189af16d0580c20bceadf3d4ed29348bf5c7",
}
RAW_NOT_HELD = ("The raw page is not held because it embeds a third-party token that GitHub push protection "
                "refuses.")


def test_no_file_in_the_tree_carries_the_embedded_token() -> None:
    """The key the embedded token sat under appears in no file of the tree (every tracked or untracked file
    outside .git), and the two raw pages are gone. Files checked are counted in the message."""
    import os
    n, hits = 0, []
    for dirpath, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for name in files:
            n += 1
            if _TOKEN_KEY.encode() in (pathlib.Path(dirpath) / name).read_bytes():
                hits.append(str(pathlib.Path(dirpath) / name))
    check(f"no file of the tree ({n} checked) contains the page-configuration key the embedded token sat under",
          not hits, str(hits))
    for name in ("nist-licensing-statements.html", "nist-licensing-technical-series.html"):  # the raw pages
        check(f"the raw page _meta/snapshots/{name} is not in the tree",
              not (ROOT / "_meta" / "snapshots" / name).exists())


def _page_text(path) -> str:
    import html
    import re as _re
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = _re.sub(r"<script.*?</script>|<style.*?</style>", "", raw, flags=_re.S)
    return " ".join(html.unescape(_re.sub(r"<[^>]+>", " ", raw)).split())


def test_pages_the_basis_quotes_are_held() -> None:
    """S1 (second review of #42): the licensing pages and csrc pages the bases quote are held, with
    the date they were read, so the licensing leg can be audited without a scratch folder."""
    import hashlib
    reg_path = ROOT / "_meta" / "nist-pages-read.yml"
    check("_meta/nist-pages-read.yml records the pages read", reg_path.is_file())
    if not reg_path.is_file():
        return
    reg = yaml.safe_load(reg_path.read_text(encoding="utf-8"))
    entries = {e["id"]: e for e in reg["pages"]}
    check("it lists exactly the pages this check expects", sorted(entries) == sorted(PAGES_READ), str(sorted(entries)))
    check("the earlier-printing pages are all eight (4 publications x the 12/01/2017 and 06/22/2017 printings)",
          len(EARLIER_PRINTING_PAGES) == 8, str(EARLIER_PRINTING_PAGES))
    for pid, sentences in PAGES_READ.items():
        e = entries.get(pid)
        if e is None:
            continue
        f = ROOT / "_meta" / "snapshots" / e["file"]
        check(f"{pid}: the page is committed at _meta/snapshots/{e['file']}", f.is_file())
        if not f.is_file():
            continue
        check(f"{pid}: its recorded sha256 is the committed bytes'",
              hashlib.sha256(f.read_bytes()).hexdigest() == e["sha256"])
        check(f"{pid}: records the address read and the date", str(e["url"]).startswith("https://")
              and str(e["retrieved"]) == "2026-12-11", str(e))
        if pid in TEXT_ONLY_PAGES:
            # Held as the page's readable text only (third fix pass of #42): the raw page embeds a
            # third-party token in its own page-configuration script, and GitHub push protection refuses it.
            raw_hash = TEXT_ONLY_PAGES[pid]
            check(f"{pid}: is held as text (.txt), not as the raw page", e["file"].endswith(".txt")
                  and not (ROOT / "_meta" / "snapshots" / (e["file"][:-4] + ".html")).exists(), e["file"])
            check(f"{pid}: records the sha256 of the raw bytes as fetched, labelled as bytes not held",
                  e.get("raw_sha256") == raw_hash and e.get("raw_held") is False, str(e.get("raw_sha256")))
            check(f"{pid}: the held text's sha256 differs from the raw bytes' (it is another file)",
                  e["sha256"] != e.get("raw_sha256"))
            why = " ".join(str(e.get("raw_not_held_because", "")).split())
            check(f"{pid}: says in one sentence that the raw page is not held because it embeds a third-party "
                  "token that GitHub push protection refuses",
                  why == RAW_NOT_HELD, why)
            check(f"{pid}: records how the held text was derived", "html_to_text" in str(e.get("text_derivation", "")),
                  str(e.get("text_derivation")))
            check(f"{pid}: the held text carries no script or style content and no token key name",
                  _TOKEN_KEY not in f.read_text(encoding="utf-8") and "<script" not in f.read_text(encoding="utf-8"))
            text = " ".join(f.read_text(encoding="utf-8").split())
        else:
            text = _page_text(f)
        for sent in sentences:
            check(f"{pid}: the held page prints {sent[:60]!r}", sent in text)
        if pid in EARLIER_PRINTING_PAGES:
            raw = f.read_text(encoding="utf-8", errors="replace")
            check(f"{pid}: NIST's page for this earlier printing links no PDF and no DOI",
                  "nvlpubs.nist.gov" not in raw and "doi.org/10.6028/NIST.SP" not in raw)
    # Every basis that says it read the licensing statement names where the pages are held.
    for did in HELD:
        got = load(did)
        if got is None or did.startswith("fips"):
            continue
        fm, _ = got
        basis = " ".join(str(fm.get("reproduction_basis")).split())
        check(f"{did}: the basis says the licensing pages are held, and where",
              "_meta/snapshots/nist-licensing-technical-series.txt" in basis
              and "_meta/snapshots/nist-licensing-statements.txt" in basis, basis[-200:])
    import re as _re
    for did in HELD:
        got = load(did)
        if got is None:
            continue
        named = set(_re.findall(r"_meta/snapshots/([\w.-]+\.(?:html|txt))", got[1].split("## Full text", 1)[0]
                                + str(got[0].get("reproduction_basis"))))
        missing = [n for n in named if not (ROOT / "_meta" / "snapshots" / n).is_file()]
        check(f"{did}: every snapshot page it names exists ({len(named)} named)", not missing, str(missing))
    adr = " ".join((ROOT / "docs" / "adr" / "0008-fips-140-and-sp-800-63.md").read_text(encoding="utf-8").split())
    check("ADR-0008 says where the licensing and csrc pages are held (_meta/nist-pages-read.yml)",
          "_meta/nist-pages-read.yml" in adr and "_meta/snapshots/nist-licensing-statements.txt" in adr
          and "embeds a third-party token" in adr)


# M1 and S3 (second review of #42). Two federal rules incorporate revision 3 by name, each naming a
# printing EARLIER than the one held; NIST lists those printings but links no PDF for either, so neither
# is held. The words below are the rules' own, checked against the held CFR documents by the test itself.
RULE_6_CFR_37_4_G11 = "NIST SP 800-63-3, NIST Special Publication: Digital Identity Guidelines, June 2017"
RULE_6_CFR_37_4_G12 = ("NIST SP 800-63B, NIST Special Publication: Digital Identity Guidelines Authentication and "
                       "Lifecycle Management, June 2017 (including updates as of December. 1, 2017)")
RULE_49_CFR_580_3 = ("NIST Special Publication 800-63-3, Revision 3, Digital Identity Guidelines (including "
                     "sub-parts 800-63-3A, 800-63-3B and 800-63-3C), June 2017")
RULE_49_CFR_580_3_ENFORCE = ("To enforce any edition other than that specified in this section, NHTSA must "
                             "publish a document in the Federal Register and the material must be available to "
                             "the public.")
ERRATA_HEADING = ("Errata updates can include corrections, clarifications, or other minor changes in the "
                  "publication that are either editorial or substantive in nature.")
# id: (6 CFR 37.4 paragraphs that name it, csrc page slug of its earlier printings, errata PDF page)
INCORPORATED = {
    "nist-sp-800-63-3": (("(g)(11)",), "3", 13),
    "nist-sp-800-63a-3": ((), "a", 10),
    "nist-sp-800-63b-3": (("(g)(12)",), "b", 11),
    "nist-sp-800-63c-3": ((), "c", 10),
}


def errata_counts(did: str, pdf_page: int) -> str:
    """The Errata table of the held PDF, counted by the type word NIST prints in its first column:
    `2017-12-01: 10 Editorial, 3 Substantive; 2020-03-02: 4 Editorial, 1 Substantive`."""
    import collections
    import re as _re
    import subprocess
    t = subprocess.run(["pdftotext", "-f", str(pdf_page), "-l", str(pdf_page + 1), "-layout",
                        str(ROOT / "_meta" / "snapshots" / f"{did}.pdf"), "-"],
                       capture_output=True, text=True).stdout
    cur, counts = None, collections.OrderedDict()
    for line in t.split("\n"):
        s = line.strip()
        m = _re.match(r"(20\d\d-\d\d-\d\d)\s+(Editorial|Substantive)\b", s)
        if m:
            cur = m.group(1)
            counts.setdefault(cur, collections.Counter())[m.group(2)] += 1
            continue
        m = _re.match(r"(Editorial|Substantive)\b", s)
        if m and cur:
            counts[cur][m.group(1)] += 1
    return "; ".join(f"{d}: " + ", ".join(f"{c[k]} {k}" for k in ("Editorial", "Substantive") if c[k])
                     for d, c in counts.items())


RULE_6_CFR_37_4_G11_AVAILABLE = ("(Available at https://nvlpubs.nist.gov/nistpubs/SpecialPublications/"
                                 "NIST.SP.800-63-3.pdf.)")
RULE_6_CFR_37_4_G12_AVAILABLE = ("(Available at https://nvlpubs.nist.gov/nistpubs/SpecialPublications/"
                                 "NIST.SP.800-63b.pdf.)")
RULE_6_CFR_37_4_SOURCE = "[89 FR 85376, Oct. 25, 2024]"
RULE_49_CFR_580_3_AMENDED = "84 FR 52699, Oct. 2, 2019"
RULE_49_CFR_580_3_AVAILABLE = (
    "All approved material is available for inspection at NHTSA Office of Technical Information Services, 1200 "
    "New Jersey Avenue SE, phone number (202) 366-2588, and is available from the National Institute of "
    "Standards and Technology, U.S. Department of Commerce, 100 Bureau Drive, Gaithersburg, Maryland 20899, "
    "https://pages.nist.gov/800-63-3/sp800-63-3.html. It is also available for inspection at the National "
    "Archives and Records Administration (NARA).")
# Statements that must not survive in any note, basis or ADR paragraph (third review of #42).
OVERREACH = (
    "which is how NIST dates its original printing",
    "is not the text either rule incorporates",
    "the held text is not the text",
    "federal rules incorporate those, not this one",
    "obtain it from NIST",
    "there is no address to fetch",
    "is the only one NIST serves",
    "is the only printing NIST serves",
    "NIST lists the earlier printings but does not serve them",
    "NIST lists but does not serve",
    "its csrc page for each links no PDF",
    "links no PDF and no DOI",
    "is answered with this printing, because",
    "A citation from either rule is answered with the one printing held",
)


def _by_round(counts: str) -> dict:
    """`2017-12-01: 10 Editorial, 3 Substantive; 2020-03-02: 4 Editorial, 1 Substantive` -> per-date text."""
    return {seg.split(": ", 1)[0]: seg.split(": ", 1)[1] for seg in counts.split("; ")}


def test_incorporated_printings() -> None:
    import subprocess
    sixcfr = " ".join((ROOT / "instruments" / "6-cfr-37.md").read_text(encoding="utf-8").split())
    fortynine = " ".join((ROOT / "instruments" / "49-cfr-580.3.md").read_text(encoding="utf-8").split())
    check("6 CFR 37.4(g)(11) reads as quoted in the held 6-cfr-37", RULE_6_CFR_37_4_G11 in sixcfr)
    check("6 CFR 37.4(g)(12) reads as quoted in the held 6-cfr-37", RULE_6_CFR_37_4_G12 in sixcfr)
    check("6 CFR 37.4(g)(11) and (g)(12) print the 'Available at' addresses quoted, and the section's source note "
          "reads as quoted",
          RULE_6_CFR_37_4_G11_AVAILABLE in sixcfr and RULE_6_CFR_37_4_G12_AVAILABLE in sixcfr
          and RULE_6_CFR_37_4_SOURCE in sixcfr)
    check("49 CFR 580.3 reads as quoted in the held 49-cfr-580.3",
          RULE_49_CFR_580_3 in fortynine and RULE_49_CFR_580_3_ENFORCE in fortynine)
    check("49 CFR 580.3 says where the material is available, and its last amendment reads as quoted",
          RULE_49_CFR_580_3_AVAILABLE in fortynine and RULE_49_CFR_580_3_AMENDED in fortynine)
    # the addresses 6 CFR 37.4 prints are the source URLs of the held printings (SF2)
    for did, avail in (("nist-sp-800-63-3", RULE_6_CFR_37_4_G11_AVAILABLE),
                       ("nist-sp-800-63b-3", RULE_6_CFR_37_4_G12_AVAILABLE)):
        got = load(did)
        url = avail[len("(Available at "):-2]
        check(f"{did}: the address 6 CFR 37.4 prints is this document's source URL", got and got[0]["source_url"] == url,
              str(got and got[0]["source_url"]))
    csrc = {}
    for slug in ("3", "a", "b", "c"):
        for page in ("final", "upd1", "upd2"):
            csrc[(slug, page)] = _page_text(ROOT / "_meta" / "snapshots" / f"nist-csrc-sp-800-63{'-' if slug == '3' else ''}{slug if slug != '3' else '3'}-{page}.html")
    for slug in ("3", "a", "b", "c"):
        check(f"csrc, SP 800-63{slug if slug != '3' else '-3'}: only the original printing's page dates it 'June 2017' "
              "with no update line; the other two add the update date",
              "Date Published: June 2017 Supersedes" in csrc[(slug, "final")]
              and "Date Published: June 2017 (includes updates as of 12-01-2017)" in csrc[(slug, "upd1")]
              and "Date Published: June 2017 (includes updates as of 03-02-2020)" in csrc[(slug, "upd2")])
    for did, (paras, slug, pg) in INCORPORATED.items():
        got = load(did)
        if got is None:
            check(f"{did}: a document exists", False)
            continue
        fm, body = got
        head = " ".join(body.split("## Full text", 1)[0].split())
        pdf_text = " ".join(subprocess.run(["pdftotext", "-f", str(pg), "-l", str(pg),
                                            str(ROOT / "_meta" / "snapshots" / f"{did}.pdf"), "-"],
                                           capture_output=True, text=True).stdout.split())
        check(f"{did}: the PDF's Errata page (PDF page {pg}) prints the editorial-or-substantive sentence",
              ERRATA_HEADING in pdf_text, pdf_text[:80])
        counts = errata_counts(did, pg)
        rounds = _by_round(counts)
        check(f"{did}: read off the PDF, the Errata table marks changes ({counts})", "Substantive" in counts, counts)
        check(f"{did}: the note counts the Errata table as the PDF prints it ({counts})",
              counts in head and "Substantive" in head and ERRATA_HEADING in head, counts)
        check(f"{did}: says the held printing MAY differ from each incorporated printing, that the printings "
              "NIST lists before it are not held, and that the held text MAY not be the text the rules incorporate",
              "may differ from the printing" in head and "are not held" in head
              and "may not be the text the rules incorporate" in head, head[:200])
        check(f"{did}: names 49 CFR 580.3 and its words, with the Federal Register sentence",
              "49 CFR 580.3" in head and RULE_49_CFR_580_3 in head and RULE_49_CFR_580_3_ENFORCE in head)
        # SF2: what the rules themselves say about availability, quoted
        check(f"{did}: quotes what 49 CFR 580.3 says about where the material is available, and says the "
              "pages.nist.gov address was not read", RULE_49_CFR_580_3_AVAILABLE in head
              and "was not read" in head and "https://pages.nist.gov/800-63-3/sp800-63-3.html" in head, head[:200])
        check(f"{did}: quotes the amendment record of 49 CFR 580.3 as evidence for the other reading",
              RULE_49_CFR_580_3_AMENDED in head)
        for para in paras:
            rule = RULE_6_CFR_37_4_G11 if para == "(g)(11)" else RULE_6_CFR_37_4_G12
            avail = RULE_6_CFR_37_4_G11_AVAILABLE if para == "(g)(11)" else RULE_6_CFR_37_4_G12_AVAILABLE
            check(f"{did}: names 6 CFR 37.4{para} and its words", f"6 CFR 37.4{para}" in head and rule in head)
            check(f"{did}: quotes 6 CFR 37.4{para}'s own 'Available at' address and the section's source note, and "
                  "says that address is the one this document was fetched from",
                  avail in head and RULE_6_CFR_37_4_SOURCE in head and "fetched from" in head, head[:200])
        check(f"{did}: states the reading of an unqualified \"June 2017\" as an INFERENCE, gives the opposite "
              "reading and says where this corpus does not decide it",
              "is an inference" in head and "the rule may mean any printing NIST dates June 2017" in head
              and "ADR-0008" in head and "Left to the owner" in head, head[:200])
        # N4: only the rules that name the volume are said to incorporate it; 6 CFR 37.4's 63B wording is not
        # the example in the other volumes' notes.
        if not paras:
            check(f"{did}: says 49 CFR 580.3, the one rule that names this volume, incorporates it (not 'federal "
                  "rules ... the printing each names')",
                  "49 CFR 580.3 incorporates this publication" in head
                  and "the printing each names" not in head, head[:200])
        if "(g)(12)" not in paras:
            check(f"{did}: the note does not use 6 CFR 37.4's SP 800-63B wording as its example",
                  'names SP 800-63B "June 2017 (including updates' not in head, head[:200])
        if not paras:
            check(f"{did}: says 6 CFR 37.4 names no printing of this volume", "6 CFR 37.4 names no printing" in head)
        if "(g)(12)" in paras:
            check(f"{did}: says 6 CFR 37.4(g)(12) names its printing by date (12/01/2017), names no revision, and is "
                  "refused as naming no edition",
                  "names its printing by date" in head and "names no revision" in head
                  and "refused as naming no edition" in head, head[:200])
        # N5: which round separates which rule's printing from the held text
        if "(g)(12)" in paras:
            check(f"{did}: says only the 2020-03-02 round ({rounds['2020-03-02']}) separates (g)(12)'s 12/01/2017 "
                  "printing from the held text",
                  f"only the 2020-03-02 round ({rounds['2020-03-02']})" in head, head[:200])
        check(f"{did}: says both rounds separate the printing read as the original (06/22/2017) from the held text",
              f"both rounds (2017-12-01: {rounds['2017-12-01']}; 2020-03-02: {rounds['2020-03-02']})" in head, head[:200])
        check(f"{did}: records what NIST lists (the 06/22/2017 and 12/01/2017 printings) and the two pages read, "
              "and that NIST's pages linked no PDF, as read on 2026-12-11",
              f"https://csrc.nist.gov/pubs/sp/800/63/{slug}/final" in head
              and f"https://csrc.nist.gov/pubs/sp/800/63/{slug}/upd1/final" in head
              and "06/22/2017" in head and "12/01/2017" in head and "linked no PDF" in head
              and "as read on 2026-12-11" in head, head[:200])
        check(f"{did}: no longer says csrc offers no earlier printing",
              "offers no earlier one" not in head and "lists no later" not in head, head[:200])
        for bad in OVERREACH:
            check(f"{did}: the note no longer says {bad!r}", bad not in head, head[:120])
        check(f"{did}: no sentence about what NIST serves leaves out 'as read on 2026-12-11'",
              all("2026-12-11" in sent for sent in re.split(r"(?<=\.) ", head) if re.search(r"\bserves?\b", sent)),
              head[:120])
    adr = " ".join((ROOT / "docs" / "adr" / "0008-fips-140-and-sp-800-63.md").read_text(encoding="utf-8").split())
    check("ADR-0008 no longer says csrc lists no later printing and offers no earlier one",
          "offers no earlier one" not in adr and "NIST lists the earlier printings" in adr
          and "6 CFR 37.4(g)(12)" in adr and "49 CFR 580.3" in adr and "nist-sp-800-63b-3-2017-12-01" in adr, "")
    man = (ROOT / "_meta" / "source-manifest.yml").read_text(encoding="utf-8")
    check("the manifest no longer says csrc offers no earlier printing", "offers no earlier one" not in " ".join(man.split()))
    manflat = " ".join(man.split())
    for bad in OVERREACH:
        check(f"the manifest no longer says {bad!r}", bad not in manflat)
        check(f"ADR-0008 no longer says {bad!r}", bad not in adr)
    ctx = " ".join((ROOT / "CONTEXT.md").read_text(encoding="utf-8").split())
    for bad in OVERREACH:
        check(f"CONTEXT.md no longer says {bad!r}", bad not in ctx)
    for name, text in (("ADR-0008", adr), ("CONTEXT.md", ctx)):
        check(f"{name}: no sentence about what NIST serves or does not serve leaves out the date it was read",
              all("2026-12-11" in sent for sent in re.split(r"(?<=\.) ", text)
                  if re.search(r"NIST (lists but )?(does not )?serve|only (one|printing) NIST serves", sent)), "")
    check("ADR-0008 states the reading of 'June 2017' as the original printing as an inference, with the other "
          "reading and the evidence (the rules' 'Available at' addresses, quoted; the amendment dates)",
          "is an inference" in adr and "the rule may mean any printing NIST dates June 2017" in adr
          and RULE_6_CFR_37_4_G11_AVAILABLE in adr and RULE_6_CFR_37_4_SOURCE in adr
          and RULE_49_CFR_580_3_AMENDED in adr and "which is the original 06/22/2017 printing" not in adr, "")
    left = adr.split("## Left to the owner", 1)[1]
    check("ADR-0008 'Left to the owner' names the reading of 'June 2017' as open", "June 2017" in left and "inference" in left)
    check("ADR-0008 'Left to the owner' names 6 CFR 37.4(g)(12) beside the no-edition question, as a citation "
          "that is refused today and that the owner's decision would change",
          "6 CFR 37.4(g)(12)" in left and "names no revision" in left and "refused" in left, left[:300])
    check("ADR-0008 no longer says a (g)(12) citation is answered with the held printing; it says what the "
          "resolver does",
          "6 CFR 37.4(g)(12) names SP 800-63B without a revision number" in adr and "is refused" in adr
          and "a citation from either rule is answered with the printing held" not in adr)
    # SF3: the no-edition argument is stated fairly, with the CJIS counter-example
    cjis = " ".join((ROOT / "instruments" / "cjis-sp-6-1.md").read_text(encoding="utf-8").split())
    check("the held CJIS 6.1 prints 800-63-4 beside 63B's -4 title with no edition",
          "800-63-4 Digital Identity Guidelines and 800 -63B Digital Identity Guidelines: Authentication and "
          "Authenticator Management" in cjis)
    check("ADR-0008 states the counter-example to 'every held citer predates July 2025' (CJIS 6.1)",
          "every held citer predates July 2025" not in adr
          and "CJIS 6.1 cites 800-63-4 and once names 63B by its -4 title with no edition; revision-3-first would "
              "mislead there" in adr, "")
    # SF4: the id precedent
    check("ADR-0008 names irs-pub-1075-11-2021 as the nearest document-id precedent, says holding an earlier "
          "printing would be an exception to ADR-0001, and leaves the reserved ids as a proposal for the owner",
          "irs-pub-1075-11-2021" in adr and "exception to ADR-0001" in adr and "a proposal for the owner" in adr
          and "point-in-time precedent (`2-cfr-200-2021-02-21`)" not in adr and "snapshot_id" in adr, "")
    # N6
    check("ADR-0008 dates the 60-mention re-measure 2026-12-11", "Re-measured on 2026-12-10" not in adr
          and "2026-12-11" in adr.split("| standard |", 1)[0], adr[:400])
    check("ADR-0008 no longer says the csrc page 'prints its \"Supersedes\" entry, and it is withdrawn'",
          'prints its "Supersedes" entry, and it is withdrawn' not in adr)


# S2 (second review of #42): NIST's Technical Series statement says "Please use the recommended citation
# format below followed by 'Republished courtesy of the National Institute of Standards and Technology.'"
# and gives the format "Author/editor (Publication Year), Title, Series and Publication Identifier,
# Publisher, Persistent Identifier (PID) or URL (Access date)". Each expectation below is written out by
# hand from the cover of the PDF (names in the order the cover prints them, initials, the year, the DOI
# the PDF prints) and the access date the document records; the test then reads the PDF's cover and
# checks every name, the year, the series number and the DOI are really printed there.
COURTESY = "Republished courtesy of the National Institute of Standards and Technology."
_NIST = "National Institute of Standards and Technology"
_ACC = "(Accessed December 10, 2026)."
RECOMMENDED = {
    "fips-140-3": dict(
        cite=f"Information Technology Laboratory (2019), Security Requirements for Cryptographic Modules, Federal "
             f"Information Processing Standards Publication (FIPS PUB) 140-3, {_NIST}, "
             f"https://doi.org/10.6028/NIST.FIPS.140-3 {_ACC}",
        names=["Information Technology Laboratory"], year="2019", number="140-3",
        pid="https://doi.org/10.6028/NIST.FIPS.140-3"),
    "fips-140-2": dict(
        cite=f"Information Technology Laboratory (2001), Security Requirements for Cryptographic Modules, Federal "
             f"Information Processing Standards Publication (FIPS PUB) 140-2, Change Notices (12-03-2002), {_NIST}, "
             f"https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.140-2.pdf {_ACC}",
        names=["Information Technology Laboratory"], year="2001", number="140-2", pid=None),
    "nist-sp-800-63-3": dict(
        cite=f"Grassi, P.A., Garcia, M.E., and Fenton, J.L. (2017), Digital Identity Guidelines, NIST Special "
             f"Publication (SP) 800-63-3, Includes updates as of 03-02-2020, {_NIST}, "
             f"https://doi.org/10.6028/NIST.SP.800-63-3 {_ACC}",
        names=["Paul A. Grassi", "Michael E. Garcia", "James L. Fenton"], year="2017", number="800-63-3",
        pid="https://doi.org/10.6028/NIST.SP.800-63-3"),
    "nist-sp-800-63a-3": dict(
        cite=f"Grassi, P.A., Fenton, J.L., Lefkovitz, N.B., Danker, J.M., Choong, Y.-Y., Greene, K.K., and "
             f"Theofanos, M.F. (2017), Digital Identity Guidelines: Enrollment and Identity Proofing, NIST Special "
             f"Publication (SP) 800-63A, Includes updates as of 03-02-2020, {_NIST}, "
             f"https://doi.org/10.6028/NIST.SP.800-63a {_ACC}",
        names=["Paul A. Grassi", "James L. Fenton", "Naomi B. Lefkovitz", "Jamie M. Danker", "Yee-Yin Choong",
               "Kristen K. Greene", "Mary F. Theofanos"], year="2017", number="800-63A",
        pid="https://doi.org/10.6028/NIST.SP.800-63a"),
    "nist-sp-800-63b-3": dict(
        cite=f"Grassi, P.A., Fenton, J.L., Newton, E.M., Perlner, R.A., Regenscheid, A.R., Burr, W.E., Richer, "
             f"J.P., Lefkovitz, N.B., Danker, J.M., Choong, Y.-Y., Greene, K.K., and Theofanos, M.F. (2017), "
             f"Digital Identity Guidelines: Authentication and Lifecycle Management, NIST Special Publication (SP) "
             f"800-63B, Includes updates as of 03-02-2020, {_NIST}, https://doi.org/10.6028/NIST.SP.800-63b {_ACC}",
        names=["Paul A. Grassi", "James L. Fenton", "Elaine M. Newton", "Ray A. Perlner", "Andrew R. Regenscheid",
               "William E. Burr", "Justin P. Richer", "Naomi B. Lefkovitz", "Jamie M. Danker", "Yee-Yin Choong",
               "Kristen K. Greene", "Mary F. Theofanos"], year="2017", number="800-63B",
        pid="https://doi.org/10.6028/NIST.SP.800-63b"),
    "nist-sp-800-63c-3": dict(
        cite=f"Grassi, P.A., Richer, J.P., Squire, S.K., Fenton, J.L., Nadeau, E.M., Lefkovitz, N.B., Danker, "
             f"J.M., Choong, Y.-Y., Greene, K.K., and Theofanos, M.F. (2017), Digital Identity Guidelines: "
             f"Federation and Assertions, NIST Special Publication (SP) 800-63C, Includes updates as of "
             f"03-02-2020, {_NIST}, https://doi.org/10.6028/NIST.SP.800-63c {_ACC}",
        names=["Paul A. Grassi", "Justin P. Richer", "Sarah K. Squire", "James L. Fenton", "Ellen M. Nadeau",
               "Naomi B. Lefkovitz", "Jamie M. Danker", "Yee-Yin Choong", "Kristen K. Greene", "Mary F. Theofanos"],
        year="2017", number="800-63C", pid="https://doi.org/10.6028/NIST.SP.800-63c"),
    "nist-sp-800-63-4": dict(
        # N1 (third review of #42): the authors in the order the PDF's own "How to Cite this NIST Technical
        # Series Publication" prints them: Temoshok, Galluzzo, LaSalle, Lefkovitz, Regenscheid, Choong,
        # Proud-Madruga, Gupta.
        cite=f"Temoshok, D., Galluzzo, R., LaSalle, C., Lefkovitz, N., Regenscheid, A., Choong, Y.-Y., "
             f"Proud-Madruga, D., and Gupta, S. (2025), Digital Identity Guidelines, NIST Special Publication (SP) "
             f"800-63-4, {_NIST}, https://doi.org/10.6028/NIST.SP.800-63-4 {_ACC}",
        names=["David Temoshok", "Ryan Galluzzo", "Connie LaSalle", "Naomi Lefkovitz", "Andrew Regenscheid",
               "Yee-Yin Choong", "Diana Proud-Madruga", "Sarbari Gupta"], year="2025", number="800-63-4",
        pid="https://doi.org/10.6028/NIST.SP.800-63-4"),
    "nist-sp-800-63a-4": dict(
        cite=f"Temoshok, D., Abruzzi, C., Choong, Y.-Y., Fenton, J.L., Galluzzo, R., LaSalle, C., Lefkovitz, N., "
             f"Regenscheid, A., and Vachino, M. (2025), Digital Identity Guidelines: Identity Proofing and "
             f"Enrollment, NIST Special Publication (SP) 800-63A-4, {_NIST}, "
             f"https://doi.org/10.6028/NIST.SP.800-63A-4 {_ACC}",
        names=["David Temoshok", "Christine Abruzzi", "Yee-Yin Choong", "James L. Fenton", "Ryan Galluzzo",
               "Connie LaSalle", "Naomi Lefkovitz", "Andrew Regenscheid", "Maria Vachino"], year="2025",
        number="800-63A-4", pid="https://doi.org/10.6028/NIST.SP.800-63A-4"),
    "nist-sp-800-63b-4": dict(
        cite=f"Temoshok, D., Fenton, J.L., Choong, Y.-Y., Lefkovitz, N., Regenscheid, A., Galluzzo, R., and "
             f"Richer, J.P. (2025), Digital Identity Guidelines: Authentication and Authenticator Management, "
             f"NIST Special Publication (SP) 800-63B-4, {_NIST}, https://doi.org/10.6028/NIST.SP.800-63B-4 {_ACC}",
        names=["David Temoshok", "James L. Fenton", "Yee-Yin Choong", "Naomi Lefkovitz", "Andrew Regenscheid",
               "Ryan Galluzzo", "Justin P. Richer"], year="2025", number="800-63B-4",
        pid="https://doi.org/10.6028/NIST.SP.800-63B-4"),
    "nist-sp-800-63c-4": dict(
        cite=f"Temoshok, D., Richer, J.P., Choong, Y.-Y., Fenton, J.L., Lefkovitz, N., Regenscheid, A., and "
             f"Galluzzo, R. (2025), Digital Identity Guidelines: Federation and Assertions, NIST Special "
             f"Publication (SP) 800-63C-4, {_NIST}, https://doi.org/10.6028/NIST.SP.800-63C-4 {_ACC}",
        names=["David Temoshok", "Justin P. Richer", "Yee-Yin Choong", "James L. Fenton", "Naomi Lefkovitz",
               "Andrew Regenscheid", "Ryan Galluzzo"], year="2025", number="800-63C-4",
        pid="https://doi.org/10.6028/NIST.SP.800-63C-4"),
}


def test_recommended_citation_and_courtesy_line() -> None:
    import re as _re
    import subprocess
    shape = _re.compile(r"^\S.*? \((\d{4})\), .+, National Institute of Standards and Technology, "
                        r"(https://\S+) \(Accessed [A-Z][a-z]+ \d{1,2}, \d{4}\)\.$")
    for did, want in RECOMMENDED.items():
        got = load(did)
        if got is None:
            check(f"{did}: a document exists", False)
            continue
        fm, body = got
        head = " ".join(body.split("## Full text", 1)[0].split())
        cover = " ".join(subprocess.run(["pdftotext", "-f", "1", "-l", "4", str(ROOT / "_meta" / "snapshots" / f"{did}.pdf"), "-"],
                                        capture_output=True, text=True).stdout.split())
        for n in want["names"]:
            check(f"{did}: {n!r} is printed on the PDF's cover pages", n in cover)
        # N1 (third review of #42): where the PDF prints its own "How to Cite" line, the authors follow ITS order.
        mc = _re.search(r"How to Cite this NIST Technical Series Publication (.*?) \(\d{4}\)", cover)
        if mc:
            theirs = [a.split()[0].replace("-", "").lower() for a in mc.group(1).split(", ")]
            ours = [x.replace("-", "").lower() for x in
                    _re.findall(r"(?:^|, |and )([A-Z][A-Za-z-]+), [A-Z]", want["cite"].split(" (")[0])]
            check(f"{did}: the authors follow the order of the PDF's own How-to-Cite line ({', '.join(theirs)})",
                  theirs == ours, f"{theirs} {ours}")
        check(f"{did}: the year {want['year']} is printed on the cover pages",
              want["year"] in cover or (did == "fips-140-2" and "Issued May 25, 2001" in cover))
        check(f"{did}: the series number {want['number']} is printed on the cover pages", want["number"] in cover)
        if want["pid"]:
            check(f"{did}: the DOI {want['pid']} is printed on the cover pages", want["pid"] in cover)
        else:
            check(f"{did}: the PDF prints no DOI, so the citation's PID is the source URL the document records",
                  "doi.org" not in cover and fm.get("source_url") in want["cite"])
        check(f"{did}: the access date is the date the document records it was retrieved ({fm.get('retrieved')})",
              fm.get("retrieved") == "2026-12-10" and "(Accessed December 10, 2026)" in want["cite"])
        # In NIST's order, followed immediately by the courtesy line.
        check(f"{did}: the recommended citation is in NIST's format, in the document's note and followed "
              "immediately by the courtesy line",
              f"{want['cite']} {COURTESY}" in head, head[:300])
        m = shape.match(want["cite"])
        check(f"{did}: the citation has NIST's shape (Author (Year), Title, Series, Publisher, PID (Access date))",
              bool(m) and m.group(1) == want["year"], want["cite"][:80])
        # The courtesy line comes AFTER a citation, not as a bare last sentence of another note.
        before = head.split(f"{want['cite']} {COURTESY}")[0] if f"{want['cite']} {COURTESY}" in head else head
        check(f"{did}: no bare courtesy line stands anywhere else in the note (it follows the citation)",
              COURTESY not in before.replace("\u201cRepublished courtesy of the National Institute of Standards "
                                             "and Technology.\u201d", ""), "")


ROMAN = {"i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"}


def test_notes_say_exactly_what_is_removed() -> None:
    """S5 (second review of #42): the Whole publication note said "page numbers and any running header or
    footer repeated across the pages are removed". The extractor removes a line that is only an Arabic page
    number and a line repeated word for word among the first or last three lines of more than half the
    pages. It does NOT remove the second line of the -4 volumes' running header, the revision-3 volumes'
    repeated footer line, or the Roman page numbers of the front matter. Extraction is unchanged; the note
    says what is true. Every number below is counted by this test from the committed text."""
    import collections
    import re as _re
    for did in RECOMMENDED:
        got = load(did)
        if got is None:
            check(f"{did}: a document exists", False)
            continue
        fm, body = got
        head, full = body.split("## Full text", 1)
        note = " ".join(head.split())
        lines = [l.strip() for l in full.split("\n") if l.strip()]
        roman = [l for l in lines if l in ROMAN]
        c = collections.Counter(lines)
        recurring = [(k, v) for k, v in c.most_common(3) if v > 40 and len(k) > 10]
        check(f"{did}: the note no longer says every running header or footer is removed",
              "any running header or footer repeated across the pages are removed" not in note, note[:200])
        check(f"{did}: the note says what IS removed (a line that is only an Arabic page number; a line "
              "repeated word for word among the first or last three lines of more than half the pages)",
              "only an Arabic page number" in note and "word for word" in note
              and "at the head or foot of a page" in note
              and "first or last three lines of more than half the pages" in note, note[:300])
        check(f"{did}: the note says what is NOT removed, and the Roman front-matter page numbers "
              f"({len(roman)} lines: {roman[0]} to {roman[-1]}) stay",
              "Not removed" in note and f"{roman[0]} to {roman[-1]}" in note
              and f"{len(roman)} lines of their own" in note, note[:300])
        for k, v in recurring:
            check(f"{did}: the note names the recurring line {k[:50]!r} that stays ({v} times)",
                  f"\"{k}\"" in note and f"{v} times" in note, note[:300])
        if did.endswith("-4") and did != "nist-sp-800-63-4":
            check(f"{did}: the second line of the running header is named as kept", "second line of the running header" in note
                  and recurring, str(recurring))
        if did.endswith("-3") and did.startswith("nist-sp"):
            check(f"{did}: the repeated footer line is named as kept", "repeated footer line" in note and recurring, str(recurring))
    fm, _ = load("fips-140-2")
    basis = " ".join(str(fm.get("reproduction_basis")).split())
    check("fips-140-2 basis: no longer says everything but page numbers is reproduced",
          "except page numbers is reproduced" not in basis and "the lines the note names as removed" in basis, basis[-300:])
    fm3, _ = load("fips-140-3")
    check("fips-140-3 basis: no longer says it reproduces everything the PDF prints without exception",
          "everything the PDF prints, and nothing it does not" not in " ".join(str(fm3.get("reproduction_basis")).split()))
    adr = " ".join((ROOT / "docs" / "adr" / "0008-fips-140-and-sp-800-63.md").read_text(encoding="utf-8").split())
    check("ADR-0008 says what is removed and what is not",
          "any running header or footer repeated across the pages." not in adr and "Roman page numbers" in adr)


def test_figures_and_open_question_are_recorded() -> None:
    """The figures are the measured ones (src/measure_nist_resolution.py, the real resolver): by the
    issue's regex SP 800-63 is 30 of 50; by the regex that sees a spaced, line-broken or en-dash dash, 36 of
    60. The no-edition question stays the owner's, with the review's recommendation and what it would change."""
    adr = " ".join((ROOT / "docs" / "adr" / "0008-fips-140-and-sp-800-63.md").read_text(encoding="utf-8").split())
    log = " ".join((ROOT / "CHANGELOG.md").read_text(encoding="utf-8").split())
    ctx = " ".join((ROOT / "CONTEXT.md").read_text(encoding="utf-8").split())
    check("ADR-0008 records the owner's open call: both editions, revision 3 first, and 30 of 50 to 50 of 50",
          "Left to the owner" in adr and "revision 3 listed first" in adr and "30 of 50 to 50 of 50" in adr
          and "A citation naming no edition of SP 800-63 stays refused" in adr)
    check("ADR-0008 and CHANGELOG carry the re-measured SP 800-63 figures (36 of 60 wider, 30 of 50 issue's)",
          "36 resolve" in adr and "30 of 50" in adr and "36 of 60" in log and "30 of 50" in log)
    check("CHANGELOG gives both denominators (50 by the issue's regex, 60 by the wider one)",
          "50 times by the issue's regex" in log and "60 times by a regex" in log)
    check("CONTEXT says what is removed from a whole publication and that revisions 1 and 2 are not held",
          "Arabic page number" in ctx and "Revisions 1 and 2 of SP 800-63 are refused as not held" in ctx)


def test_whole_publication_needs_its_manifest_facts() -> None:
    """A whole publication whose manifest entry lacks `furniture_kept` or `recommended_citation` is refused
    with a message naming the field, not published with a note that says less than is true."""
    from ingest_instruments import build
    base = {"id": "fips-140-3", "url": "https://example.test/f.pdf", "format": "pdf",
            "instrument_kind": "nist_publication", "citation": "FIPS 140-3", "title": "T", "version": "140-3",
            "amended_on": "2019-03-22", "reproduction_basis": "basis"}
    full = {**base, "furniture_kept": "the Roman page numbers (i to vi)",
            "recommended_citation": {"author_org": "Information Technology Laboratory", "year": "2019",
                                     "series": "FIPS PUB 140-3", "pid": "https://doi.org/10.6028/NIST.FIPS.140-3"}}
    for drop in ("furniture_kept", "recommended_citation"):
        try:
            build({k: v for k, v in full.items() if k != drop}, "body " * 500, "ab" * 32, {"pages": 5}, "140-3",
                  "2026-12-10", "2026-12-10")
            ok, msg = False, "no error"
        except ValueError as e:
            ok, msg = drop in str(e), str(e)
        check(f"a whole publication without {drop} is refused by name", ok, msg)
    md = build(full, "body " * 500, "ab" * 32, {"pages": 5}, "140-3", "2026-12-10", "2026-12-10")
    check("with both it builds the citation, the courtesy line straight after it, and the not-removed list",
          "Information Technology Laboratory (2019), T, FIPS PUB 140-3, National Institute of Standards and "
          "Technology, https://doi.org/10.6028/NIST.FIPS.140-3 (Accessed December 10, 2026). Republished courtesy "
          "of the National Institute of Standards and Technology." in " ".join(md.split())
          and "the Roman page numbers (i to vi)" in md)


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
    check("two held editions of two standards in one string: both are returned (-3 with its withdrawal note)",
          sorted(ids) == ["fips-140-2", "nist-sp-800-63-3"] and "withdrawn" in note.lower(), f"{ids} {note[:200]}")
    ids, note = resolve("NIST SP 800-63-3 or SP 800-63A-4")
    check("the second of two 800-63 citations is not dropped (-3 and 63A-4 each answered by their own document)",
          sorted(ids) == ["nist-sp-800-63-3", "nist-sp-800-63a-4"], f"{ids} {note[:200]}")
    ids, note = resolve("NIST SP 800-63-5 or SP 800-63A-4")
    check("an edition NIST has not published beside a held one: held returned, -5 refused by name",
          ids == ["nist-sp-800-63a-4"] and "800-63-5" in note and "not held" in note.lower(), f"{ids} {note[:200]}")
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

    for did, ident in (("nist-sp-800-63-4", "NIST SP 800-63-4"), ("nist-sp-800-63a-4", "NIST SP 800-63A-4"),
                       ("nist-sp-800-63b-4", "NIST SP 800-63B-4"), ("nist-sp-800-63c-4", "NIST SP 800-63C-4")):
        fm, body = load(did)
        full = body.split("## Full text", 1)[-1].strip().splitlines()
        check(f"{did}: the full text opens with the printed cover (series, publication number, title)",
              full[:3] == ["NIST Special Publication", ident, "Digital Identity Guidelines"], str(full[:4]))
        check(f"{did}: the title page that follows keeps them too (both pages print them)",
              full[:40].count(ident) >= 2 and full[:40].count("Digital Identity Guidelines") >= 2, str(full[:40]))
        check(f"{did}: the note says exactly what is removed (running headers and page numbers)",
              "running header" in body.split("## Full text", 1)[0] and "page numbers" in body.split("## Full text", 1)[0]
              and "Everything the PDF" not in body.split("## Full text", 1)[0])
    # Revision 3: the PDF opens with NIST's own withdrawal sheet (page 1), then the cover (page 2) and
    # the title page (page 3). All three are kept as printed.
    for did, ident in (("nist-sp-800-63-3", "NIST Special Publication 800-63-3"),
                       ("nist-sp-800-63a-3", "NIST Special Publication 800-63A"),
                       ("nist-sp-800-63b-3", "NIST Special Publication 800-63B"),
                       ("nist-sp-800-63c-3", "NIST Special Publication 800-63C")):
        fm, body = load(did)
        full = body.split("## Full text", 1)[-1].strip().splitlines()
        check(f"{did}: the full text opens with NIST's withdrawal sheet, as printed",
              full[:3] == ["Date updated: July 24, 2025", "Withdrawn NIST Technical Series Publication",
                           "Warning Notice"], str(full[:4]))
        check(f"{did}: the cover and the title page that follow the sheet keep the publication number",
              full[:120].count(ident) >= 2 and full[:120].count("Digital Identity Guidelines") >= 2, str(full[:60]))
        head = body.split("## Full text", 1)[0]
        check(f"{did}: the note says exactly what is removed (running headers and page numbers)",
              "running header" in head and "page numbers" in head and "Everything the PDF" not in head)
        check(f"{did}: the note says the first 3 pages are NIST's withdrawal sheet, the cover and the title page",
              "the first 3 pages, NIST's withdrawal sheet, the cover and the title page, are kept as printed"
              in " ".join(head.split()))


def test_withdrawn_revision_3() -> None:
    """NIST withdrew SP 800-63-3 and its three volumes on 2025-08-01 and superseded each in its
    entirety by the -4 edition. Every revision-3 document says so in NIST's own words, which were
    read off NIST's csrc page of record and off the withdrawal sheet each PDF opens with; says which
    printing it is (NIST republished revision 3 with errata; the PDFs print `includes updates as of
    03-02-2020`, which csrc lists as the update of 03/02/20); and points at its -4 successor."""
    import re as _re
    for did, num, succ, title in (
            ("nist-sp-800-63-3", "NIST SP 800-63-3", "nist-sp-800-63-4", "Digital Identity Guidelines"),
            ("nist-sp-800-63a-3", "NIST SP 800-63A", "nist-sp-800-63a-4",
             "Digital Identity Guidelines: Enrollment and Identity Proofing"),
            ("nist-sp-800-63b-3", "NIST SP 800-63B", "nist-sp-800-63b-4",
             "Digital Identity Guidelines: Authentication and Lifecycle Management"),
            ("nist-sp-800-63c-3", "NIST SP 800-63C", "nist-sp-800-63c-4",
             "Digital Identity Guidelines: Federation and Assertions")):
        got = load(did)
        if got is None:
            check(f"{did}: a document exists", False)
            continue
        fm, body = got
        succ_cite = {"nist-sp-800-63-4": "NIST SP 800-63-4", "nist-sp-800-63a-4": "NIST SP 800-63A-4",
                     "nist-sp-800-63b-4": "NIST SP 800-63B-4", "nist-sp-800-63c-4": "NIST SP 800-63C-4"}[succ]
        check(f"{did}: the title carries the supersession (a sibling reads only the title)",
              fm.get("title") == f"{title} (SUPERSEDED by {succ_cite})", str(fm.get("title")))
        check(f"{did}: relationships.related points at the -4 edition",
              succ in ((fm.get("relationships") or {}).get("related") or []), str(fm.get("relationships")))
        head = " ".join(body.split("## Full text", 1)[0].split())
        check(f"{did}: the document is described as superseded, not as the edition in force",
              "superseded by" in head.lower() and "not the text now in force" in head, head[:300])
        for phrase in (f"{num} is withdrawn and superseded in its entirety by {succ_cite}.",
                       "Withdrawn on August 01, 2025", "Superseded by", "August 1, 2025",
                       "includes updates as of 03-02-2020"):
            check(f"{did}: quotes NIST's own words {phrase[:50]!r}", phrase in head, head[:200])
        check(f"{did}: says which printing it is and where NIST lists it (csrc upd2)",
              "2017-12-01" in head and "2020-03-02" in head and "update 2" in head.lower(), head[:200])
        check(f"{did}: amended_on is the date of the printing the PDF prints",
              fm.get("amended_on") == "2020-03-02", str(fm.get("amended_on")))
        check(f"{did}: At a glance says {fm.get('version')!r}", fm.get("version") ==
              "Rev. 3 (includes updates as of 03-02-2020)", str(fm.get("version")))


def test_recorded_statements_are_true() -> None:
    """M1, S3, S4, S5, N2 (review of #42): what the documents record about themselves must be
    true of the PDFs. Expected values were read off the committed PDFs with pdftotext."""
    # Owner decision 2026-12-11: all eight SP 800-63 publications are held whole. Each carries one
    # attributed ISO/IEC 9241-11 definition of "usability" (page numbers below are PDF pages, read off
    # the committed PDFs with pdftotext by the test itself, not copied from the documents), and each
    # basis says so, says the question is decided, and records what NIST's licensing statement says.
    import subprocess
    pages = {"nist-sp-800-63-4": [93], "nist-sp-800-63a-4": [113], "nist-sp-800-63b-4": [79, 127],
             "nist-sp-800-63c-4": [113, 149], "nist-sp-800-63-3": [69], "nist-sp-800-63a-3": [40],
             "nist-sp-800-63b-3": [61], "nist-sp-800-63c-3": [41]}
    for did, pgs in pages.items():
        got = load(did)
        if got is None:
            check(f"{did}: a document exists", False)
            continue
        fm, body = got
        glance = body.split("## Full text", 1)[0]
        pdf = ROOT / "_meta" / "snapshots" / f"{did}.pdf"
        for pg in pgs:
            txt = " ".join(subprocess.run(["pdftotext", "-f", str(pg), "-l", str(pg), str(pdf), "-"],
                                          capture_output=True, text=True).stdout.split())
            check(f"{did}: PDF page {pg} prints the ISO/IEC 9241-11 definition (read off the PDF)",
                  "to achieve specified goals with effectiveness, efficiency" in txt and "9241-11" in txt,
                  txt[:80])
        for where, text in (("frontmatter", " ".join(str(fm.get("reproduction_basis")).split())),
                            ("At a glance", " ".join(glance.split()))):
            check(f"{did} {where}: records the attributed ISO/IEC 9241-11 definition and each of its pages",
                  "ISO/IEC 9241-11" in text and "usability" in text.lower()
                  and all(f"page {pg}" in text or f"pages {pg}" in text or f"and {pg}" in text for pg in pgs), text[:80])
            check(f"{did} {where}: records the owner's decision of 2026-12-11, and no longer calls it open",
                  "Owner decision, 2026-12-11" in text and "OPEN FOR THE OWNER" not in text
                  and "pending the owner" not in text, text[:80])
            check(f"{did} {where}: records the licensing statement as READ, and what it grants",
                  "Copyright, Fair Use, and Licensing Statements" in text and "was NOT read" not in text
                  and "royalty-free, worldwide right to reprint works in all formats" in text
                  and "Republished courtesy of the National Institute of Standards and Technology" in text, text[:80])
            check(f"{did} {where}: no claim that it quotes no definition",
                  "quotes no definition" not in text and "no definition or passage" not in text)
    adr = " ".join((ROOT / "docs" / "adr" / "0008-fips-140-and-sp-800-63.md").read_text(encoding="utf-8").split())
    check("ADR-0008 quotes the owner's decision and its date, and no longer holds the question open",
          "I accept your recommendation" in adr and "2026-12-11" in adr and "Open for the owner" not in adr
          and "OPEN FOR THE OWNER" not in adr and "Hold all eight SP 800-63 publications whole" in adr, adr[:200])
    check("ADR-0008 records what NIST's licensing statement says about reproduction, and the requests that read it",
          "royalty-free, worldwide right to reprint works in all formats" in adr
          and "Some works published by NIST may have been written by third parties" in adr
          and "CROSSMARK-POLICY" in adr and "was NOT read" not in adr, "")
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
    check("fips-140-2 basis: decided by the owner on 2026-12-11 (the same ruling), no longer open",
          "Owner decision, 2026-12-11" in " ".join(basis.split()) and "OPEN FOR THE OWNER" not in basis, basis[:80])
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
                    ("800-63C-3", ["nist-sp-800-63c-3"]),
                    # The series prefix may be glued to the number (`SP800-63C`, IRS Pub 1075's own
                    # spelling; `sp800-63-3.html`, the path of NIST's pages.nist.gov site): the
                    # lookbehind that keeps `1800-63` out must not reject the prefix itself.
                    ("NIST SP800-63-3", ["nist-sp-800-63-3"]), ("SP800-63C-4", ["nist-sp-800-63c-4"]),
                    ("https://pages.nist.gov/800-63-3/sp800-63-3.html", ["nist-sp-800-63-3"]),
                    ("NIST800-63-4", ["nist-sp-800-63-4"])):
        got = candidates(c)
        check(f"{c!r} derives {want}", got == want, str(got))
    for c in ("ISP800-63-3", "ISO800-63-4", "1800-63-3", "x800-63-3"):
        got = candidates(c)
        check(f"{c!r} is not an SP 800-63 citation (a letter or digit before the series number)",
              not any(i.startswith("nist-sp-800-63") for i in got), str(got))
    for c in ("FIPS 140", "FIPS 140 Level 1", "NIST SP 800-63", "NIST SP 800-63A", "NIST SP 800-63B", "SP800-63C",
              "FIPS 197", "FIPS 1400", "NIST SP 800-630", "SP 800-63Bsup1"):
        got = candidates(c)
        check(f"{c!r} derives nothing (no edition named, or not these publications)",
              not any(i.startswith(("fips-140", "nist-sp-800-63")) for i in got), str(got))
    check("an SP 800-53 citation naming FIPS 140-3 afterwards still derives the 800-53 control only",
          candidates("NIST SP 800-53 Rev. 5 AC-2 and FIPS 140-3 SC-13") == ["nist-sp-800-53-r5.ac-2"])


# S4 (second review of #42): a citation broken across lines or spaced around its dash is still a
# citation. These are the forms the review lists, each taken from a held document (CJIS SP 6.1 and
# IRS Pub 1075 print them; the PDF text layer breaks lines inside the number).
SPACED_FORMS = (
    ("NIST SP 800-\n63-3", ["nist-sp-800-63-3"]),
    ("NIST SP 800 -63-3", ["nist-sp-800-63-3"]),
    ("NIST SP 800- 63-3", ["nist-sp-800-63-3"]),
    ("NIST SP 800-63 -3", ["nist-sp-800-63-3"]),
    ("NIST SP 800-63-\n3", ["nist-sp-800-63-3"]),
    ("NIST SP 800-\n63B-3", ["nist-sp-800-63b-3"]),
    ("[NIST SP 800\u201363-3]", ["nist-sp-800-63-3"]),
    ("[NIST SP 800\u201363\u20133]", ["nist-sp-800-63-3"]),
    ("NIST SP 800 \u2013 63 \u2013 4", ["nist-sp-800-63-4"]),
    ("800\u201363-4", ["nist-sp-800-63-4"]),
    ("[NIST SP 800\u201363\u20131]", ["nist-sp-800-63-1"]),
    ("NIST SP 800 -63C-4", ["nist-sp-800-63c-4"]),
)
# A spaced or broken form that names NO edition derives nothing, as the unspaced one does.
SPACED_NO_EDITION = ("NIST SP 800-\n63B", "NIST SP 800 -63B", "NIST SP 800- 63", "800 -63A",
                     # N7 (third review of #42): a hyphen with a space on BOTH sides is a sentence dash, not an
                     # edition separator, so a number after it is not a revision ("SP 800-63 - 2 percent").
                     "SP 800-63 - 2 percent", "NIST SP 800-63B - 4 pages", "NIST SP 800-63C  -  3 of 4")
# Other series, and numbers that merely begin like 800-63, are not SP 800-63 however they are spaced.
SPACED_OTHER = ("NIST SP 800-\n53", "NIST SP 800 -53 Rev. 5", "NIST SP 800- 171", "NIST SP 800 - 630",
                "NIST SP 800- 63x", "NIST SP 800-\n163", "NIST SP 1800 -63-3", "NIST SP 800-53 -63")


def test_spaced_and_broken_forms() -> None:
    from corpus_toolkit import config as cfg
    from corpus_toolkit.mcp.framework import CorpusFramework
    from federal_ids import candidates

    fw = CorpusFramework(cfg.load("_meta/corpus.yml"))
    fw.search_corpus = lambda *a, **k: []
    for c, want in SPACED_FORMS:
        got = candidates(c)
        check(f"{c!r}: derives {want}", got == want, str(got))
    for c, want in SPACED_FORMS:
        if want[0] in ("nist-sp-800-63-1",):
            continue
        r = fw.resolve_citation(c)
        ids = [m["id"] for m in r.get("matches", [])]
        check(f"{c!r}: the real resolver answers {want}, not 'no scheme recognized this format'",
              ids == want, f"{ids} {(r.get('note') or '')[:120]}")
    for c in SPACED_NO_EDITION:
        got = candidates(c)
        check(f"{c!r}: names no edition, derives nothing", not any(i.startswith("nist-sp-800-63") for i in got),
              str(got))
        r = fw.resolve_citation(c)
        check(f"{c!r}: names no edition, so the resolver refuses with the no-edition note",
              not r.get("matches") and "no edition" in (r.get("note") or "").lower(), str(r)[:160])
    for c in SPACED_OTHER:
        check(f"{c!r}: is not an SP 800-63 citation", not any(i.startswith("nist-sp-800-63") for i in candidates(c)),
              str(candidates(c)))
        r = fw.resolve_citation(c)
        check(f"{c!r}: the SP 800-63 resolver does not answer it",
              not any(m["id"].startswith("nist-sp-800-63") for m in r.get("matches", [])), str(r)[:160])


def main() -> int:
    test_federal_ids()
    test_spaced_and_broken_forms()
    test_cover_and_title_pages_are_kept()
    test_withdrawn_revision_3()
    test_resolution()
    test_revision_3_in_every_form()
    test_earlier_revisions_were_published_but_are_not_held()
    test_pages_the_basis_quotes_are_held()
    test_no_file_in_the_tree_carries_the_embedded_token()
    test_incorporated_printings()
    test_recommended_citation_and_courtesy_line()
    test_notes_say_exactly_what_is_removed()
    test_figures_and_open_question_are_recorded()
    test_whole_publication_needs_its_manifest_facts()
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

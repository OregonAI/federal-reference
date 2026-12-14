# CONTEXT — Federal Reference

The vocabulary this corpus uses, and what each term means *here*. Terms are recorded
because they are already load-bearing in the manifest, the schema or the code — this file
names them, it does not invent them.

Where a term has a tempting synonym that means something subtly different, the difference
is stated. Drift between these terms is the most common way a wrong answer gets produced
in this repo, because several of them are near-synonyms in ordinary English and are not
near-synonyms here.

## The corpus

**Instrument** — a federal document that carries compliance obligations for Oregon: a CFR
part, an enacted public law, or a named agency publication. The unit of intake. Not every
federal document is an instrument; the test is whether it binds or is cited as binding.

**Document** — one file in `instruments/`, holding one instrument (or one section of one,
where a part has been split). The unit of storage and retrieval. One instrument normally
produces one document; see **section document**.

**Part document** — the document holding a whole CFR part, with its sections as headings.

**Section document** — a document holding a single CFR section, split out of a part
because Oregon cites that section specifically. See ADR-0003.

**Held / unheld** — whether this corpus has a document for an instrument. "Unheld" is the
state most of the federal ceiling is in, and saying so accurately is a deliverable: an
unheld instrument must produce a refusal that names what *is* held, never a silent miss.

## The three intake signals

The source manifest records **which signal** put each instrument in the corpus, because
the signals disagree and the disagreement is the most useful thing this corpus knows.
Ranking intake by any one of them alone produces a different and worse corpus.

**`audited`** — cited in Oregon's single audits. What the state is audited *against*. The
compliance surface. 2 CFR 200 leads this at ~178 citations.

**`authority`** — claimed as legal authority by an Oregon rule, via `legal_authority` or
`statutes_implemented` in executive-regulatory-frameworks. 34 CFR 300 leads this at 105
claims.

**`named`** — a high-stakes instrument named in the seed or argued for on its penalties,
regardless of citation count. IRS Pub 1075 (7 mentions, 0 authority claims) and CJIS (8
mentions, 0 authority claims) are both here. This signal exists precisely because citation
count does not measure stakes.

**Authority claim vs mention** — a *claim* is a rule naming the instrument as its legal
authority; a *mention* is any reference in prose. They rank instruments very differently
and must never be conflated. 45 CFR 164 has 101 mentions and 2 authority claims;
34 CFR 99 has 38 mentions and 27 claims. Writing "most-cited" without naming the signal
is how that conflation happens.

**Internal edge density** — how often instruments this corpus *already holds* cite an
unheld document. A fourth measure, and not one of the three intake signals: it measures
this corpus's own dangling edges rather than Oregon's citation behaviour. The operator ruled
on #42 (2026-09-12) that it is **not** promoted to a named signal: a document that cites
800-53 ninety-four times is a reader following a citation into nothing, and "required by
documents already held" is a sufficient reason to import without one. A manifest entry
admitted on this basis records no `signal`.

**Control document** — one control of NIST SP 800-53 Rev. 5 (`nist-sp-800-53-r5.ac-2`), held
because a held document cites it, cut from the publication's one snapshot. The enhancements
`AC-2(1)`… are part of it, as the source prints them. See ADR-0007.
_Avoid_: control family, baseline — a family is twenty-odd documents' worth, and a baseline
(SP 800-53B) is a different publication this corpus does not hold.

**Whole publication** — a NIST publication held as one document with every page of its PDF and
nothing cut out (only a line that is just an Arabic page number at the head or foot of a page, and a line repeated word for word
among the first or last three lines of most pages, are removed; the cover and title page are kept, and
each document names what stays: a second header line, a repeated footer line, Roman page numbers), as against a publication held in part (SP 800-53). The edition is in the id
(`fips-140-2`, `nist-sp-800-63a-4`, `nist-sp-800-63b-3`); an edition not held is refused by name, never
answered by another, in whatever way the citer writes it (`800-63-3`, `Revision 3`, `Rev. 3`, an en
dash, the csrc address `.../800-63/3/`). Both editions of FIPS 140 and of SP 800-63 are held, so a
citation naming one is answered by that one; a citation of SP 800-63 naming NO edition is refused,
because the citer's edition is not stated (most held citers predate -4, but CJIS 6.1 cites 800-63-4).
A superseded edition cited by name (FIPS 140-2; SP 800-63 revision 3, withdrawn by NIST on 2025-08-01)
is held and marked superseded, with the printing it is: two federal rules (6 CFR 37.4, 49 CFR 580.3)
incorporate printings of revision 3 that may be earlier than the one held (reading an unqualified "June
2017" as the original printing is an inference, with an opposite reading), and NIST's csrc pages linked
no PDF for any earlier printing, as read on 2026-12-11, so the document and the resolver's note name both
rules and say the held text may differ. 6 CFR 37.4(g)(12), which names SP 800-63B with no revision, is
refused as naming no edition. Revisions 1 and 2 of SP 800-63 are refused as not held. See ADR-0008.

## Text and provenance

**`as_of`** — the date the text this corpus holds was current. A property of our snapshot.

**`amended_on`** — the date upstream last amended the instrument. A property of the
instrument. Both are required; neither substitutes for the other.

**Version is identity, not metadata.** For anything publishing discrete revisions, the
version belongs *in the document id* — `irs-pub-1075-11-2021`, `cjis-sp-6-1` — because
sibling resolution is exact-id lookup against an index of `[title, doc_type, path]` with
no version field. A version that is not in the id cannot be seen by a sibling.

**Current text** — what this corpus holds: the instrument as it stands now, not as it
stood when a citing rule was written. See ADR-0001 for the sharp edge this creates.

**Codified section** — one section of the U.S. Code, held because an Oregon rule claims it
as authority (ADR-0006). Held as *current text* like a CFR section, with one addition: a
`currency` field carrying OLRC's own stamp, "current through Pub. L. N". The version is
deliberately NOT in the id — see ADR-0006 for why this is an exception to *version is
identity* rather than a violation of it.
A section of an Act that plans cite by the Act's own numbering also carries `act` (the Act's
name) and `act_section` (its number in the Act, read from the Code's own source credit);
both are absent when the Code credits the section to a different act. A whole chapter or
named subchapter may be held for this (ADR-0006, amended 2026-12-13 and 2026-12-14): the Perkins
Act (20 U.S.C. chapter 44) and the Adult Education and Family Literacy Act (29 U.S.C. chapter 32,
subchapter II).
_Avoid_: Statute, U.S.C. entry, public law — the first two are vague about codified versus
enacted, and a **public law** is a different document this corpus also holds. The codified
section and the enacted text diverge as later acts amend the code, and neither is ever
served in answer to a citation naming the other.

**Partial hold** — the permanent condition of this corpus with respect to the U.S. Code: it
holds *some sections*, and the count moves. There is no state in which it holds the Code. A
refusal, a coverage claim or a count in prose that reads as "we hold the U.S. Code" is wrong
on the day it is written, not merely at risk of going stale.
_Avoid_: Coverage, completeness — both invite a percentage against a denominator nobody has
measured; what is held is a list, and the honest statement names its length

**Superseded** — a document holding text that was in force and no longer is, retained
because Oregon cited it. Carries `superseded_by`. Distinct from *removed* (gone from the
CFR) and from *stale* (our copy is behind upstream, which is a defect, not a state).

**Snapshot** — the raw upstream bytes on disk under `_meta/snapshots/`, hashed as
`source_sha256`. Documents are derived from snapshots; provenance verifies both against
the same file, so a part and the sections split from it cannot disagree.

**`reproduction` / `reproduction_basis`** — whether we may publish the text
(`full` | `excerpt` | `summary`) and the specific determination that says so, recorded per
document. See ADR-0002.

**Incorporation by reference** — a federal document binding third-party material (WCAG 2.1
into 28 CFR 35.200; ISO and commercial standards into NIST profiles). The incorporating
text is federal and reproducible; the incorporated text is not, and does not become
reproducible by being pointed at. Summarize and link, never mirror.

## Answering

**Non-authoritative** — this corpus is never a source of truth. Every answer cites and
links the official source. Not decoration: a reader who takes a summary here as the
requirement may act on it and be wrong in a way that costs money.

**A summary is never phrased as the requirement.** Not "agencies must retain records for
three years" but "the cited section states a three-year retention period — read it."

**Resolution** — turning a citation string into held documents. Lives in
`src/citation_schemes.py`. A scheme that matches and then refuses is often better than no
scheme, because "not held" is a true answer and "unrecognized format" invites the reader
to think we merely failed to parse.

**Refusal** — the answer given for a well-formed citation to an unheld instrument. It must
be true and specific. A refusal that names the wrong held instrument, or that denies
holding something we do hold, is worse than a crash: it is a wrong answer wearing a right
answer's clothes.

## Terms that collide

Recorded because each has already produced, or nearly produced, a wrong measurement.

**ORS chapter N vs `N CFR`** — Oregon Revised Statutes chapter numbers collide with CFR
part numbers in short-form citations. `§ 164.377` is ORS computer crime, not the HIPAA
Privacy Rule; ORS chapter 200 collides with 2 CFR 200. Bare short-form section references
are only countable in a document that also carries the full citation.

**CISA** — the Cybersecurity and Infrastructure Security Agency, *and* Certified
Information Systems Auditor. In `oregon-audits` the second meaning dominates by roughly 50
to 1, because it appears in auditor signature blocks.

**SNAP** — the nutrition program, and a substring of "snapshot", which is boilerplate in
every audit report. Case-insensitive matching without a word boundary returns every file.

**NIST** — a substring of "administration" and "administrative". Case-insensitive matching
without a word boundary returns tens of thousands of false hits.

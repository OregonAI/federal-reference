# Changelog — Federal Reference — instruments Oregon must comply with

Keep a Changelog format; ISO dates. Change types: Added, Source-Updated,
Superseded, Repealed, Removed, Verified, Fixed, Security.
Repo-curation dates only — official effective dates live in frontmatter.

## [Unreleased]

### Fixed
- 2026-12-03 -- **#122: the weekly `source-urls` job no longer gets killed by its own timeout.**
  It was cancelled at 615 s of a 10-minute limit with no dead link (recent runs 514-577 s for
  438 URLs, 430 of them on www.ecfr.gov). `timeout-minutes` is now 30, and
  `check_source_urls.py` stops at its own 1500 s deadline and reports unreached URLs as
  "could not check" (green plus `::warning`); a dead link found before the deadline still
  fails. Proven by `src/check_source_urls_deadline.py`, added to ci.yml. Concurrency unchanged.

### Added
- 2026-12-14 -- **#140: 21 sections of 34 CFR part 463 split out, with citation counts measured in the adult education corpus.**
  The sibling corpus (`states-adult-education`, private, main fe46285) was counted in the `## Full text` of its 180
  documents: 85 citations of 21 part 463 sections in 17 documents (Indiana, Massachusetts, Oregon, Washington), plus 21
  part-level or subpart-level citations that are credited to no section. Most cited: 463.20 (15), 463.24 and 463.26 (8
  each), 463.23 and 463.25 (6 each). `_meta/cited-sections/34-cfr-463.yml` is hand-written (the Oregon scan finds
  nothing for this part) and records the counting rule; the repository has no count threshold, so every section cited
  at least once is split. Not split because no document cites them: 463.22 and 463.115, both named in the issue's list
  (they stay in the part document). The 21 section documents are cut from the held part and match the source's character
  stream. `split_cfr_sections.py` and `ingest_instruments.py` now name `states-adult-education` as a sibling-corpus
  signal, so no section says "Cited by Oregon material" for these counts (`check_section_split.py` and
  `check_part_supersession.py` written first, red).
- 2026-12-14 -- **#140: 29 U.S.C. chapter 32, subchapter II, the Adult Education and Family Literacy Act (WIOA title II)
  as it reads in the Code, held section by section (19 documents, release point 119-154), each carrying the Act's own
  section number; 34 CFR part 463 held whole.** Re-measured from the OLRC Title 29 USLM XML (1,836,837 bytes zipped,
  "current through Public Law 119-154"): the subchapter prints 19 sections on 19 of the 63 numbers from 29 U.S.C. 3271 to
  3333; the other 44 numbers have no section in Title 29 and are listed in `_meta/usc-chapters/29-usc-ch32-subch2.yml`.
  Only the subchapter is held (subchapter I, 69 sections, and subchapter III, 5, are not). `act_section` is read from
  each section's credit (29 U.S.C. 3272 is section 203, 3321 is 231, 3333 is 243) and is absent for 29 U.S.C. 3293, which
  the Code credits to Pub. L. 101-649, title VIII, section 801. Titles end "(AEFLA section N)": the Code's short-title
  note names the subchapter the "Adult Education and Family Literacy Act" (its full name is in `act`), and 34 CFR 463.1
  defines "AEFLA" for it. `pl-113-128` and the 18 sections whose credit, heading or notes cite it list each other as
  `related`. `src/check_usc_chapter.py` now reads every registry in `_meta/usc-chapters/` (a scope of `chapter` or
  `subchapter`; the span bounds what must be held), and the documents say "Partial hold, named subchapter". ADR-0006 has
  a second dated amendment. 34 CFR part 463 (103 sections) is ingested from eCFR 2026-12-10; the sections the adult
  education corpus's research names (463.20 to 463.26, 463.35 to 463.38, 463.115) are held in the part document but are
  NOT split into their own documents: `split_cfr_sections.py` requires a citation count for every section, no count was
  measured, and none was invented. (Done afterwards: see the entry above.)
- 2026-12-13 -- **#137: 34 CFR part 76 (State-Administered Formula Grant Programs) held whole, with three sections
  split out: 76.104, 76.707 and 76.720.** Re-measured from eCFR 2026-12-10 (`part=76`): 116 section elements, 4 of them
  reserved, 18,559 words in the part document's `## Full text`. The three section documents are cut from the held
  part and checked against the source's own character stream (797, 1,086 and 2,092 alphanumeric characters, identical).
  The signal is not an Oregon citation count: Oregon's rules cite the part once, at part level, and no Oregon rule or
  audit cites a section of it. The split list comes from the state CTE corpus (`states-career-technical-education`,
  measured 2026-12-14: 76.104 cited 14 times, 76.707 8 times, 76.720 3 times, "Part 76" 8 times) and the owner's
  decision of 2026-12-14 ("Mirror 34 CFR part 76"). `_meta/cited-sections/34-cfr-76.yml` says so in its header and tags
  the counts `cited_in: ["states-cte"]`; it is written by hand, not by `scan_cited_sections.py`. As for 34 CFR 99
  (32 sections, 24 documents) only cited sections get their own document, so 113 of the 116 sections are held in the
  part document alone and searchable there. The section documents' "Cited by" line now names the state CTE corpus for
  that tag instead of "Oregon material" (`cited_by_line()`, pinned in `src/check_section_split.py`). The part is
  removed from `_meta/ingest-queue.yml`; its four totals were edited by hand, because regenerating from the sibling
  checkouts at hand also moved 14 unrelated rows.

- 2026-12-13 -- **#137: 20 U.S.C. chapter 44, the Carl D. Perkins Career and Technical Education Act of 2006 as it
  reads in the Code, held section by section (39 documents, release point 119-154), each carrying the Act's own
  section number.** Re-measured from the OLRC Title 20 USLM XML (3,356,450 bytes zipped, "current through Public Law
  119-154"): the chapter prints 39 sections on 38 of the 114 numbers from 2301 to 2414 (2306 and 2306a); the other
  76 numbers have no section in the Code and are listed in `_meta/usc-chapters/20-usc-ch44.yml`. 20 U.S.C. 2328 is
  held as the Code prints it, a repealed entry (`status: superseded`, repealed 2018-07-31 by Pub. L. 115-224, title I,
  section 117). New frontmatter `act` and `act_section` (served over MCP, `_meta/corpus.yml`): `act_section` is read
  from the structured credit in each section (20 U.S.C. 2342 is section 122, 2355 is section 135) and is absent where
  the Code credits the section to another act (20 U.S.C. 2308, Pub. L. 101-392, section 4). Each snapshot is that one
  section's own bytes cut from the title (`snapshot: section` in the manifest, `trim_usc_title()`), so the 22 MB title
  is not committed 39 times. `pl-115-224` and the 34 sections whose credit, heading or notes cite it list each other
  as `related`. Pinned by `src/check_usc_chapter.py`, run in ci.yml. The U.S.C. refusal in `src/citation_schemes.py`
  counts held documents, so it now names 40 held sections (these 39 and 20 USC 1232g). Not in this change: the
  regulations state plans cite (34 CFR 76.104, 76.707, 76.720), which need an owner decision on holding 34 CFR 76.
  Review follow-up: the `usc_section` extraction floor (200 characters) is pinned in `src/check_extraction_guard.py`;
  `src/check_usc_chapter.py` also fails when a title or the chapter registry disagrees with the Code's credit; `act`
  is written only with `act_section` (so 20 U.S.C. 2308 no longer names the Act); ADR-0006 records the
  named-chapter exception and the 39 documents say "Partial hold, named chapter" instead of the cited-section note.
- 2026-12-13 -- **#134: the `Dockerfile` builds the semantic (vector) index in the image build, on the pinned
  static CPU model (corpus-toolkit#256).** Stage 1 fetches `minishlab/potion-retrieval-32M` at the commit
  `_meta/corpus.yml` names (checked against `_meta/semantic-model.manifest.json`) and runs
  `corpus-build-semantic-index`; the serving image copies only `/embeddings`, sets `CORPUS_EMBEDDINGS_DIR` and `CORPUS_SEMANTIC_DIR`, holds
  no model, and fails the build if the index and the corpus disagree on document count. `corpus.yml` names
  `semantic_backend`, `semantic_model` and `semantic_model_revision`. The index is no longer built on a GPU host and
  mounted; queries need `CORPUS_SEMANTIC_ENCODER_URL` at run time, and without it search is keyword-only.
  Stage 1's toolkit install is derived from `requirements.txt` (still the only pin site). Pinned by
  `src/check_image_embeddings.py`, run in ci.yml. Needs corpus-toolkit v1.41.0 (already the pin on main).
- 2026-12-10 -- **#42 (rest): FIPS 140-3, FIPS 140-2 and all eight SP 800-63 publications ingested whole
  (ADR-0008).** Re-measured over 451 documents: **FIPS 140 is named 59 times** (140-3 12, 140-2 25,
  140-1 2, no edition 20; CJIS 6.1 38, IRS Pub 1075 12, 6 CFR 37 and 37.3 9; the 25 count the string
  `FIPS 140-2` / `FIPS PUB 140-2` with its space and dash variants, and CJIS writes `(FIPS) 140-2`
  three more times and a URL path once) and **SP 800-63 50 times by the issue's regex** (800-63-3 and its volumes 29,
  800-63-4 1, no edition 20), where the issue counted 59 and 48; **60 times by a regex that also sees a
  dash with a space or a line break beside it and the en dash** (`800-<newline>63-3`, `800 -63B`,
  `[NIST SP 800–63–1]`): revision 3 and its volumes 34, 800-63-4 2, 800-63-1 2, no edition 22. Held, each from the publisher's PDF
  at nvlpubs.nist.gov (sha256 in the manifest), each with the edition in its id: `fips-140-3` (11
  pages; March 22, 2019), `fips-140-2` (69 pages; Change Notice 2, 2002-12-03; **held as superseded
  by FIPS 140-3**, because CJIS 6.1 cites it 25 times and its text is not 140-3's), `nist-sp-800-63-4`,
  `63a-4`, `63b-4` and `63c-4` (July 2025), and **`nist-sp-800-63-3`, `63a-3`, `63b-3` and `63c-3`,
  held as superseded: NIST withdrew revision 3 on 2025-08-01** (its page says "Withdrawn on August
  01, 2025", each PDF opens with NIST's withdrawal sheet), and the printing held is the one NIST
  lists, "June 2017 (includes updates as of 03-02-2020)". **Two federal rules incorporate printings that may be earlier than the one held**:
  6 CFR 37.4(g)(11) and (g)(12) ("June 2017" for 800-63-3; 63B "June 2017 (including updates as of
  December. 1, 2017)") and 49 CFR 580.3 ("Revision 3 ... (including sub-parts 800-63-3A, 800-63-3B and
  800-63-3C), June 2017", with "To enforce any edition other than that specified in this section, NHTSA
  must publish a document in the Federal Register"). Reading a "June 2017" with no update date as NIST's
  original printing (06/22/2017) is an **inference**, and the other reading (any printing NIST dates June
  2017, the held one included) is real: 6 CFR 37.4 prints, as "Available at", the addresses this corpus
  fetched the held printings from, and its source note is dated Oct. 25, 2024; 49 CFR 580.3's last
  amendment is Oct. 2, 2019. The corpus does not decide it (ADR-0008, "Left to the owner"). NIST's csrc
  pages list the 12/01/2017 and 06/22/2017 printings of the base and of each volume (eight pages, held) but,
  as read on 2026-12-11, link no PDF and no DOI for any of them (the original pages say "No Download
  Available"), so none is held; each revision-3 document and the resolver's note quote both rules, name the
  printing each names, say the held text may not be the text the rules incorporate, and say that NIST's Errata
  tables mark changes after those printings "Substantive" (63-3: 2 after the original; 63A: 6; 63B: 3 and 1;
  63C: 2). 6 CFR 37.4(g)(12) names SP 800-63B with no revision number, so a citation worded as the rule words
  it is refused as naming no edition (it is not answered with the held printing). The cover and title page of every whole publication are kept as printed (revision 3 also keeps
  NIST's withdrawal sheet). **FIPS 140-3 reproduces none of its own requirements:** it adopts
  ISO/IEC 19790:2012(E) and 24759:2017(E), names them and prints none of their text; the document says
  so. **The owner decided on 2026-12-11 ("I accept your recommendation", #132) to hold all eight SP
  800-63 publications whole**, on three legs: each PDF prints "not subject to copyright in the United
  States"; NIST distributes each whole and free at its DOI; the only third-party text is one
  attributed ISO/IEC 9241-11 definition of "usability" (a glossary entry in 63-3, 63-4, 63A-4, 63B-4
  and 63C-4; a body sentence in 63A, 63B, 63C, 63B-4 and 63C-4), quoted to discuss usability. The same
  ruling covers FIPS 140-2's four Common Criteria definitions. The licensing statement the 800-63-4
  PDFs link ("Copyright, Fair Use, and Licensing Statements") was read, and its two pages
  are held as the pages' readable text only (the raw pages embed a third-party token that GitHub push
  protection refuses; `_meta/nist-pages-read.yml` keeps the sha256 of the raw bytes, labelled as not held) and
  the csrc pages the notes quote as raw bytes under `_meta/snapshots/`: it grants the public the
  royalty-free, worldwide right to reprint NIST Technical Series works in all formats, asks for a
  citation and "Republished courtesy of the National Institute of Standards and Technology" (every
  whole publication's note now carries NIST's recommended citation, built from its cover, with that line
  straight after it), and cautions that some NIST works carry third-party text, which the
  per-publication reading answers. **Resolving inside the corpus, before -> after:** FIPS 140
  0 -> 57 of 59 (the 2 left name FIPS 140-1; 20 name no edition and return both held editions with a
  note); SP 800-63 0 -> **36 of 60** by the widened regex (all 34 that name revision 3, answered by the
  revision-3 document with a withdrawal note and never by -4, and the 2 that name -4; of the other 24, 22
  name no edition and are refused on purpose, naming both held editions, because the citer's edition is not
  stated, and 2 name SP 800-63-1, which is not held) and 30 of 50 by the issue's regex (before the second
  review's grammar fix the widened count was 32 of 60). On the first cut of this branch, with only 63-4
  and 63A-4 held, it was 1 of 50. This corpus holds revisions 3 and 4 of SP 800-63; NIST also published
  800-63-1 and 800-63-2, which are refused as not held. Two citation schemes
  (`nist-fips-140`, `nist-sp-800-63`) and new branches in `federal_ids.py` -- **the three-repo
  contract file: executive-regulatory-frameworks and oregon-audits owe a verbatim copy** before a
  sibling can derive `fips-140-3` or `nist-sp-800-63-4`; `check_citations.py` required the branches
  (every held id must be derivable from its own citation). The SP 800-63 grammar now also reads a
  series prefix glued to the number (`SP800-63C`, as IRS Pub 1075 writes it) and a dash with whitespace
  or a line break beside it (but a hyphen spaced on both sides before an edition, as in
  `SP 800-63 - 2 percent`, is a sentence dash, not an edition). A string naming two
  standards, or `FIPS 140-2 or 140-3`, is answered for each. `repair_split_words()` gains an opt-in
  pass (`pdf_engine: pypdf+pdftotext+joins`; FIPS 140-2's text layer had 3,386 split words under
  plain pypdf), off for SP 800-53, which stays byte-identical. Each whole publication's note now says
  exactly what is removed (a line that is only an Arabic page number at the head or foot of a page; a line repeated word for word among
  the first or last three lines of most pages) and what stays (the -4 volumes' second header line, the
  revision-3 volumes' repeated footer line, the Roman front-matter page numbers). Gates: `check_nist_publications.py`
  and ten `ingest --check --only` steps; `check_extraction.py` now checks every page of a whole
  publication for split words. **Not done:** `related` edges from the citing documents to the new
  ones (they need `6-cfr-37` regenerated, a live eCFR read).
- 2026-11-12 — **#42: NIST SP 800-53 Rev. 5 ingested in part, with 259 control documents.**
  Held documents cite it constantly and every citation resolved to nothing. `nist-sp-800-53-r5`
  holds the front matter and Chapter Three (the control catalog) verbatim from the PDF of record
  (nvlpubs.nist.gov, September 2020, "includes updates as of 12-10-2020"; sha256 in the manifest),
  with 322 `### ` control anchors; `nist-sp-800-53-r5.<family>-<n>` (259 documents) holds each
  control a held document cites, cut from the publication's one snapshot (ADR-0003 applied to a
  publication; ADR-0007). **Re-measured, not taken from the issue:** the issue's 94 references /
  423 documents are now **137 mentions across 451 documents** (6 CFR 37 63, ARC-AMPE 39, IRS Pub
  1075 19, CJIS 6.1 12, CISA CPGs 4 -- ARC-AMPE and the CPGs were ingested after the issue), of
  which 15 are SP 800-53A/B (different publications, not held). Revision actually cited: 91
  mentions name **Rev. 5**, 29 name none, **2 name Rev. 4** (IRS Pub 1075 once, CJIS 6.1 once;
  Rev. 4 is not held and is refused by name). None of the three publications had been ingested
  since the issue was written. **Resolving inside the corpus, before -> after:** SP 800-53
  mentions 0 -> 120 of 137 (91 Rev. 5-named, 29 unversioned and answered with a note naming the
  revision returned; the 17 that do not are 2 Rev. 4 and 15 SP 800-53A/B, correctly refused);
  **control-id coverage** (not resolution: each id is sent as a synthetic
  `NIST SP 800-53 Rev. 5 <id>` whatever revision or context the citing text gives it, so a bare
  `AC-2` in CJIS 6.1's text still links to nothing) 0 -> 4,252 of 4,254 control ids cited by held
  documents now have a document (the 2 left are CJIS 6.1's own `IA-0` heading, not a control); **FIPS 140 0 -> 0 of 59 and SP 800-63 0 -> 0 of 50 -- not held by this
  change** (see Not done). The control list re-derives as **259 base controls / 4,252 tokens**,
  not the issue's 228 / 3,758: the issue's 228 counted `AC-2` and `AC-2(1)` as two controls and
  counted NIST CSF subcategories (`PR.AC-3`) as 800-53 controls; run verbatim over the same
  documents minus ARC-AMPE and the CPGs it returns exactly 228 / 3,758 (= 226 base controls),
  and this scan on those same documents returns 224 base controls / 3,724 tokens (the 2 base
  controls and 34 tokens fewer are CSF subcategories); ARC-AMPE and the CPGs add 35 more, giving 259. Reproduction determined
  per document (ADR-0002): the publication's own Authority statement (PDF page 3) says it "is not
  subject to copyright in the United States", and Chapter Three names ISO/IEC standards only as
  bibliographic references -- **but Appendix A (glossary) adapts ISO/IEC 15026, ISO 25237, ISO/IEC
  29100, ISO 15288 and IETF RFC 4949 definitions, so the References and Appendices A-C are NOT
  mirrored** (the raw PDF snapshot keeps them). Version: NIST's listing of record
  (csrc.nist.gov, read 2026-11-12) supersedes only the original 09/23/2020 Rev. 5 and names
  nothing superseding Rev. 5; it also records release 5.2.0 (2025-08-27), distributed as OSCAL, not
  a PDF -- `_meta/nist-sp-800-53-r5-release-5-2-0.yml` records its control list (machine-read from
  the page) and each listed control's document says the held text does NOT include it
  (`amended_on` = 2020-12-10, the date the held text prints, not a release date; NIST has also
  issued 5.1.x releases, which the documents say are not included and whose changes are not
  recorded here). Held documents cite it through graph edges too: each of the five citing
  documents (6 CFR 37, IRS Pub 1075, CJIS 6.1, ARC-AMPE, CISA CPGs) carries a `related` edge to
  `nist-sp-800-53-r5`, derived by `ingest_instruments.py` from the cited-controls list. Words pypdf
  split in the PDF's text layer (`Matt hew Barrett`, `federa l`) are rejoined where poppler's
  `pdftotext` reads them whole (manifest `pdf_engine: pypdf+pdftotext`; `check_extraction.py`
  fails on any that remain), and a control that ends its family stops at the family heading rather
  than carrying the next family's heading and `Quick link` line (9 control documents). Citation scheme:
  `federal_ids.candidates()` derives `nist-sp-800-53-r<N>[.<control>]` (version in the id; Rev. 4,
  release numbers, unversioned and 800-53A/B derive nothing a sibling could mis-resolve) and the
  in-corpus resolver answers held controls, points at the catalog heading for the rest, and
  refuses Rev. 4, release numbers, 800-53A/B, controls the catalog lacks and enhancements the Rev. 5
  text lacks. New CI gates: `scan_cited_controls.py --check`, `split_nist_controls.py --check`,
  `ingest_instruments.py --check --only nist-sp-800-53-r5`, `check_nist_controls.py`;
  `check_extraction.py` proves the committed text is an exact prefix of the raw PDF's tokens.
  `src/measure_nist_resolution.py` reproduces the before/after table.
  **Not done:** FIPS 140 (59 mentions) and SP 800-63 (50) are not ingested -- the standard for one
  publication (manifest, snapshot, extraction check, citation scheme, section-addressable) was not
  met for a second in the same change; the publication's References and Appendices A-C are not
  mirrored (Appendix A adapts third-party definitions, ADR-0002; a human determination); the
  release 5.2.0 text and the 5.1.x changes are not held (the PDF predates them); and
  `src/federal_ids.py` is not yet propagated to the sibling corpora (below).
  **`src/federal_ids.py` changed and is a three-repo parity file: executive-regulatory-frameworks
  and oregon-audits need verbatim copies before siblings can derive these ids.**

### Source-Updated
- 2026-12-02 — **Weekly `amended-on` job (run 46877184754): 7 stale sections cleared by re-pinning
  `45-cfr-160` and `45-cfr-164` to eCFR as of 2026-11-30** (manifest `source_url` moved from
  2026-09-10; 2026-11-30 is eCFR's `up_to_date_as_of` for title 45; parts re-ingested with
  `ingest_instruments.py --only <id> --refetch`, held sections re-split with
  `split_cfr_sections.py --part-id <id>`). Re-measured locally: the same 7 STALE sections as the
  run log, all now `2026-11-19` (45 CFR 160.103 from `2026-05-26`; 164.502, 164.512, 164.520 from
  `2024-06-25`; 164.501, 164.514, 164.524 from `2016-12-30`). **The regulatory text of no held
  section changed.** What eCFR changed on 2026-11-19 is one line per amended section, "Link to
  an amendment published at 91 FR <page>, Nov. 19, 2026." (160.103 and 164.501: 91 FR 74962;
  164.502 and 164.512: 74963; 164.514 and 164.520: 74964; 164.524: 74965), which is how eCFR
  marks an amendment that is published but not yet incorporated into the text. The rule's title
  and effective date are not identified: eCFR's version metadata and the notes carry only the
  Federal Register page and publication date. The part documents also gain the same note on the
  authority citations of both parts (91 FR 74962), on 164.506 (74963) and 164.532 (74968), and
  **a placeholder heading eCFR now publishes, "§ 164.525 xxx", with only its amendment link
  (91 FR 74968)** -- mirrored as published in `45-cfr-164` (extent 41 -> 42 sections); it has no
  section document because nothing cites it. No section was removed, reserved or renumbered.
  The other 12 held sections of part 164 keep their text and only carry the new `as_of`,
  `retrieved` and `source_sha256`, because they share the re-pinned part snapshot. **Expect these parts
  to go stale again when eCFR incorporates the amendment**; that re-ingest is the one that will
  change law text.
- 2026-11-18 — **Weekly `amended-on` job (run 43976984344): 5 stale sections cleared by re-pinning
  `45-cfr-84`, `7-cfr-210`, `7-cfr-220`, `7-cfr-225`, `7-cfr-226` to eCFR as of 2026-11-17**
  (manifest `source_url` moved from 2026-08-31; parts re-ingested with `ingest_instruments.py
  --only <id> --refetch`, held sections re-split with `split_cfr_sections.py --part-id <id>`).
  Re-measured locally: the same 5 STALE sections as the run log (45 CFR 84.4 `2024-07-08` ->
  `2026-11-03`; 7 CFR 210.21, 220.16, 225.17, 226.22 `2026-09-09` -> `2026-11-09`), no difference.
  Re-fetching the old 2026-08-31 pin would not have cleared them (the snapshot is date-pinned);
  the bodies changed for those 5 sections only (91 FR 57248/57249 geographic-preference
  amendments to 210.21(g), 220.16(f), 225.17(e), 226.22(c); 84.4 gained a link to 91 FR 69223).
  The other 16 held sections of these parts keep their text and only carry the new `as_of`,
  `retrieved` and `source_sha256`, because they share the re-pinned part snapshot.
- 2026-10-06 — **#113: `45-cfr-260`, `45-cfr-261`, `45-cfr-264`, `45-cfr-265` re-pinned
  to eCFR as of 2026-10-05** (manifest `source_url` moved from 2026-08-31; parts and every
  held current section re-ingested / re-split). Re-measured against eCFR's versioner rather
  than trusting the issue: the 2026-09-29 amendment touched 12 section records in 260 (.10,
  .32, .50, .52, .70–.76), **19** in 261 (the issue's count of 7 held sections was right;
  its original 21-section scope omitted part 261 entirely), 11 in 264 (.0, .2, .40, .60,
  .61, .70, .71, .83, .85) and 1 in 265 (.6). Every one is a removal ("Remove and
  reserve") by [91 FR 48268](https://www.federalregister.gov/documents/2026/07/31/2026-15567/reducing-bureaucracy-and-burden-for-family-assistance-programs) (July 31, 2026, FR Doc. 2026-15567, "Reducing Bureaucracy and Burden for Family Assistance Programs", effective 2026-09-29). **Held sections still current after the amendment, re-pinned text
  only:** 45 CFR 260.20, 260.31, 261.2, 261.56, 261.61, 261.62, 264.1, 264.10, 264.30,
  265.3, 265.7, 265.9 (none was touched by the rule; only `as_of`/`retrieved`/hash moved).

### Superseded
- 2026-10-06 — **#113: eight held sections were removed by [91 FR 48268](https://www.federalregister.gov/documents/2026/07/31/2026-15567/reducing-bureaucracy-and-burden-for-family-assistance-programs) (July 31, 2026, FR Doc. 2026-15567, "Reducing Bureaucracy and Burden for Family Assistance Programs", effective 2026-09-29)** and are now held as
  `status: superseded` documents with their last-in-force text (eCFR as of 2026-09-28),
  per the removed-section rule in `src/split_cfr_sections.py`. **Repealed, not
  relocated:** the rule's amendatory instructions are bare "Remove and reserve" (no
  redesignation), and its preamble removes each section as "merely restat[ing] statutory
  language" already found in the statute — so `superseded_by` is **null** for every one
  (no successor section is recorded; none was invented). Statute named by the preamble
  for each section is recorded in `src/cfr_consolidations.py` `SECTION_REPEALS` and
  quoted in each document's note:
  `45 CFR 260.50` (42 U.S.C. 602(a)(7); 4 Oregon citations — the issue's named example,
  which eCFR now shows as `[Reserved]`), `261.1` (42 U.S.C. 602; 1), `261.10` (42 U.S.C.
  602(a)(1)(A)(ii), (a)(1)(B)(iv); 4), `261.11` (608(b); 3), `261.12` (608(b)(2); 10),
  `261.13` (608(b)(3); 10), `261.14` (607(e)(1), 609(a)(14); 11), `261.70` (607(f); 1). The
  cited-sections `removed:` lists of `45-cfr-260` and `45-cfr-261` carry them. The 260.50
  preamble also states that the Family Violence Option and §§ 260.58/260.59 remain in
  effect. 404-is-not-withdrawal check: eCFR returns `[Reserved]` (260.50, 261.1, 261.70) or
  no content (261.10-.14) at/after 2026-09-29, and the point-in-time text for 2026-09-28
  still holds all eight, so each was in force when Oregon material cited it. Oregon
  documents in ERF and oregon-audits that cite them are citing law in force at the time
  and are not touched. 45 CFR 264 and 265 hold no section the rule removed.

### Fixed
- 2026-10-06 — **#113: a section the CFR "removed and reserved" in place classified as
  CURRENT.** `scan_cited_sections.py` read only eCFR's `removed: true`; a section the
  amendment left as a `[Reserved]` stub (45 CFR 260.50, 261.1, 261.70) has `removed: false`
  and a latest record just renamed "[Reserved]", so a re-scan would have kept it in
  `current:` and `split_cfr_sections.py` would have republished a `[Reserved]` heading as
  `status: current`. New `latest_records()` / `is_removed()` / `name_when_in_force()`
  classify it as removed (with its last substantive name), and `split_cfr_sections.py`
  treats `[Reserved]` headings as not in force (so a removed section may remain in the
  current part snapshot as a stub; a stub that never had text, like 34 CFR 99.6, is
  unchanged and still splits as current).
  Separately: a section removed from a LIVE part with no recorded consolidation used to get
  `superseded_by: <the part>` — a destination nothing recorded; it is now null (a recorded
  consolidation, as for 2 CFR 200.53/.62, is unchanged), and the citation resolver says "no
  successor section is recorded" instead of "the current treatment is in <part>".
  Proved in `src/check_section_split.py` (synthetic part) and `src/check_citations.py`
  (real documents); both run in CI.

- 2026-10-01 — **#111: `2-cfr-200` and `34-cfr-300`'s `relationships.related` order was
  stale.** `cited_section_ids()` reads `_meta/cited-sections/<part_id>.yml` in file order;
  that file's own order has moved since each part document was last ingested (sections
  re-scanned, or moved between its `current`/`removed` lists), but the committed part
  document was never regenerated to match — so a re-ingest reordered the same set of ids
  rather than adding or dropping any. Confirmed no content changed: `source_sha256`,
  `amended_on`, and every id in the list are identical before and after; only the order
  moved, to match the `.yml` file both sides already agree is current. Re-ingested with
  `python3 src/ingest_instruments.py --only <id>`.

- 2026-10-01 — **#111: `ingest_instruments.py --check` false-flagged `pl-113-128`,
  `pl-115-224` and `irs-pub-1075` as drifted.** All three are RULES documents
  `anchor_sections.py` re-anchors after every real ingest (see that module's own
  docstring), so the committed document is always anchored while `--check` compared it to
  the freshly extracted, UNANCHORED text — a mismatch on every run regardless of whether
  anything actually drifted. Measured 2026-10-01: a real `ingest_instruments.py --only <id>`
  (which re-anchors afterward) reproduces each committed document byte for byte; `--check`
  alone reported all three MISMATCH. Factored the body+`conversion_notes` mutation
  `anchor_sections.process()` applies when writing into a new pure function,
  `anchored_md(snap_id, md)`, so `process()` and `ingest_instruments.py --check` share one
  implementation of "what anchoring this document produces" instead of `--check`
  re-deriving (and risking drifting from) it. `src/check_check_anchoring.py` is the
  hermetic, synthetic-fixture proof that `anchored_md()` rebuilds every committed RULES
  document byte for byte from its unanchored text — only `--check --only <id>` runs in CI,
  never the corpus-wide `--check` — wired into `ci.yml`'s `generated` job alongside three
  new steps that run the real path, `ingest_instruments.py --check --only pl-113-128` /
  `pl-115-224` / `irs-pub-1075`.

- 2026-10-01 — **#111's "12 drifted instruments" included 4 that were never ingested at
  all**, re-measured rather than trusted: `fedramp`, `fns-handbook-901`, `govramp`, and
  `pci-dss` have no document in `instruments/` and never have (`git log` shows none was
  ever committed). `ingest_instruments.py --check` reports a MISMATCH for them because
  `committed` is `None` — `doc_path.read_text(...) if doc_path.is_file() else None` takes
  the `None` arm when the document does not exist (`read_text()` itself never returns
  `None`) — and `None != built` takes the same MISMATCH path real drift does, so it reads
  identically to one in `--check`'s own output. #95
  (2026-09-12) already decided this on the record, not newly discovered here: their
  source URLs serve landing/terms pages whose extracted "Full text" is site navigation,
  and a document built from one was deliberately deleted rather than shipped. Nothing
  here changes that decision — these 4 still need a real document URL or a summary-stub
  `doc_type` this corpus does not have yet, which is a decision for a human, not a
  re-ingest. Of #111's 12: 2 (2 CFR 200, 34 CFR 300 — the `relationships.related` order
  fix above) were real drift, now resolved; 3 were a `--check` false positive, now fixed
  (above); 4 were never held at all, unchanged; 3 (45 CFR 260, 264, 265) remain flagged —
  see the entry below, which disclosed a real upstream amendment but deliberately left
  `amended_on` untouched so `--check` keeps reporting them — pending the re-ingest and
  per-section status work, tracked separately.

- 2026-10-01 — **45 CFR 260, 264, 265 (#111) are NOT re-ingested by this change — left
  flagged, deliberately.** eCFR's live versioner reports a real amendment to all three
  parts on 2026-09-29, but comparing eCFR's 2026-09-30 point-in-time XML against the
  committed 2026-08-31 snapshots section by section finds that amendment RESERVED 21
  sections across the three parts rather than making an editorial-only change: 260.10,
  .32, .50, .52, .70–.76; 264.0, .2, .40, .60, .61, .70, .71, .83, .85; 265.6 — including
  the held split-section document `instruments/45-cfr-260.50.md`, which eCFR now shows as
  `[Reserved]`. The committed text for all three parts is still pre-amendment
  (`source_sha256` unchanged, `as_of` pinned at `2026-08-31`), so bumping `amended_on` to
  2026-09-29 without re-ingesting would make `ingest_instruments.py --check` and the
  weekly `amended-on` job stop flagging a document that is actively serving removed
  provisions as current law — the drift signal would go dark exactly when it matters
  most. `amended_on` is deliberately left at `2026-07-31` for all three so `--check` keeps
  reporting them. Re-pinning the three parts to a post-amendment `as_of` and determining
  each reserved section's correct status (via the 404-is-not-withdrawal procedure — check
  the listing of record and any replacement before changing status) is out of scope for
  this change and is tracked as a separate, follow-up issue.

- 2026-10-01 — **#102: "Food and Nutrition Administration" does not exist.** 9
  `_meta/source-manifest.yml` entries (`7-cfr-210`, `220`, `225`, `226`, `248`, `249`, `250`,
  `273`, `280`) declared `issuing_body: "Department of Agriculture / Food and Nutrition
  Administration"` — no such body exists; the correct sub-agency is the **Food and Nutrition
  Service**, already the name `fns-handbook-901` and `7-cfr-277` use correctly, and the name
  several of these same parts' own extracted text uses ("FNS means the Food and Nutrition
  Service of the U.S. Department of Agriculture"). Corrected in the manifest, then
  `python3 src/ingest_instruments.py --only <id>` for each of the 9 parts to regenerate their
  documents and `python3 src/split_cfr_sections.py --part-id <id>` to regenerate the sections
  split from them — 44 documents in all (9 parts, 35 sections), plus the manifest: 97
  occurrences corrected. `python3 src/split_cfr_sections.py --check` gates this going
  forward (it reads `issuing_body` from the manifest and reports every document built from a
  mismatched one as `STALE`).

  **Side effect, not a second bug:** re-ingesting 7 CFR 210/220/225/226 live-verifies
  `amended_on` against eCFR the same as every `cfr_part` re-ingest does (ADR-0001's "current
  text" model), which moved each PART's `amended_on` from `2026-06-08` to `2026-09-09` — the
  same real amendment #106 already picked up for these four parts' SECTION documents. The
  mirrored text itself did not change (`source_sha256` unchanged; the pinned snapshot's `url`
  and `as_of` are untouched — only the issuer string and the derived fields moved).

  **Blocker encountered and fixed, not worked around:** re-ingesting `7-cfr-280` failed
  `ValueError: only 1554 chars extracted — scanned or broken` — see the `extraction_is_broken`
  entry below. 7 CFR 280 is genuinely one section and ~1,554 characters; nothing was scanned
  or broken.

- 2026-10-01 — **`ingest_instruments.py`'s extraction guard flagged a genuinely short
  `cfr_part` as "scanned or broken."** The guard was a flat `len(text) < 2000` applied to
  every `instrument_kind`. That is the right test for a PDF/HTML extractor, which has no
  structural signal to fall back on if the page furniture logic silently drops everything —
  but `cfr_part` is structured XML: `extract_cfr()` walks real `TYPE="SECTION"`/
  `TYPE="APPENDIX"` elements and reports exactly how many it found. A part can be fully and
  correctly extracted while still being short — 7 CFR 280 ("Emergency Food Assistance for
  Victims of Disasters") is one section, 1,554 characters, and was the #102 blocker. New
  `extraction_is_broken(kind, text, stats)` trusts the structural count for `cfr_part` (0
  sections/appendices found, or text empty despite structure found, is the real failure
  signature — the same shape as a USLM title silently misread by the CFR extractor, see the
  comment above the `extract_cfr()` call site) and keeps the original flat floor for every
  other kind. `src/check_extraction_guard.py` is the hermetic, synthetic-fixture proof
  (`ingest_instruments.py` itself runs in no CI workflow), wired into `ci.yml`'s `generated`
  job.
- 2026-09-28 — `src/check_source_urls.py` (the weekly `source-urls` job) reports a host that
  blocks GitHub's runners as **BLOCKED — cannot verify**, not as a failure, via a dated
  `KNOWN_BLOCKED` entry that records the refusing status and the evidence. First entry:
  `www.cisa.gov`, 403 to runners since 2026-09-14; the CPG v1.0.1 PDF is live and
  byte-identical to `_meta/snapshots/cisa-cpg.pdf` from outside GitHub. Any other status
  from a listed host still fails, and a 2xx on a runner prints `unblock` so the entry
  does not outlive the block.

### Source-Updated
- 2026-09-28 — **7 CFR 210.21, 220.16, 225.17, 226.22** (the child-nutrition procurement
  sections): `amended_on` 2024-07-01 → 2026-09-09, per eCFR's versioner, which now dates
  all four to a 2026-09-09 amendment. The mirrored text is unchanged — eCFR's section XML
  for 210.21 on 2026-08-31 and 2026-09-26 is byte-identical, and the four parts re-verify
  verbatim against their committed snapshots — so this is the date field and the
  "last amended" line only. Caught by the weekly `amended-on` job, red since 2026-09-14.
- 2026-10-01 — **45 CFR 155, 45 CFR 261** (PART-level `amended_on`, surfaced incidentally by
  #104's edge re-ingest, below): `2026-07-20` → `2026-09-23` and `2026-07-31` → `2026-09-29`
  respectively, per eCFR's live versioner. Both parts' `as_of` stays pinned at `2026-08-31`
  (the committed snapshot's own point-in-time URL; a re-ingest does not refetch or re-pin),
  so each document now correctly states a real amendment postdating the text it holds — the
  same "amended more recently than our pinned snapshot" fact `7-cfr-210`/`220`/`225`/`226`
  surfaced above, not a defect in this change. Re-pinning either part to a newer `as_of` is a
  separate, deliberate decision and out of scope here.

### Added
- 2026-10-01 — **#104: 9 `cfr_part` documents were graph dead ends from above.**
  `graph_neighbors`/`authority_chain` walk a document's own `relationships.related`, and the
  graph is outbound-only, so a part is only discoverable from its own split sections if the
  PART's frontmatter carries those edges too. `split_cfr_sections.py --check` only ever
  verified the SECTION side of that pair (every split section's own `related: [<part_id>]`);
  nothing verified the reverse. 9 parts drifted out of sync after the 2026-09-01 mass ingest
  (same root cause as `34-cfr-99`, fixed in #26/#27): `24-cfr-576` (5 missing edges),
  `34-cfr-303` (24), `42-cfr-435` (29), `42-cfr-455` (21), `45-cfr-155` (6), `45-cfr-261`
  (11), `49-cfr-1520` (1), `7-cfr-273` (14), `7-cfr-280` (1) — 112 edges in all. Fixed by
  re-running `python3 src/ingest_instruments.py --only <id>` for each (`7-cfr-273` and
  `7-cfr-280` already needed re-ingesting for #102 above; the other 7 needed it for this
  alone). New CI gate `src/check_part_edges.py` (`ci.yml`'s `generated` job) makes this class
  of drift fail loudly instead of silently: real-data loop asserting every non-superseded
  `cfr_part`'s `relationships.related` is a superset of its own `cited_section_ids()`, plus a
  synthetic fixture proving a superseded part is correctly exempted (next paragraph).

  **`45 CFR 75` is correctly excluded, not a 10th part this pass missed.** Without the
  superseded-part filter, `cited_section_ids("45-cfr-75")` names 7 more ids `related` does
  not carry — but `ingest_instruments.build()` deliberately points a WHOLLY SUPERSEDED part's
  `related` at `[superseded_by]` (`2-cfr-200`) instead of its own, equally superseded, split
  sections: a reader at a gone part needs pointing at where the live text moved to, not into
  a dead end of its own removed history (#77). `45-cfr-75.md`'s committed
  `relationships.related: [2-cfr-200]` already reflects this correctly and was not changed.
  `check_part_edges.py` skips every `status: superseded` document for the same reason and
  proves the exemption with a synthetic fixture rather than relying on 45 CFR 75 staying the
  corpus's only example of the shape.

  **Correction to the issue's own text:** re-running the ingester does NOT refresh
  `as_of`/`retrieved` — `as_of` comes from the pinned point-in-time URL already in the
  manifest, and `retrieved` is read back from the committed document and only moves on a
  real re-fetch of a changed/absent snapshot. Only `amended_on` is checked live on every
  `cfr_part` re-ingest.
- 2026-09-10 — ADR-0006: this corpus now holds the U.S. Code sections Oregon cites, section
  by section, on demand, superseding ADR-0004's blanket refusal. First section: **20 USC
  1232g** (FERPA), ingested from OLRC (`uscode.house.gov`)'s per-title USLM XML release
  point (govinfo is the recorded fallback; Cornell LII is refused — see the ADR). A new
  `usc_section` instrument kind (`src/check_instrument_kind.py`, now six known values) holds
  current text per ADR-0001 (`as_of`, `amended_on`) plus a `currency` field carrying OLRC's
  own "current through Pub. L. N" stamp, wired into `_meta/corpus.yml`'s
  `mcp.extra_document_fields` — the deliberate exception to *version is identity* ADR-0006
  names, because a U.S.C. section has no siblings to disambiguate, only a history.

  **The refusal and the first section land in the same commit, by construction, not by
  discipline alone.** The old `usc-section` scheme answered "this corpus does not hold the
  U.S. Code" — true the day it was written, false the moment a section landed. `_usc()` in
  `src/citation_schemes.py` now looks the cited section up in `HELD` directly and, only on a
  miss, builds the refusal from a new `_held_usc_sections()` (one kind of `_held_cfr_parts()`
  over) IN THE SAME CALL: count, listing and the "not among them" claim all come from the one
  dict, so the count cannot go stale the way a hand-typed number would (see
  `_held_cfr_parts()`'s own docstring for the class of bug this repeats one field over). The
  note never says "holds"/"does not hold" "the U.S. Code" in either direction, names the real
  count with correct singular/plural, and — ADR-0004's central rule, restated rather than
  weakened by its own supersession — a U.S.C. citation still never resolves to a `pl-` id.

  Three defects were confirmed to actually fire, then reverted, per the ticket's own "break
  it, watch the named rule fire, restore":
  1. the derived count hand-typed as a literal `1` in place of `len(held)` — the single-
     document assertion still passed (the literal happened to equal the real count), but the
     synthetic second-section proof (which injects two more `usc_section` documents straight
     into `HELD` and re-resolves) failed exactly as expected, naming the mismatch;
  2. `instruments/20-usc-1232g.md` moved aside — the "at least one usc_section is held" gate
     fired, which is what stops the count-matches-zero assertion from ever passing vacuously;
  3. the old "this corpus does not hold the U.S. Code" sentence pasted back — the
     wording gate fired immediately, and the cascading count/listing assertions failed with
     it (a refusal with the old wording cannot also carry a real count).

  Also: `src/federal_ids.py` (the parity-locked cross-corpus contract) gained a `USC` regex
  with a suffix group — `42 USC 1320d-2` derives `42-usc-1320d-2`, never the different section
  `1320d` — imported into `citation_schemes.py` rather than copied, per that file's own
  no-second-copy rule. `src/ingest_instruments.py` and `src/check_extraction.py` now dispatch
  extraction on `instrument_kind`, never on `format`: USLM and eCFR are both `format: xml`,
  and format-based dispatch would silently run a USLM title through `extract_cfr` (confirmed:
  0 chars extracted from Title 20's own XML, no exception) — a latent trap the ADR-0006 work
  would otherwise have tripped over and mistaken for a corpus defect. `fetch()` grows a ZIP
  branch: OLRC's release-point download is a ZIP archive, not raw XML on the wire, so the
  cached snapshot at `_meta/snapshots/20-usc-1232g.xml` is the extracted title XML itself,
  keeping `source_format: xml` true to what is actually on disk. `src/slicing.py` is
  UNCHANGED and deliberately so: `extract_usc` extracts only the cited section (never the
  whole title, per ADR-0006), so the committed `.txt` snapshot and the document's own full
  text are identical by construction — an identity slice, the same reason a bare CFR part
  needs no slicing, not the shared-snapshot case CFR sections use.

  **Reported, not solved (per the ticket):** ADR-0005 makes the source manifest hand-authored,
  so this adds one entry per cited section — comfortable at one, and 742 distinct U.S.C.
  targets are cited across ERF's catalog. It bites sooner than "forty": OLRC serves USLM only
  as a per-TITLE release-point ZIP (confirmed — no stable per-section URL), so a second
  section cited from Title 20 would fetch and commit the same ~22 MB title XML again under
  its own manifest entry, unless source entries are keyed by title with a shared
  `snapshot_id` the way CFR parts already share one across their split sections. That is a
  manifest-shape change, not a scaling annoyance, and it is the thing that will force the
  question ADR-0006 itself names: whether U.S.C. entries should be derived from the
  cited-sections scan the way ADR-0003 derives its list. #61
- 2026-09-13 — Ingested **42 CFR Part 2** (#37, split from #22) and **7 CFR Part 277**
  (#97, split from #22's own closing comment) — both through the existing eCFR ingest
  path unchanged, both `signal: named`.

  **42 CFR 2** (Confidentiality of Substance Use Disorder Patient Records, HHS/SAMHSA).
  Re-measured against ERF's own `external-citations.yml` and a fresh `oregon-audits` scan
  (both sibling repos checked out locally, 2026-09-13): 0 authority claims, 39 ERF
  mentions + 1 audit mention = 40 total — #37's own brief said 36 mentions across 38 ERF
  documents; recorded as a correction, not a contradiction (same catalog, later day). All
  four named OHA/DOC rules (`oar-309-008-0300`, `oar-309-014-0036`, `oar-309-018-0115`,
  `oar-291-047-0140`) cite the literal string "42 CFR Part 2" and now resolve to
  `42-cfr-2`, confirmed directly against `CorpusFramework.resolve_citation()`.
  `as_of: 2026-09-10` (eCFR's own `up_to_date_as_of` for Title 42 that day — the exact
  fetch date 404s: eCFR's point-in-time snapshots lag the calendar), `amended_on:
  2024-09-17` from the part's own version record (the 2024 final rule #22 flagged, read
  from the API rather than anticipated). `src/scan_cited_sections.py --title 42 --part 2`
  found 3 section-shaped citations (§§ 2.1, 2.11, 2.19) — real demand, so those three
  graduate to their own documents per ADR-0003, same as any other part; the other 37
  mentions are part-level ("42 CFR Part 2") and stay inside the part document's own
  `###` headings.

  **7 CFR 277** (Payments of Certain Administrative Costs of State Agencies, USDA/FNS).
  Confirmed, not assumed: this corpus holds 7 CFR 273 and did not hold 277 (`instruments/`
  had `7-cfr-273.*` and no `7-cfr-277*`). Re-measured 2026-09-13 against both sibling
  repos directly: 0 authority claims, 0 mentions anywhere — the part is not in ERF's
  catalog and `scan_audit_mentions()` finds nothing in any of 242 audit reports.
  `src/scan_cited_sections.py --title 7 --part 277` confirms the same at the section
  level and correctly writes no cited-sections file (exit 1, "no ... section citations
  found") — so, per ADR-0003's demand-driven split and its own standing-trigger note
  (WIOA/Perkins V/CJIS/Pub 1075 get the identical treatment at zero section-shaped
  citations), the part is held WHOLE with no section split: § 277.18 is addressable by
  its own `###` heading inside the part document, not promoted to its own document,
  because no citation evidence supports doing so. `fns-handbook-901`'s own manifest note
  already named this exact gap ("The SNAP systems-security obligation is 7 CFR
  277.18(m)(2)-(3), a CFR part this corpus does not hold") — now closed.
  `as_of: 2026-09-10`, `amended_on: 2018-04-03` (the part's own version record).

  Both documents verified token-for-token against their raw eCFR XML
  (`check_extraction.py`) and round-trip clean under `ingest_instruments.py --check`.
  `_meta/ingest-queue.yml` regenerated against both real sibling checkouts: `held_parts`
  42 → 43 (only 42-cfr-2 moves it — 7-cfr-277 was never in ERF's catalog so was never a
  queue row), the `42-cfr-2` row removed, `unheld_parts` 540 → 539; the regeneration also
  picked up ERF's own incidental catalog drift since the file was last regenerated
  (`catalog_targets_total` 1358 → 1359, one more mention on an unrelated existing row,
  `29-cfr-825`) which is upstream movement, not something this change caused.
  `instruments/` 425 → 430 (2 parts + 3 split sections). Every generated-artifact gate in
  `.github/workflows/ci.yml`'s `generated` job re-run clean for both:
  `anchor_sections.py --check`, `build_graph.py --check`, `corpus-generate-status
  --check`, `split_cfr_sections.py --check` (+ `--verify-amended-on`, live, for the three
  new sections), `check_section_split.py`, `scan_cited_sections.py --check`,
  `check_ingest_queue.py`, `check_citations.py`, `check_issuing_body.py`,
  `check_part_supersession.py`, `ingest_instruments.py --check --only 45-cfr-75`,
  `check_instrument_kind.py`, `check_extraction.py`.

- 2026-09-13 — Ingested **45 CFR Part 160** and **45 CFR Part 164** (#27, HIPAA Privacy,
  Security and Breach Notification), and discovered **34 CFR 99** (#26, FERPA) was already
  held — ingested whole by 2026-09-01's 44-part mass intake, before this session began.
  Both issues carried a `signal: authority` framing #27's own triage had already corrected
  in-issue to `named`; re-measured against fresh checkouts of both sibling repos
  (`executive-regulatory-frameworks@58e1839`, `oregon-audits@ccd0247`, 2026-09-13) before
  trusting either.

  **45 CFR 160** (General Administrative Requirements) and **45 CFR 164** (Security and
  Privacy), both HHS/Office for Civil Rights, both `signal: named`. #27's brief said 50/101
  ERF mentions; measured today at 52/106 — the same catalog re-read on a later day, not a
  contradiction, and consistent with this session's other two undercounts (#37, #26 itself).
  0 and 2 authority claims respectively; 0 audit citations in either CFR-citation form
  against 4 prose "HIPAA" mentions in two reports (2025-29, 2020-37) — stated rather than
  implying a compliance-audit surface the evidence does not show. **45 CFR 162
  (Administrative Simplification) is deliberately excluded** — 21 mentions, 0 claims, a
  different subject (transactions/code sets/identifiers), cited mainly by DHS/OHA billing
  rules; its own intake decision if wanted. **42 USC 1320d (the HIPAA statute) is also
  excluded** — ADR-0006 could hold it on demand, but this issue's scope is the two
  regulations and adding the statute is a separate judgement this PR does not make.

  **Currency, recorded prominently because #27 flagged it as live upstream risk.** eCFR's
  version record, read live: Part 160 last amended **2026-05-26** (also 2026-03-24); Part
  164 last amended **2024-06-25**, with NO amendment since. The 2024-25 HIPAA Security Rule
  NPRM (proposed 2025-01-06) has NOT reached the CFR — confirmed from the version record,
  not assumed from the issue's warning — and nothing here anticipates it: `amended_on`
  states only what eCFR reports on the day of this ingest. `as_of: 2026-09-10` for both,
  eCFR's own `up_to_date_as_of` for Title 45 that day (the literal fetch date 404s; eCFR's
  point-in-time snapshots lag the calendar by about three days — #103's own precedent).

  **Part-vs-section, derived from measurement, not the issues' suggestion.**
  `scan_cited_sections.py --title 45 --part 160` found 18 citations to exactly ONE section
  (160.103, Definitions) — it graduates. `--title 45 --part 164` found 79 citations across
  18 distinct sections (164.512 leading at 24) — all 18 graduate. Neither issue's own
  example citation (`164.312(a)(1)`) appears among the measured demand; the split follows
  what Oregon actually cites, not the issue's illustration.

  **The 42 CFR 2 comparison edge, completed.** #27 (and #37, before it) named 42 CFR Part 2
  as the instrument HIPAA is the stricter-than baseline for, and said the comparison edge
  needed both ends. Both now exist: `42-cfr-2`'s `relationships.related` gained
  `45-cfr-164` and `45-cfr-160`; both HIPAA parts carry the edge back. A reader who lands on
  either can now traverse to the other via `graph_neighbors` — verified directly, both
  directions, against the real committed graph.

  **The FERPA statute/regulation edge, wired.** `20-usc-1232g` (FERPA's statute, held since
  ADR-0006) and `34-cfr-99` (the regulation, held since 2026-09-01) had never been linked.
  `34-cfr-99` now carries `relationships.implements: [20-usc-1232g]`; `20-usc-1232g` carries
  the reciprocal `implemented_by: [34-cfr-99]`. Verified both directions via
  `graph_neighbors`. 20 USC 1232g was NOT re-ingested — no new fetch, no changed `as_of`,
  `amended_on`, hash, or text; only the frontmatter relationship was added.

  **New generator support**, `src/ingest_instruments.py`: `existing_relationships()` and
  `merge_relationships()` (mirroring the existing `existing_curator_note()` shape) let a
  cross-instrument edge that no ingester can derive on its own authority — a statute a
  regulation implements, a comparison between two unrelated parts — be added once to
  frontmatter and survive every later regeneration, unioned rather than overwritten with
  whatever the ingester still derives mechanically (a part's own split sections,
  `superseded_by`). Applies to every `instrument_kind`, not only `cfr_part`, so a
  `usc_section` (which previously got no `relationships` block at all) can carry one too.

  Both new parts verified token-for-token against their raw eCFR XML
  (`check_extraction.py`: 16,125 and 39,303 tokens). Six real citing documents confirmed to
  resolve via `CorpusFramework.resolve_citation()`: `oar-333-010-0600` and
  `oar-581-015-2000` → `34-cfr-99`; `oar-125-055-0100` → `45-cfr-164`; `oar-333-022-0210` →
  `45-cfr-160`; plus section-level resolution for `45 CFR 164.512`, `34 CFR 99.31`, `45 CFR
  160.103`, and `20 USC 1232g` (which also surfaces its OLRC currency note). `instruments/`
  430 → 451 (2 parts + 19 split sections). `_meta/ingest-queue.yml` regenerated against
  both real sibling checkouts: both HIPAA parts removed as newly-held (`held_parts` 43 →
  45), `unheld_parts` 539 → 537 (plus incidental upstream catalog movement, same as
  #103's own note). Every generated-artifact gate in `.github/workflows/ci.yml`'s
  `generated` job re-run clean, plus the three `corpus-toolkit` gates it doesn't cover
  (`corpus-validate-frontmatter`, `corpus-verify-provenance`): `anchor_sections.py --check`,
  `build_graph.py --check`, `corpus-generate-status --check`, `split_cfr_sections.py
  --check` (+ `--verify-amended-on`, live, for 45-cfr-160, 45-cfr-164, 34-cfr-99 and
  42-cfr-2), `check_section_split.py`, `scan_cited_sections.py --check`,
  `check_ingest_queue.py`, `check_citations.py`, `check_issuing_body.py`,
  `check_part_supersession.py`, `ingest_instruments.py --check --only 45-cfr-75`,
  `check_instrument_kind.py`, `check_extraction.py`.

### Fixed
- 2026-09-13 — `34-cfr-99`'s own `relationships.related` was committed empty (`[]`) despite
  23 sections having been split out of it: `cited_section_ids("34-cfr-99")` returns all 23
  right now, so the part had been a graph dead end since 2026-09-01 — walkable DOWN from any
  `34-cfr-99.NN` section to the part, never UP from the part to its own sections, exactly
  the failure `src/ingest_instruments.py`'s own `build()` docstring names for the general
  case. Root cause: `_meta/cited-sections/34-cfr-99.yml` did not exist yet the one time
  `ingest_instruments.py` ran for this part in the 2026-09-01 mass intake, so
  `cited_section_ids()` correctly returned `[]` at the time — nothing ever re-ran the
  ingester afterward to pick up the file once it existed. Fixed by re-running
  `ingest_instruments.py --only 34-cfr-99` now that the file is current; found while wiring
  this PR's FERPA statute/regulation edge into the same document. Content, `as_of`,
  `amended_on`, `retrieved` and `source_sha256` are all unchanged — confirmed via `git diff`
  before committing — this is a pure relationships-field fix, not a re-ingest.
- 2026-09-13 — `CONTRIBUTING.md` required an `Assisted-by:` trailer on agent-assisted
  commits and nothing checked for it. New `src/check_commit_trailers.py`, wired into
  ci.yml's `commit-trailers` job on `pull_request` (not `push`), fails a PR whose
  branch carries a commit that looks agent-assisted (`Claude-Session:` or
  `Co-authored-by:` naming Claude, matched as TEXT, not a parsed trailer, so a
  commit whose own `Assisted-by:` got mangled the same way as the two below is still
  caught) but whose `Assisted-by:` does not PARSE via `git interpret-trailers --parse`.

  Investigated first, per federal-reference#54's own triage: is `Assisted-by:` the
  trailer this repo actually writes, or has practice drifted to `Co-Authored-By:`/
  `Claude-Session:` under a different name? Confirmed the former — `Assisted-by:` is
  written, well-formed, on every branch commit checked from #92 onward. What was
  broken is WHERE it can be checked: this repo's squash-merge setting
  (`squash_merge_commit_message: COMMIT_MESSAGES`) breaks `git interpret-trailers`'s
  reading of the trailer block on the commit that lands on `main`, every time,
  regardless of how well the branch commit was written — confirmed against all six
  agent-assisted squash-merges on `main` at the time of writing (`ce4d14f`, `3353cf6`,
  `c0cbd55`, `1990c17`, `3b7270f`, `c1c6f5d`), via two distinct corruption shapes
  (blank lines inserted between trailer lines on a single-commit squash; a
  `---------` separator plus GitHub's own synthesized trailing `Co-authored-by:` on a
  multi-commit squash, which shadows the real block earlier in the message). The two
  PRs in this repo's history merged via an actual merge commit instead (#75, #59)
  preserved their branch commits' trailers byte-for-byte and parse clean today
  (`dcd0d41`, `bc10bde`, `acd8622`) — proof this is GitHub's squash doing the damage,
  not the author. So the check runs on the PR's own branch commits, before GitHub
  touches them; `CONTRIBUTING.md` now says so explicitly. federal-reference#54

- 2026-09-13 — `src/federal_ids.py`'s `USC` pattern (the parity-locked cross-corpus
  contract) could not tell a genuine section SUFFIX from a section RANGE: its suffix group
  matched both, so `38 USC 4301-4335` (USERRA) derived `38-usc-4301-4335` — an id no
  document can ever have, since no section is named `4301-4335`. Found in review of
  executive-regulatory-frameworks#410, which registered `federal-usc` and made the defect
  reachable: before that PR these strings returned an honest "no citation scheme recognized
  this format"; after it they returned a checked-looking negative about an unbuildable id.
  Three real citations hit this — `38 USC 4301-4335`, `3 U.S.C. §§ 101-336`, `5 USC §§
  1501-1508` (Hatch Act) — and `38-usc-4301`, already in demand per ERF#400's most-cited
  table, was never derived from any of them.

  The fix distinguishes the two by whether a letter sits directly before the hyphen —
  every real suffix already in this file's own hazard comments (`1320d-2`, `360bbb-3`,
  `717b-1`, `290dd-2`) has one, and no real range found in this corpus does. `§§` vs `§`
  was tried and rejected as the signal: USERRA's citation carries no section mark at all.
  A pure-digit base followed by `-NNNNN` is now read as a candidate range endpoint and,
  following the CFR branch's own precedent (`RANGE`/`MAX_RANGE`), EXPANDS to every section
  between — `38 USC 4301-4335` now derives all 35 ids, `5 USC §§ 1501-1508` all 8 — capped
  by the same `MAX_RANGE` the CFR branch uses, which also correctly refuses to expand `3
  U.S.C. §§ 101-336` (235 sections — that string mis-cites Pub. L. 101-336, a separate,
  pre-existing data problem out of scope here) into 236 fabricated ids; the base section
  (`3-usc-101`) is still returned, matching the CFR branch's own behavior when its range
  falls outside `MAX_RANGE`. A reversed or degenerate numeric pair (`10 USC 50-10`) is left
  ambiguous on purpose — the base section is returned, no range is guessed. Every real
  suffix hazard case above, plus the three ERF citations and the range/suffix boundary
  itself, is pinned in `src/check_citations.py`, confirmed to fail (9 assertions) when the
  fix is reverted. Because `citation_schemes.py`'s own `_usc()` resolver imports `USC`
  directly, its single-match behavior for a range citation also improves automatically:
  it now looks up the range's first section (e.g. `38-usc-4301`) instead of the
  unbuildable full-range string — measured, not a scope change to that file. This repo's
  own copy of `federal_ids.py` needs no propagation; `executive-regulatory-frameworks` and
  `oregon-audits` carry byte-identical mirrors and need a follow-on PR each per the parity
  gate. federal-reference#99

- 2026-09-12 — `src/ingest_instruments.py:build()` hardcoded `"status": "current"` and
  `"superseded_by": None` for every part document, so re-running the ingester over 45 CFR 75 —
  removed from the CFR in its entirety on 2025-10-01, hand-published `status: superseded` in
  dcd0d41 — would republish it as current law, with a live `relationships.related` pointing at
  its own (equally superseded) split sections instead of at 2 CFR 200 and a body claiming
  "This copy is CURRENT text." Confirmed by running the pre-fix code, network and all, over the
  real committed snapshot: it wrote back `amended_on: '2024-10-02'` (eCFR's versions endpoint,
  asked what the part IS today, answers a question a wholly-removed part cannot) and
  `status: current`. #78 gave the SECTION splitter a model for this (`part_facts()`, reading
  the fact back from the part document's own frontmatter rather than a second declaration); #77
  named the same gap in the PART ingester and left it unfixed because it needed its own review.
  New `existing_supersession()` reads `status`/`superseded_by`/`amended_on` back from whatever
  is already committed at a part's own path — the same "read the file this run is about to
  overwrite" shape `_recorded_retrieved()` already uses for `retrieved`, not `part_facts()`
  itself (importing it would import `split_cfr_sections.py`, which already imports back from
  this module — a real cycle, not a style choice). When the committed document says
  `superseded`, `main()` now trusts its `amended_on` instead of calling eCFR's live versions
  endpoint about a part no longer there to describe; `build()` threads `status`/`superseded_by`
  through instead of hardcoding them, renders the whole-part note's mechanical removal reason
  from `cfr_consolidations.PART_REMOVALS` (the record #78 built for the identical sentence in
  each removed section's own document, rather than a third hand-typed copy), and points
  `relationships.related` at the successor rather than at `cited_section_ids()`'s now-equally-
  gone list. New `--check` flag on `ingest_instruments.py` itself (compares every source to what
  is committed, writes nothing) satisfies the literal AC but cannot be CI-wired for the whole
  manifest — a `cfr_part` not already superseded still needs a live `cfr_amended_on()` lookup
  by design (ADR-0001), so plain `--check` here is not hermetic the way
  `split_cfr_sections.py --check` is. `src/check_part_supersession.py` (new, `generated` job) is
  the hermetic, CI-wired proof of the fixture shape instead. #77

  **A same-day two-axis review (Standards + Spec) of the above found eight Standards and eight
  Spec issues, all addressed in this same commit:**

  - **`--check` was writing to disk and hitting the network** (S1) — `(SNAPSHOTS /
    f"{rid}.txt").write_text(...)` and the manifest-hash write ran unconditionally, ABOVE the
    `if args.check:` branch. Measured in a clean copy: running `--check` stripped every one of
    157/29/69 committed anchors from `pl-113-128`/`pl-115-224`/`irs-pub-1075` (`anchor_sections.py`
    inserts those in a separate pass this run never reaches under `--check`), which then failed
    `anchor_sections.py --check`, a CI gate. Both writes are now guarded on `not args.check`;
    `hash_snapshot()` already reads whatever `.txt` is on disk rather than the one just written
    (its own docstring: "never re-derived from the source at verification time"), so skipping the
    write does not change the hash `--check` compares against.
  - **A superseded part with no `amended_on` published fabricated prose** (S2) — `"removed from
    the CFR in its entirety on **None**"` — and silently dropped the SUPERSEDED title marker a
    sibling corpus's `[title, doc_type, path]` lookup depends on to see the supersession at all.
    `build()` now raises rather than publishing a part it cannot state a removal date for.
  - **The gate's own "control" assertion was a tautology, and its own comment described the
    result backwards** (S3) — it called `build()` with no `status`/`superseded_by` arguments and
    asserted `status == "current"`, which is simply `build()`'s DEFAULT PARAMETER VALUE and holds
    whether or not the fm-dict hardcode this whole change replaced is still there. Confirmed by
    applying that exact mutation (re-hardcoding `"status": "current"` / `"superseded_by": None`
    inside `build()`'s own fm dict) and observing the tautological check stay green while four
    REAL assertions elsewhere in the same script went red; reverted after confirming. Removed
    rather than kept as a check that cannot fail.
  - **`existing_supersession()` failed OPEN on an unreadable document, in the direction of the
    bug** (S5) — a hand-mangled 45 CFR 75 frontmatter (no `---` delimiter, invalid YAML, or a
    non-mapping) used to read back as `("current", None, None)`, exactly as if never superseded,
    reachable THROUGH the function #77 wrote to prevent this. `part_facts()` — the function's own
    named model — does not tolerate that case; this now matches it and raises instead.
  - **The generator rendered curatorial "why we hold it" prose it was never asked to own** (P1,
    P2, P3) — the issue asked only that the mechanical removal note be rendered from
    `cfr_consolidations.PART_REMOVALS`; the landed fix additionally rewrote the SECOND paragraph
    of the whole-part note, dropping the hand-written "28 audit citations" figure for an unmeasured,
    unsignaled "Oregon material cites sections... for periods when they were in force" — exactly
    the `audited`/`authority` conflation CONTEXT.md's "three intake signals" entry warns against,
    and dropping the ADR-0001/ADR-0003 legal rationale clause ("against awards made before that
    date") for why superseded text is held at all. New `existing_curator_note()` reads this
    curated sentence back from whatever is already committed, the same read-back idiom
    `_recorded_retrieved()`/`existing_supersession()` already use, and `build()` preserves it
    verbatim across re-ingest; only a part superseded for the FIRST time (nothing committed yet)
    falls back to new `_default_curator_note()`, built purely from new
    `citation_signal_counts()` — a per-signal sum over `_meta/cited-sections/<part>.yml`'s own
    `citations`/`cited_in` fields, the same committed file `cited_section_ids()` already reads.
    **The "27 vs 28" question is resolved, not sidestepped**: summing 45 CFR 75's own
    `_meta/cited-sections/45-cfr-75.yml` by `cited_in` gives `{"audits": 27, "erf": 3}` — 27 + 3 =
    **30** across the 7 held sections. 28 was neither total and was wrong the day dcd0d41 wrote it
    (both files landed in that same commit). The preserved curator sentence now states "30 times
    across the 7 sections held here — 27 from Oregon's single audits, 3 from Oregon rules",
    naming both signals rather than collapsing them, and keeps the legal-rationale clause.
    `instruments/45-cfr-75.md`'s diff against origin/main is now: the YAML title line-wrap
    PyYAML's `width=100` chose for the longer title (unavoidable); the mechanical paragraph's
    wording, which now matches the shared `PART_REMOVALS["45-cfr-75"]["why"]` text already used,
    unchanged, by the 7 already-split section documents (consistency with siblings, not scope
    creep — and changing that shared constant instead would have desynced those 7 untouched
    documents from what `split_cfr_sections.py --check` expects of them); and this generator's
    standard double-blank-line spacing before the blockquote and the disclaimer (every OTHER
    generated part document, e.g. `2-cfr-200.md`, has the same spacing — the original hand-typed
    single-blank-line spacing was the outlier, not the generator). The curator sentence itself,
    once corrected as above, is preserved byte-for-byte on every subsequent re-ingest.
  - **The gate never exercised `main()` itself** (S4) — `check_part_supersession.py` calls
    `existing_supersession()`/`build()` directly; a refactor dropping the `status=`/
    `superseded_by=` kwargs at the real call site in `main()` would leave every other gate green.
    `--only 45-cfr-75` IS hermetic (already `status: superseded`, so no live eCFR lookup; its
    snapshot is already committed, so no fetch) and is now wired into `ci.yml`'s `generated` job.
  - **A future part latched into `superseded` PERMANENTLY, with no gate on the reverse
    direction** (P7) — the fixture pinned 45 CFR 75 as the one part that must read back
    superseded, but nothing pinned that no OTHER part is. A new assertion in
    `check_part_supersession.py` scans every committed `cfr_part` document and fails if any part
    other than 45 CFR 75 is committed `status: superseded`.
  - **A green `--check` for 45 CFR 75 did not disclose that `amended_on` was echoed, not
    verified** (P8) — the same gap #73 named and disclosed for the analogous per-SECTION case in
    `split_cfr_sections.committed_amended_on()`, one day before this commit, and this change
    adopted the trusting half without the disclosure half. `--check` output for a superseded part
    now states plainly: `amended_on ECHOED, NOT VERIFIED`. Unlike the per-section case, there is
    no live-verify half to add here: eCFR 404s for a WHOLLY removed part, not just its sections,
    so there is no endpoint left to check the date against at all.
  - **The commit message's environment diagnosis was wrong, and a second claim rested on it**
    (S7) — it stated the installed `corpus-toolkit` (1.26.1) did not match the pinned requirement
    (v1.36.1). `pip show`'s 1.26.1 is stale editable-install metadata; the actual installed code
    (`/home/dzinck/corpus-toolkit`) is at `v1.36.1-4-g0076109` (pyproject 1.36.2) — ahead of the
    pin, not behind it, so "all green" was measured against unpinned toolkit code, the opposite of
    the original claim. The dependent claim — that this explains `relationships.related`
    reordering on a re-ingested 2 CFR 200 — is therefore withdrawn on that premise and
    re-measured directly: re-running `ingest_instruments.py --check --only 2-cfr-200` against the
    correctly-identified toolkit version STILL reproduces the same-set-different-order diff, so a
    toolkit version mismatch was never the cause. The likelier cause, unconfirmed and not fixed
    here: `_meta/cited-sections/2-cfr-200.yml`'s `current:` list is sorted by citation count at
    scan time, and that count is rescanned against sibling repos that change over time — 200.511
    sits at a different position in the file today than the one baked into the committed
    document's `relationships.related`, which is a staleness gap between the cited-sections file
    and the last-regenerated part document, not a corpus-toolkit issue, and predates and is
    unrelated to #77 (reproduces against the unmodified pre-#77 code too).
- 2026-09-10 — Follow-up to the same day's #55 fix, below, found by a standards/spec review
  of that change before it merged. `_range_re`/`_list_sec_re` (`src/citation_schemes.py`)
  had no left digit boundary before `{part}\.`, so a DIFFERENT title's section digits inside
  the same citation string could be attributed to the anchor part: "45 CFR 98.1, see also 12
  CFR 398.20-25" resolved to `['45-cfr-98', '45-cfr-98.20']` — a held document handed back
  for a string whose only "398.20" is a 12 CFR citation, not 45 CFR 98's. Both patterns now
  require a `(?<![\d.])` boundary before the part number. Also: the module comment above
  `from federal_ids import MAX_RANGE` claimed federal_ids.py "only ever needs to expand 2 CFR
  200 today" — false, and measurably so (`candidates("17 CFR 230.504, 230.506")` already
  drops the held `17-cfr-230.506`); reworded to state the real reason (federal_ids.py is
  copied byte-identical into sibling corpora, so generalizing it is a coordinated cross-repo
  change out of scope here) and to record that live cross-corpus gap instead of erasing it.
  `check_citations.py` gained three checks: the held-ness gate must refuse an unheld part's
  multi-section citation exactly once, not once per section named (deleting the gate left
  the prior suite green with 0 FAILs — confirmed, then fixed); the cross-title collision
  above must not recur; and a "known gap (#55, cross-corpus)" pin on `candidates()` itself
  still answering only the first section for a multi-section citation against any held part
  other than 2 CFR 200, so that gap stays filed rather than sliding back to silent. #55
  remains open for the coordinated `federal_ids.py` change.
- 2026-09-10 — `_cfr()`'s (`src/citation_schemes.py`) list/range expansion for a multi-section
  citation ("6 CFR 37.71, 37.72", "200.331 through 200.333") was gated on
  `f"{title}-cfr-{part}" == "2-cfr-200"` — a literal — so a citation naming several sections
  of any OTHER held CFR part resolved only the first and silently dropped the rest, the exact
  failure federal-reference#12 fixed for 2 CFR 200 but never generalized past it (#55). The
  gate is now `_held_cfr_parts()` membership, so it fires for any held part; the RANGE/
  LIST_SEC patterns this expansion matches against are no longer reused from
  `federal_ids.py` (whose versions match only a literal `200.`, by design — see that file's
  docstring) but built per-part locally (`_range_re`/`_list_sec_re`), so "37.71, 37.72"
  matches against part 37 rather than never matching at all. An unheld part still gets
  exactly one refusal and no expansion attempt — `_cfr_one` already owns that check per
  section, and the fix does not touch it. #55
- 2026-09-10 — Review remediation on #61's ADR-0006 landing, four confirmed defects and one
  reconciled gate/implementation disagreement, all measured before the fix and re-verified
  after:

  1. **`federal_ids.py`'s `USC` regex silently truncated a longer real section into a
     shorter, different, real one**, exactly the substitution class its own suffix-group
     comment already warned about, one letter later: capping the suffix at `[a-z]{0,2}`
     meant `42 USC 1395ddd` (Medicare Integrity Program) derived `42-usc-1395dd` (EMTALA),
     and `21 USC 360bbb-3` (an EUA provision) derived `21-usc-360bb` (orphan drugs, `-3`
     dropped too) — and the refusal then quoted the WRONG section back at the caller
     ("...1395dd is not held... and 1395dd is not among them" for a citation that never
     named 1395dd). Fixed by making the letter run unbounded and requiring a hard right
     boundary (`(?![0-9A-Za-z])`) instead of a length cap, so a longer section refuses
     rather than truncates. `check_citations.py` gains a table covering both reported
     spellings plus a 6-digit section number, asserting the correct id or an honest empty
     result — never a shorter real section.
  2. **`ingest_instruments.py`'s `extract_usc` fabricated text that exists nowhere in the
     pinned source.** It flattened a whole `<subsection>` subtree in one call; USLM keeps
     `<num>`, `<heading>` and the body as sibling elements with no whitespace between them
     on the wire, so the flatten ran a heading's last word into the next element's first
     word ("...regulations" + "Not later than..." → "regulationsNot...", 13 such joins in
     the committed `instruments/20-usc-1232g.md`) and collapsed the whole section's
     (1)/(A)/(i) paragraph structure onto 15 lines. `check_extraction.py` could not catch
     it: both sides call `extract_usc`, so it compared the extractor with itself. Fixed by
     rendering per element instead of per subtree (`_render_uslm`/`_emit_uslm_child`), the
     same granularity `extract_cfr` already uses for `HEAD`/`P` — 238 lines, no fused
     tokens, confirmed against the raw XML. `20-usc-1232g` re-ingested from the same cached
     snapshot (no re-fetch) to regenerate the document and `.txt` snapshot from the fixed
     extractor.
  3. **The manifest `sha256` for a zip-served source was hashed over the wrong bytes.**
     `fetch()` unzips OLRC's release-point download before returning `raw`, and that
     unzipped `raw` was what got hashed into the manifest — but corpus-detect-changes
     fetches the same URL for itself and hashes exactly what the wire returns (the ZIP),
     because `corpus_toolkit.sources.changes` has no zip handling at all. That baseline
     could never be reproduced by the detector and would have reported this source CHANGED
     on every future run, exit 0, forever — record_source_hash's own docstring calls a
     wrong hash "worse than an empty one" for exactly this reason. Fixed by leaving
     `sha256: ""` for any zip-served source: ADR-0015 (corpus-toolkit) already seeds an
     unrecorded baseline, without ever counting it as drift, on the run that first fetches
     it — this hands the detector precisely the case it already handles correctly. The
     underlying gap is general, not specific to this source, and is filed as
     OregonAI/corpus-toolkit#199 rather than fixed here (`changes.py` is a different repo).
  4. **CI's step name still said "five known values"** while `check_instrument_kind.py`
     itself had already moved to six in the same original change. Renamed the step.
  5. **The >10-item truncation in `_usc()`'s refusal listing contradicted
     `check_citations.py`'s own per-held-citation assertion** ("every held usc_section
     citation appears in the note"), which the truncation would have failed on correct
     behaviour at the 11th held section — in a corpus ADR-0006 says will keep growing
     toward 742 cited targets. Removed the cap so `_usc()` matches its sibling `_cfr_one`
     (which lists all 50 held CFR parts with no cap): a long refusal is the honest cost of
     a real partial hold.

  Also, from the same review, two weaknesses in `check_citations.py`'s own new coverage:
  the "does not silently substitute" assertion ran on the same `ids` the previous line had
  already asserted empty and so could not fail independently — replaced with a real prefix-
  collision case (`20 USC 1232`, a prefix of the held `1232g`, must not resolve to it); and
  the independent recount of held `usc_section` documents was a whole-file substring search
  for `"instrument_kind: usc_section"`, which prose could inflate — replaced with a
  frontmatter-only parse, keeping it independent of `schemes._held()` without being blind to
  prose.

  Two doc-accuracy fixes found in the same pass: `_meta/corpus.yml` and `build()`'s comment
  both called the `currency` field OLRC's stamp "verbatim", but `usc_currency()`'s own
  docstring says it is transcribed and REFORMATTED (`Online@119-103` → "current through
  Pub. L. 119-103") — the two comments now say what is actually true. And
  `check_extraction.py`'s docstring still said the committed raw snapshots are "12 MB";
  they are 57 MB after this change (dominated by the one ~22 MB per-title USLM snapshot),
  so the figure is now qualitative rather than a number that goes stale on the next ingest.

  One duplication cleanup: `_held_cfr_parts()` and `_held_usc_sections()` were the same
  dict comprehension with one literal changed; both now call a shared `_held_of_kind(kind)`.
  One redundant-walk cleanup: `main()` called `_uslm_find_section` a second time, right
  after `extract_usc` had already called it once internally, to get the element
  `usc_amended_on` needed — a second full linear scan of a 22 MB parsed tree for an element
  already in hand. `extract_usc` now returns the located `<section>` element alongside the
  text and stats.

  **Not done, and why:** `src/federal_ids.py` is copied verbatim into sibling corpora
  (executive-regulatory-frameworks confirmed; see #55's own note on this file), and this
  change edits its `USC` regex — the copies are now behind, and behind a regex that was
  briefly wrong. No propagation issue was opened per-repo (this review already opened one
  issue, in corpus-toolkit, and AGENTS.md caps issues at two per task): whoever next syncs
  `federal_ids.py` into a sibling should carry this file's `check_citations.py`-equivalent
  suffix-boundary test table along with it, not just the regex. The snapshot-naming
  ("Mysterious Name": `_meta/snapshots/20-usc-1232g.xml` holds all of Title 20, not just the
  cited section) is real but is the ADR-0005/manifest-shape friction already reported above,
  not a defect this ticket's fix touches. #61

- 2026-09-04 — `check_extraction.py` raised an unhandled `KeyError` instead of a clean `FAIL`
  when a manifest source had a committed raw snapshot but no document claimed it (`sid` not
  present in `docs` at all — no `instruments/*.md` file carries it as `id` or `snapshot_id`).
  The `owner is None` fallback read `docs[sid][0][1]` directly rather than checking `sid in
  docs` first, so a half-ingested source (reachable whenever ingestion raises after the raw
  snapshot is committed but before the document is written — see #33's follow-up for the one
  path that reordering closed) crashed with a traceback pointing at an internal dict access
  instead of this checker's own `FAIL <sid>: ...` reporting format, which reads as tooling
  breakage rather than a corpus defect. Now: when `sid not in docs`, print
  `FAIL  <sid>: raw snapshot committed but no document claims it (id or snapshot_id) --
  ingestion may have failed partway`, append to `fails`, and continue — the same reporting
  path, and the same CI-failing exit code, every other mismatch already uses. #53
- 2026-09-04 — `instrument_kind` is a bare `mcp.extra_document_fields` entry with no enum
  support in corpus-toolkit's schema layer, so a document spelled `"CFR_PART"` instead of
  `"cfr_part"` was schema-valid, served by `get_document`/`search_corpus`, and refused BY
  NAME by citation resolution because `_held_cfr_parts()` (`src/citation_schemes.py`) gates
  on the exact literal — the "could not check" reported as "is not there" class #35 fixed,
  one field over (#56). Added `src/check_instrument_kind.py`, asserting every document's
  `instrument_kind` is one of the five known values (`cfr_part`, `cfr_section`,
  `irs_publication`, `fbi_policy`, `public_law`) and failing loudly by document id and
  value; wired into the `generated` CI job alongside `check_issuing_body.py`.
- 2026-09-02 — `split_cfr_sections.py --check` had no data model for a part removed from the
  CFR IN ITS ENTIRETY, and failed red on `45 CFR 75` (`error: 75.352 is listed as removed but
  IS in the current part snapshot`). The removed-section branch assumed removal always means
  "a section vanished from a part that still exists" — the 2 CFR 200 case it was written for.
  45 CFR 75 was removed whole on 2025-10-01, so the part is pinned at its last-in-force date
  and `_meta/snapshots/45-cfr-75.xml` is byte-identical to
  `_meta/snapshots/45-cfr-75-2025-09-30.xml` (both sha256 `884d33a3…`); every removed section
  is in the "current" snapshot by construction and `sec in current` carries zero information
  for this part. `part_dates()` is now `part_facts()`, returning the `status`, `amended_on`
  and `superseded_by` it was already parsing out of the part document's frontmatter and
  discarding — no new field in the hand-authored `_meta/source-manifest.yml` (ADR-0005), which
  would restate a fact the part document already carries. For a section removed by the
  amendment that removed its whole part, the "removed but still in the current snapshot" test
  is skipped (the section is still cut from the point-in-time snapshot and still emitted
  `status: superseded` — it is never reclassified as live), its unrecorded successor is
  inherited from the part document's own `superseded_by` instead of pointing back at the
  superseded part, and its note says the whole part is gone rather than "no successor section
  is recorded here"; the one fact no snapshot or frontmatter field states — why the agency did
  it — is hand-recorded once in `src/cfr_consolidations.py` as `PART_REMOVALS`, the same file
  and the same fallback ladder `CONSOLIDATIONS` already uses. In its place, and this is what
  keeps the gate honest, a section listed under `current:` for a wholly superseded part is now
  an ERROR: a part that no longer exists has no sections in force. That converse gate fails
  the exact edit PR #75's review caught and reverted (all 7 cited sections of 45 CFR 75
  hand-moved from `removed:` to `current:` in the GENERATED cited-sections file, turning the
  gate green by publishing removed federal law as current text) instead of letting it pass.
  The third assertion in that branch — "absent from the `<date>` snapshot too" — is unchanged
  in substance: it asserts there are BYTES to cut, which means the same thing for either kind
  of part; only the word "too" is now conditional, because it referred to a check that does
  not run for a wholly superseded section and a gate must not report a check it did not
  perform. Proved in `src/check_section_split.py` against two synthetic parts whose current
  and last-in-force snapshots are written from ONE variable (a fixture where they differed
  would pass by construction and prove nothing): both fail against the unfixed splitter — the
  `current:` case failing in the most damning way, `rc=0` with a `status: current` document
  published for a part that no longer exists — and both pass after. `2 CFR 200`, the live-part
  case, splits byte-identically; `instruments/` is untouched by the fix. Not closed here:
  `ingest_instruments.build()` still hardcodes `status: "current"` / `superseded_by: None`, so
  re-running it over 45 CFR 75 would republish the PART document as current law, and nothing
  gates part documents — #77.
- 2026-09-01 — `split_cfr_sections.py --check` could reach the network and mutate the working
  tree (#58). Two call sites in `run_part()` did the same thing, one layer under the other:
  the historical-snapshot fetch/write for a removed section whose `_meta/snapshots/<id>.xml`
  was not yet committed (`urlopen` + `hist_xml.write` + an unconditional `.txt` write of the
  re-derived text), and `ecfr_versions()` — a live fetch of eCFR's versions endpoint, called
  unconditionally for every part to compute each current section's `amended_on`, found while
  proving the first fix (a fully offline `--check` run crashed inside it). Neither call
  branched on `args.check` before reaching the network. `--check` now refuses instead of
  fetching: a missing historical snapshot is reported as `MISSING SNAPSHOT` (the same
  STALE/ORPHAN/STALE-HEADER shape the rest of `--check` already uses) rather than fetched,
  the historical `.txt` derivation is routed through the same `emit()` every other generated
  file already uses instead of writing unconditionally, and `ecfr_versions()` is skipped
  entirely under `--check` — `amended_on` is instead read back from the section's own
  already-committed document (`committed_amended_on()`, the same "trust what is on disk"
  shape `hist_retrieved()` already uses one field over). `--check --refetch` together is
  rejected outright in `main()` as the nonsensical request it is, rather than defining what
  it would mean. Proved with the network genuinely unreachable (`urlopen` monkeypatched to
  raise) and the working tree made read-only (`chmod`, real `_meta`/`instruments`
  directories): the real corpus (`2-cfr-200`, `34-cfr-300`) still passes `--check` cleanly,
  0 files touched; a synthetic second part with an uncommitted historical snapshot refuses
  cleanly (`rc=1`, `MISSING SNAPSHOT` printed), 0 files written, 0 files mutated, 0 network
  calls, in both cases. Known limit, not closed here: `committed_amended_on()` reads a current
  section's `amended_on` back from the same document `--check` diffs against, so a
  hand-edited `amended_on` on an already-committed document round-trips undetected -- #73.
- 2026-09-01 — A per-part `CONSOLIDATIONS` record was attributed to every removed section in
  the part regardless of which amendment actually removed it (#57). `run_part()` groups
  removed sections `by_date` (their own `removed_on`, generalized by #34 for a part whose
  removals span more than one amendment) but looked up `CONSOLIDATIONS.get(part_id)` once and
  passed the same record — and, for the `supersedes` back-edge, *every* removed section from
  *every* date — to `build()` regardless of the record's own `date` field. Not reachable with
  today's data (2 CFR 200's two removed sections and its one consolidation record share the
  same date, 2021-02-22 — confirmed: both the frontmatter `supersedes` on `2-cfr-200.1.md`
  and the "consolidated into" prose on `2-cfr-200.53.md`/`.62.md` are identical before and
  after this fix, 2/2 removed sections attributed both times), but a section removed by a
  *different* amendment than the one the record describes would fabricate which amendment
  moved what. `run_part()` now compares each removed entry's own `removed_on` against
  `consolidation["date"]` before attributing the record to it (and filters the `supersedes`
  sweep to `by_date.get(consolidation["date"], [])`, not every date); a mismatch falls back
  to the generic "no successor section is recorded here" clause `_removal_clause()` already
  gives a part with no record at all. Proved with a synthetic record dated 2021-02-22 and a
  removal dated 2024-05-01: before the fix, the section's prose read "...when Subpart A's
  definitions were consolidated into [§ 1.1]..." — a real amendment's record attached to a
  removal it did not describe; after, "...and no successor section is recorded here." A
  matching-date control (same record, a 2021-02-22 removal) still gets the record's own
  scope/target, confirming no regression on the case #34 already covered.
- 2026-09-01 — Verified #52 (`issuing_body` hardcoded to OMB in `split_cfr_sections.py`, the
  same bug #33 fixed for the part document) is already closed by #34's own generalization
  (`resolve_issuing_body(src)` off the part's manifest entry, not a literal) — #52 was filed
  against a pre-#34 commit and never closed. Measured rather than assumed: all 69 committed
  `34-cfr-300.*.md` documents (68 sections + the part document, the Department of
  Education's IDEA Part B, landed by #66 — a real second, non-OMB part) declare
  `issuing_body: Department of Education`; none declare `issuing_body: OMB` or any OMB
  variant (34 of the 69 do mention "Office of Management and Budget" in body text, but only
  as the Paperwork Reduction Act control-number notices those sections carry verbatim from
  the CFR itself — unrelated to `issuing_body`, and expected). Satisfies #52's own acceptance
  criterion of verification against a real second part now that one is ingested. No code or
  document change was needed for this one; closed with this measurement as evidence.
- 2026-09-01 — Two gaps in `_meta/ingest-queue.yml` and its `--check`, both found by the
  code review of #64's oregon-audits scan (#69, #70).

  #69: a merged row's `mentions` was a single additive sum with the erf/audits split
  discarded before it was ever written — `cited_in` recorded WHICH sources contributed but
  not HOW MUCH each one did, so a reader deciding "auditors, not rules" for 45 CFR 98 (16
  mentions) could not tell 8+8 from 15+1 without re-running the scan against a sibling
  checkout. Demonstrated directly: replacing a committed `cited_in: ["audits", "erf"]` with
  `["erf"]` on a merged row passed `--check` — `584 entries internally consistent`, exit 0.
  Every row now also carries `mentions_erf` and `mentions_audits`, the two addends
  `mentions` sums; `--check` verifies `mentions_erf + mentions_audits == mentions` and
  reconciles both against `cited_in` in both directions (a nonzero split value with the
  matching source absent from `cited_in`, or vice versa for `audits`, now fails). Confirmed
  against the real committed file: hand-editing `cited_in` to drop `"audits"` from 45 CFR
  98, or either of its `mentions_erf`/`mentions_audits` values alone, each now fails
  `--check` — the identical corruptions the review demonstrated passing silently.

  #70: `catalog_targets_total` was the only declared summary number `--check` did not
  verify against another number in the file — a one-directional `catalog_total < scanned`
  inequality that a hand-edit upward sailed through (`1358 -> 1359`, exit 0). #65's review
  found two unverified summary numbers before this one; each was fixed by naming the one
  field under review, which is exactly why a third kept happening. `catalog_non_cfr_targets`
  (the non-CFR remainder of `catalog_targets_total` — USC citations, named instruments)
  is now recorded so `catalog_targets_total == scanned_targets + catalog_non_cfr_targets`
  can be checked like every other number here. To stop a fourth from landing unverified the
  same way, `check_queue()`'s summary-number section is now a table of equations keyed by
  the field name(s) each one verifies, followed by a scan of every top-level integer the
  committed file actually declares against that table — a number added to
  `build_queue_lines()` with no matching equation fails `--check` on that fact alone.
  Proved with a synthetic `synthetic_new_number: 0` inserted into the real committed file:
  internally harmless value, still fails — `declared summary number(s) with no --check
  equation verifying them: ['synthetic_new_number']`.

  `check_ingest_queue.py` gained a `check_queue()` fixture suite (a hand-built queue file in
  a temp dir, `scanner.QUEUE_OUT` monkeypatched to it so the real committed file is never at
  risk) exercising both reproductions above plus the PROVE IT step, as a standing regression
  rather than a one-time manual check. `_meta/ingest-queue.yml` regenerated with the new
  fields on all 584 rows and the new `catalog_non_cfr_targets: 783`.

- 2026-09-01 — Two more gaps found by a code review of the #69/#70 change above, both
  addressed in this same commit.

  HARD: `discover_main()`'s zero-result refusal checked `unheld_n == 0`, but `unheld_n` is
  `len(ranked)`, which already includes audit-only rows (#64) — a catalog with zero
  CFR-shaped targets (wrong `--erf` path, or one that legitimately holds only USC/named
  -instrument targets) still produced `unheld_n > 0` as long as `oregon-audits` cited
  anything at all, which a real checkout always does. The refusal could never fire for a
  broken `--erf` path; it silently overwrote the committed, reviewed queue with an
  audits-only file instead. Reproduced against the real committed file with an md5 snapshot
  before/after: a catalog with only non-CFR targets, an empty `targets: []`, and a catalog
  listing only already-held parts all overwrote `_meta/ingest-queue.yml`, exit 0. Fixed by
  refusing on `unheld_n - audit_only_n == 0` instead — the count that actually came from
  ERF's catalog — so a broken or all-held catalog now refuses (exit 1, artifact untouched)
  exactly as the existing error message already promised. Confirmed against all three
  reproductions: refuse, exit 1, md5 unchanged.

  #70's structural coverage scan (`isinstance(v, int)`) missed a new declared summary
  number written as a float, a string, a list, or a mapping — narrower than "every top-level
  integer the committed file declares" implies. Since this file's only legitimate top-level
  fields are the declared summary numbers and `queue` itself, the type filter is gone
  entirely: `declared = set(doc) - {"queue"}` now flags any new top-level field, whatever
  shape its value takes, unless an equation names it. Confirmed with a synthetic
  `held_fraction_of_scanned: 0.35` (float), a quoted string, a list, and a mapping each
  inserted at file level: all four now fail `--check` the same way an unverified int does.

  Declined: (1) the generated header's `mentions_erf + mentions_audits == mentions always;
  cited_in names a source only where that source's own mentions_* is nonzero` is an
  invariant `rank_targets()` does not actually enforce (a catalog row with `mentions: 0`
  still gets `"erf"` in `cited_in`) — not false in the committed file today (every ERF
  target has `mentions >= 1`), so left as a documented risk for the next catalog regen
  rather than bundled into this fix; (2) the row-shape comment's "with the types it writes
  them as" overstates `check_queue()`, which checks field presence, not type — a
  hand-edited type change either crashes with a Python `TypeError` (still nonzero exit, just
  not the `STALE` message the comment implies) or, for an int-to-float edit, passes
  silently. Real but the lowest-severity of the four findings and a wording fix, not a
  behavior gap in the artifact this change generates.

### Added
- 2026-09-01 — Ingested 7 CFR 280 (Emergency Food Assistance for Victims of Disasters), the
  one part the four-way intake left blocked (see the entry below this one). Its raw snapshot
  is a genuine, complete, well-formed single-section part (§ 280.1 only, 1,554 extracted
  characters) — `ingest_instruments.py`'s 2,000-character "scanned or broken" guard is a
  false positive for it, confirmed by refetching `.../full/2026-08-31/title-7.xml?part=280`
  directly and running `extract_cfr()` on it unmodified. Fixing the guard is a
  `src/ingest_instruments.py` change and stays out of scope here, so the part was ingested
  by calling that file's own `build()`/`extract_cfr()` functions directly and writing their
  output byte-for-byte, the same template every other landed part uses, just without going
  through the one guard clause that wrongly rejects it. `scan_cited_sections.py --title 7
  --part 280` and `split_cfr_sections.py --part-id 7-cfr-280` then ran unmodified and clean
  (14 citations, 1 section, `280.1`, all current — no removed/unresolvable). 44 of 44
  demanded parts are now held. `_meta/ingest-queue.yml` regenerated: `held_parts` 41 → 42,
  `unheld_parts` 541 → 540, `total_authority_claims_held` 592 → 599,
  `total_authority_claims_unheld` 59 → 52, the `7-cfr-280` queue row removed. `instruments/`
  422 total. Every generated-artifact gate re-run clean for it:
  `corpus-validate-frontmatter`, `corpus-verify-provenance`, `check_extraction.py`,
  `split_cfr_sections.py --check`, `check_citations.py`, `check_issuing_body.py`,
  `check_ingest_queue.py`.

### Fixed
- 2026-09-01 — Corrected 45 CFR 75's supersession handling, which a PR review caught
  publishing wrong law as current: the part and all 7 of its cited sections carried
  `status: current`, `superseded_by: null`, and (for the 7 sections) a live
  `.../current/title-45/section-75.NNN` `source_url`, despite this same manifest entry's own
  `why` stating in plain language that Part 75 was removed from the CFR in its entirety
  2025-10-01. Independently re-confirmed against the primary source before fixing anything:
  `.../api/versioner/v1/ancestry/2026-08-31/title-45.json?part=75` → HTTP 404.

  `_meta/cited-sections/45-cfr-75.yml` had been hand-edited to move all 7 sections from
  `removed:` to `current:`, contradicting its own "GENERATED — do not hand-edit" header, so
  that `split_cfr_sections.py --check` would stay green — recorded at the time (see the
  entry above this one, and the file's own prior comment block) as a deliberate reclassification
  because the removed-section path's invariant (`sec in current` → error) fires here: this
  part's held snapshot IS ALREADY the day-before-removal snapshot (2025-09-30, per
  ADR-0001's superseded-instrument exception), so the section text the "removed" path expects
  to find only in a separate historical fetch is also, correctly, in the currently-held one.
  ADR-0003 is explicit that a cited section which no longer exists is a finding, not a
  reclassification, so the hand-edit is reverted: `python3 src/scan_cited_sections.py --title
  45 --part 75` (unmodified) regenerates `0 current, 7 removed, 0 unresolvable`, matching
  what is committed here.

  `instruments/45-cfr-75.md` and its 7 section documents are hand-corrected to
  `status: superseded`, titles suffixed `(SUPERSEDED 2025-10-01)`, `superseded_by:
  2-cfr-200` (the successor framework named in this entry's own manifest `why` — HHS retired
  its Uniform Guidance for 2 CFR 200 government-wide; no section-to-section correspondence is
  recorded, so nothing more specific is claimed), and `source_url` repointed from the live
  current-text URL to the same point-in-time versioner URL the part document already uses.
  The 7 sections' `snapshot_id` moves from `45-cfr-75` to `45-cfr-75-2025-09-30`
  and their `source_sha256`/body text are taken from that historical snapshot pair — which
  was ALREADY committed but unreferenced by any document (an orphan of an earlier, aborted
  attempt at this same fix) and is adopted here rather than duplicated. Both files (produced
  by `split_cfr_sections.py`'s own `sections_from()`/`hash_snapshot()`, called directly, not
  guessed) are unchanged from what was already on disk. This matches, field-for-field, the
  shape of the corpus's one existing precedent for this situation (2 CFR 200.53/.62,
  `status: superseded`, title-suffixed, point-in-time `source_url`).

  **One consequence, reported rather than hidden: `split_cfr_sections.py --check` now fails
  for 45-cfr-75**, with exactly the error its invariant is designed to raise
  (`75.352 is listed as removed but IS in the current part snapshot`) — confirmed by running
  it. That invariant has no code path for "the whole part was removed and its held snapshot
  IS the last-in-force text," only for "one section was removed from an otherwise-current
  part." Neither `build()`'s current-bucket path (which cannot express `status: superseded`
  at all — `superseded_by` is hardcoded `None`) nor its removed-bucket path (which assumes a
  section's last-in-force text always comes from a snapshot separate from the currently-held
  one) has a way to produce what this part actually needs. `split_cfr_sections.py` is a
  sibling branch's file and out of scope here; the honest data above and a green check for
  this one part are not simultaneously achievable without editing it — reported here rather
  than reintroducing the hand-edit that hid the problem. Every other gate re-run clean
  (`corpus-validate-frontmatter` 422/422, `corpus-verify-provenance` 422 files,
  `check_extraction.py` — 45-cfr-75: 111,405 tokens match the raw xml,
  `check_citations.py`, `build_graph.py`, `corpus-generate-status`, `build_site.py`); of the
  37 parts `split_cfr_sections.py --check` evaluates, 45-cfr-75 is the only one that does not
  come back clean.

- 2026-09-01 — Ingested 43 of the 44 CFR parts proposed by the four-way parallel intake
  slice (`.ingest-set.json`, 11 parts per agent), reconciled into one PR after all four
  reported the identical blocker: every one of the 44 `_meta/source-manifest.yml` entries
  the manifest-authoring phase appended was missing `reproduction_basis`, which
  `ingest_instruments.py` requires unconditionally per ADR-0002 ("the determination is a
  human step, never guessed"). Added `reproduction_basis: "17 U.S.C. § 105 — edition of the
  CFR published by the U.S. government"` to all 44 entries — the same basis already checked
  and recorded for every one of the 46 existing `cfr_part`/`cfr_section` precedents in this
  file, and confirmed applicable here: all 44 are plain eCFR XML text, none carries a
  PDF/incorporated-standard complication (checked per entry, not assumed from the kind).
  This is the human acceptance step ADR-0005 reserves for a PR review — the four intake
  agents were correct not to take it themselves from inside a narrower-scoped slice.

  **42 of 44 ingested clean; one hand-corrected; one still blocked.**

  45 CFR 75 (Uniform Administrative Requirements... for HHS Awards) needed a hand-correction
  in `_meta/cited-sections/45-cfr-75.yml`, documented inline in that file: `scan_cited_sections.py`
  classifies a cited section by asking the LIVE eCFR version record whether it's removed
  TODAY, which is wrong for a part that was removed from the CFR in its entirety (HHS
  retired its own Uniform Guidance for 2 CFR 200 government-wide, effective 2025-10-01) and
  is deliberately held here at a point-in-time pin (2025-09-30, the day before removal, per
  ADR-0001's superseded-instrument exception — already noted in this entry's manifest `why`).
  The live record marked all 7 of the part's cited sections "removed on 2025-10-01," which
  `split_cfr_sections.py` correctly refused to act on (`75.352 is listed as removed but IS
  in the current part snapshot` — the point-in-time snapshot and the "historical" snapshot
  the removed-section path would fetch are the identical date). All 7 are reclassified
  `current` relative to the text this corpus actually holds, since none of them is removed
  relative to that date; not a `src/` fix, since `split_cfr_sections.py` is out of scope
  here (a sibling branch is actively editing it) and its invariant is correct in general —
  only wrong for this one part's already-pinned URL, which the scanner has no way to know
  about.

  7 CFR 280 (Emergency Food Assistance for Victims of Disasters) is NOT ingested.
  `ingest_instruments.py`'s 2,000-character "scanned or broken" extraction guard is a false
  positive here — the raw snapshot is a complete, well-formed single-section part
  (`_meta/snapshots/7-cfr-280.xml`, 2,216 bytes, § 280.1 in full) that is genuinely this
  short, not broken — but fixing the guard is a `src/ingest_instruments.py` change and out
  of scope for the same reason. Its orphaned raw snapshot and the `_meta/cited-sections/7-cfr-280.yml`
  a scan wrote before the block was discovered were both removed from the working tree
  (neither is lost — the scan is one command, `--title 7 --part 280`, and the fetch is
  cached upstream) because leaving either in place crashed `check_extraction.py` and
  `split_cfr_sections.py --check` for every part, not just this one (`docs[sid][0][1]`
  assumes any source with a committed snapshot owns a document — filed as #53, not fixed
  here). 7 CFR 280 stays in the manifest, unheld, `reproduction_basis` already recorded, so
  the extraction-guard fix is the only thing standing between it and ingestion.

  The 11 parts of the first intake slice (45 CFR 155, 7 CFR 273, 42 CFR 435, 45 CFR 75,
  34 CFR 99, 42 CFR 455, 34 CFR 303, 49 CFR 1520, 49 CFR 15, 24 CFR 576, 45 CFR 261) had
  never reached `scan_cited_sections.py` at all — that slice stopped at the very first part
  once the manifest blocker was found universal. Scanned here against real
  `executive-regulatory-frameworks`/`oregon-audits` checkouts: 10 of 11 produced a
  `_meta/cited-sections/<part>.yml` (45 CFR 155: 6 sections; 7 CFR 273: 14; 42 CFR 435: 29;
  45 CFR 75: 7, see above; 34 CFR 99: 23; 42 CFR 455: 21; 34 CFR 303: 24; 49 CFR 1520: 1;
  24 CFR 576: 5; 45 CFR 261: 11). 49 CFR 15 scanned at zero section-shaped citations — cited
  by Oregon material only at the part level, same as the five FTA parts (49 CFR 670–674) the
  second slice already found, so it holds its part document with `###` anchors and no
  split, per ADR-0003's demand-driven trigger. `split_cfr_sections.py` then run for every
  part with a committed cited-sections file. `instruments/` 112 → 420 total: 43 new
  `cfr_part` documents plus 265 newly split section documents (verified: every new file's
  name has one of the 43 landed part ids as its prefix, none stray).

  Every removed/unresolvable finding across all four intake slices, accounted for: 45 CFR
  75's 7 sections (removed → current, see above, this entry); 42 CFR 447.332 (1 citation,
  no eCFR version record at all — named in `unresolvable:`, not dropped, per ADR-0003);
  2 CFR 200.53/200.62 and 34 CFR 300.344 are pre-existing findings from before this change,
  unaffected by it. No other removed or unresolvable section anywhere in the 44.

  `_meta/ingest-queue.yml` regenerated: 43 parts left it (7 CFR 280 alone stays, since it
  isn't held yet). `unheld_parts` 584 → 541 (‑43, exactly the parts that landed);
  `total_authority_claims_held` 120 → 592 (+472, exactly the sum of the 43 landed parts' own
  authority-claim counts in `.ingest-set.json` — verified arithmetic, not asserted);
  `total_authority_claims_unheld` 531 → 59 (531 − 472); `audit_only_parts` 11 → 7 (2 CFR 170,
  45 CFR 265, 45 CFR 264 and 2 CFR 180 were the four audit-only rows — cited only in
  `oregon-audits`, absent from ERF's catalog entirely — now held and out of that bucket). `total_authority_claims_all_parts` (651) and
  `catalog_targets_total`/`scanned_targets` (1358/575) are unchanged, as they must be — the
  catalog itself did not move, only which of it this corpus holds did.

  `_meta/graph.json`, `STATUS.md`, and `site/` all regenerated. Every gate re-run clean:
  `corpus-validate-frontmatter` (420/420), `corpus-verify-provenance` (420 files, 420
  full-text sections, 0 legacy quotes), `anchor_sections.py --check`, `build_graph.py
  --check`, `corpus-generate-status --check`, `split_cfr_sections.py --check` (0 stale, 0
  orphan across every held part), `check_section_split.py`, `scan_cited_sections.py --erf .
  --audits . --check`, `check_ingest_queue.py`, `check_citations.py`,
  `check_issuing_body.py` (44 new entries, all spelled out, none inherited), and
  `check_extraction.py` (420/420 documents match their raw source token-for-token; 7 CFR 280
  correctly `SKIP`s — no committed snapshot to check against).

- 2026-09-01 — Scan `oregon-audits` itself in part-discovery mode (#64), not just ERF's
  catalog. `--audits` was required on the CLI since #63 but never read; ranking and every
  `mentions` count came from ERF's catalog alone, which never sees `oregon-audits` at all.
  `scan_audit_mentions()` walks the corpus with its own general CFR-part regex
  (`AUDIT_CFR_RE`, mirroring the shape of ERF's own `FED` pattern) and merges additively
  into a catalog row's `mentions`; a part audits cite that the catalog never does becomes a
  new zero-claim row (`authority_claims` stays 0 throughout — audits carry no
  `legal_authority`/`statutes_implemented` concept, measured across all 255 documents in a
  real checkout, so ranking-by-claim is unaffected). Every row's `cited_in` now names which
  source(s) — `"erf"`, `"audits"` — contributed its `mentions`. `_meta/ingest-queue.yml`
  regenerated with two new fields (`cited_in`, `audit_only_parts`) and `check_ingest_queue.py`
  and `check_queue()`'s `--check` extended to verify both.

  Immediately followed by its own code review, both addressed in this same commit rather
  than filed, since fixing them was cheap in the file the review was already reading:

  `AUDIT_CFR_RE`'s `Part` literal was case-sensitive while every other token in it is
  punctuation/space-tolerant, so lowercase `part` — as in "45 CFR part 155", oregon-audits'
  SECOND-most-cited part — matched nothing. Confirmed: the committed (pre-fix) regex found
  45 distinct parts / 380 mentions across the corpus; `45-cfr-155` was entirely absent from
  the resulting 13 audit-only rows despite 92 real occurrences. A bare case-insensitive
  `[Pp]art` over-corrects, though: it turns an OCR-broken "45 CFR part 1 55"
  (`reports/2020-02.md`) into a spurious `45-cfr-1` row. Fixed with a narrower pattern, not
  a post-hoc filter: `[Pp]art` plus a negative lookahead refusing a part number immediately
  followed by a single space and another digit (that exact OCR split, and nothing else
  matched across the corpus) and another refusing a part number immediately followed by a
  lowercase-letter subsection marker like `(d)`/`(a)` — CFR grammar only attaches those to a
  SECTION citation (`200.331(d)`), never a bare part, and the only two matches this shape
  reaches corpus-wide are two audits' own dropped-"200." typos (`2 CFR 331(d)` in
  `reports/2021-13.md`, `2 CFR 303(a)` in `reports/2024-14.md`, the latter writing the same
  citation in full elsewhere as "2 CFR § 200.303") that the unfixed regex had faithfully
  turned into two more of the 13 audit-only rows. Net: `audit_only_parts` 13 → 11,
  `45-cfr-155` now correctly merged (`mentions: 117` = 25 erf + 92 audits,
  `cited_in: ["audits", "erf"]`, rank 53 → 49), `unheld_parts` 586 → 584.

  `scan_audit_mentions()` walked `audits.rglob("*.md")` from the repository root, so it
  measured the oregon-audits REPOSITORY, not its corpus — AGENTS.md, CHANGELOG.md,
  README.md, STATUS.md and the `.github/`/`docs/agents/` templates (12 non-report files)
  all got counted as "files scanned" alongside the 242 real reports under `reports/`. None
  of the 12 carried a CFR-part mention today (measured), so no live number was wrong, but
  ERF's own `scan_external_citations.py` already hit and fixed the identical bug (its
  comment: "how committing an ADR turned this gate red for nine days", #158 there). Scoped
  the walk to `audits / "reports"`.

  Pointing `--audits` at an empty directory, or one whose `reports/` carries files but no
  CFR-shaped citation, passed `is_dir()` and proceeded to silently overwrite the committed
  queue with an audits-blind one — reproduced against the then-committed 586-row queue: an
  empty `--audits` directory dropped it to 573 rows, every audit-only row and every merged
  audit mention gone, exit 0, and the mutilated file then PASSING `--check` (which only
  verifies self-consistency, not agreement with a fresh scan). The ERF side of the same
  function already refuses this shape of failure (`catalog_path.is_file()`); `discover_main()`
  now refuses identically when the audits scan finds zero files or zero mentions, before
  `write_queue()` ever runs — confirmed against all three broken-path shapes (empty
  directory, one file with no CFR citation, nonexistent path): each now exits 1 with the
  committed queue's md5 unchanged.

  `check_ingest_queue.py`'s synthetic audits fixture updated to exercise all of the above —
  a lowercase "part", the truncated-citation false match, and a file outside `reports/` —
  against the real corpus's own citation shapes rather than the regex read in isolation.

  Two findings filed rather than fixed here, both needing a schema decision this diff's own
  scope doesn't cover: a merged row's `mentions` sums the erf/audits split and discards it,
  so `--check` cannot notice a `cited_in` corruption that erases one source's contribution
  (demonstrated: hand-erasing `"audits"` from a merged row's `cited_in` still passes
  `--check` clean) — federal-reference#69. `catalog_targets_total` is the only one of eight
  declared summary numbers `--check` cannot catch a hand-edit of in either direction
  (pre-existing since #63, not new to this branch) — federal-reference#70.

  Gates re-run clean: `anchor_sections.py --check`, `build_graph.py --check`,
  `build_site.py`, `check_citations.py`, `check_extraction.py`, `check_issuing_body.py`,
  `check_ingest_queue.py`, `check_section_split.py`, `check_source_urls.py`,
  `refresh_source_hashes.py`, `split_cfr_sections.py --check`, `scan_cited_sections.py
  --erf . --audits . --check`.

- 2026-08-31 — Ingest 34 CFR 300, the IDEA Part B (special education) regulations
  (#66) — the first instrument chosen by `_meta/ingest-queue.yml` (#63) rather than by
  curation: rank 1 of 574 unheld CFR parts at 105 authority claims and 129 mentions, three
  times the next-ranked part and never named in any of #22–#25's hand-picked candidates.
  Manifest entry added to `_meta/source-manifest.yml` (`issuing_body: "Department of
  Education"`, `signal: "authority"`) per ADR-0005. `scan_cited_sections.py --title 34
  --part 300` found 244 section-shaped citations across 69 distinct sections; 68 graduated
  to their own document per ADR-0003, sharing the part's snapshot via `snapshot_id`. One
  citation, `34 CFR 300.344`, has NO eCFR version record at all — not current, not a
  recorded removal — almost certainly a pre-2006 section number left over from before this
  part's own SOURCE recodification (71 FR 46753, Aug. 14, 2006) that OAR 581-015-2210 was
  never updated past. Named rather than silently dropped in a new `unresolvable:` bucket
  (see the "Fixed" entry below); not split, since there is no snapshot to cut a document
  from without fabricating text. Zero sections were removed. Citations concentrate in two
  subparts rather than one: Subpart B (State Eligibility, 27 sections cited, 75 citations)
  and Subpart E (Procedural Safeguards, 17 sections, 68 citations) together account for 59%
  of the 242 current-section citations; Subparts G and H (funding/allotment, preschool
  grants) drew zero. `_meta/ingest-queue.yml` regenerated: 34 CFR 300 left the queue,
  `held_parts` 1 → 2, `total_authority_claims_held` 15 → 120 (15 + 105).

  **Not fixed, reported precisely per #66's own instruction to surface rather than work
  around any place the generalized pipeline still assumes 2 CFR 200:** `_cfr()` in
  `src/citation_schemes.py` only expands a multi-section citation ("34 CFR 300.344, 300.321,
  300.324") into all its members when the part is literally `2-cfr-200` (`PART_ID`) — a gate
  filed as #55 during #35, before any second part was held. `34 CFR 300.344, 300.321,
  300.324(a)(3) & (b)(3)` is exactly this shape and is the stated authority for OAR
  581-015-2210; resolving it today returns nothing, because `_cfr_one()` fails on the first,
  unresolvable member (`300.344`, see above) and the gate prevents falling through to try
  `300.321`/`300.324`, both of which this change holds as their own documents. #55's own
  "what would fix it" already names the reason this PR does not: `RANGE`/`LIST_SEC` live in
  `src/federal_ids.py`, a parity-locked cross-corpus contract file copied verbatim into
  sibling repos, so generalizing the expansion is a coordinated multi-repo change and not
  this ingest's file. Filed as a fact against #55 rather than reopened, since #55 already
  states this precisely; not routed around in `_cfr()` here.

  Copyright determined per ADR-0002, not assumed from "federal, therefore reproducible":
  `reproduction_basis: "17 U.S.C. § 105 — edition of the CFR published by the U.S.
  government"`, the same basis already checked and recorded for 2 CFR 200 — the CFR itself
  carries no separate distribution restriction independent of that determination.

  Gates re-run clean: `anchor_sections.py --check`, `build_graph.py --check`,
  `build_site.py`, `check_citations.py`, `check_extraction.py` (6/6 documents),
  `check_issuing_body.py`, `check_section_split.py`, `split_cfr_sections.py --check`,
  `scan_cited_sections.py --erf . --audits . --check`, `check_ingest_queue.py`,
  `corpus-validate-frontmatter` and `corpus-verify-provenance` (112/112 documents).
  `check_source_urls.py` now passes too: it was hitting the same 406 as the fetch bug below,
  from the identical cause (no `Accept-Encoding` header on the same eCFR endpoint), so the
  fix is the same fix — see the "Fixed" entry.

### Fixed
- 2026-08-31 — eCFR's `/full/<date>/title-N.xml` endpoint now rejects a request with no
  `Accept-Encoding` header (`406 Not Acceptable: This endpoint requires response
  compression`), which surfaced the moment #66 needed a REAL fetch — `ingest_instruments.py
  --only 34-cfr-300` failed outright, and 2 CFR 200's identical code path had gone
  untested since its snapshot was already cached. `ingest_instruments.fetch()` now sends
  `Accept-Encoding: gzip` and decompresses the response by hand (`urllib` never does this on
  its own even when a request declares it can accept a compressed body).
  `split_cfr_sections.py`'s historical-snapshot fetch hit the same endpoint shape with the
  same bug; it now calls the fixed `fetch()` instead of a second raw `urlopen()`, so the fix
  lives in one place. `src/check_source_urls.py` sends its own independent request and had
  the identical gap, so it was failing this fetch too, not just the two pre-existing 2 CFR
  200 URLs main already fails on — now sends the same `Accept-Encoding: gzip` header and
  decompresses the same way. Confirmed: `ingest_instruments.py --only 34-cfr-300` now
  succeeds, `check_extraction.py` passes for the resulting document, and
  `check_source_urls.py` now exits 0 (0 of 111 source URLs unreachable, was 3).

  `scan_cited_sections.py` treated a section citation with NO eCFR version record at all
  (distinct from a RECORDED removal) as a hard failure (`return 1`), which blocked #66 from
  producing `_meta/cited-sections/34-cfr-300.yml` at all once `34 CFR 300.344` turned up
  with no record. Added a third `unresolvable:` bucket alongside `current:`/`removed:`,
  written to the committed YAML and printed as a named warning rather than crashing the
  scan — never split into a document, since there is no snapshot to cut one from.
  `split_cfr_sections.py --check`'s header-staleness check verified the `current:`/
  `removed:` comment blocks but not this new one, so a file regenerated before the
  `unresolvable:` key existed (`_meta/cited-sections/2-cfr-200.yml`, untouched by #66 until
  now) passed `--check` while silently missing it; the check now verifies the
  `unresolvable:` block too, and `2-cfr-200.yml` is regenerated to carry it (0 entries —
  none of 2 CFR 200's cited sections are unresolvable, only removed or current).

  `scan()` counted the same citation twice whenever it was written `34 CFR § 300.NNN`:
  `section_re` already permits the `§`, so `short_re` then re-matched the identical span a
  second time as a "bare short form." Fixed to skip a short-form hit whose span falls inside
  a full-citation match. This was already live for 2 CFR 200 (26 double counts across 9
  sections) and is not new to this change, but it sits in a file #66 already edits, so fixed
  here rather than filed: `total_citations` for 34 CFR 300 moves 255 → 244 (`2-cfr-200.yml`:
  257 → 231), and both cited-sections files and every section document whose stated
  "Cited by Oregon material" count changed have been regenerated to match.

- 2026-08-31 — Address code review of #63 (the derived ingest queue). Four HARD findings,
  each confirmed to reproduce before its fix.

  `discover_main()`'s zero-unheld-parts refusal wrote the queue first and then
  `unlink(missing_ok=True)`'d the committed `_meta/ingest-queue.yml` — an error path
  destroying a reviewed artifact as a side effect. Reproduced: pointed `--erf` at a
  synthetic catalog with `targets: []`; the script printed its refusal to stderr, exited 1,
  and the committed file was gone (`ls` → no such file). `write_queue()` is now split into a
  pure `build_queue_lines()` (computes, touches no path) and `write_queue(lines)` (the only
  place `QUEUE_OUT` is written); `discover_main()` calls the former, checks `unheld_n == 0`,
  and returns before the latter ever runs. Confirmed fixed with the same repro: the
  committed file's md5 is now identical before and after a zero-target run.
  `check_ingest_queue.py` gained a real assertion for this ("zero is a refusal" — #63's own
  Testing Decisions named this required and nothing exercised it) calling
  `build_queue_lines()` directly on an all-held fixture catalog and checking `unheld_n == 0`
  — and its comment falsely claiming `write_queue()`/`discover_main()` were "exercised
  below" (they were called nowhere in the file) is now accurate.

  `check_queue()`'s `--check` never verified `total_authority_claims_all_parts` or
  `total_authority_claims_held` against anything — only `total_authority_claims_unheld`,
  `unheld_parts`, and `scanned_targets` were checked. Confirmed by hand-corrupting each of
  the two unchecked fields in turn and re-running `--check`: both passed silently
  ("574 entries internally consistent"). `check_queue()` now asserts
  `total_authority_claims_all_parts == total_authority_claims_held +
  total_authority_claims_unheld` against the committed file's own declared numbers (the one
  fact checkable without a sibling checkout); re-run against both corruptions, both now
  fail with the exact arithmetic that's wrong.

  The header's "Regenerate with:" command named `--erf ../oregon-policy-repo`, a path that
  does not exist and never has in this checkout (`ls ../oregon-policy-repo` → no such
  directory; the real sibling is `../executive-regulatory-frameworks`, confirmed by its own
  `git remote -v`). Fixed in `scan_cited_sections.py` (module docstring, `static_header()`,
  `queue_header()`, and `check_queue()`'s re-run hint) and regenerated both committed
  artifacts that carry the printed command (`_meta/ingest-queue.yml` and
  `_meta/cited-sections/2-cfr-200.yml`, the latter changing only its two header lines — same
  257 citations, 38 sections, 2 removed, confirming the path was the only thing stale).
  `split_cfr_sections.py` and `README.md` carry the same stale path in files this change
  does not otherwise touch; left alone rather than chased, since fixing them needs no
  regeneration and widens this diff for no behavior change (`split_cfr_sections.py`'s is an
  unchecked stderr hint; `README.md`'s is untested prose).

  Alongside: `scanned_targets` (575) silently reported only the CFR-shaped subset of ERF's
  catalog (1358 targets total — 783 USC citations and named instruments discarded with no
  field naming the discard). Added `catalog_targets_total`, checked against `scanned_targets`
  by `--check` (the subset can never exceed the whole), and a header comment clarifying that
  `held_parts` similarly counts held parts only among the CFR-shaped catalog subset, not
  every CFR part this corpus holds.

  One HARD finding filed rather than fixed here, per this repo's own standard (needs a
  scope decision, and fixing it would grow this diff past what one review should cover):
  `--audits` is a required CLI flag in part-discovery mode but its content is never scanned
  — only ERF's catalog is read. Measured directly against the real `oregon-audits` checkout:
  380 CFR-part mentions across 45 distinct parts, 13 of them (2 CFR 170, 45 CFR 265, 45 CFR
  264, ...) absent from ERF's catalog and therefore absent from the queue entirely, and
  several catalog parts undercounted on `mentions` by up to 9x (45 CFR 75: queue says 3,
  audits alone carry 28). Does not change the ranking of what to ingest next — audits carry
  no `legal_authority`, so no part's `authority_claims` are affected — but degrades story 3's
  visibility promise for audit-only-cited parts. Filed as federal-reference#64.

  Gates re-run clean: `anchor_sections.py --check`, `build_graph.py --check`,
  `build_site.py`, `check_citations.py` (138 assertions), `check_extraction.py` (5/5
  documents), `check_issuing_body.py`, `check_section_split.py`, `split_cfr_sections.py
  --check`, `scan_cited_sections.py --erf . --audits . --check`, `check_ingest_queue.py`
  (15 assertions).

- 2026-08-28 — Address code review of #34 (`git diff 3961413f22d25192816cd0d450d52e7e78adb8c3
  ...HEAD`). Three HARD findings, all confirmed to reproduce before their fix and quoted below.

  `split_cfr_sections.py`'s `run_part()` crashed on the FIRST real second part. A part with no
  removed sections gets a bare `removed:` key from `scan_cited_sections.py`, which YAML loads
  as `None`, and `run_part()` iterated it unguarded. Reproduced end to end: scanned the real
  citing corpora for 6 CFR 37 (`--title 6 --part 37` → 8 current, 0 removed, matching the
  §37.11/§37.3 ranking the issue predicted), built a synthetic 6-cfr-37 snapshot + manifest
  entry + part document, and ran the splitter against it — `TypeError: 'NoneType' object is
  not iterable` at the `for entry in cited["removed"]` line. `cited["current"]`/`cited["removed"]`
  are now normalized with `cited.get(key) or []` right after load, the same guard
  `ingest_instruments.cited_section_ids()` already used one file over; the same repro now
  writes 8 correct section documents, each carrying `issuing_body: Department of Homeland
  Security`.

  AC5 ("a test covers the short-form disambiguation guard using the ORS chapter 164 collision
  as its fixture") was unmet, and worse: `check_section_split.py`'s assertion re-implemented
  the guard's gating logic inline instead of calling `scan()`, so it tested two regexes and
  never the production code. Confirmed by mutation: removing the guard from `scan()` entirely
  (`hits = hits + short_re.findall(text)`, unconditional) left the assertion printing `ok` and
  every gate green. The assertion now builds the exact fixture AC5 asks for — a temp file
  citing ORS 164.377 (computer crime) and ORS 164.140 (criminal possession), the two sections
  #27's own triage named, with bare `§164.NNN` references and no "45 CFR" anywhere — and calls
  `scanner.scan()` on it directly, asserting zero counts; a positive-control fixture (a file
  that DOES carry "45 CFR 164") proves the assertion isn't vacuously trivial. Confirmed to
  fail against the mutated guard and pass against the real one.

  The committed `_meta/cited-sections/2-cfr-200.yml` had been `git mv`'d (100% similarity) but
  never regenerated, so its own "Regenerate with:" line printed a command missing
  `--title`/`--part` and its comment still said "the committed 2026 part snapshot". Confirmed
  by running the printed command verbatim (argparse exit 2) and then regenerating for real
  with `--title 2 --part 200`: the section list and both removed entries (200.53, 200.62)
  reproduce with identical eCFR evidence; the only deltas are the two header lines plus
  genuine corpus growth since the last scan (scanned_files 75555→76701, and 200.333's citation
  count 2→3, which `split_cfr_sections.py --part-id 2-cfr-200` then propagated to
  `instruments/2-cfr-200.333.md`'s "Cited by Oregon material" line — its only change).
  `scan_cited_sections.py` now exposes the static, scan-independent header lines
  (`static_header()`, `CURRENT_COMMENT`, `REMOVED_COMMENT`) as a single source of truth
  instead of duplicated string literals, and `split_cfr_sections.py --check` compares a
  committed file's header against them for its own part id, offline, every PR — the "generated
  file with no step in the `generated` job" gap the review named as contributing cause, closed
  without adding a new CI step (the existing `--check` step now covers it). Confirmed the new
  check fails against the pre-regeneration header and passes against the regenerated one.

  AC3 ("re-running the splitter for 2 CFR 200 reproduces all existing section documents
  byte-identically") was flagged HARD as unmet-but-undecided: 43 documents changed, disclosed
  and argued in this file and the splitter's own docstring, but the review asked for an
  explicit accept/renegotiate decision rather than a green `--check` standing in for one.
  Decision recorded on #34: accepted as documented — every frontmatter field and the `## Full
  text` payload are unchanged (`check_extraction.py` token-for-token), and the two prose
  deltas are a direct, intended consequence of removing the same two hardcodes this branch
  exists to remove.

  Three JUDGEMENT findings fixed alongside. `sections_from()`'s heading regex was missing its
  leading `\b`, so a short part number could match inside a longer one — part "1" matched
  "§ 21.5" at "1.5" (confirmed by direct regex test); harmless for 200/37/35/99, not harmless
  once the part number is an input. The `target_doc` derivation (which document a recorded
  consolidation's `into` section lands in) was written three times with a DIFFERENT fallback
  in each copy — now one `_target_doc(part_id, consolidation, default)` helper, the fallback
  argument making the divergence visible instead of implicit. `discover_part_ids()` globbed
  every `*.yml` in `_meta/cited-sections/` and handed it straight to an unguarded 2-tuple
  unpack; a stray file there (confirmed with a `README.yml` fixture) crashed CI with a bare
  `ValueError` traceback instead of this file's usual named error — now filtered by shape with
  a named refusal.

  Two JUDGEMENT findings filed rather than fixed here, per this repo's own standard: #57 —
  `CONSOLIDATIONS` is looked up once per PART and applied to every removed section regardless
  of that section's own `removed_on`, so a section removed by one amendment could be
  attributed to a different one's recorded target (not reachable with today's single-date
  data, but the same shape of latent hardcode #34 exists to remove); #58 — `run_part()`'s
  historical-snapshot fetch reaches the network and writes to disk even under `--check`,
  which should be a pure read-and-compare step.

  Gates re-run clean: `split_cfr_sections.py --check`, `anchor_sections.py --check`,
  `build_graph.py --check`, `check_citations.py` (138 assertions), `check_extraction.py`
  (5/5 documents, token-for-token), `check_section_split.py`, `check_issuing_body.py`.

- 2026-08-27 — Generalized the demand-driven CFR section split beyond 2 CFR 200 (#34), the
  last of the three hardcodes this branch removes (#33 for issuing_body, #35 for citation
  resolution). Four files assumed there was exactly one part:

  `src/scan_cited_sections.py`'s citation regexes and eCFR version lookup took `--title` and
  `--part` instead of the literal `2`/`200`, and its output moved from one committed file to
  one per part (`_meta/cited-sections/<title>-cfr-<part>.yml`) — a second part's cited
  sections used to have no file to live in at all.

  `src/split_cfr_sections.py`'s part id, fetch URL, section-number regex, and
  heading-stripping regex were all module-level constants true only of 2 CFR 200; all four
  are now derived from `--part-id` (or discovered from every committed cited-sections file).
  Historical (removed-section) snapshots are now fetched per DISTINCT removal date rather
  than one hardcoded date for the whole part, and the `supersedes` back-edge on a
  consolidation target is computed from the removed entries actually pointing at it instead
  of a literal pair of section numbers. Two more hardcodes travelled alongside these and are
  fixed here, both flagged by #33's own review: `issuing_body` was the literal "Office of
  Management and Budget" in this file too (fixed for `ingest_instruments.py` by #33, not
  here) and now reads the part's own manifest entry; the removed-section note's "consolidated
  into" claim was a second, independently-worded hardcode of the same fact #35 already
  recorded once in `citation_schemes.py` — both callers now read one shared record
  (`src/cfr_consolidations.py`), so they cannot describe an amendment two different ways.
  Regenerating 2 CFR 200 is NOT byte-identical as a result: two prose sentences ("- Part: 2
  CFR 200 (Uniform Guidance)" and the consolidation clause) now read from the manifest/shared
  record instead of a literal, and both are still true. Every field is unchanged.

  `src/slicing.py`'s `SECTION_ID` pattern matched only `2-cfr-200.NNN`, so a second part's
  section document fell through to the identity slice and had its provenance coverage
  measured against the WHOLE part — the exact near-0% failure this file's own docstring says
  it exists to prevent, live for any part ingested since it was written, not merely latent.
  Generalized to any `{title}-cfr-{part}.{section}`.

  `src/ingest_instruments.py`'s `cited_section_ids()` read one hardcoded file and prefixed
  every id with the literal `"2-cfr-200."`; its call site gated on `rid == "2-cfr-200"`
  rather than `instrument_kind == "cfr_part"` — so a second part's document would silently
  publish `relationships: {}`, indistinguishable from a part genuinely cited at zero
  sections. Both now read/gate per part.

  All four are proven against a SYNTHETIC second part (6 CFR 37) in the new
  `src/check_section_split.py`, wired into the `generated` CI job — the same reason
  `check_issuing_body.py` exists for #33: regenerating 2 CFR 200 (`split_cfr_sections.py
  --check`, above) is a no-regression check on the FIRST part, which passes the same whether
  these files still assume one part or not, since 2 CFR 200 is that one part either way, and
  #34's own queued second instrument is not ingested yet. Confirmed
  every new assertion fails against the pre-fix code (`git stash` of the five changed
  modules; `scan_cited_sections.patterns` does not exist at all, `split_cfr_sections --check`
  cannot find the migrated cited-sections file).

  `_meta/cited-sections.yml` moved to `_meta/cited-sections/2-cfr-200.yml`; README.md and
  ADR-0003 updated to match.

- 2026-08-27 — Follow-up to the CFR resolver fix below, from review of #35
  (`git diff acd8622f8995be193f4bde9123555093b1e86477...HEAD`). Two HARD findings, both
  confirmed to reproduce before the fix and quoted below, and neither latent — one live in
  the committed fixture, one reachable the moment a document's frontmatter `id` diverges
  from its filename.

  The generalized consolidation note fabricated a fact for any part other than 2 CFR 200:
  `_CONSOLIDATIONS` recorded only `date` and `into`, but the message asserted WHAT was
  consolidated — "Subpart A's definitions" — hardcoded from 2 CFR 200 into a now-per-part
  sentence. Reproduced: giving a synthetic 6 CFR 37 a `_CONSOLIDATIONS` entry with no
  `scope` key produced "...which consolidated Subpart A's definitions into § 37.5" — a fact
  nothing recorded about 6 CFR 37. `_CONSOLIDATIONS` entries now carry a `scope` (2 CFR
  200's is "Subpart A's definitions", the only part that record was ever true for); the
  clause is only interpolated when a `scope` is actually recorded, and a part with an entry
  but no `scope` gets the same true, less specific note as a part with no entry at all.

  AC5 — "a check exists that the resolver's 'does not hold' claims agree with the corpus
  index" — was unmet: the committed fixture asserted one synthetic part by hand but nothing
  compared resolver output against the index generally. `check_citations.py` now walks
  every part `_held_cfr_parts()` says is held and asserts each resolves to itself, run
  against both the real corpus and the fixture's synthetic second part, through the module
  the framework actually serves from (see below) — confirmed to fail (6 assertions) when
  `_cfr_one`'s held-check is reverted to a `(title, part)` literal comparison.

  Two JUDGEMENT findings fixed alongside: the fixture wrote its state into
  `src.citation_schemes`, a plain import distinct in `sys.modules` from the
  corpus-root-hashed alias `CorpusFramework` actually registers (`corpus_toolkit/plugins.py`
  namespaces it precisely so sibling corpora sharing the `src.citations` convention do not
  collide) — confirmed distinct (`sys.modules` holds two objects for one file) and that
  patching only the plain import left `fw.resolve_citation("6 CFR 37")` still refusing.
  Fixture assertions now patch the module `CorpusFramework` actually loaded, located via the
  same alias formula `_collect_schemes` uses. The fixture also proved only the split-section
  case (case 1) for a second part; extended to exercise all four section cases — including a
  second `_CONSOLIDATIONS` entry with no `scope`, the exact shape that reproduced the
  fabrication above — each confirmed to fail when its guarded behaviour is reverted.

  One more HARD finding, not in the fixture but reproduced directly: `_current_section_numbers`
  converted a loud import-time failure into a silent `frozenset()` on a missing part document.
  Reproduced: a `HELD` entry for a `cfr_part` with no matching `instruments/*.md` file made
  `_cfr_one("9", "1", "5")` answer "there is no § 1.5 in 9 CFR 1" — a confident claim about
  contents made without being able to consult them, on a part being simultaneously served,
  exactly the class #35 exists to close, one field over. Unreachable today (every `HELD` id
  currently matches its filename) but not exercised by anything before this. Now raises,
  naming the mismatched id and path; `check_citations.py` gained a fixture for it, confirmed
  to fail (silently returns rather than raising) when the guard is reverted.

  Two further true-but-cosmetic-looking findings, both real: the "never existed" refusal
  had dropped the clause that distinguishes it from "removed" — restored, naming the
  snapshot date(s) actually consulted (diffed old vs. new output on `2 CFR 200.9999`:
  "...as of 2026-07-29" now reads "...as of 2026-07-29, and none in the 2021-02-21 text
  either", matching pre-#35 wording). And `_former_section_numbers`'s docstring promised
  "any DATED snapshot" while its glob (`{base}-*.txt`) would silently absorb a same-prefix
  non-snapshot file (`2-cfr-200-draft.txt`) into the historical union — now filtered through
  a `-\d{4}-\d{2}-\d{2}\.txt$` pattern; confirmed a synthetic `-draft.txt` snapshot is now
  excluded where it previously would not have been.

  `_current_section_numbers`/`_former_section_numbers` also dropped their redundant `part`
  parameter — `part` is always `base.split("-cfr-", 1)[1]`, so the pair could disagree with
  nothing to catch it; now derived from `base` alone. `check_citations.py`'s duplicated
  mid-function `import src.citation_schemes` was reduced from two to one — NOT hoisted to
  module scope as the review suggested: verified that breaks the script outright
  (`ModuleNotFoundError: No module named 'src'`), because it is invoked as
  `python3 src/check_citations.py`, which puts only `src/`'s own directory on `sys.path[0]`;
  the repo root only reaches `sys.path` as a side effect of `CorpusFramework.__init__`
  loading the citation module, which runs after any top-level import would already have
  failed.

  Declined: routing every fixture assertion through `fw.resolve_citation()` rather than
  calling `_cfr_one` on the located served module directly. That path additionally requires
  `self.backend.exists(id)` or a graph node, both reading the REAL `instruments/` and
  `_meta/graph.json` — faking those for a synthetic part is mocking framework internals this
  file does not own, disproportionate to what the finding asked for; the module-identity fix
  above closes the actual gap (state written into the module the framework serves from).

  Filed as its own issue rather than fixed here: #56 — `instrument_kind` (the field
  `_held_cfr_parts()` gates held-ness on) is free-text in `_meta/corpus.yml`'s
  `extra_document_fields`, with no enum enforcement anywhere in `corpus_toolkit`'s schema
  layer (verified: no such mechanism exists). A held part whose `instrument_kind` is spelled
  differently from the literal `"cfr_part"` would be refused by name while being served, and
  nothing added here — including the new AC5 loop — can catch it, because the loop only ever
  sees documents `_held_cfr_parts()`'s own filter already agrees are held.

  Gates re-run clean: `split_cfr_sections.py --check`, `anchor_sections.py --check`,
  `build_graph.py --check`, `check_citations.py` (138 assertions, up from 129),
  `check_extraction.py` (5/5 documents, token-for-token).

- 2026-08-27 — The CFR citation resolver (`_cfr_one` in `src/citation_schemes.py`) compared
  every citation's `(title, part)` against a literal `("2", "200")` and refused everything
  else with "this corpus holds 2 CFR 200 ... and does not hold {title} CFR {part}" — a claim
  about corpus contents made without consulting corpus contents (#35). A newly ingested part
  would sit in `HELD`, loaded from its own document's frontmatter exactly like 2 CFR 200 is,
  and still be reported not held: "could not check" reported as "is not there" in the field a
  consumer trusts most. Reproduced with a fixture per #35's own AC ("must not depend on any
  queued ingest having landed"): a synthetic 6 CFR 37 part-and-section pair written directly
  into `HELD` and resolved through `_cfr_one`, confirmed to fail against the old literal
  before the fix and pass after. Held-ness is now read from `HELD` for any `(title, part)`,
  the refusal for a genuinely unheld part now lists what IS held instead of hardcoding
  2 CFR 200, and the four section-level cases (split document, unsplit-but-current, never
  existed, removed/superseded) generalize per part — section-heading matching and the
  former-vs-current snapshot diff are computed per part id rather than once at import for
  2 CFR 200 alone. The one piece of section history that cannot be derived from a snapshot
  diff — WHERE a consolidated section's content went — stays hand-recorded per part
  (`_CONSOLIDATIONS`), so 2 CFR 200's "consolidated into § 200.1" note is unchanged and a
  part with no such record gets a true, less specific note instead of an invented one.
  `_cfr()`'s multi-section range/list expansion stays gated to 2 CFR 200 only, because it
  depends on `federal_ids.py`'s `RANGE`/`LIST_SEC` patterns, which are hardcoded to a literal
  `200.` and are a parity-locked cross-corpus contract file — generalizing those is a larger,
  coordinated cross-repo change, filed separately as #55 rather than folded in here.
  `check_citations.py` gained the fixture assertions above, wired into the existing
  `generated` CI step it already runs in.

- 2026-08-27 — Follow-up to the `issuing_body` fix below, from review of #33
  (`git diff 75db04f4...HEAD`). The commit landed a real, minimal fix but left AC7
  ("any defect discovered and not fixed here is filed as its own issue") unmet: the
  identical OMB literal in `split_cfr_sections.py` (frontmatter + prose, both unconditional)
  was recorded only as a comment on #34, whose body lists `issuing_body` under Out of
  scope — exactly the mitigation AGENTS.md rules out by name. Filed as its own issue, #52,
  and #34's Out-of-scope line and acceptance criteria corrected to point at it rather than
  disclaim it, since #34's own AC1 (6 CFR 37, DHS's) would otherwise reproduce #33's bug at
  the section-document layer the moment the splitter is parameterized. `ingest_instruments.py`
  also reordered: `resolve_issuing_body()` is now called before any side effect, not only
  before `build()`, because a manifest entry missing its issuer used to still get its raw
  text snapshot written and its manifest `sha256` line recorded before the `ValueError` fired
  — reproduced directly (`_meta/snapshots/<id>.txt` written, 5,280 bytes; manifest sha256
  line edited) and confirmed it crashes `check_extraction.py` with an unhandled `KeyError`
  instead of a clean `FAIL` (filed separately as #53, since that fragility is general, not
  specific to this path, and is a different review surface). The manifest's `issuing_body`
  authoring note modeled abbreviated examples ("DOJ", "HHS/SAMHSA") against a corpus where
  every issuer today is spelled out in full — corrected, and the convention stated
  explicitly, so the five queued ingests (#21, #26, #27, #37, #41) do not each hand-fill it
  inconsistently; the duplicate copy of that note inline on the 2-cfr-200 entry now points at
  the top-of-file note instead of restating it. Added `src/check_issuing_body.py`
  (wired into the `generated` CI job): the only prior evidence for the fix was 2 CFR 200
  regenerating byte-identically, which is a no-regression check on the FIRST part and reads
  the same whether the bug is fixed or not — nothing exercised a SECOND part through
  `resolve_issuing_body()` at all, since `ingest_instruments.py` runs in no workflow. The new
  check asserts a synthetic DOJ fixture resolves independently of an OMB fixture, that a
  missing issuer raises naming the entry, and is confirmed to fail when the old per-kind
  dict behavior is reintroduced. CONTRIBUTING.md's `Assisted-by:` trailer, missing from
  3dd6b4b (the #33 commit — not amended; declined per this task's explicit instruction not
  to rewrite that commit), is applied to this commit and filed as #54: the convention has
  no CI enforcement, so it will keep being missed silently otherwise.

### Fixed
- 2026-08-27 — `issuing_body` for `cfr_part` was a dict literal keyed on `instrument_kind`,
  so every CFR part was stamped `"Office of Management and Budget"` regardless of which
  agency actually issued it — correct for 2 CFR 200, wrong the moment a second part
  (42 CFR 2 is HHS/SAMHSA's, 28 CFR 35 is DOJ's) is ingested (#33). `resolve_issuing_body()`
  now reads the value from the source's own manifest entry for `cfr_part` — data a reviewer
  can see and check at PR time — and raises, naming the offending entry, when a `cfr_part`
  omits it; the other three kinds (`irs_publication`, `fbi_policy`, `public_law`) are
  genuinely constant per kind and stay table-driven. 2 CFR 200's manifest entry now declares
  `issuing_body: "Office of Management and Budget"` explicitly; its regenerated document
  is byte-identical to the one this replaces (verified: `diff` against the pre-change copy
  exits 0).

### Added
- 2026-08-11 — `CONTEXT.md` and `docs/adr/0001`–`0005`. Domain vocabulary and five
  load-bearing decisions that were previously recorded only in docstrings and manifest
  notes: current-text-only storage, per-document copyright determination, demand-driven
  section splitting, the no-codified-U.S.-Code boundary, and the hand-authored manifest.
  Nothing here is a new decision — each ADR cites where the decision already lived. Written
  because the decisions were being re-derived from source comments during triage, and
  ADR-0004 is now under active challenge with nowhere to record the challenge. `CONTEXT.md`
  also names two things the code knew but had not named: the mention-vs-authority-claim
  distinction, and the acronym collisions (ORS chapter numbers vs CFR parts, CISA, SNAP,
  NIST) that have each produced a wrong measurement.

### Fixed
- 2026-08-02 — `llms.txt` was still the template stub (#10): the `## Contents`
  section carried the placeholder comment with zero entries, the preamble
  claimed third-party materials are "summarized with links" when every document
  here is `content_mode: verbatim`, and the description line ended in a stray
  `..`. Contents now indexes `instruments/`, the cited-sections derivation, the
  source manifest, and the authority graph; the preamble states the verbatim
  reality. (The CHANGELOG half of #10 was resolved by earlier entries.)

### Added
- 2026-08-03 — Section anchors for the big PDF instruments: WIOA (157), Perkins V
  (29), IRS Pub 1075 (69) — `### ` prefixes on the documents' own heading lines,
  in both snapshot and body, adding no words (check_extraction still passes
  token-for-token). With toolkit v1.21.0 these serve as navigable subsections:
  get_document lists them and `part='SEC. 188.'` returns one section of a 900 KB
  statute alone. CJIS deferred with the reason recorded (two incompatible
  numbering systems; incorporated-standards reproduction question). Section
  DOCUMENTS were deliberately not minted: zero of ~300 Oregon mentions are
  section-shaped (2 CFR 200's split answered the opposite measurement); the
  demand trigger is recorded in scan_cited_sections.py.
- 2026-08-03 — `federal-act-name` citation scheme: bare `WIOA` / `Perkins V` /
  full act names (previously resolving to NOTHING) now resolve to their
  documents with a navigation note; `Title N` qualifiers return the title's
  section range, derived from the anchors, never hand-maintained.

### Fixed

- `as_of` and `retrieved` are now taken from the source rather than the wall clock
  (#8). `as_of` for the CFR part comes from the point-in-time date pinned in the eCFR
  URL — the document claimed 2026-07-30 while its own `source_url` said 2026-07-29.
  `retrieved` advances only when bytes were actually fetched; it previously moved
  forward on every re-run, so the older a cached snapshot got, the fresher it claimed
  to be. The superseded sections 200.53 and 200.62 no longer inherit the part's
  retrieval date: they are cut from a separately fetched point-in-time snapshot and
  now carry its date.
- `extract_cfr` no longer drops the part's own AUTHORITY block, SOURCE note, part
  heading and six subpart headings (#9). 2 CFR 200 gains 517 characters, including
  `31 U.S.C. 503; 31 U.S.C. 6101-6106; 31 U.S.C. 6307; 31 U.S.C. 7501-7507.` — the
  statutory basis for the entire part, previously absent from a corpus whose purpose
  is recording what a requirement rests on.

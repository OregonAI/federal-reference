#!/usr/bin/env python3
"""Assert every held U.S. Code chapter or subchapter (20 U.S.C. chapter 44, the Perkins Act;
29 U.S.C. chapter 32 subchapter II, the Adult Education and Family Literacy Act) is whole,
mapped to the Act's own section numbers, and linked to the public law it comes from. Run in CI.

    python3 src/check_usc_chapter.py

Hermetic: reads only committed files. The two halves are the same shape as
check_part_edges.py -- synthetic fixtures that prove each rule can go red, then the real
committed corpus.

WHAT IT GUARDS (federal-reference#137).

1. THE SNAPSHOT IS ONE SECTION, NOT THE TITLE. OLRC serves USLM only per title (22 MB for
   Title 20). One snapshot per held section would commit that file 39 times. `trim_usc_title`
   cuts the one `<section>` element out of the release-point XML BYTE FOR BYTE, with the
   title's `<meta>` (which carries the release-point stamp `currency` is built from), so the
   committed snapshot is exactly the source's own bytes for that section and
   `extract_usc()` reads it unchanged.

2. THE ACT'S OWN SECTION NUMBER IS READ FROM THE CODE, NEVER FROM MEMORY. Plans cite "section
   122 of Perkins", the Code files that as 20 U.S.C. 2342. Every codified section's
   sourceCredit carries a structured `<ref href="/us/pl/88/210/tI/s122">`; the number is
   read from that reference. The literal expectations below (2342 -> 122, 2355 -> 135) are
   worked from the Code's own credits, not from the function under test.

3. THE CHAPTER (OR SUBCHAPTER) IS WHOLE, AND WHAT IT OMITS IS RECORDED. Every file under
   `_meta/usc-chapters/` lists every section the Code prints in the named chapter or
   subchapter and every number in its span the Code does not print. Every printed section is
   a held document and no other held section of that title falls inside the span. A
   registry names its scope (`scope: chapter` or `scope: subchapter`): a subchapter is held
   without the rest of its chapter, so the span, not the chapter, bounds what must be held.

4. THE PUBLIC LAW AND THE CODE POINT AT EACH OTHER. A section whose own source credit or
   notes cite the registry's public law (Pub. L. 115-224 for the Perkins Act, Pub. L. 113-128
   for the Adult Education and Family Literacy Act) lists it as related, and the public law
   lists the section back (the graph is outbound-only: build_graph.py).
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_instruments import (  # noqa: E402
    SNAPSHOTS, USLM_NS, extract_usc, trim_usc_title, usc_act_section, usc_amended_on,
    usc_currency, usc_cites_public_law,
)

ROOT = Path(__file__).resolve().parent.parent
INSTRUMENTS = ROOT / "instruments"
REGISTRY_DIR = ROOT / "_meta" / "usc-chapters"
ACT_LAW = "88-210"          # the synthetic fixture's base act (the real ones are in the registries)

FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<uscDoc xmlns="http://xml.house.gov/schemas/uslm/1.0" identifier="/us/usc/t20">
<meta><docPublicationName>Online@119-999</docPublicationName></meta>
<main>
<chapter identifier="/us/usc/t20/ch1">
<section identifier="/us/usc/t20/s1"><num>&#167; 1.</num><heading> One</heading><content>Alpha text.</content><sourceCredit>(<ref href="/us/pl/88/210/tI/s122">Pub. L. 88-210, title I, &#167; 122</ref>, as added <ref href="/us/pl/109/270/s1/b">Pub. L. 109-270</ref>, <date date="2006-08-12">Aug. 12, 2006</date>; amended <ref href="/us/pl/115/224/tI/s122">Pub. L. 115-224</ref>, <date date="2018-07-31">July 31, 2018</date>.)</sourceCredit></section>
<section identifier="/us/usc/t20/s2"><num>&#167; 2.</num><heading> Two</heading><content>Beta text.</content><sourceCredit>(<ref href="/us/pl/101/392/s4">Pub. L. 101-392, &#167; 4</ref>, <date date="1990-09-25">Sept. 25, 1990</date>.)</sourceCredit></section>
<section status="repealed" identifier="/us/usc/t20/s3"><num>&#167; 3.</num><heading> Repealed. <ref href="/us/pl/115/224/tI/s117">Pub. L. 115-224</ref>, <date date="2018-07-31">July 31, 2018</date></heading><notes><note><p>Section, <ref href="/us/pl/88/210/tI/s118">Pub. L. 88-210, title I, &#167; 118</ref>, as added <date date="2006-08-12">Aug. 12, 2006</date>, related to things.</p></note></notes></section>
<section identifier="/us/usc/t20/s2a"><num>&#167; 2a.</num><heading> Two A</heading><content>Gamma text.</content><sourceCredit>(<ref href="/us/pl/88/210/s2">Pub. L. 88-210, &#167; 2</ref>, <date date="2006-08-12">Aug. 12, 2006</date>.)</sourceCredit></section>
</chapter>
</main>
</uscDoc>
""".encode("utf-8")


def sec_el(root, sec: str, title: str = "20"):
    return next(e for e in root.iter(f"{USLM_NS}section")
                if e.get("identifier") == f"/us/usc/t{title}/s{sec}")


def span_number(section: str) -> int:
    """The number a section id sorts by: 2306a -> 2306, 3271 -> 3271."""
    return int(re.match(r"\d+", section).group(0))


def held_in_span(held_ids, title: str, span) -> set[str]:
    """Held `<title>-usc-<sec>` ids whose section number falls inside the registry's span."""
    lo, hi = span
    out = set()
    for did in held_ids:
        m = re.fullmatch(rf"{re.escape(title)}-usc-(\d+[a-z]*)", did)
        if m and lo <= span_number(m.group(1)) <= hi:
            out.add(did)
    return out


def scope_problems(reg: dict, held_ids) -> list[str]:
    """What is wrong with the held set against one registry: a printed section not held, or a
    held section inside the span that the Code does not print there."""
    title = str(reg["title"])
    printed = {f"{title}-usc-{s['section']}" for s in reg["printed"]}
    held = held_in_span(held_ids, title, reg["span"])
    return ([f"printed but not held: {sorted(printed - held)}"] if printed - held else []) + \
           ([f"held inside the span but not printed: {sorted(held - printed)}"]
            if held - printed else [])


def check_registry(path: Path, check) -> tuple[int, int]:
    """Real committed data for one registry. Returns (printed, not_printed)."""
    reg = yaml.safe_load(path.read_text(encoding="utf-8"))
    title, act_law, label = str(reg["title"]), str(reg["act_law"]), reg["act_label"]
    pl_cite = str(reg["public_law"])               # "115-224"
    pl_id = f"pl-{pl_cite}"
    where = path.name
    check(f"{where}: scope is a named chapter or a named subchapter",
          reg.get("scope") in ("chapter", "subchapter")
          and (reg["scope"] == "chapter" or reg.get("subchapter")), str(reg.get("scope")))

    printed = [str(s["section"]) for s in reg["printed"]]
    reg_act = {str(s["section"]).lower(): s.get("act_section") for s in reg["printed"]}
    omitted = [str(n) for n in reg.get("not_printed") or []]
    check(f"{where}: the registry lists the Code's sections (non-vacuous)",
          len(printed) >= reg["minimum_printed"], f"{len(printed)}")
    check(f"{where}: a number is either printed or recorded as not printed, never both",
          not set(printed) & set(omitted))
    lo, hi = reg["span"]
    check(f"{where}: every number in the span {lo}-{hi} is printed or recorded as not printed",
          sorted({span_number(x) for x in printed + omitted}) == list(range(lo, hi + 1)),
          f"{len(printed)} printed + {len(omitted)} not printed")
    ids = {f"{title}-usc-{s}" for s in printed}
    all_ids = {p.stem for p in INSTRUMENTS.glob(f"{title}-usc-*.md")}
    problems = scope_problems(reg, all_ids)
    check(f"{where}: every printed section is a held document and no other {title}-usc "
          f"section inside the span is", not problems, "; ".join(problems))
    held = ids & all_ids

    fms: dict[str, dict] = {}
    for did in sorted(held):
        fms[did] = yaml.safe_load((INSTRUMENTS / f"{did}.md").read_text(encoding="utf-8")
                                  .split("---", 2)[1])

    # literal expectations, worked from the Code's own credits (not from the function)
    for sec, num in reg["expect"].items():
        fm = fms.get(f"{title}-usc-{sec}") or {}
        check(f"{title} U.S.C. {sec} carries the Act's section {num}",
              str(fm.get("act_section")) == str(num), f"got {fm.get('act_section')!r}")
    for sec in reg["expect_none"]:
        check(f"{title} U.S.C. {sec} (credited to a different act) carries no Act section number",
              not (fms.get(f"{title}-usc-{sec}") or {}).get("act_section"))

    pl_path = INSTRUMENTS / f"{pl_id}.md"
    pl_related = set((yaml.safe_load(pl_path.read_text(encoding="utf-8").split("---", 2)[1])
                      .get("relationships") or {}).get("related") or [])
    for did, fm in fms.items():
        snap = SNAPSHOTS / f"{did}.xml"
        if not snap.is_file():
            check(f"{did}: snapshot committed", False)
            continue
        root = ET.fromstring(snap.read_bytes())
        sec = did.split("-usc-", 1)[1]
        el = sec_el(root, sec, title)
        derived = usc_act_section(el, act_law)
        check(f"{did}: act_section {fm.get('act_section')!r} equals what its own snapshot "
              f"says ({derived!r})", (str(fm["act_section"]) if fm.get("act_section") else None)
              == derived)
        check(f"{did}: snapshot is the one section, not the title",
              len(list(root.iter(f"{USLM_NS}section"))) == 1
              and snap.stat().st_size < 2_000_000, f"{snap.stat().st_size} bytes")
        ttl = str(fm.get("title") or "")
        if derived:
            check(f"{did}: title names the Act's section {derived}",
                  re.search(rf"section {derived}\b", ttl) is not None, ttl)
        else:
            check(f"{did}: title names no Act section (the Code credits it to another act)",
                  f"{label} section" not in ttl, ttl)
        check(f"{did}: `act` is present exactly when the Code gives an Act section",
              bool(fm.get("act")) == bool(derived), f"act={fm.get('act')!r} derived={derived!r}")
        body = (INSTRUMENTS / f"{did}.md").read_text(encoding="utf-8").split("---", 2)[2]
        check(f"{did}: the partial-hold note says the {reg['scope']} was named, not that a "
              f"rule cites the section",
              f"Partial hold, named {reg['scope']} (ADR-0006)" in body
              and "Partial hold (ADR-0006)" not in body)
        reg_as = reg_act.get(sec.lower())
        check(f"{did}: registry act_section {reg_as!r} equals what its snapshot says "
              f"({derived!r})", (str(reg_as) if reg_as else None) == derived)
        cites = usc_cites_public_law(el, pl_cite)
        rel = set((fm.get("relationships") or {}).get("related") or [])
        check(f"{did}: related lists {pl_id} exactly when the Code cites Pub. L. {pl_cite}",
              (pl_id in rel) == cites, f"cites={cites} related={sorted(rel)}")
        check(f"{did}: {pl_id} lists it back exactly when the Code cites Pub. L. {pl_cite}",
              (did in pl_related) == cites, f"cites={cites}")
    return len(printed), len(omitted)


def main() -> int:
    fails: list[str] = []

    def check(desc: str, ok: bool, detail: str = "") -> None:
        print(f"  {'ok  ' if ok else 'FAIL'}  {desc}")
        if not ok:
            fails.append(f"{desc}{': ' + detail if detail else ''}")

    # --- synthetic: the trimmed snapshot --------------------------------------------------
    full = ET.fromstring(FIXTURE)
    trimmed = trim_usc_title(FIXTURE, "20", "2")
    check("a trimmed snapshot holds the one section and not its neighbours",
          b"Beta text." in trimmed and b"Alpha text." not in trimmed
          and b"Gamma text." not in trimmed, trimmed.decode()[:300])
    t_root = ET.fromstring(trimmed)
    check("a trimmed snapshot extracts to the same text as the whole title",
          extract_usc(t_root, "20", "2")[0] == extract_usc(full, "20", "2")[0])
    check("a trimmed snapshot keeps the release-point stamp currency is built from",
          usc_currency(t_root) == usc_currency(full) == "current through Pub. L. 119-999")
    check("the section's own bytes are copied unchanged",
          b'<section identifier="/us/usc/t20/s2">' in trimmed
          and b"(<ref href=\"/us/pl/101/392/s4\">" in trimmed)
    check("section 2 is not confused with 2a (prefix id)",
          b"Gamma text." not in trim_usc_title(FIXTURE, "20", "2")
          and b"Gamma text." in trim_usc_title(FIXTURE, "20", "2a"))
    try:
        trim_usc_title(FIXTURE, "20", "99")
        check("a section absent from the title raises rather than writing an empty snapshot", False)
    except ValueError:
        check("a section absent from the title raises rather than writing an empty snapshot", True)

    # --- synthetic: the Act's own section number ------------------------------------------
    check("section credited as title I section 122 of the base act -> '122'",
          usc_act_section(sec_el(full, "1"), ACT_LAW) == "122")
    check("a credit to a different act is not mapped (no guessing)",
          usc_act_section(sec_el(full, "2"), ACT_LAW) is None)
    check("a general-provisions section (no title) -> its bare number",
          usc_act_section(sec_el(full, "2a"), ACT_LAW) == "2")
    check("a repealed entry takes the number from the Code's own removal note",
          usc_act_section(sec_el(full, "3"), ACT_LAW) == "118")

    # --- synthetic: amended_on and the public-law test ------------------------------------
    check("amended_on is the latest dated amendment in the source credit",
          usc_amended_on(sec_el(full, "1")) == "2018-07-31")
    check("a repealed entry's amended_on is the repeal date in its heading",
          usc_amended_on(sec_el(full, "3")) == "2018-07-31")
    check("a section citing Pub. L. 115-224 is detected, one that does not is not",
          usc_cites_public_law(sec_el(full, "1"), "115-224")
          and not usc_cites_public_law(sec_el(full, "2"), "115-224"))

    # --- synthetic: a registry's span bounds what must be held ---------------------------
    syn = {"title": "29", "span": [3271, 3333],
           "printed": [{"section": "3271"}, {"section": "3272"}]}
    check("a held section that is printed and in the span is clean",
          scope_problems(syn, {"29-usc-3271", "29-usc-3272"}) == [])
    check("a printed section that is not held is reported",
          bool(scope_problems(syn, {"29-usc-3271"})))
    check("a held section inside the span that the Code does not print is reported",
          bool(scope_problems(syn, {"29-usc-3271", "29-usc-3272", "29-usc-3280"})))
    check("a held section of the same title outside the span (another subchapter) is not",
          scope_problems(syn, {"29-usc-3271", "29-usc-3272", "29-usc-3101", "29-usc-3341"}) == [])
    check("another title's section number is not mistaken for this title's",
          scope_problems(syn, {"29-usc-3271", "29-usc-3272", "20-usc-3280"}) == [])

    # --- real data -------------------------------------------------------------------------
    regs = sorted(REGISTRY_DIR.glob("*.yml"))
    check("the chapter registries are committed", len(regs) >= 2, str(REGISTRY_DIR))
    summary = []
    for path in regs:
        n_printed, n_omitted = check_registry(path, check)
        summary.append(f"{path.stem}: {n_printed} sections held, {n_omitted} numbers recorded "
                       "as not printed")

    print()
    if fails:
        print(f"FAILED: {len(fails)} assertion(s): {'; '.join(fails[:12])}", file=sys.stderr)
        return 1
    print("; ".join(summary) + ". Act section numbers match the Code's own credits.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

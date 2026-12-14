#!/usr/bin/env python3
"""Assert the held U.S. Code chapter (20 U.S.C. chapter 44, the Perkins Act) is whole, mapped
to the Act's own section numbers, and linked to the public law that amended it. Run in CI.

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

3. THE CHAPTER IS WHOLE, AND WHAT IT OMITS IS RECORDED. `_meta/usc-chapters/20-usc-ch44.yml`
   lists every section the Code prints in the chapter and every number in the span the Code
   does not print. Every printed section is a held document and the reverse.

4. THE PUBLIC LAW AND THE CODE POINT AT EACH OTHER. A section whose own source credit or
   notes cite Pub. L. 115-224 lists `pl-115-224` as related, and pl-115-224 lists the section
   back (the graph is outbound-only: build_graph.py).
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
REGISTRY = ROOT / "_meta" / "usc-chapters" / "20-usc-ch44.yml"
ACT_LAW = "88-210"          # the base act the Perkins Act's sections are numbered in
PUBLIC_LAW = "pl-115-224"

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


def sec_el(root, sec: str):
    return next(e for e in root.iter(f"{USLM_NS}section")
                if e.get("identifier") == f"/us/usc/t20/s{sec}")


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

    # --- real data -------------------------------------------------------------------------
    reg = yaml.safe_load(REGISTRY.read_text(encoding="utf-8")) if REGISTRY.is_file() else None
    check("the chapter registry is committed", reg is not None, str(REGISTRY))
    if reg is None:
        print()
        print(f"FAILED: {len(fails)} assertion(s): {'; '.join(fails)}", file=sys.stderr)
        return 1

    printed = [str(s["section"]) for s in reg["printed"]]
    reg_act = {str(s["section"]).lower(): s.get("act_section") for s in reg["printed"]}
    omitted = [str(n) for n in reg.get("not_printed") or []]
    check("the registry lists the Code's sections (non-vacuous)", len(printed) >= 39,
          f"{len(printed)}")
    check("a number is either printed or recorded as not printed, never both",
          not set(printed) & set(omitted))
    ids = {f"20-usc-{s}" for s in printed}
    held = {p.stem for p in INSTRUMENTS.glob("20-usc-23*.md")} | \
           {p.stem for p in INSTRUMENTS.glob("20-usc-24*.md")}
    check("every printed section is a held document and no other 20-usc-23xx/24xx is",
          held == ids, f"missing {sorted(ids - held)} extra {sorted(held - ids)}")

    fms: dict[str, dict] = {}
    for did in sorted(ids & held):
        fms[did] = yaml.safe_load((INSTRUMENTS / f"{did}.md").read_text(encoding="utf-8")
                                  .split("---", 2)[1])

    # literal expectations, worked from the Code's own credits (not from the function)
    for sec, num in (("2342", "122"), ("2355", "135")):
        fm = fms.get(f"20-usc-{sec}") or {}
        check(f"20 U.S.C. {sec} carries the Act's section {num}",
              str(fm.get("act_section")) == num, f"got {fm.get('act_section')!r}")
    check("20 U.S.C. 2308 (credited to a different act) carries no Act section number",
          not (fms.get("20-usc-2308") or {}).get("act_section"))

    pl_path = INSTRUMENTS / f"{PUBLIC_LAW}.md"
    pl_related = set((yaml.safe_load(pl_path.read_text(encoding="utf-8").split("---", 2)[1])
                      .get("relationships") or {}).get("related") or [])
    for did, fm in fms.items():
        snap = SNAPSHOTS / f"{did}.xml"
        if not snap.is_file():
            check(f"{did}: snapshot committed", False)
            continue
        root = ET.fromstring(snap.read_bytes())
        sec = did.split("-usc-", 1)[1]
        el = sec_el(root, sec)
        derived = usc_act_section(el, ACT_LAW)
        check(f"{did}: act_section {fm.get('act_section')!r} equals what its own snapshot "
              f"says ({derived!r})", (str(fm["act_section"]) if fm.get("act_section") else None)
              == derived)
        check(f"{did}: snapshot is the one section, not the title",
              len(list(root.iter(f"{USLM_NS}section"))) == 1
              and snap.stat().st_size < 2_000_000, f"{snap.stat().st_size} bytes")
        title = str(fm.get("title") or "")
        if derived:
            check(f"{did}: title names the Act's section {derived}",
                  re.search(rf"section {derived}\b", title) is not None, title)
        else:
            check(f"{did}: title names no Act section (the Code credits it to another act)",
                  "Perkins Act section" not in title, title)
        check(f"{did}: `act` is present exactly when the Code gives an Act section",
              bool(fm.get("act")) == bool(derived), f"act={fm.get('act')!r} derived={derived!r}")
        reg_as = reg_act.get(sec.lower())
        check(f"{did}: registry act_section {reg_as!r} equals what its snapshot says "
              f"({derived!r})", (str(reg_as) if reg_as else None) == derived)
        cites = usc_cites_public_law(el, "115-224")
        rel = set((fm.get("relationships") or {}).get("related") or [])
        check(f"{did}: related lists {PUBLIC_LAW} exactly when the Code cites Pub. L. 115-224",
              (PUBLIC_LAW in rel) == cites, f"cites={cites} related={sorted(rel)}")
        check(f"{did}: {PUBLIC_LAW} lists it back exactly when the Code cites Pub. L. 115-224",
              (did in pl_related) == cites, f"cites={cites}")

    print()
    if fails:
        print(f"FAILED: {len(fails)} assertion(s): {'; '.join(fails[:12])}", file=sys.stderr)
        return 1
    print(f"20 U.S.C. chapter 44: {len(printed)} sections held, {len(omitted)} numbers "
          "recorded as not printed, Act section numbers match the Code's own credits.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

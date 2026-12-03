#!/usr/bin/env python3
"""Assert check_source_urls.py stops by its own deadline and reports the rest as not checked.

    python3 src/check_source_urls_deadline.py

Hermetic: a fake fetcher and a fake clock, no network. WHY (#122): the scheduled job was
cancelled by its timeout (615 s of 600 s) and went red with no dead link. A job killed
mid-run reports nothing; a script that reaches its own deadline can say which URLs it did
not get to, and per this repo's inconclusive rule that is green plus a `::warning`.
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_source_urls as c  # noqa: E402


def run(urls, codes, deadline_s):
    """codes: url -> status, or an Exception to raise. Each fetch costs 10 fake seconds."""
    t = [0.0]
    seen = []

    def fetch(url, timeout):
        seen.append((url, timeout))
        t[0] += 10
        v = codes.get(url, 200)
        if isinstance(v, Exception):
            raise v
        return v

    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        rc = c.main(urls=urls, fetch=fetch, clock=lambda: t[0], deadline_s=deadline_s)
    return rc, out.getvalue(), seen


def main() -> int:
    fails: list[str] = []

    def check(desc, ok):
        print(f"  {'ok  ' if ok else 'FAIL'}  {desc}")
        if not ok:
            fails.append(desc)

    urls = {f"https://example.test/{i}": [f"d{i}"] for i in range(10)}

    rc, out, seen = run(urls, {}, deadline_s=35)
    check("stops fetching once the deadline passes", len(seen) == 4)
    check("unchecked URLs are green, not red", rc == 0)
    check("unchecked URLs reported with a ::warning", "::warning" in out and "6" in out)
    check("never claims every URL is reachable after a partial run",
          "Every source_url this corpus publishes is reachable" not in out)
    # A request started just before the deadline must get the full per-request timeout.
    # Shortening it to the time left would turn a healthy-but-slow URL into a timeout,
    # i.e. into a "dead link" the deadline itself manufactured. scheduled.yml's
    # timeout-minutes covers the deadline plus one full request.
    check("a request started before the deadline keeps the full 90 s timeout",
          all(t == 90 for _, t in seen))

    rc, out, seen = run(urls, {}, deadline_s=None)
    check("no deadline: every URL is fetched", len(seen) == 10 and rc == 0)
    check("no deadline: no warning, success line kept",
          "::warning" not in out and "Every source_url this corpus publishes is reachable" in out)

    bad = {"https://example.test/1": 404}
    rc, out, _ = run(urls, bad, deadline_s=35)
    check("a real dead link before the deadline still fails", rc == 1)

    rc, out, _ = run(urls, {"https://example.test/0": OSError("boom")}, deadline_s=35)
    check("an unreachable URL before the deadline still fails", rc == 1)

    if fails:
        print(f"\n{len(fails)} assertion(s) failed", file=sys.stderr)
        return 1
    print("\nAll deadline assertions hold.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Workarounds

Things in this repository that exist only because something upstream is broken or missing. Each entry says what to run to find out whether it is still needed, and what makes it removable. A permanent choice that differs from the obvious route belongs in a `DEVIATIONS.md`, not on this list

Rules for this file: one entry per workaround, and every entry carries a mechanical removal check, a command whose output decides it, never a date

---

## Zotero MCP taken from its upstream flake with its own nixpkgs

**Where:** the `zotero-mcp-upstream` input and the `zotero-mcp` package in `flake.nix`, the `zotero-mcp` check, and `programs.papers.zotero` in `nix/home-module.nix`. The input has no `inputs.nixpkgs.follows`, so `flake.lock` carries a second nixpkgs entry, `nixpkgs_2`. This is the one exception to the shared nixpkgs pin, and it covers every system the flake declares

**Symptom it prevents:** building Zotero MCP against this repository's nixpkgs fails with `Refusing to evaluate package 'python3.14-fastmcp-slim-3.4.7' ... broken: This package is broken.` That nixpkgs carries `mcp` 2.x, and `fastmcp-slim` marks itself broken when `mcp >= 2`. The upstream flake pins nixpkgs `02c087f` with `mcp` 1.x, so its package builds without a flag override

**Why it happens:** FastMCP 3.x declares `mcp<2.0,>=1.24.0` in its `mcp` extra. The upstream package depends on nixpkgs' `fastmcp` and offers no overlay for the SDK version. Upgrading the whole nixpkgs input does not fix this: current `nixos-unstable` still has `fastmcp` 3.4.7 and `mcp` 2.x

**Why this works:** `zotero-mcp-upstream.packages.<system>.zotero-mcp` is used as it is, with the Python environment that its own flake builds. The Home Manager module registers its binary as a stdio server and sets `ZOTERO_NO_CLAUDE=1`, so the server does not read another client's configuration. No `broken` or `insecure` flag is bypassed, because the native nixpkgs revision carries neither mark

**What this does not fix:** [GHSA-7xgj-8392-5q4r](https://github.com/advisories/GHSA-7xgj-8392-5q4r) affects FastMCP 3.4.7, which the upstream nixpkgs still resolves. The advisory is fixed in FastMCP 3.4.10. The module starts the server over stdio, not HTTP. The transport does not restrict writes. The server can write if Zotero grants it write access

**Rejected alternative:** pin FastMCP 3.4.10 as a separate flake input and override `fastmcp` and `fastmcp-slim` in the upstream package. It removes the advisory, but adds a second source tree that needs its own version bump on every FastMCP release

**Removal check:**

```sh
nix eval --raw --impure --expr 'let f = builtins.getFlake ("git+file://" + toString ./.); p = f.inputs.zotero-mcp-upstream.inputs.nixpkgs.legacyPackages.x86_64-linux.python3Packages; in p.fastmcp.version'
```

Prints 3.4.10 or later -> the upstream flake has the patched FastMCP: bump `zotero-mcp-upstream` to that release and remove this entry. Prints 3.4.7 -> keep it

**Upstream:** [GHSA-7xgj-8392-5q4r](https://github.com/advisories/GHSA-7xgj-8392-5q4r), fixed in FastMCP 3.4.10; not reported to [54yyyu/zotero-mcp](https://github.com/54yyyu/zotero-mcp) yet

---

## Semantic Scholar failures patched into `paper-search-mcp`

**Where:** `nix/package.nix`, `patches`: a `fetchpatch` of the commit behind [openags/paper-search-mcp#115](https://github.com/openags/paper-search-mcp/pull/115), limited to `paper_search_mcp/`, so the tests it also touches, which the PyPI release does not ship, stay out. The install without Nix in the README takes the PyPI release as it is, so it answers zero for a refusal until a release carries the fix

**Symptom it prevents:** `search_papers` with `semantic` among its sources answers `"semantic": 0` and an empty `errors` map when Semantic Scholar refused the request (rate limited after every retry, an HTTP error, a network error), which is the same answer as a query that matched nothing. The anonymous pool is throttled at busy hours, so without the patch a zero from `semantic` says nothing. With it, the refusal lands in `errors["semantic"]`, and `search_semantic` fails as a tool call instead of returning an empty list

**Why it happens:** `SemanticSearcher.request_api()` does tell the failures apart, and `search()` logs the failure and returns `[]`; `search_papers` records a source's error only when its searcher raises

**Removal check:**

```sh
# prints a count above 0 once the latest PyPI release ships the fix: then bump version and
# hash in nix/package.nix to that release, and drop patches and this entry. It fails
# rather than printing 0 when the sdist has no semantic.py, since a renamed module is not
# the same answer as an unfixed one
# (Python rather than jq and tar: GNU tar needs --wildcards here, and bsdtar rejects it)
v=$(curl -s https://pypi.org/pypi/paper-search-mcp/json | python3 -c 'import json, sys; print(json.load(sys.stdin)["info"]["version"])')
curl -s "https://pypi.org/pypi/paper-search-mcp/$v/json" \
  | python3 -c 'import json, sys; print(next(u["url"] for u in json.load(sys.stdin)["urls"] if u["packagetype"] == "sdist"))' \
  | xargs curl -sL \
  | python3 -c 'import sys, tarfile; t = tarfile.open(fileobj=sys.stdin.buffer, mode="r|gz"); c = [t.extractfile(m).read().count(b"SemanticScholarRequestError") for m in t if m.name.endswith("/academic_platforms/semantic.py")]; sys.exit("no academic_platforms/semantic.py in the sdist") if not c else print(sum(c))'
```

**Upstream:** [openags/paper-search-mcp#115](https://github.com/openags/paper-search-mcp/pull/115), merged

---

## PMC full text read by `skills/papers/tools/pmc_text.py`, not by the server

**Where:** `skills/papers/tools/pmc_text.py` and `tests/test_pmc_text.py`; the first rung of the ladder and the `PMC_ID` and `PMC_TEXT` placeholders in `skills/papers/references/reader.md`; the PMC paragraph of "Full text" in `skills/papers/references/sources.md`

**Symptom it prevents:** a biomedical paper with an open-access copy in PMC is digested from its abstract, or not at all. `read_pubmed_paper` returns a fixed note that PubMed has no text. The server's `pmc` and `europepmc` downloads ask `https://www.ncbi.nlm.nih.gov/pmc/articles/<PMCID>/pdf/` and Europe PMC's `?pdf=render` link, and both answer with HTML: a bot check with status 200, and a 403

**Why it happens:** `PubMedSearcher.read_paper()` returns its message without a request. PMC's article pages are for a browser, and PMC publishes its open-access articles for programs as a separate dataset on AWS, `pmc-oa-opendata`, which the server does not use

**Removal check:**

```sh
# prints a byte count far above the 207 of the note once the server reads PubMed through
# PMC: then drop skills/papers/tools/pmc_text.py, its test and its gate step, the ladder's first rung
# and its placeholders, and this entry. PMID 32015507 is an open-access article in PMC
nix develop -c paper-search read pubmed 32015507 -o "$(mktemp -d)" 2>/dev/null | wc -c
```

**Upstream:** [openags/paper-search-mcp#151](https://github.com/openags/paper-search-mcp/pull/151), open: the server reads PubMed, PMC and Europe PMC through the same dataset

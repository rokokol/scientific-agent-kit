#!/usr/bin/env python3
"""Report publication notices and direct citation links for one DOI"""

import argparse
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from urllib.parse import quote, urlencode

from paper_doi import doi_from

CROSSREF = "https://api.crossref.org/works"
OPENALEX = "https://api.openalex.org/works"
AGENT = "scientific-agent-kit trace.py (https://github.com/rokokol/scientific-agent-kit)"
TIMEOUT = 20
DEFAULT_LIMIT = 20
MAX_LIMIT = 100


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def work_id(value):
    if isinstance(value, str) and re.fullmatch(r"https://openalex\.org/W[0-9]+", value):
        return value
    return None


def count_from(value):
    return value if type(value) is int and value >= 0 else None


def request_json(source, url, key=None):
    info = {"source": source, "url": url, "checked_at": timestamp(), "http_status": None}
    target = url
    if key:
        target += ("&" if "?" in url else "?") + urlencode({"api_key": key})
    request = urllib.request.Request(target, headers={"User-Agent": AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            info["http_status"] = response.status
            data = json.load(response)
    except urllib.error.HTTPError as error:
        error.close()
        info.update(http_status=error.code, outcome="not_found" if error.code == 404 else "http_error")
    except (OSError, http.client.HTTPException):
        info["outcome"] = "network_error"
    except (ValueError, RecursionError):
        info["outcome"] = "invalid_response"
    else:
        if isinstance(data, dict):
            info["outcome"] = "ok"
            return info, data
        info["outcome"] = "invalid_response"
    return info, None


def crossref_notices(record, field, gaps):
    entries = record.get(field, [])
    if not isinstance(entries, list):
        entries = [None]
    result = []
    for entry in entries:
        if not isinstance(entry, dict):
            gaps.add("invalid_notice_metadata")
            continue
        doi = doi_from(entry.get("DOI"))
        kind = entry.get("type")
        if not isinstance(kind, str) or not kind.strip():
            kind = None
        if not doi or not kind:
            gaps.add("invalid_notice_metadata")
        updated = entry.get("updated")
        dates = updated.get("date-parts") if isinstance(updated, dict) else None
        date = dates[0] if isinstance(dates, list) and dates else None
        if not isinstance(date, list) or not 1 <= len(date) <= 3 or any(type(n) is not int for n in date):
            date = None
        row = {"field": field, "doi": doi, "type": kind, "date_parts": date}
        for name in ("label", "source", "record-id"):
            if isinstance(entry.get(name), str):
                row[name] = entry[name]
        result.append(row)
    return result


def publication_status(doi, requests):
    info, body = request_json("Crossref", f"{CROSSREF}/{quote(doi, safe='')}")
    requests["crossref"] = info
    record = body.get("message") if body is not None else None
    if body is not None:
        if not isinstance(record, dict) or body.get("status") != "ok":
            info["outcome"] = "invalid_response"
        elif doi_from(record.get("DOI")) != doi:
            info["outcome"] = "doi_mismatch"
    gaps = set()
    notices, updates = [], []
    if info["outcome"] != "ok":
        outcome = "not_checked"
        gaps.add("crossref_record_unavailable")
    else:
        notices = crossref_notices(record, "updated-by", gaps)
        updates = crossref_notices(record, "update-to", gaps)
        if any(row["doi"] or row["type"] for row in notices):
            outcome = "notice_found"
        elif gaps:
            outcome = "indeterminate"
        else:
            outcome = "no_notice_found"
    return {
        "outcome": outcome,
        "request": "crossref",
        "notices": notices,
        "updates_other_works": updates,
        "openalex_retraction_flag": None,
        "gaps": sorted(gaps),
        "ambiguities": [],
    }


def direction(limit, request):
    return {
        "limit": limit,
        "request": request,
        "indexed_count": None,
        "truncated": None,
        "edges": [],
        "gaps": [],
    }


def collect_edges(direction, rows, indexed_count, root, incoming):
    direction["indexed_count"] = indexed_count
    if not isinstance(rows, list):
        direction["gaps"].append("edge_list_unavailable")
        return
    edges = direction["edges"]
    gaps = direction["gaps"]
    limit = direction["limit"]
    if indexed_count is None:
        gaps.append("index_count_unavailable")
    elif indexed_count < len(rows):
        gaps.append("count_smaller_than_response")
    elif indexed_count > len(rows) and (len(rows) < limit or not incoming):
        gaps.append("count_larger_than_response")
    if len(rows) > limit or (incoming and len(rows) == limit and indexed_count is not None and indexed_count > limit):
        direction["truncated"] = True
    elif indexed_count == len(rows):
        direction["truncated"] = False
    if direction["truncated"]:
        gaps.append("result_limit")
    seen = set()
    for row in rows[:limit]:
        identifier = row.get("id") if isinstance(row, dict) else None
        other = work_id(identifier if incoming else row)
        if not other or other == root or other in seen:
            if "duplicate_or_invalid_edge" not in gaps:
                gaps.append("duplicate_or_invalid_edge")
            continue
        seen.add(other)
        citing, cited = (other, root) if incoming else (root, other)
        edge = {"citing": citing, "cited": cited}
        if incoming:
            title = row.get("title")
            edge.update(doi=doi_from(row.get("doi")), title=title if isinstance(title, str) else None,
                        year=count_from(row.get("publication_year")))
        edges.append(edge)


def citation_graph(doi, limit, requests, key):
    outgoing = direction(limit, "openalex_work")
    incoming = direction(limit, "openalex_citing")
    graph = {"work_id": None, "work_cited_by_count": None, "outgoing": outgoing, "incoming": incoming}
    url = f"{OPENALEX}/https://doi.org/{quote(doi, safe='/')}"
    url += "?" + urlencode({"select": "id,doi,referenced_works,referenced_works_count,cited_by_count,is_retracted"})
    info, work = request_json("OpenAlex", url, key)
    requests["openalex_work"] = info
    root = None
    if work is not None:
        if doi_from(work.get("doi")) != doi:
            info["outcome"] = "doi_mismatch"
        else:
            root = work_id(work.get("id"))
            if root is None:
                info["outcome"] = "invalid_response"
    if root is None:
        for result in (outgoing, incoming):
            result["gaps"].append("index_work_unavailable")
        return graph, None
    graph["work_id"] = root
    graph["work_cited_by_count"] = count_from(work.get("cited_by_count"))
    collect_edges(outgoing, work.get("referenced_works"), count_from(work.get("referenced_works_count")), root, False)
    query = urlencode({"filter": "cites:" + root.rsplit("/", 1)[-1], "per-page": limit, "page": 1,
                       "select": "id,doi,title,publication_year"})
    info, page = request_json("OpenAlex", f"{OPENALEX}?{query}", key)
    requests["openalex_citing"] = info
    if page is None:
        incoming["gaps"].append("citation_query_unavailable")
    else:
        meta = page.get("meta")
        indexed = count_from(meta.get("count")) if isinstance(meta, dict) else None
        collect_edges(incoming, page.get("results"), indexed, root, True)
        reported = graph["work_cited_by_count"]
        if indexed is not None and reported is not None and indexed != reported:
            incoming["gaps"].append("work_and_filter_counts_differ")
    flag = work.get("is_retracted")
    return graph, flag if isinstance(flag, bool) else None


def trace(doi, limit, key=None):
    started = timestamp()
    requests = {}
    publication = publication_status(doi, requests)
    graph, flag = citation_graph(doi, limit, requests, key)
    publication["openalex_retraction_flag"] = flag
    if flag is None:
        publication["gaps"].append("openalex_retraction_flag_unavailable")
    types = {row["type"].strip().lower() for row in publication["notices"] if row["type"]}
    if flag is False and "retraction" in types:
        publication["ambiguities"].append("retraction_signals_differ")
    if flag is True and "retraction" not in types and publication["outcome"] != "not_checked":
        publication["ambiguities"].append("openalex_flag_without_crossref_retraction_notice")
    return {
        "doi": doi,
        "checked_at": started,
        "publication_status": publication,
        "citations": graph,
        "requests": requests,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check Crossref notices and direct OpenAlex citation links for one DOI. Write JSON to stdout.",
        epilog="Set OPENALEX_API_KEY to use a key. Exit 0 for usable checks, 1 for failed or incomplete checks, "
               "and 2 for invalid arguments. Exit 0 does not certify publication status or citation coverage.",
    )
    parser.add_argument("doi", metavar="DOI", help="bare DOI, doi: prefix, or doi.org URL")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT, metavar="N",
                        help=f"maximum edges per direction, 1 to {MAX_LIMIT} (default: %(default)s)")
    args = parser.parse_args(argv)
    doi = doi_from(args.doi)
    if doi is None:
        parser.error("enter a DOI or doi.org URL")
    if not 1 <= args.limit <= MAX_LIMIT:
        parser.error(f"--limit must be between 1 and {MAX_LIMIT}")
    result = trace(doi, args.limit, os.environ.get("OPENALEX_API_KEY"))
    json.dump(result, sys.stdout, indent=2)
    print()
    if any(info["outcome"] != "ok" for info in result["requests"].values()):
        return 1
    if result["publication_status"]["gaps"]:
        return 1
    failed_edges = {
        "edge_list_unavailable", "duplicate_or_invalid_edge", "index_count_unavailable",
        "count_smaller_than_response", "count_larger_than_response",
    }
    return int(any(failed_edges.intersection(result["citations"][key]["gaps"]) for key in ("incoming", "outgoing")))


if __name__ == "__main__":
    sys.exit(main())

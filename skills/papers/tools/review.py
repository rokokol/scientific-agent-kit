import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from paper_doi import doi_from

FIELDS = {
    "search": ("id source date query", "filters pages hits gap"),
    "record": (
        "id search title edition",
        "doi authors year source_id library attachment url",
    ),
    "decision": ("record stage decision reviewer", "reason target report studies"),
    "evidence": (
        "id record study claim location result uncertainty comparison limits",
        "sample outcome attachment",
    ),
}


def require(row, key):
    value = row.get(key)
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{key}: expected nonempty text without outer spaces")
    return value


def validate(row):
    if not isinstance(row, dict):
        raise TypeError("expected an event object")
    event = require(row, "event")
    if event not in FIELDS:
        raise ValueError(f"unknown event: {event}")
    required, optional = (part.split() for part in FIELDS[event])
    unknown = set(row).difference(required, optional, ["event"])
    if unknown:
        raise ValueError(f"unknown fields: {sorted(unknown)}")
    for key in required + [k for k in optional if k in row and k != "studies"]:
        require(row, key)
    if event == "search":
        date.fromisoformat(row["date"])
    return event


def normalized(value):
    return " ".join(value.casefold().split())


def candidates(records, decisions):
    anchors = {}
    for key, row in records.items():
        current = decisions.get(key, {})
        if current.get("decision") == "duplicate":
            continue
        doi = doi_from(row.get("doi"))
        title = normalized(row["title"])
        keys = [("title", title)]
        if doi:
            keys.append(("doi", doi))
            if (
                row.get("authors")
                and row.get("year")
                and normalized(row["edition"]) != "unknown"
            ):
                keys.insert(
                    0,
                    (
                        "exact",
                        doi,
                        title,
                        normalized(row["authors"]),
                        row["year"],
                        row["edition"],
                    ),
                )
        matches = {}
        for fingerprint in keys:
            target = anchors.setdefault(fingerprint, key)
            if target != key:
                matches.setdefault(target, fingerprint[0])
        for target, match in matches.items():
            yield {
                "record": key,
                "target": target,
                "kind": "exact" if match == "exact" else "inspect",
            }


class Review:
    def __init__(self):
        self.searches = {}
        self.records = {}
        self.decisions = {}
        self.history = []
        self.evidence = {}
        self.superseded = []
        self.targets = Counter()
        self.reports = {}

    def apply(self, row):
        kind = validate(row)
        if kind == "decision":
            self.decide(row)
            return
        key = row["id"]
        table = {
            "search": self.searches,
            "record": self.records,
            "evidence": self.evidence,
        }[kind]
        if key in table or (kind == "evidence" and key in self.superseded):
            raise ValueError(f"duplicate id: {key}")
        if kind == "record" and row["search"] not in self.searches:
            raise ValueError("unknown search")
        if kind == "evidence":
            decision = self.decisions.get(row["record"], {})
            if decision.get("decision") != "included":
                raise ValueError("evidence requires an included record")
            if row["study"] not in decision["studies"]:
                raise ValueError("study absent from report")
            row = dict(
                row,
                report=decision["report"],
                edition=self.records[row["record"]]["edition"],
            )
        table[key] = row

    def decide(self, row):
        key, stage, choice = row["record"], row["stage"], row["decision"]
        if key not in self.records:
            raise ValueError("unknown record")
        if stage not in ("initial", "full") or choice not in (
            "pending",
            "excluded",
            "included",
            "not retrieved",
            "duplicate",
        ):
            raise ValueError("unknown stage or decision")
        if choice in ("included", "not retrieved") and stage != "full":
            raise ValueError("expected full stage")
        old = self.decisions.get(key, {})
        if old or choice in ("excluded", "not retrieved", "duplicate"):
            require(row, "reason")
        if choice == "duplicate":
            target = require(row, "target")
            if (
                target not in self.records
                or target == key
                or self.targets[key]
                or self.decisions.get(target, {}).get("decision") == "duplicate"
            ):
                raise ValueError("target must be a distinct retained record; no chains")
        elif "target" in row:
            raise ValueError("only a duplicate can have a target")
        if choice == "included":
            report = require(row, "report")
            if self.reports.get(report, key) != key:
                raise ValueError("report already included; check for duplicates")
            studies = row.get("studies")
            if (
                not isinstance(studies, list)
                or not studies
                or any(
                    not isinstance(s, str) or not s or s.strip() != s for s in studies
                )
                or len(set(studies)) != len(studies)
            ):
                raise ValueError(
                    "studies must be a nonempty list of distinct study IDs"
                )
        elif "studies" in row or "report" in row:
            raise ValueError("only included records can link studies and reports")
        if "target" in old:
            self.targets[old["target"]] -= 1
        if "target" in row:
            self.targets[row["target"]] += 1
        if "report" in old:
            del self.reports[old["report"]]
            for eid, result in list(self.evidence.items()):
                if result["record"] == key:
                    self.superseded.append(eid)
                    del self.evidence[eid]
        if "report" in row:
            self.reports[row["report"]] = key
        self.decisions[key] = row
        self.history.append(row)

    def summary(self):
        counts = Counter((r["stage"], r["decision"]) for r in self.decisions.values())
        unseen = len(self.records) - len(self.decisions)
        full = counts["full", "pending"]
        flow = {
            "obtained": len(self.records),
            "duplicates": sum(self.targets.values()),
            "initial_excluded": counts["initial", "excluded"],
            "pending": unseen + counts["initial", "pending"] + full,
            "full_pending": full,
            "sought": sum(
                n
                for (stage, d), n in counts.items()
                if stage == "full" and d != "duplicate"
            ),
            "unavailable": counts["full", "not retrieved"],
            "full_excluded": counts["full", "excluded"],
            "reports": len(self.reports),
            "studies": len(
                {s for row in self.decisions.values() for s in row.get("studies", [])}
            ),
        }
        totals = Counter(r["search"] for r in self.records.values())
        return {
            "flow": flow,
            "searches": {
                k: dict(v, obtained=totals[k]) for k, v in self.searches.items()
            },
            "records": self.records,
            "decisions": self.decisions,
            "history": self.history,
            "candidates": list(candidates(self.records, self.decisions)),
            "evidence": self.evidence,
            "superseded": self.superseded,
        }


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("repeated JSON field")
    return obj


def main():
    parser = argparse.ArgumentParser(
        description="Replay a review journal and emit a JSON snapshot"
    )
    parser.add_argument("journal", help="UTF-8 JSON Lines file or - for stdin")
    parser.add_argument(
        "--propose",
        action="store_true",
        help="Emit draft duplicate decisions as JSON Lines",
    )
    args = parser.parse_args()
    review = Review()
    line = 0
    try:
        with (
            sys.stdin
            if args.journal == "-"
            else Path(args.journal).open(encoding="utf-8")
        ) as stream:
            for line, raw in enumerate(stream, 1):
                if raw.strip():
                    review.apply(json.loads(raw, object_pairs_hook=unique_fields))
        if not review.searches:
            raise ValueError("expected at least one search")
    except (OSError, ValueError, TypeError) as exc:
        parser.error(f"{args.journal}:{line}: {exc}")
    if not args.propose:
        print(json.dumps(review.summary(), ensure_ascii=False))
        return
    for pair in candidates(review.records, review.decisions):
        key = pair["record"]
        if (
            pair["kind"] == "exact"
            and key not in review.decisions
            and not review.targets[key]
        ):
            print(
                json.dumps(
                    {
                        "event": "decision",
                        "record": key,
                        "stage": "initial",
                        "decision": "duplicate",
                        "target": pair["target"],
                        "reason": "DOI and citation fields match",
                    }
                )
            )


if __name__ == "__main__":
    main()

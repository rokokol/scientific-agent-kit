import json
import subprocess
import sys
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "skills/papers/tools/review.py"
SEARCH = {
    "event": "search",
    "id": "Q",
    "source": "index",
    "date": "2026-01-02",
    "query": "attention",
}
RECORD = {
    "event": "record",
    "id": "A",
    "search": "Q",
    "title": "Trial",
    "doi": "10.1234/ABC",
    "edition": "final",
    "authors": "Smith",
    "year": "2025",
}
INCLUDE = {
    "event": "decision",
    "record": "A",
    "stage": "full",
    "decision": "included",
    "report": "P",
    "studies": ["S", "T"],
    "reviewer": "Alice",
}
RESULT = {
    "event": "evidence",
    "id": "E",
    "record": "A",
    "study": "S",
    "claim": "Benefit",
    "location": "Table 2",
    "result": "RR 0.9",
    "uncertainty": "CI 0.6 to 1.4",
    "comparison": "Control at week 3",
    "limits": "Attrition",
}


class ReviewTests(unittest.TestCase):
    def run_tool(self, *rows, flag=None, error=None):
        proc = subprocess.run(
            [sys.executable, str(TOOL), *([flag] if flag else []), "-"],
            input="".join(json.dumps(row) + "\n" for row in rows),
            text=True,
            capture_output=True,
            check=False,
        )
        if error:
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn(error, proc.stderr)
            self.assertEqual(proc.stdout, "")
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_guide_example(self):
        guide = TOOL.parents[1] / "references/review.md"
        journal = (
            guide.read_text(encoding="utf-8").split("```jsonl\n")[1].split("```")[0]
        )
        state = self.run_tool(*(json.loads(line) for line in journal.splitlines()))
        self.assertEqual(state["flow"]["duplicates"], 1)
        self.assertEqual(state["flow"]["studies"], 1)
        self.assertEqual(len(state["evidence"]), 1)

    def test_exact_candidates_require_confirmation_and_preserve_sources(self):
        rows = [
            SEARCH,
            RECORD,
            dict(SEARCH, id="Q2"),
            dict(RECORD, id="B", search="Q2", doi="https://doi.org/10.1234/abc"),
        ]
        state = self.run_tool(*rows)
        self.assertEqual(state["flow"]["pending"], 2)
        proposal = self.run_tool(*rows, flag="--propose")
        self.assertEqual(proposal["target"], "A")
        state = self.run_tool(*rows, dict(proposal, reviewer="Bob"), INCLUDE, RESULT)
        self.assertEqual(state["flow"]["duplicates"], 1)
        self.assertEqual(state["records"]["B"]["search"], "Q2")
        self.assertEqual(state["flow"]["studies"], 2)
        self.assertEqual(state["evidence"]["E"]["report"], "P")
        self.assertEqual(state["evidence"]["E"]["edition"], "final")

    def test_doi_url_escapes_do_not_change_identity(self):
        link = "https://doi.org/10.1234/ab%63?view=full#page=1"
        state = self.run_tool(SEARCH, RECORD, dict(RECORD, id="B", doi=link))
        self.assertEqual(state["candidates"][0]["kind"], "exact")

    def test_ambiguous_pairs_are_not_merged(self):
        for changes in (
            {"edition": "preprint"},
            {"title": "Erratum"},
            {"doi": "10.1234/d"},
            {"authors": "Green"},
            {"year": "2022"},
            {"doi": None},
        ):
            b = dict(RECORD, id="B", **changes)
            if b["doi"] is None:
                del b["doi"]
            state = self.run_tool(SEARCH, RECORD, b)
            self.assertEqual(state["candidates"][0]["kind"], "inspect")
            self.assertEqual(state["flow"]["duplicates"], 0)

    def test_flow_and_study_overlap(self):
        rows = [SEARCH, RECORD, INCLUDE]
        for key, stage, decision in [
            ("B", "initial", "excluded"),
            ("C", "full", "not retrieved"),
            ("D", "full", "pending"),
            ("E", "full", "excluded"),
        ]:
            rows += [
                dict(RECORD, id=key, doi="10.1234/" + key),
                {
                    "event": "decision",
                    "record": key,
                    "stage": stage,
                    "decision": decision,
                    "reviewer": "Bob",
                    "reason": "protocol",
                },
            ]
        rows += [
            dict(RECORD, id="F", doi="10.1234/f"),
            dict(INCLUDE, record="F", report="P2"),
        ]
        flow = self.run_tool(*rows)["flow"]
        for key, expected in {
            "obtained": 6,
            "sought": 5,
            "unavailable": 1,
            "initial_excluded": 1,
            "full_excluded": 1,
            "pending": 1,
            "reports": 2,
            "studies": 2,
        }.items():
            self.assertEqual(flow[key], expected, key)

    def test_invalid_events_fail_without_partial_output(self):
        for rows, message in [
            ([RECORD], "search"),
            ([SEARCH, RECORD, RECORD], "duplicate id"),
            ([SEARCH, RECORD, RESULT], "included"),
            ([SEARCH, RECORD, INCLUDE, dict(RESULT, study="X")], "study"),
            ([SEARCH, RECORD, INCLUDE, dict(RESULT, location=" ")], "location"),
            ([SEARCH, RECORD, dict(INCLUDE, studies="S")], "studies"),
            ([SEARCH, RECORD, dict(INCLUDE, decision="excluded")], "reason"),
            ([SEARCH, dict(RECORD, doii="typo")], "doii"),
            ([SEARCH, dict(RECORD, title=[])], "title"),
        ]:
            with self.subTest(message=message):
                self.run_tool(*rows, error=message)

    def test_reversal_retracts_evidence_and_retains_history(self):
        reversal = {
            "event": "decision",
            "record": "A",
            "stage": "full",
            "decision": "excluded",
            "reviewer": "Bob",
            "reason": "Wrong population",
        }
        state = self.run_tool(SEARCH, RECORD, INCLUDE, RESULT, reversal)
        self.assertFalse(state["evidence"])
        self.assertEqual(state["flow"]["reports"], 0)
        self.assertEqual(len(state["history"]), 2)
        self.assertEqual(state["superseded"], ["E"])

    def test_no_duplicate_chains_or_reused_report(self):
        rows = [SEARCH, RECORD, dict(RECORD, id="B"), dict(RECORD, id="C")]
        duplicate = {
            "event": "decision",
            "record": "B",
            "decision": "duplicate",
            "target": "A",
            "stage": "initial",
            "reviewer": "Bob",
            "reason": "same edition",
        }
        for record, target in [("A", "C"), ("C", "B"), ("C", "C")]:
            self.run_tool(
                *rows,
                duplicate,
                dict(duplicate, record=record, target=target),
                error="target",
            )
        self.run_tool(*rows, INCLUDE, dict(INCLUDE, record="B"), error="report")

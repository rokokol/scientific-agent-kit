"""Exercise the trace CLI with in-memory HTTP responses"""

import contextlib
import importlib.util
import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, unquote, urlsplit

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "papers" / "tools" / "trace.py"
spec = importlib.util.spec_from_file_location("trace_tool", SCRIPT)
assert spec is not None and spec.loader is not None
trace_tool = importlib.util.module_from_spec(spec)
with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
    spec.loader.exec_module(trace_tool)

DOI = "10.1016/s0140-6736(97)11096-0"
RETRACTION = "10.1016/s0140-6736(10)60175-4"
CORRECTION = "10.1016/s0140-6736(04)15715-2"
WORK = "https://openalex.org/W2117847125"
REFERENCE = "https://openalex.org/W40430408"
CITER = "https://openalex.org/W2135400982"


def notice(doi, kind, date):
    return {"DOI": doi, "type": kind, "source": "retraction-watch", "updated": {"date-parts": [date]}}


class Response(io.BytesIO):
    status = 200


class Trace(unittest.TestCase):
    def setUp(self):
        self.crossref = {"message": {"DOI": DOI}, "status": "ok"}
        self.openalex = {
            "id": WORK, "doi": f"https://doi.org/{DOI}", "is_retracted": True,
            "referenced_works": [REFERENCE, "https://openalex.org/W141317774"],
            "referenced_works_count": 2, "cited_by_count": 3585,
        }
        self.citations = {
            "meta": {"count": 1},
            "results": [{"id": CITER, "doi": "https://doi.org/10.1016/j.jclinepi.2010.07.015"}],
        }
        self.calls = []

    def reply(self, request, timeout):
        url = urlsplit(request.full_url)
        path = unquote(url.path)
        self.calls.append(url)
        if url.netloc == "api.crossref.org":
            self.assertEqual(path, f"/works/{DOI}")
            data = self.crossref
        else:
            self.assertEqual(url.netloc, "api.openalex.org")
            if path == "/works":
                self.assertEqual(parse_qs(url.query)["filter"], ["cites:W2117847125"])
                data = self.citations
            else:
                self.assertEqual(path, f"/works/https://doi.org/{DOI}")
                data = self.openalex
        self.assertGreater(timeout, 0)
        if isinstance(data, int):
            raise urllib.error.HTTPError(request.full_url, data, "test response", None, None)
        if isinstance(data, Exception):
            raise data
        if isinstance(data, bytes):
            return Response(data)
        return Response(json.dumps(data).encode())

    def run_cli(self, *args, doi=DOI, env=None):
        stdout = io.StringIO()
        with (
            patch("urllib.request.urlopen", side_effect=self.reply),
            patch.dict("os.environ", env or {}, clear=True),
            contextlib.redirect_stdout(stdout),
        ):
            code = trace_tool.main([doi, *args])
        return code, json.loads(stdout.getvalue())

    def test_notices_and_edges_keep_direction_and_source(self):
        self.citations["meta"]["count"] = 3364
        self.crossref["message"]["updated-by"] = [
            notice(CORRECTION, "correction", [2004, 3, 6]),
            notice(RETRACTION, "retraction", [2010, 2, 6]),
        ]
        code, result = self.run_cli("--limit", "1", doi=f"https://doi.org/{DOI.upper()}")
        self.assertEqual(code, 0)
        self.assertEqual(result["doi"], DOI)
        self.assertRegex(result["checked_at"], r"^\d{4}-\d{2}-\d{2}T.*Z$")
        status = result["publication_status"]
        self.assertEqual(status["outcome"], "notice_found")
        by_type = {row["type"]: row for row in status["notices"]}
        self.assertEqual(by_type["correction"]["doi"], CORRECTION)
        self.assertEqual(by_type["retraction"]["doi"], RETRACTION)
        self.assertEqual(by_type["retraction"]["date_parts"], [2010, 2, 6])
        self.assertEqual(by_type["retraction"]["source"], "retraction-watch")
        self.assertEqual(by_type["retraction"]["field"], "updated-by")
        self.assertEqual(result["requests"]["crossref"]["source"], "Crossref")
        self.assertEqual(result["requests"]["openalex_citing"]["source"], "OpenAlex")
        outgoing = result["citations"]["outgoing"]
        incoming = result["citations"]["incoming"]
        for direction in (outgoing, incoming):
            self.assertEqual(direction["limit"], 1)
            self.assertTrue(direction["truncated"])
            self.assertEqual(len(direction["edges"]), 1)
        self.assertEqual(outgoing["indexed_count"], 2)
        self.assertEqual(incoming["indexed_count"], 3364)
        self.assertEqual((outgoing["edges"][0]["citing"], outgoing["edges"][0]["cited"]), (WORK, REFERENCE))
        self.assertEqual((incoming["edges"][0]["citing"], incoming["edges"][0]["cited"]), (CITER, WORK))
        self.assertEqual(parse_qs(self.calls[-1].query)["per-page"], ["1"])

    def test_notice_record_does_not_inherit_the_targets_retraction(self):
        self.crossref["message"]["update-to"] = [notice("10.1234/target", "retraction", [2010, 2])]
        self.openalex["is_retracted"] = False
        self.openalex.update(referenced_works=[], referenced_works_count=0, cited_by_count=0)
        self.citations = {"meta": {"count": 0}, "results": []}
        code, result = self.run_cli()
        self.assertEqual(code, 0)
        status = result["publication_status"]
        self.assertEqual(status["outcome"], "no_notice_found")
        self.assertEqual(status["notices"], [])
        self.assertEqual(status["updates_other_works"][0]["doi"], "10.1234/target")
        self.assertEqual(status["updates_other_works"][0]["date_parts"], [2010, 2])
        self.assertEqual(result["citations"]["incoming"]["indexed_count"], 0)
        self.assertFalse(result["citations"]["incoming"]["truncated"])

    def test_one_source_can_fail_without_losing_other_evidence(self):
        self.crossref = 404
        self.citations = 429
        code, result = self.run_cli()
        self.assertEqual(code, 1)
        status = result["publication_status"]
        self.assertEqual(status["outcome"], "not_checked")
        self.assertIs(status["openalex_retraction_flag"], True)
        self.assertEqual(result["requests"]["crossref"]["http_status"], 404)
        self.assertEqual(result["requests"]["openalex_citing"]["http_status"], 429)
        self.assertTrue(result["citations"]["outgoing"]["edges"])
        self.assertIsNone(result["citations"]["incoming"]["indexed_count"])
        self.assertIsNone(result["citations"]["incoming"]["truncated"])

    def test_conflicting_signal_does_not_erase_a_notice(self):
        self.crossref["message"]["updated-by"] = [notice(RETRACTION, "retraction", [2010])]
        self.openalex["is_retracted"] = False
        code, result = self.run_cli()
        self.assertEqual(code, 0)
        status = result["publication_status"]
        self.assertEqual(status["outcome"], "notice_found")
        self.assertIn("retraction_signals_differ", status["ambiguities"])
        self.assertEqual(len(status["notices"]), 1)

    def test_flag_is_not_a_notice(self):
        _, result = self.run_cli()
        status = result["publication_status"]
        self.assertEqual(status["outcome"], "no_notice_found")
        self.assertIn("openalex_flag_without_crossref_retraction_notice", status["ambiguities"])
        self.assertEqual(status["notices"], [])

    def test_rejects_mismatched_index_work_before_querying_its_citations(self):
        self.openalex["doi"] = "https://doi.org/10.1234/wrong"
        code, result = self.run_cli()
        self.assertEqual(code, 1)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(result["requests"]["openalex_work"]["outcome"], "doi_mismatch")
        self.assertIsNone(result["publication_status"]["openalex_retraction_flag"])
        self.assertFalse(result["citations"]["outgoing"]["edges"])

    def test_partial_notices_survive_malformed_metadata(self):
        self.crossref["message"]["updated-by"] = [notice(RETRACTION, "retraction", [2010]), None]
        code, result = self.run_cli()
        self.assertEqual(code, 1)
        self.assertEqual(result["publication_status"]["outcome"], "notice_found")
        self.assertIn("invalid_notice_metadata", result["publication_status"]["gaps"])
        self.assertEqual(len(result["publication_status"]["notices"]), 1)

    def test_malformed_responses_and_key_redaction(self):
        self.crossref = b"not JSON"
        self.openalex = urllib.error.URLError("test-secret")
        code, result = self.run_cli(env={"OPENALEX_API_KEY": "test-secret"})
        self.assertEqual(code, 1)
        self.assertEqual(result["requests"]["crossref"]["outcome"], "invalid_response")
        self.assertEqual(result["requests"]["openalex_work"]["outcome"], "network_error")
        self.assertEqual(parse_qs(self.calls[1].query)["api_key"], ["test-secret"])
        self.assertNotIn("test-secret", json.dumps(result))

    def test_missing_counts_and_flags_are_not_zero_or_false(self):
        del self.openalex["is_retracted"]
        del self.openalex["referenced_works_count"]
        code, result = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIsNone(result["publication_status"]["openalex_retraction_flag"])
        outgoing = result["citations"]["outgoing"]
        self.assertIsNone(outgoing["indexed_count"])
        self.assertIsNone(outgoing["truncated"])
        self.assertTrue(outgoing["edges"])

    def test_incomplete_first_page_is_not_a_user_limit(self):
        self.citations["meta"]["count"] = 3364
        code, result = self.run_cli()
        self.assertEqual(code, 1)
        incoming = result["citations"]["incoming"]
        self.assertIn("count_larger_than_response", incoming["gaps"])
        self.assertNotIn("result_limit", incoming["gaps"])

    def test_reported_count_does_not_hide_a_short_response(self):
        self.openalex["referenced_works_count"] = 6
        code, result = self.run_cli()
        self.assertEqual(code, 1)
        outgoing = result["citations"]["outgoing"]
        self.assertEqual(outgoing["indexed_count"], 6)
        self.assertIsNone(outgoing["truncated"])
        self.assertIn("count_larger_than_response", outgoing["gaps"])

    def test_invalid_input_makes_no_http_request(self):
        with contextlib.redirect_stderr(io.StringIO()), patch("urllib.request.urlopen") as fetch:
            for args in (["not a DOI"], [DOI, "--limit", "0"], [DOI, "--limit", "101"]):
                with self.subTest(args=args), self.assertRaises(SystemExit) as exc:
                    trace_tool.main(args)
                self.assertEqual(exc.exception.code, 2)
        fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()

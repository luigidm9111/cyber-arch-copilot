import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from cyber_arch_copilot import engine, report, cli
from cyber_arch_copilot.integrations import WebhookNotifier
from cyber_arch_copilot.llm import LLMClient
from cyber_arch_copilot.model import ParseError, parse_architecture, to_mermaid

SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "sample_architecture.txt"


def rev():
    return engine.review(parse_architecture(SAMPLE.read_text()), engine.load_controls())


def by_id(r):
    return {f["control_id"]: f for f in r["findings"]}


class ParserTests(unittest.TestCase):
    def test_parse_sample(self):
        a = parse_architecture(SAMPLE.read_text())
        self.assertEqual(a.name, "Demo Shop")
        self.assertIs(a.components["web"].attrs["waf"], False)
        self.assertEqual(len(a.flows), 4)
        self.assertEqual(a.components["user"].type, "external")  # implicit actor

    def test_bad_line(self):
        with self.assertRaises(ParseError):
            parse_architecture("banana")

    def test_mermaid(self):
        m = to_mermaid(parse_architecture(SAMPLE.read_text()))
        self.assertTrue(m.startswith("flowchart LR"))
        self.assertIn("-->|https|", m)


class EngineTests(unittest.TestCase):
    def test_statuses(self):
        f = by_id(rev())
        self.assertEqual(f["CAC-CRYPTO-01"]["status"], "fail")   # plain http flow
        self.assertEqual(f["CAC-AUTH-02"]["status"], "fail")     # auth=none
        self.assertEqual(f["CAC-NET-01"]["status"], "fail")      # waf=false
        self.assertEqual(f["CAC-SEC-01"]["status"], "fail")
        self.assertEqual(f["CAC-AUTH-01"]["status"], "pass")
        self.assertEqual(f["CAC-REC-01"]["status"], "unknown")   # explicit "unknown" value
        self.assertEqual(f["CAC-SDLC-01"]["status"], "unknown")  # not stated
        self.assertEqual(f["CAC-NET-02"]["status"], "pass")

    def test_open_questions_only_for_unknown(self):
        r = rev()
        ids = {q["control_id"] for q in r["open_questions"]}
        self.assertIn("CAC-SDLC-01", ids)
        self.assertNotIn("CAC-AUTH-01", ids)

    def test_not_applicable(self):
        a = parse_architecture("system: x\ncomponent a [service]\n")
        f = by_id(engine.review(a, engine.load_controls()))
        self.assertEqual(f["CAC-CRYPTO-02"]["status"], "not_applicable")

    def test_framework_filter(self):
        a = parse_architecture(SAMPLE.read_text())
        r = engine.review(a, engine.load_controls(), "owasp_asvs")
        self.assertTrue(all("owasp_asvs" in f["refs"] for f in r["findings"]))
        self.assertNotIn("CAC-MON-01", by_id(r))

    def test_controls_have_refs(self):
        for c in engine.load_controls():
            self.assertTrue(c["refs"], c["id"])


class ReportTests(unittest.TestCase):
    def test_markdown_and_json(self):
        r = rev()
        md = report.to_markdown(r, "AI text")
        self.assertIn("## Open questions", md)
        self.assertIn("AI text", md)
        self.assertEqual(json.loads(report.to_json(r))["system"], "Demo Shop")


class LLMTests(unittest.TestCase):
    def test_disabled_without_key(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            c = LLMClient()
            self.assertFalse(c.enabled)
            with self.assertRaises(RuntimeError):
                c.chat("s", "u")

    def test_chat_mocked(self):
        resp = mock.MagicMock()
        resp.read.return_value = json.dumps({"choices": [{"message": {"content": " ok "}}]}).encode()
        resp.__enter__.return_value = resp
        with mock.patch("urllib.request.urlopen", return_value=resp) as u:
            c = LLMClient(base="http://llm.invalid/v1", key="k")
            self.assertEqual(c.chat("s", "u"), "ok")
            req = u.call_args[0][0]
            self.assertTrue(req.full_url.endswith("/chat/completions"))
            self.assertEqual(req.get_header("Authorization"), "Bearer k")


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        buf = io.StringIO()
        with mock.patch.dict("os.environ", {}, clear=True), redirect_stdout(buf):
            code = cli.main(list(args))
        return code, buf.getvalue()

    def test_review_json_fail_on(self):
        code, out = self.run_cli("review", str(SAMPLE), "--format", "json", "--no-ai", "--fail-on", "high")
        self.assertEqual(code, 1)
        self.assertIn("findings", json.loads(out))

    def test_review_output_file(self):
        with tempfile.TemporaryDirectory() as d:
            o = Path(d) / "r.md"
            code, _ = self.run_cli("review", str(SAMPLE), "--no-ai", "--output", str(o))
            self.assertEqual(code, 0)
            self.assertIn("# Security review", o.read_text())

    def test_missing_file(self):
        code, _ = self.run_cli("review", "/nonexistent/x.txt", "--no-ai")
        self.assertEqual(code, 2)

    def test_diagram_and_list(self):
        self.assertIn("flowchart", self.run_cli("diagram", str(SAMPLE))[1])
        self.assertIn("CAC-AUTH-01", self.run_cli("list-controls")[1])


class WebhookTests(unittest.TestCase):
    def test_send(self):
        resp = mock.MagicMock(status=200)
        resp.__enter__.return_value = resp
        with mock.patch("urllib.request.urlopen", return_value=resp) as u:
            self.assertEqual(WebhookNotifier("http://hook.invalid/x").send("t", "b", {"a": 1}), 200)
            self.assertEqual(json.loads(u.call_args[0][0].data)["data"], {"a": 1})

    def test_no_url(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(RuntimeError):
                WebhookNotifier().send("t", "b")


if __name__ == "__main__":
    unittest.main()

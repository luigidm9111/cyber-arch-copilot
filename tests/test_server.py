import json
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from cyber_arch_copilot import server

SAMPLE = (Path(__file__).resolve().parent.parent / "examples" / "sample_architecture.txt").read_text()


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = server.make_server("127.0.0.1", 0, api_key="k")
        cls.url = "http://127.0.0.1:%d" % cls.srv.server_address[1]
        cls.t = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.t.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def post(self, body, key="k", path="/review", raw=None):
        data = raw if raw is not None else json.dumps(body).encode()
        h = {"Content-Type": "application/json"}
        if key:
            h["X-API-Key"] = key
        req = urllib.request.Request(self.url + path, data=data, headers=h, method="POST")
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_health(self):
        with urllib.request.urlopen(self.url + "/health") as r:
            self.assertEqual(json.loads(r.read()), {"status": "ok"})

    def test_review_ok(self):
        code, out = self.post({"architecture": SAMPLE, "format": "md"})
        self.assertEqual(code, 200)
        self.assertEqual(out["report"]["system"], "Demo Shop")
        self.assertIn("# Security review", out["markdown"])

    def test_same_as_engine(self):
        code, out = self.post({"architecture": SAMPLE})
        code2, out2 = self.post({"architecture": SAMPLE})
        self.assertEqual(out, out2)  # deterministic

    def test_auth_required(self):
        self.assertEqual(self.post({"architecture": SAMPLE}, key=None)[0], 401)
        self.assertEqual(self.post({"architecture": SAMPLE}, key="bad")[0], 401)

    def test_bad_input(self):
        self.assertEqual(self.post({})[0], 400)
        self.assertEqual(self.post(None, raw=b"not json")[0], 400)
        self.assertEqual(self.post(None, raw=b"[1]")[0], 400)
        self.assertEqual(self.post({"architecture": "garbage line here"})[0], 422)

    def test_unknown_path(self):
        self.assertEqual(self.post({}, path="/nope")[0], 404)


class RunReviewTests(unittest.TestCase):
    def test_framework_filter(self):
        code, out = server.run_review({"architecture": SAMPLE, "framework": "nist_800_53"})
        self.assertEqual(code, 200)
        self.assertTrue(all("nist_800_53" in f["refs"] for f in out["report"]["findings"]))


if __name__ == "__main__":
    unittest.main()

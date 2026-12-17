"""Exercise the wire contract with a local HTTP server; no model or network account."""
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

WEBAPP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WEBAPP))
from nero_client import NeroAPIError, NeroClient

PDF = b"%PDF-1.7\r\ntrue raw input\n%%EOF\n"
RESULT = {"q02": 1.2, "classifier_score": 0.98, "decision": "AI-generated", "valid_letters": 26}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, status, body, **headers):
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name.replace("_", "-"), value)
        self.end_headers()
        if body:
            self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        if self.path == "/api/status" and self.headers.get("Cookie") == "nero_session=token":
            self.reply(200, {"decision_ready": True})
        else:
            self.reply(401, {"detail": "Sign in to NERO."})

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path == "/login":
            if body == b"password=plus%2B%23+space":
                self.reply(303, None, Location="/", Set_Cookie="nero_session=token; Path=/; HttpOnly; SameSite=Strict")
            else:
                self.reply(200, None, Content_Type="text/html")
            return
        if self.path != "/api/analyze" or self.headers.get("Cookie") != "nero_session=token":
            self.reply(401, {"detail": "Sign in to NERO."})
            return
        p = BytesParser(policy=default).parsebytes(
            b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + body
        )
        parts = list(p.iter_parts())
        if (len(parts) != 1 or parts[0].get_param("name", header="content-disposition") != "file"
                or parts[0].get_content_type() != "application/pdf" or parts[0].get_payload(decode=True) != PDF):
            self.reply(422, {"detail": "Bad PDF."})
            return
        self.reply(200, RESULT, Content_Type="application/json")


class TestClient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_session_and_exact_multipart(self):
        client = NeroClient(self.url, password="plus+# space")
        self.assertTrue(client.status()["decision_ready"])
        with TemporaryDirectory() as temp:
            path = Path(temp) / "doc ü.pdf"
            path.write_bytes(PDF)
            self.assertEqual(client.analyze_pdf(path), RESULT)
            path.write_bytes(b"not a PDF")
            with self.assertRaisesRegex(NeroAPIError, "HTTP 422.*Bad PDF"):
                client.analyze_pdf(path)

    def test_bad_password_and_unauthorized(self):
        with self.assertRaisesRegex(NeroAPIError, "sign-in failed"):
            NeroClient(self.url, password="wrong")
        with self.assertRaisesRegex(NeroAPIError, "HTTP 401"):
            NeroClient(self.url).status()

    def test_does_not_send_password_over_nonlocal_http(self):
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            NeroClient("http://example.com", password="never send")

    def test_cli_json_stdout(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "story.pdf"
            path.write_bytes(PDF)
            proc = subprocess.run([sys.executable, str(WEBAPP / "nero_client.py"), str(path),
                                   "--url", self.url], capture_output=True, text=True,
                                  env={"NERO_PASSWORD": "plus+# space"}, check=True)
            self.assertEqual(json.loads(proc.stdout), RESULT)
            self.assertFalse(proc.stderr)


if __name__ == "__main__":
    unittest.main()

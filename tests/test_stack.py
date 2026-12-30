from __future__ import annotations

import copy
import json
import tempfile
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import stack


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.requests.append(self.path)
        self.send_response(self.server.status)
        self.send_header("Content-Type", self.server.content_type)
        if self.server.status == 302:
            self.send_header("Location", "https://example.invalid/")
        self.end_headers()
        self.wfile.write(self.server.body)

    def log_message(self, *args):
        pass


class ProbeServer:
    def __init__(self, body, status=200, content_type="application/json"):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.body = body
        self.server.status = status
        self.server.content_type = content_type
        self.server.requests = []
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    @property
    def port(self):
        return self.server.server_address[1]


class RegistryTests(unittest.TestCase):
    def test_five_pinned_licenses(self):
        r = stack.load_registry()
        self.assertEqual([c["id"] for c in r["components"]], list(stack.ORDER))
        self.assertEqual(sum(c["license"] == "AGPL-3.0" for c in r["components"]), 1)

    def reject(self, mutator):
        r = copy.deepcopy(stack.load_registry())
        mutator(r)
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "lock.json"
            p.write_text(json.dumps(r))
            with self.assertRaises(ValueError):
                stack.load_registry(p)

    def test_moving_ref_rejected(self):
        self.reject(lambda r: r["components"][0].update(ref="main"))

    def test_unexpected_repository_rejected(self):
        self.reject(lambda r: r["components"][0].update(repo="untrusted/example"))

    def test_unexpected_license_rejected(self):
        self.reject(lambda r: r["components"][2].update(license="MIT"))

    def test_duplicate_component_rejected(self):
        self.reject(lambda r: r["components"][1].update(id=r["components"][0]["id"]))

    def test_unexpected_probe_rejected(self):
        self.reject(lambda r: r["components"][2]["probe"].update(path="/admin"))

    def test_plan_has_no_actions(self):
        self.assertEqual(stack.plan(stack.load_registry())["actions_executed"], [])
        for s in stack.plan(stack.load_registry())["steps"]:
            self.assertEqual(len(s["source"].split("/")[-1]), 40)

    def test_doctor_default_never_connects(self):
        with patch("stack.probe_endpoint", side_effect=AssertionError("network")):
            r = stack.doctor(stack.load_registry(), False, 3672, 8091)
        self.assertEqual(r["status"], "partial_checks_only")
        self.assertEqual([c["status"] for c in r["components"]].count("not_probed"), 2)
        self.assertEqual([c["status"] for c in r["components"]].count("manual_check_required"), 3)


class ProbeTests(unittest.TestCase):
    def test_forage_liveness_only(self):
        with ProbeServer(b'{"status":"ok","service":"forage","secret":"DO_NOT_PRINT"}') as s:
            r = stack.probe_endpoint("forage", s.port)
            self.assertEqual(s.server.requests, ["/health"])
            self.assertEqual(r["status"], "reachable")
            self.assertEqual(r["scope"], "liveness_only")
            self.assertNotIn("DO_NOT_PRINT", json.dumps(r))

    def test_model_list_without_model_names(self):
        with ProbeServer(b'{"data":[{"id":"private-name"}]}') as s:
            r = stack.probe_endpoint("models", s.port)
            self.assertEqual(s.server.requests, ["/v1/models"])
            self.assertEqual(r["model_count"], 1)
            self.assertNotIn("private-name", json.dumps(r))

    def test_empty_model_list_not_healthy(self):
        with ProbeServer(b'{"data":[]}') as s:
            self.assertEqual(stack.probe_endpoint("models", s.port)["reason"], "empty_model_list")

    def test_redirect_not_followed(self):
        with ProbeServer(b"{}", status=302) as s:
            r = stack.probe_endpoint("forage", s.port)
            self.assertEqual(r["status"], "unhealthy")
            self.assertEqual(s.server.requests, ["/health"])

    def test_invalid_json(self):
        with ProbeServer(b"no") as s:
            self.assertEqual(stack.probe_endpoint("forage", s.port)["reason"], "invalid_json")

    def test_oversized_response(self):
        with ProbeServer(b" " * (stack.MAX_RESPONSE + 1)) as s:
            self.assertEqual(stack.probe_endpoint("forage", s.port)["reason"], "oversized_response")

    def test_wrong_service(self):
        with ProbeServer(b'{"status":"ok","service":"other"}') as s:
            self.assertEqual(stack.probe_endpoint("forage", s.port)["reason"], "unexpected_service")

    def test_non_json_type(self):
        with ProbeServer(b'{"status":"ok","service":"forage"}', content_type="text/html") as s:
            self.assertEqual(stack.probe_endpoint("forage", s.port)["reason"], "unexpected_content_type")

    def test_invalid_port_and_kind(self):
        for kind, port in [("models", 0), ("other", 80), ("forage", True), ("forage", 65536)]:
            with self.assertRaises(ValueError):
                stack.probe_endpoint(kind, port)

    def test_network_error_has_no_exception_data(self):
        with patch("stack.http.client.HTTPConnection.request", side_effect=OSError("secret")):
            r = stack.probe_endpoint("forage", 3672)
        self.assertEqual(r["status"], "unreachable")
        self.assertNotIn("secret", json.dumps(r))

    def test_doctor_never_claims_full_readiness(self):
        with ProbeServer(b'{"status":"ok","service":"forage"}') as f, ProbeServer(b'{"data":[{"id":"fixture"}]}') as t:
            r = stack.doctor(stack.load_registry(), True, f.port, t.port)
        self.assertEqual(r["status"], "partial_checks_only")
        self.assertEqual(sum(c["status"] == "reachable" for c in r["components"]), 2)
        self.assertEqual(sum(c["status"] == "manual_check_required" for c in r["components"]), 3)


class CliTests(unittest.TestCase):
    def call(self, *args):
        return subprocess.run(
            [sys.executable, str(stack.ROOT / "stack.py"), *args],
            cwd=stack.ROOT, capture_output=True, text=True, timeout=12
        )

    def test_validate_and_plan_entry_points(self):
        for command, expected in [("validate", "registry_valid"), ("plan", "plan_only"), ("doctor", "partial_checks_only")]:
            result = self.call(command)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], expected)

    def test_probe_entry_point_success_and_failure(self):
        with ProbeServer(b'{"status":"ok","service":"forage"}') as f, ProbeServer(b'{"data":[{"id":"fixture"}]}') as t:
            result = self.call("doctor", "--probe", "--forage-port", str(f.port), "--turbofit-port", str(t.port))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(sum(c["status"] == "reachable" for c in json.loads(result.stdout)["components"]), 2)
        with ProbeServer(b'{}', status=503) as f, ProbeServer(b'{"data":[{"id":"fixture"}]}') as t:
            result = self.call("doctor", "--probe", "--forage-port", str(f.port), "--turbofit-port", str(t.port))
            self.assertEqual(result.returncode, 1, result.stderr)


if __name__ == "__main__":
    unittest.main()

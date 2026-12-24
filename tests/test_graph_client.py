"""Offline tests for FoxMath's crypto-lab Research Graph client and CLI."""

from __future__ import annotations

import http.server
import json
import os
import socket
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock
import urllib.parse

SRC_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
SCRIPT = os.path.join(SRC_ROOT, "foxmath", "foxmath.py")
if SRC_ROOT not in sys.path:
    sys.path.insert(0, SRC_ROOT)

import foxmath  # noqa: E402


CATALOG_PAYLOAD = {
    "mode": "catalog",
    "level": "intermediate",
    "category_filter": None,
    "summary": {
        "total_catalog_nodes": 3,
        "returned_nodes": 2,
        "returned_edges": 1,
        "category_counts": {"workbench": 1, "track": 1, "record": 1},
    },
    "active_node": None,
    "nodes": [
        {
            "id": "workbench:gnfs",
            "category": "workbench",
            "kind": "workbench",
            "title": "GNFS Workbench",
            "summary": "General Number Field Sieve dossier and benchmarks.",
            "page_path": "/factordb/workbench/gnfs?level=intermediate",
            "graph_path": "/factordb/graph?node=workbench:gnfs&level=intermediate",
            "facts": ["Sub-exponential L(1/3)", "Used on RSA-155"],
        },
        {
            "id": "track:foundations",
            "category": "track",
            "kind": "track",
            "title": "Foundations Track",
            "summary": "Core modular arithmetic and factorization track.",
            "page_path": "/factordb/tracks/foundations?level=intermediate",
            "graph_path": "/factordb/graph?node=track:foundations&level=intermediate",
            "facts": ["Prerequisite for RSA & GNFS"],
        },
    ],
    "edges": [
        {
            "from": "track:foundations",
            "to": "workbench:gnfs",
            "to_kind": "workbench",
            "label": "GNFS Workbench",
            "href": "/factordb/workbench/gnfs?level=intermediate",
            "score": 8,
            "reason": "Shared Topic (+5) · Level Fit (+3)",
        }
    ],
    "trails": [],
    "path": None,
}

NODE_PAYLOAD = {
    "mode": "node",
    "level": "advanced",
    "category_filter": "method",
    "summary": {
        "total_catalog_nodes": 3,
        "returned_nodes": 1,
        "returned_edges": 1,
        "category_counts": {"workbench": 1, "method": 1},
    },
    "active_node": {
        "id": "workbench:gnfs",
        "category": "workbench",
        "kind": "workbench",
        "title": "GNFS Workbench",
        "summary": "General Number Field Sieve research dossier.",
        "page_path": "/factordb/workbench/gnfs?level=advanced",
        "graph_path": "/factordb/graph?node=workbench:gnfs&level=advanced",
        "facts": ["Asymptotic L_n[1/3, (64/9)^(1/3)]"],
    },
    "nodes": [
        {
            "id": "method:gnfs",
            "category": "method",
            "kind": "method",
            "title": "General Number Field Sieve",
            "summary": "Fastest classical algorithm for large RSA moduli.",
            "page_path": "/factordb/explore/which-algorithm",
            "graph_path": "/factordb/graph?node=method:gnfs&level=advanced",
            "facts": ["Over 100 digits"],
        }
    ],
    "edges": [
        {
            "from": "workbench:gnfs",
            "to": "method:gnfs",
            "to_kind": "method",
            "label": "General Number Field Sieve",
            "href": "/factordb/graph?node=method:gnfs&level=advanced",
            "score": 11,
            "reason": "Shared Method (+8) · Level Fit (+3)",
        }
    ],
    "trails": [
        {
            "title": "GNFS Deep Dive",
            "summary": "Follow theory to RSA challenge factorizations.",
            "steps": [
                {
                    "node_id": "workbench:gnfs",
                    "kind": "workbench",
                    "label": "GNFS Workbench",
                    "href": "/factordb/workbench/gnfs?level=advanced",
                    "note": "Start with dossier overview",
                },
                {
                    "node_id": "record:RSA-155",
                    "kind": "record",
                    "label": "RSA-155",
                    "href": "/factordb/graph?node=record:RSA-155&level=advanced",
                    "note": "Inspect 512-bit factorization milestone",
                },
            ],
            "cta_href": "/factordb/workbench/gnfs?level=advanced",
            "cta_label": "Open GNFS Workbench",
        }
    ],
    "path": None,
}

PATH_PAYLOAD = {
    "mode": "path",
    "level": "advanced",
    "category_filter": None,
    "summary": {
        "total_catalog_nodes": 3,
        "returned_nodes": 2,
        "returned_edges": 1,
        "category_counts": {"track": 1, "record": 1},
    },
    "active_node": None,
    "nodes": [],
    "edges": [],
    "trails": [],
    "path": {
        "from": "track:foundations",
        "to": "record:RSA-155",
        "found": True,
        "hop_count": 1,
        "total_score": 12,
        "hops": [
            {
                "from": "track:foundations",
                "to": "record:RSA-155",
                "to_kind": "record",
                "to_label": "RSA-155",
                "to_href": "/factordb/graph?node=record:RSA-155&level=advanced",
                "score": 12,
                "reason": "Shared Topic (+5) · Shared Collection (+4) · Level Fit (+3)",
            }
        ],
    },
}


class _ThreadedServer(http.server.ThreadingHTTPServer):
    daemon_threads = True


class TestResearchGraphClient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requests: list[dict] = []
        cls.flaky_counts: dict[str, int] = {}

        class GraphHandler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                parsed = urllib.parse.urlparse(self.path)
                length = int(self.headers.get("Content-Length", "0"))
                if length:
                    self.rfile.read(length)
                cls.requests.append(
                    {
                        "method": "POST",
                        "path": parsed.path,
                        "params": {},
                        "auth": self.headers.get("Authorization"),
                    }
                )
                self._send_json(503, {"error": "Service temporarily unavailable"})

            def do_GET(self):
                parsed = urllib.parse.urlparse(self.path)
                params = urllib.parse.parse_qs(parsed.query)
                cls.requests.append(
                    {
                        "method": "GET",
                        "path": parsed.path,
                        "params": params,
                        "auth": self.headers.get("Authorization"),
                    }
                )

                if parsed.path != "/graph":
                    self._send_json(404, {"error": f"Unknown endpoint {parsed.path}"})
                    return

                category = (params.get("category") or [None])[0]
                if category == "invalid":
                    self._send_json(400, {"error": "Invalid category 'invalid'"})
                    return

                node = (params.get("node") or [None])[0]
                if node == "unknown:xyz":
                    self._send_json(404, {"error": "Graph node 'unknown:xyz' not found"})
                    return
                if node == "slow:timeout":
                    time.sleep(0.35)
                    self._send_json(200, CATALOG_PAYLOAD)
                    return
                if node == "bad:json":
                    body = b"{not-valid-json"
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    try:
                        self.wfile.write(body)
                    except OSError:
                        pass
                    return
                if node == "bad:schema":
                    self._send_json(200, {"mode": "catalog", "level": "intermediate"})
                    return
                if node == "flaky:5xx":
                    count = cls.flaky_counts.get(node, 0) + 1
                    cls.flaky_counts[node] = count
                    if count == 1:
                        self._send_json(503, {"error": "Service unavailable"})
                        return
                    if count == 2:
                        self._send_json(502, {"error": "Bad gateway"})
                        return
                    self._send_json(200, NODE_PAYLOAD)
                    return
                if node == "always:503":
                    self._send_json(503, {"error": "Still unavailable"})
                    return
                if node == "flaky:drop":
                    count = cls.flaky_counts.get(node, 0) + 1
                    cls.flaky_counts[node] = count
                    if count == 1:
                        try:
                            self.connection.close()
                        except OSError:
                            pass
                        return
                    self._send_json(200, NODE_PAYLOAD)
                    return

                if node is not None:
                    self._send_json(200, NODE_PAYLOAD)
                    return

                if "from" in params and "to" in params:
                    self._send_json(200, PATH_PAYLOAD)
                    return

                self._send_json(200, CATALOG_PAYLOAD)

            def _send_json(self, status: int, payload: dict):
                body = json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                try:
                    self.wfile.write(body)
                except OSError:
                    pass

            def log_message(self, format, *args):
                return

        cls.server = _ThreadedServer(("127.0.0.1", 0), GraphHandler)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.__class__.requests.clear()

    def test_catalog_node_and_path_modes_return_validated_models(self):
        catalog = foxmath.factordb_graph_catalog(level="intermediate", limit=10, api_url=self.base_url)
        self.assertIsInstance(catalog, foxmath.GraphResponse)
        self.assertEqual(catalog.mode, "catalog")
        self.assertEqual(catalog.summary.total_catalog_nodes, 3)
        self.assertEqual(catalog.nodes[0].id, "workbench:gnfs")
        self.assertEqual(catalog.edges[0].from_id, "track:foundations")
        self.assertEqual(catalog.to_dict(), CATALOG_PAYLOAD)

        node_resp = foxmath.factordb_graph_node(
            "workbench:gnfs", category="method", level="advanced", api_url=self.base_url
        )
        self.assertEqual(node_resp.mode, "node")
        self.assertEqual(node_resp.level, "advanced")
        self.assertIsNotNone(node_resp.active_node)
        self.assertEqual(node_resp.active_node.id, "workbench:gnfs")
        self.assertEqual(node_resp.trails[0].steps[1].node_id, "record:RSA-155")
        self.assertEqual(node_resp.to_dict(), NODE_PAYLOAD)

        path_resp = foxmath.factordb_graph_path(
            "track:foundations", "record:RSA-155", level="advanced", api_url=self.base_url
        )
        self.assertEqual(path_resp.mode, "path")
        self.assertIsNotNone(path_resp.path)
        self.assertTrue(path_resp.path.found)
        self.assertEqual(path_resp.path.from_id, "track:foundations")
        self.assertEqual(path_resp.path.hops[0].score, 12)
        self.assertEqual(path_resp.to_dict(), PATH_PAYLOAD)

    def test_graph_requests_never_send_env_basic_auth(self):
        old_user = os.environ.get("FOXMATH_FACTORDB_USER")
        old_pass = os.environ.get("FOXMATH_FACTORDB_PASS")
        os.environ["FOXMATH_FACTORDB_USER"] = "secret-user"
        os.environ["FOXMATH_FACTORDB_PASS"] = "secret-pass"
        try:
            foxmath.factordb_graph_catalog(api_url=self.base_url)
        finally:
            if old_user is None:
                os.environ.pop("FOXMATH_FACTORDB_USER", None)
            else:
                os.environ["FOXMATH_FACTORDB_USER"] = old_user
            if old_pass is None:
                os.environ.pop("FOXMATH_FACTORDB_PASS", None)
            else:
                os.environ["FOXMATH_FACTORDB_PASS"] = old_pass

        self.assertEqual(len(self.requests), 1)
        self.assertIsNone(self.requests[0]["auth"])

    def test_error_classification_400_404_timeout_connection_and_malformed(self):
        with self.assertRaises(foxmath.FactorDbBadRequestError) as ctx_400:
            foxmath.factordb_graph_catalog(category="invalid", api_url=self.base_url)
        self.assertIsInstance(ctx_400.exception, foxmath.FactorDbError)
        self.assertIsInstance(ctx_400.exception, RuntimeError)
        self.assertIn("400", str(ctx_400.exception))

        with self.assertRaises(foxmath.FactorDbNotFoundError) as ctx_404:
            foxmath.factordb_graph_node("unknown:xyz", api_url=self.base_url)
        self.assertIsInstance(ctx_404.exception, foxmath.FactorDbError)
        self.assertIn("404", str(ctx_404.exception))

        with self.assertRaises(foxmath.FactorDbTimeoutError) as ctx_timeout:
            foxmath.factordb_graph_node("slow:timeout", api_url=self.base_url, timeout=0.05, retries=0)
        self.assertIsInstance(ctx_timeout.exception, foxmath.FactorDbConnectionError)

        # Bind an ephemeral socket and immediately close it for a deterministic refused port.
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        closed_port = sock.getsockname()[1]
        sock.close()
        with self.assertRaises(foxmath.FactorDbConnectionError):
            foxmath.factordb_graph_catalog(api_url=f"http://127.0.0.1:{closed_port}", timeout=0.5, retries=0)

        with self.assertRaises(foxmath.FactorDbResponseError):
            foxmath.factordb_graph_node("bad:json", api_url=self.base_url)

        with self.assertRaises(foxmath.FactorDbResponseError):
            foxmath.factordb_graph_node("bad:schema", api_url=self.base_url)

    def test_schema_and_input_validation_reject_invalid_values(self):
        with self.assertRaises(ValueError):
            foxmath.factordb_graph(node="workbench:gnfs", from_node="a", to_node="b", api_url=self.base_url)
        with self.assertRaises(ValueError):
            foxmath.factordb_graph(from_node="track:foundations", api_url=self.base_url)
        with self.assertRaises(ValueError):
            foxmath.factordb_graph_node("   ", api_url=self.base_url)
        with self.assertRaises(ValueError):
            foxmath.factordb_graph_catalog(limit=0, api_url=self.base_url)
        with self.assertRaises(ValueError):
            foxmath.factordb_graph_catalog(timeout=-1, api_url=self.base_url)
        with self.assertRaises(ValueError):
            foxmath.factordb_graph_catalog(api_url="file:///etc/passwd")

        bad_bool_int = json.loads(json.dumps(CATALOG_PAYLOAD))
        bad_bool_int["summary"]["total_catalog_nodes"] = True
        with self.assertRaises(foxmath.FactorDbResponseError):
            foxmath.GraphResponse.from_dict(bad_bool_int)

        missing_active = json.loads(json.dumps(NODE_PAYLOAD))
        missing_active["active_node"] = None
        with self.assertRaises(foxmath.FactorDbResponseError):
            foxmath.GraphResponse.from_dict(missing_active)

    def test_formatters_and_cli_graph_subcommand(self):
        catalog_text = foxmath.format_factordb_graph(CATALOG_PAYLOAD)
        self.assertIn("GNFS Workbench", catalog_text)
        self.assertIn("track:foundations -> [workbench:gnfs]", catalog_text)

        node_text = foxmath.format_factordb_graph(foxmath.GraphResponse.from_dict(NODE_PAYLOAD))
        self.assertIn("GNFS Deep Dive", node_text)
        self.assertIn("Shared Method (+8)", node_text)

        path_text = foxmath.format_factordb_graph(foxmath.GraphResponse.from_dict(PATH_PAYLOAD))
        self.assertIn("Route: track:foundations -> record:RSA-155", path_text)

        proc_json = subprocess.run(
            [
                sys.executable,
                SCRIPT,
                "graph",
                "--from",
                "track:foundations",
                "--to",
                "record:RSA-155",
                "--level",
                "advanced",
                "--api-url",
                self.base_url,
                "--json",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
            timeout=15,
        )
        self.assertEqual(proc_json.returncode, 0, proc_json.stderr)
        parsed = json.loads(proc_json.stdout)
        self.assertEqual(parsed["command"], "graph")
        self.assertEqual(parsed["mode"], "path")
        self.assertEqual(parsed["path"]["hop_count"], 1)

        proc_404 = subprocess.run(
            [
                sys.executable,
                SCRIPT,
                "graph",
                "--node",
                "unknown:xyz",
                "--api-url",
                self.base_url,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
            timeout=15,
        )
        self.assertEqual(proc_404.returncode, 1)
        self.assertIn("HTTP 404", proc_404.stderr)

    def test_get_retries_transient_5xx_and_connection_reset_with_backoff(self):
        self.__class__.flaky_counts.clear()
        with mock.patch("foxmath.foxmath.time.sleep") as sleep_mock:
            node_resp = foxmath.factordb_graph_node(
                "flaky:5xx",
                api_url=self.base_url,
                retries=2,
                backoff=0.1,
            )
        self.assertEqual(node_resp.active_node.id, "workbench:gnfs")
        self.assertEqual(self.__class__.flaky_counts["flaky:5xx"], 3)
        self.assertEqual([call.args[0] for call in sleep_mock.call_args_list], [0.1, 0.2])

        self.__class__.requests.clear()
        with mock.patch("foxmath.foxmath.time.sleep") as sleep_mock:
            with self.assertRaises(foxmath.FactorDbError) as ctx_503:
                foxmath.factordb_graph_node(
                    "always:503",
                    api_url=self.base_url,
                    retries=2,
                    backoff=0.05,
                )
        self.assertIn("HTTP 503", str(ctx_503.exception))
        self.assertEqual(len(self.__class__.requests), 3)
        self.assertEqual([call.args[0] for call in sleep_mock.call_args_list], [0.05, 0.1])

        self.__class__.flaky_counts.clear()
        with mock.patch("foxmath.foxmath.time.sleep") as sleep_mock:
            dropped = foxmath.factordb_graph_node(
                "flaky:drop",
                api_url=self.base_url,
                retries=2,
                backoff=0.05,
            )
        self.assertEqual(dropped.active_node.id, "workbench:gnfs")
        self.assertEqual(self.__class__.flaky_counts["flaky:drop"], 2)
        self.assertEqual([call.args[0] for call in sleep_mock.call_args_list], [0.05])

    def test_non_retryable_4xx_and_post_submit_fail_fast(self):
        self.__class__.requests.clear()
        with mock.patch("foxmath.foxmath.time.sleep") as sleep_mock:
            with self.assertRaises(foxmath.FactorDbBadRequestError):
                foxmath.factordb_graph_catalog(category="invalid", api_url=self.base_url, retries=3, backoff=0.5)
        self.assertEqual(len(self.__class__.requests), 1)
        sleep_mock.assert_not_called()

        self.__class__.requests.clear()
        with mock.patch("foxmath.foxmath.time.sleep") as sleep_mock:
            with self.assertRaises(foxmath.FactorDbNotFoundError):
                foxmath.factordb_graph_node("unknown:xyz", api_url=self.base_url, retries=3, backoff=0.5)
        self.assertEqual(len(self.__class__.requests), 1)
        sleep_mock.assert_not_called()

        self.__class__.requests.clear()
        with mock.patch("foxmath.foxmath.time.sleep") as sleep_mock:
            with self.assertRaises(foxmath.FactorDbError) as ctx_post:
                foxmath.factordb_submit(15, [3, 5], api_url=self.base_url, auth=("u", "p"))
        self.assertIn("HTTP 503", str(ctx_post.exception))
        self.assertEqual(len(self.__class__.requests), 1)
        sleep_mock.assert_not_called()

        with self.assertRaises(ValueError):
            foxmath.factordb_graph_catalog(retries=-1, api_url=self.base_url)
        with self.assertRaises(ValueError):
            foxmath.factordb_graph_catalog(retries=True, api_url=self.base_url)
        with self.assertRaises(ValueError):
            foxmath.factordb_graph_catalog(backoff=-0.1, api_url=self.base_url)
        with self.assertRaises(ValueError):
            foxmath.factordb_graph_catalog(backoff=float("nan"), api_url=self.base_url)


if __name__ == "__main__":
    unittest.main()

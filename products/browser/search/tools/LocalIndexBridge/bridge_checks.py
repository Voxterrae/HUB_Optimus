"""Real process contract tests for the local-index laboratory bridge."""
import json
import os
from pathlib import Path
import socket
import subprocess
import unittest

HERE = Path(__file__).resolve().parent
DLL = HERE / "bin/Release/net10.0/LocalIndexBridge.dll"
DOTNET = os.environ.get("DOTNET_HOST", "dotnet")


def invoke(query):
    p = subprocess.run(
        [DOTNET, str(DLL)], input=query, text=True,
        encoding="utf-8", capture_output=True, timeout=30,
    )
    result = json.loads(p.stdout)
    assert set(result) == {"status", "provider", "indexedDocuments", "results", "error"}
    assert p.stderr == "", "Unexpected diagnostic output"
    return p.returncode, result


class BridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DLL.is_file():
            raise RuntimeError("Build LocalIndexBridge with the reviewed SDK in Release before running this suite.")

    def test_real_catalog(self):
        code, result = invoke("Optimus Search")
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["indexedDocuments"], 8)
        self.assertTrue(result["results"])
        self.assertTrue(any("Optimus Search" in r["title"] for r in result["results"]))
        for row in result["results"]:
            self.assertEqual(set(row), {"title", "url", "snippet", "source"})

    def test_no_match(self):
        code, result = invoke("zzqxwvvnoresult123")
        self.assertEqual(code, 0)
        self.assertEqual(result["results"], [])

    def test_empty(self):
        code, result = invoke("")
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "invalid-query")

    def test_too_long(self):
        code, result = invoke("x" * 501)
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "invalid-query")

    def test_occupied_port_not_replaced(self):
        with socket.socket() as listener:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind(("127.0.0.1", 17831))
            listener.listen()
            code, result = invoke("Optimus")
            self.assertNotEqual(code, 0)
            self.assertEqual(result["status"], "unavailable")
            # Check the same listening socket without creating an accepted
            # connection: that would leave a test-owned TIME_WAIT on this port.
            self.assertEqual(listener.getsockname(), ("127.0.0.1", 17831))
            self.assertEqual(listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN), 1)

    def test_repeated_search_releases_port(self):
        for _ in range(2):
            code, _ = invoke("Windows")
            self.assertEqual(code, 0)
        with socket.socket() as check:
            check.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            check.bind(("127.0.0.1", 17831))
            check.listen()


if __name__ == "__main__":
    unittest.main()

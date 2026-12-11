import json
import os
import socket
import subprocess
import sys
import time
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from menu_app import menu_total  # noqa: E402


class MenuTests(unittest.TestCase):
    def test_order_total_uses_integer_sen(self):
        self.assertEqual(menu_total([1, 2, 3]), 1850)

    def test_invalid_items_are_rejected(self):
        for items in ([], [99], [True], "1"):
            with self.subTest(items=items), self.assertRaises(ValueError):
                menu_total(items)

    def test_deploy_and_redeploy(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        env = dict(os.environ, MENU_APP_PORT=str(port))
        pid = None
        try:
            for _ in range(2):
                result = subprocess.run([sys.executable, "deploy.py"], cwd=ROOT,
                                        env=env, text=True, capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                current_pid = int((ROOT / ".runtime/app.pid").read_text())
                if pid is not None:
                    self.assertEqual(current_pid, pid)
                pid = current_pid
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/menu") as response:
                self.assertEqual(len(json.load(response)["items"]), 3)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as response:
                self.assertIn("Place order", response.read().decode("utf-8"))
            request = urllib.request.Request(f"http://127.0.0.1:{port}/api/orders",
                                             data=b'{"items":[1,3]}',
                                             headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(request) as response:
                self.assertEqual(json.load(response)["total_rm"], "11.50")
            (ROOT / ".runtime/config.json").write_text("invalid json", encoding="utf-8")
            result = subprocess.run([sys.executable, "deploy.py"], cwd=ROOT,
                                    env=env, text=True, capture_output=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(int((ROOT / ".runtime/app.pid").read_text()), pid)
            self.assertEqual(json.loads((ROOT / ".runtime/config.json").read_text())["port"], port)
        finally:
            if pid is not None:
                os.kill(pid, 15)


if __name__ == "__main__":
    unittest.main()

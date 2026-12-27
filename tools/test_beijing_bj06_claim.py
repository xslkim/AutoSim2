"""All claim files and subprocesses are confined to a temporary directory."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import beijing_bj06_claim as claims


class ClaimTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name) / "claims"
        redirect = patch.object(claims, "CLAIMS", self.base)
        redirect.start()
        self.addCleanup(redirect.stop)

    def test_role_lifecycle(self):
        self.assertEqual(claims.state("1"), "open")
        with self.assertRaises(ValueError):
            claims.verify(1, "token")
        token = claims.claim(1)
        self.assertRegex(token, r"^[0-9a-f]{16}$")
        self.assertEqual(claims.state("1"), "active")
        claims.verify("1", token)
        record = self.base / "role-1.json"
        original = record.read_bytes()
        self.assertNotIn(token.encode(), original)
        with self.assertRaisesRegex(ValueError, "已被占用"):
            claims.claim("1")
        token2 = claims.claim("2")
        for wrong in ("", None, token2, "错误"):
            with self.assertRaises(ValueError):
                claims.finish(1, wrong)
        self.assertEqual(claims.state(1), "active")
        claims.finish("1", token)
        self.assertEqual(claims.state(1), "done")
        self.assertEqual(claims.state(2), "active")
        for func, args in ((claims.claim, (1,)), (claims.verify, (1, token)),
                           (claims.finish, ("1", token))):
            with self.assertRaisesRegex(ValueError, "已完成"):
                func(*args)
        self.assertEqual(record.read_bytes(), original)

    def test_invalid_roles(self):
        for role in (0, 6, True, 2.0, "01", " 1 ", "5/", "../1", None):
            with self.assertRaises(ValueError):
                claims.claim(role)
        self.assertFalse(self.base.exists())

    def test_never_take_over_abandoned_record(self):
        self.base.mkdir()
        path = self.base / "role-4.json"
        path.write_bytes(b"{")
        self.assertEqual(claims.state(4), "active")
        with self.assertRaisesRegex(ValueError, "已被占用"):
            claims.claim(4)
        with self.assertRaisesRegex(ValueError, "记录异常"):
            claims.verify(4, "guess")
        self.assertEqual(path.read_bytes(), b"{")

    def test_competing_processes(self):
        script = """
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import beijing_bj06_claim as c
c.CLAIMS = Path(sys.argv[2])
print("ready", flush=True)
input()
try:
    print(json.dumps({"token": c.claim("5")}))
except ValueError as exc:
    print(json.dumps({"error": str(exc)}))
"""
        args = [sys.executable, "-B", "-c", script, str(Path(__file__).resolve().parent), str(self.base)]
        workers = [subprocess.Popen(args, text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE) for _ in range(2)]
        try:
            for worker in workers:
                self.assertEqual(worker.stdout.readline().strip(), "ready")
            for worker in workers:
                worker.stdin.write("go\n")
                worker.stdin.flush()
            answers = []
            for worker in workers:
                stdout, stderr = worker.communicate(timeout=10)
                self.assertEqual(worker.returncode, 0, stderr)
                answers.append(json.loads(stdout))
            winner, = [x["token"] for x in answers if "token" in x]
            loser, = [x["error"] for x in answers if "error" in x]
            self.assertIn("已被占用", loser)
            claims.verify(5, winner)
        finally:
            for worker in workers:
                if worker.poll() is None:
                    worker.kill()
                    worker.communicate()

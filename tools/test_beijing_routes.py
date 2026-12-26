"""Exercise the BJ03 queue against throwaway worker clones, without image files or renderers."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BASE_REF = "refs/remotes/origin/bj/bj03/base"
BELT = "refs/BJ/baidu_streetview/manifest.json"
FILES = ("tools/beijing_routes.py", "tools/beijing_dispatch.py", "configs/beijing_routes.json",
         "configs/beijing_dispatch.json", BELT, "refs/BJ_CBD/streetview/manifest.json")


class BeijingRoutesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # In particular, don't inherit a real index or worktree from a Git hook.
        cls.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        cls.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", PYTHONUTF8="1")
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.template = Path(tmp.name)
        for name in FILES:
            dest = cls.template / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dest)
        code = "import json, beijing_routes as r; print(json.dumps(r.load_routes()))"
        cls.routes = json.loads(subprocess.check_output(
            [sys.executable, "-B", "-c", code], cwd=cls.template / "tools", env=cls.env))

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
            cwd=self.repo, env=self.env, encoding="utf8", stderr=subprocess.STDOUT).strip()

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "worker fixture")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        shutil.copytree(self.template, self.repo, dirs_exist_ok=True)
        self.jobs = self.routes["A"]
        self.git("init", "-q", "-b", "bj/bj03/a")
        # The inherited ZGC package predates waves. Its files may be reused.
        old = self.repo / "districts/beijing/zgc"
        old.mkdir(parents=True)
        (old / "build.py").write_text("# prior model\n", "utf8")
        (old / "report.md").write_text("# BJ02\n", "utf8")
        packet = dict(id="zgc", cell=[-13, 7], bounds_xy_m=[-13000, 7000, -12000, 8000],
                      edge="north", base="1"*40, status="needs-input", references=["ZGC_02_axis"],
                      minutes=14, boundary=[])
        (old / "handoff.json").write_text(json.dumps(packet), "utf8")
        self.commit()
        self.base = self.git("rev-parse", "HEAD")
        self.git("update-ref", BASE_REF, self.base)

    def cli(self, mode, *args, ok=True, machine="A"):
        cmd = [sys.executable, "-B", "tools/beijing_routes.py"]
        if mode != "--board":
            cmd.extend(["--machine", machine])
        cmd.extend([mode, *args])
        proc = subprocess.run(cmd, cwd=self.repo, env=self.env, capture_output=True, encoding="utf8")
        self.assertEqual(proc.returncode == 0, ok, (cmd, proc.stdout, proc.stderr))
        if ok and mode in ("--next", "--resume"):
            return json.loads(proc.stdout)
        return proc.stdout

    def deliver(self, ticket, **changes):
        directory = self.repo / ticket["code_dir"]
        directory.mkdir(parents=True, exist_ok=True)
        packet = {k: ticket[k] for k in ("id", "cell", "bounds_xy_m", "edge", "wave", "machine")}
        packet.update(base=self.base, status="needs-input", minutes=10, boundary=[],
                      references=[ticket["focus"]])
        packet.update(changes)
        (directory / "handoff.json").write_text(json.dumps(packet), "utf8")
        for name in ("report.md", "build.py"):
            path = directory / name
            if not path.exists() and (name != "build.py" or packet["status"] != "blocked"):
                path.write_text("# BJ03 fixture\n", "utf8")
        self.commit()

    def test_actual_route_ownership_and_views(self):
        self.assertEqual(set(self.routes), set("ABC"))
        images = {r["id"]: r for r in json.loads((self.repo / BELT).read_bytes())["images"]}
        seen_cells, seen_ids = set(), set()
        for machine, jobs in self.routes.items():
            self.assertEqual([t["seq"] for t in jobs], list(range(1, 9)))
            for t in jobs:
                self.assertEqual((t["wave"], t["stage"], t["machine"]), ("bj03", "route", machine))
                self.assertEqual(t["branch"], f"bj/bj03/{machine.lower()}")
                self.assertEqual(t["code_dir"], "districts/beijing/" + t["id"])
                self.assertEqual(t["local_out"], "outputs/beijing_jobs/" + t["id"])
                self.assertNotIn(t["id"], seen_ids)
                self.assertNotIn(tuple(t["cell"]), seen_cells)
                seen_ids.add(t["id"])
                seen_cells.add(tuple(t["cell"]))
                self.assertFalse(images[t["focus"]]["is_closeup"])
                self.assertEqual([r["id"] for r in t["reference_views"]], [t["focus"], *t["detail"]])
                for view in t["reference_views"]:
                    image = images[view["id"]]
                    self.assertEqual(image["tile_1km_guomao_v6"], t["cell"])
                    self.assertEqual(view["file"], "refs/BJ/baidu_streetview/" + image["file"])

    def test_inherited_package_partial_blocked_and_done(self):
        blocked = next(t for t in self.jobs[1:] if t["id"] != "zgc")
        for i, t in enumerate(self.jobs):
            ticket = self.cli("--next")
            self.assertEqual({k: ticket[k] for k in t}, t)
            self.assertEqual(ticket["base"], self.base)
            self.assertEqual(ticket["remaining"], len(self.jobs) - i)
            if t == blocked:
                self.deliver(t, status="blocked", reason="Missing viewpoint for this street segment")
                self.assertFalse((self.repo / t["code_dir"] / "build.py").exists())
            else:
                self.deliver(t)
            if i == 0:
                self.cli("--check")
        self.cli("--check")
        self.assertIs(self.cli("--next")["done"], True)

    def test_board_reads_remote_refs_and_rejects_cross_machine_changes(self):
        refs = {m: "refs/remotes/origin/" + jobs[0]["branch"] for m, jobs in self.routes.items()}
        self.deliver(self.jobs[0])
        for machine, ref in refs.items():
            self.git("update-ref", ref, "HEAD" if machine == "A" else self.base)
        self.deliver(self.jobs[1])  # Local only, deliberately absent from the board.
        board = self.cli("--board")
        for machine, index in (("A", 1), ("B", 0), ("C", 0)):
            line = next(row for row in board.splitlines() if row.startswith(machine + " |"))
            self.assertIn(f"recorded {index}/8", line)
            self.assertIn("next " + self.routes[machine][index]["id"], line)
        self.git("update-ref", refs["B"], "HEAD")
        self.assertIn("B | Outside assigned scope", self.cli("--board", ok=False))

    def test_record_blocked_requires_current_job_and_reason(self):
        self.deliver(self.jobs[0])
        current = self.jobs[1]
        folder = self.repo / current["code_dir"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "report.md").write_text("# Waiting for a reference\n", "utf8")
        handoff = folder / "handoff.json"
        reason = "Missing viewpoint, request a new survey"
        flags = ("--minutes", "10", "--result", "blocked", "--reason")
        self.cli("--record", self.jobs[2]["id"], *flags, reason, ok=False)
        self.cli("--record", current["id"], *flags, "short", ok=False)
        self.assertFalse(handoff.exists())
        self.cli("--record", current["id"], *flags, reason)
        data = json.loads(handoff.read_bytes())
        self.assertEqual((data["base"], data["status"], data["minutes"], data["reason"]),
                         (self.base, "blocked", 10, reason))
        self.assertFalse((folder / "build.py").exists())
        self.assertFalse(data["ue_verified"])
        self.commit()
        self.cli("--check")
        self.assertEqual(self.cli("--next")["id"], self.jobs[2]["id"])

    def test_other_machines_start_on_their_own_routes(self):
        for machine in ("B", "C"):
            task = self.routes[machine][0]
            self.git("branch", "-m", task["branch"])
            self.assertEqual(self.cli("--next", machine=machine)["id"], task["id"])

    def test_missing_remote_base(self):
        self.git("update-ref", "-d", BASE_REF)
        for mode in ("--next", "--check"):
            self.cli(mode, ok=False)

    def test_wrong_branch(self):
        self.deliver(self.jobs[0])
        self.git("branch", "-m", "bj/bj03/b")
        self.cli("--check", ok=False)

    def test_resume_only_unfinished_directory(self):
        self.deliver(self.jobs[0])
        current = self.jobs[1]
        folder = self.repo / current["code_dir"]
        folder.mkdir(parents=True)
        rel = current["code_dir"]+"/bridge.py"
        (self.repo / rel).write_text("# pending\n", "utf8")
        resumed = self.cli("--resume")
        self.assertEqual(resumed["open_edits"], [rel])
        self.assertEqual(resumed["id"], current["id"])
        self.cli("--next", ok=False)
        (self.repo / "tools/other.py").write_text("# unrelated\n", "utf8")
        self.cli("--resume", ok=False)

    def test_dirty_then_committed_global_file(self):
        self.deliver(self.jobs[0])
        (self.repo / "tools/unrelated.py").write_text("# outside\n", "utf8")
        for mode in ("--next", "--check"):
            self.cli(mode, ok=False)
        self.commit()
        self.cli("--check", ok=False)

    def test_other_machine_package(self):
        self.deliver(self.jobs[0])
        self.deliver(self.routes["B"][0])
        self.cli("--check", ok=False)

    def test_changed_code_without_current_handoff(self):
        folder = self.repo / self.jobs[0]["code_dir"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "build.py").write_text("# new model\n", "utf8")
        self.commit()
        self.cli("--check", ok=False)

    def test_invalid_handoffs(self):
        for change in (dict(base="2"*40), dict(machine="C"), dict(wave="bj02"),
                       dict(references=["unassigned"]), dict(status="blocked", reason="short")):
            with self.subTest(change=change):
                self.deliver(self.jobs[0], **change)
                self.cli("--check", ok=False)


if __name__ == "__main__":
    unittest.main()

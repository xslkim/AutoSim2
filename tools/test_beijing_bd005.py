"""BD_005 handover and cross-batch deduplication using temporary synthetic records."""
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

import beijing_bd003 as capture
import beijing_bj08 as wave


def write_rows(folder, rows):
    folder.mkdir(exist_ok=True)
    with (folder/"manifest.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=capture.FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def record(folder, row, pid, color):
    name = row["shot"] + ".png"
    row.update(status="ok", file=name, source="test", locator="synthetic", usage="test",
               capture_date="2023-01", group="G1", position=pid, panoid=pid,
               direction="east", anchor1="A", anchor2="B", evidence="test")
    Image.new("RGB", (4, 4), color).save(folder/name)


class CaptureHandover(unittest.TestCase):
    def test_plan(self):
        work = wave.tickets()
        plan = capture.table(capture.BJ08_TEMPLATE)
        self.assertEqual(len(plan), 16)
        self.assertEqual(len({r["shot"] for r in plan}), 16)
        for a, b in zip(plan[::2], plan[1::2]):
            self.assertEqual(a["shot"][:-2]+"-R", b["shot"])
            self.assertEqual(a["job"], b["job"])
            t = work[a["job"]]
            self.assertEqual(a["shot"][:3], t["code"])
            self.assertIn(a["job"], wave.reference_jobs(t))

    def test_handover(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            with patch.object(capture, "LIB", root), patch.object(wave.prev.old, "PRIVATE", root):
                (root/"manifest.json").write_text('{"images":[]}')
                old = capture.table(capture.TEMPLATE)
                for r in old:
                    r.update(status="missing", note="test")
                for name in ("BD_001", "BD_002", "BD_003"):
                    write_rows(root/name, old)
                fourth, fifth = root/"BD_004", root/"BD_005"
                prior = capture.table(capture.NEXT_TEMPLATE)
                rows = capture.table(capture.BJ08_TEMPLATE)
                write_rows(fourth, prior)
                write_rows(fifth, rows)
                with self.assertRaisesRegex(ValueError, "BD_004"):
                    capture.check(fifth, partial=True)
                for r in prior:
                    r.update(status="missing", note="test")
                record(fourth, prior[0], "prev", "red")
                write_rows(fourth, prior)
                self.assertEqual(capture.check(fifth, partial=True)["images"], 0)
                with self.assertRaisesRegex(ValueError, "待办"):
                    capture.check(fifth)
                for pid, color, issue in (("prev", "blue", "全景重复"), ("new", "red", "像素重复")):
                    record(fifth, rows[2], pid, color)
                    write_rows(fifth, rows)
                    with self.assertRaisesRegex(ValueError, issue):
                        capture.check(fifth, partial=True)
                record(fifth, rows[2], "one", "green")
                write_rows(fifth, rows)
                self.assertFalse(wave.supplements()["shangdi-hub"])
                record(fifth, rows[3], "two", "blue")
                write_rows(fifth, rows)
                self.assertEqual(len(wave.supplements()["shangdi-hub"]), 2)
                self.assertFalse(wave.prev.old.supplement()["shangdi-hub"])
                for r in rows:
                    if r["status"] == "todo":
                        r.update(status="missing", note="test")
                write_rows(fifth, rows)
                self.assertEqual(capture.check(fifth)["ready"], 1)
                sixth = root/"BD_006"
                next_rows = capture.table(capture.TEMPLATES["BD_006"])
                write_rows(sixth, next_rows)
                self.assertEqual(capture.check(sixth, partial=True)["statuses"], {"todo":16})
                record(sixth,next_rows[0],"one","orange")
                write_rows(sixth,next_rows)
                with self.assertRaisesRegex(ValueError,"全景重复"):
                    capture.check(sixth, partial=True)
                record(sixth,next_rows[0],"new-six","green")
                write_rows(sixth,next_rows)
                with self.assertRaisesRegex(ValueError,"像素重复"):
                    capture.check(sixth, partial=True)


if __name__ == "__main__":
    unittest.main()

"""Offline regression checks, no real capture identifiers or network calls."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

if __package__:
    from . import beijing_catalog_street as street
else:
    import beijing_catalog_street as street


class StreetComparison(unittest.TestCase):
    def test_jump_requires_consistent_record(self):
        key = "SAMPLE_ONLY_123"
        url = ("https://map.baidu.com/@1,2,18z#panoid=" + key +
               "&panotype=street&heading=0&pitch=-1&pid=" + key)
        self.assertEqual(street.panorama(url, key), url)
        for bad in (url.replace("https:", "http:"), url + "&pid=" + key,
                    url + "&unknown=1", "manual directions",
                    url.replace("pid=" + key, "pid=wrong"),
                    url.replace("heading=0", "heading=nan"),
                    url.replace("map.baidu.com", "map.baidu.com.example.org"),
                    url.replace("map.baidu.com", "user@map.baidu.com")):
            self.assertEqual(street.panorama(bad, key), "")
        self.assertEqual(street.panorama(url, "DIFFERENT_INDEX"), "")

    def test_neighbors_are_explicit_and_limited(self):
        jobs = {"taiyanggong": ["C09-NE-F", "C09-KD-R", "C09-BY-R"],
                "xingong": ["F05-XL-R", "F05-NK-F", "F05-XG-F"]}
        self.assertEqual(list(street.reference_pool(["taiyanggong-north"], jobs)),
                         ["C09-NE-F", "C09-BY-R"])
        self.assertEqual(list(street.reference_pool(["xingong-south"], jobs)),
                         ["F05-XL-R", "F05-NK-F"])
        self.assertEqual(list(street.reference_pool(["xingong"], jobs)), jobs["xingong"])

    def test_reject_file_outside_batch(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "batch"
            folder.mkdir()
            outside = folder.parent / "unrelated.png"
            Image.new("RGB", (1, 1)).save(outside)
            self.assertIsNone(street.png(folder / ".." / outside.name, folder))

    def test_heading_in_enu(self):
        for target, heading in [([0, 1], 0), ([1, 0], 90), ([-1, 0], 270)]:
            self.assertEqual(street.direction({"eye": [0, 0], "target": target}), heading)


if __name__ == "__main__":
    unittest.main()

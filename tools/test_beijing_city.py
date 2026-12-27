"""Small synthetic checks, no private images, Blender or local PBF."""
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
import shapely as s

import beijing_city as city
import beijing_massing as mass
import beijing_queue as queue


class CityTests(unittest.TestCase):
    def test_grid(self):
        poly = s.box(-1200,0,1300,800)
        xy,boxes,districts = city.cells_for(poly,{"west":s.box(-1200,0,0,800),"east":s.box(0,0,1300,800)})
        self.assertEqual([tuple(a) for a in xy],[(-2,0),(-1,0),(0,0),(1,0)])
        self.assertEqual(list(districts),["west","west","east","east"])
        self.assertAlmostEqual(sum(s.area(boxes)),poly.area)

    def test_ownership_and_segments(self):
        poly=s.box(-1000,0,1000,1000)
        xy,boxes,_=city.cells_for(poly,{"city":poly})
        c=sqlite3.connect(":memory:")
        c.execute("CREATE TABLE features(kind,subtype,tags,geom)")
        c.executemany("INSERT INTO features VALUES(?,?,?,?)",[
            ("road","trunk_link","{}",s.to_wkb(s.LineString([(-1100,100),(1100,100)]))),
            ("road","service","{}",s.to_wkb(s.LineString([(0,0),(0,500)]))),
            ("building","office",'{"height":"18"}',s.to_wkb(s.box(-5,500,5,540)))])
        res,count=city.measure(c,poly,xy,boxes)
        self.assertEqual(count,{"way_records":2,"building_records":1})
        self.assertEqual(list(res["road_m"]),[1000,1500])
        self.assertEqual(list(res["buildings"]),[0,1])
        self.assertEqual(list(res["main_m"]),[1000,1000])
        self.assertEqual(list(res["height_tag"]),[0,1])
        c.close()

    def test_empty(self):
        self.assertEqual(city.classify(0,0),"unmapped")
        self.assertEqual(city.classify(12,0),"roads")
        self.assertEqual(city.classify(0,5),"buildings")
        self.assertEqual(city.classify(12,5),"both")

    def test_dimensions(self):
        self.assertEqual(mass.height("office",{"height":"21 m","building:levels":"6"}),(21.,"explicit_m"))
        self.assertEqual(mass.height("office",{"height":"na","building:levels":"8"}),(25.6,"estimated_levels"))
        self.assertEqual(mass.height("house",{"height":"9999"})[1],"estimated_default")
        self.assertAlmostEqual(mass.radius("primary",{"lanes":"2"}),3.3)
        self.assertEqual(mass.radius("service",{"width":"5 m"}),2.5)

    def test_negative_block(self):
        self.assertEqual(mass.select([dict(x="-1",y="-5",district="test",input="roads",job="job")],True),[(-1,-2)])

    def test_release_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            for f in ("ready.md","assignment.json","views.json","shop_checks.json"):
                (p/f).write_text("{}")
            for d in ("core","context"):
                (p/d).mkdir()
                (p/d/"section.json").write_text(json.dumps({"batches":[{"file":"mesh.npz"}]}))
                (p/d/"mesh.npz").write_bytes(b"abc")
            names=queue.files(p)
            h=queue.digest(p,names)
            (p/"context"/"mesh.npz").write_bytes(b"def")
            self.assertNotEqual(h,queue.digest(p,names))
            (p/"core"/"section.json").write_text(json.dumps({"batches":[{"file":"../oops.npz"}]}))
            with self.assertRaises(ValueError):
                queue.files(p)


if __name__=="__main__":
    unittest.main()

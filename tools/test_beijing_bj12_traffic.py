"""CPU-only traffic checks. No model generation, claims or renderer."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

import beijing_bj12_traffic as t


def motor(x=0., y=0., z=0.):
    return np.array([x,y]),z,sh.box(x-.90,y-2.27,x+.90,y+2.27)


class Traffic(unittest.TestCase):
    def inspect(self, fixed, x, skin=None, z=.73, floor=0.):
        def slices(core, level):
            if level != z:
                return
            yield False,np.array([sh.LineString([(x,-5),(x,5)])]),np.array([fixed])
            if skin:
                yield True,np.array([sh.LineString([(-1.,0.),(1.,0.)])]),np.array([skin])

        with patch.object(t,"_vehicles",return_value=[motor(z=floor)]), \
             patch.object(t,"sections",side_effect=slices):
            result = t.check("taiyanggong-north",Path("."))
        json.dumps(result,allow_nan=False)
        return result

    def test_jobs(self):
        from beijing_bj11 import tickets
        self.assertEqual(set(tickets())|{"fushi-brt"},t.JOBS)
        self.assertFalse(t.check("other",Path("missing"))["issues"])

    def test_skin_and_inner_contacts(self):
        for material in ("TYGN_R_GuardrailWhite","TYGN_G_Bark","TYGN_B_BaseGranite","LobbyWall"):
            for skin in ("T_pearl","T_windshield"):
                with self.subTest(fixed=material,skin=skin):
                    r = self.inspect(material,.85,skin)
                    self.assertEqual(len(r["issues"]),1)
                    contact = r["examples"][0]["contacts"][0]
                    self.assertEqual(contact["kind"],"skin_crossing")
                    self.assertEqual(contact["xyz"],[.85,0.,.73])
        self.assertTrue(self.inspect("TreeTrunk",.2)["issues"])
        self.assertTrue(self.inspect("TreeTrunk",.8,"T_bone",z=.23)["issues"])
        self.assertTrue(self.inspect("Fence",.98,"T_charcoal_car",z=1.05)["issues"])
        self.assertTrue(self.inspect("Fence",.85,"T_cabin",z=2.73,floor=2.)["issues"])
        self.assertFalse(self.inspect("Fence",.85,"T_cabin",floor=2.)["examples"])

    def test_advisories_and_nonmotor(self):
        for mat in ("NYB_E_Hedge2","SD10_L_LightGranite","GuardrailWhite"):
            r = self.inspect(mat,.85)
            self.assertFalse(r["issues"])
            self.assertTrue(r["warnings"])
        self.assertFalse(self.inspect("Fence",.85,"T_denim")["issues"])
        self.assertFalse(self.inspect("AsphaltMain",0,"T_pearl")["examples"])
        self.assertFalse(self.inspect("MedianFenceBlack",1.1,"T_windshield")["examples"])

    def test_h04_corridors_use_body_and_ignore_viaduct(self):
        # First car's centre lies outside the 10 m test. Its nose still intrudes.
        cars = [motor(-18009.6,1592.85),motor(-18007.5,1627.659),
                motor(-18003.,1589.82,8.55),motor(-18030.,1602.)]
        with patch.object(t,"_vehicles",return_value=cars),patch.object(t,"sections",return_value=[]):
            result = t.check("fushi-brt",Path("."))
        self.assertEqual(result["vehicles"],4)
        self.assertEqual(len(result["issues"]),2)
        self.assertEqual(result["corridors"],{"fs-east":[[-18009.6,1592.85]],"fs-west":[[-18007.5,1627.659]]})

    def test_local_frozen_h04(self):
        d = Path(__file__).resolve().parents[1]/"outputs/beijing_local/versions/bj10-final/fushi-brt"
        if not (d/"core/section.json").is_file():
            self.skipTest("Optional BJ10 package unavailable")
        r = t.check("fushi-brt",d)
        self.assertEqual(r["corridors"]["fs-west"],[[-18007.5,1627.659]])
        self.assertEqual(r["corridors"]["fs-east"],[[-18011.,1592.702]])
        self.assertEqual(len(r["issues"]),2)


if __name__=="__main__":
    unittest.main()

"""Fast host-side checks for the isolated BJ13 traffic layer."""
from pathlib import Path
import unittest

import numpy as np
import shapely as sh

from beijing_show_actors import CLIP, ENVELOPE, PROFILES, DistrictIR, Stage, actor, sample_tracks, sweep, traffic


class ActorTests(unittest.TestCase):
    def test_poses_and_contacts(self):
        kinds = {spec[0] for group in PROFILES.values() for spec in group}
        self.assertEqual(kinds,set(ENVELOPE))
        for k,kind in enumerate(sorted(kinds)):
            with self.subTest(kind=kind):
                row = dict(id='sample',kind=kind,position=[-3500.,13000.,.15],
                           yaw_rad=0.,velocity=[1.,0.,0.],style=k)
                positions=[]
                for t in (-CLIP,0.,.25,CLIP):
                    ir = DistrictIR('motion_test')
                    actor(ir,traffic.palette(ir),row,t)
                    v = np.asarray(ir.buffers[0].verts).reshape(-1,3)
                    local = v-row['position']-np.array(row['velocity'])*t
                    positions.append(local)
                    self.assertLess(abs(local[:,2].min()),.004)
                    self.assertTrue((np.abs(local).max(axis=0)*[2.,2.,1.]<=ENVELOPE[kind]).all())
                if kind=='walk':
                    self.assertGreater(np.abs(positions[1]-positions[2]).max(),.04)
                else:
                    np.testing.assert_allclose(positions[0],positions[-1],atol=.001)

    def test_clearance_and_ground(self):
        origin = np.array([0.,0.])
        forward = np.array([1.,0.])
        stage = Stage([],origin)
        road = sh.box(-10,-2,10,2)
        stage.lanes['road']=road
        stage.ground['road',0.]=road
        body = sweep(origin,forward,'car',4.)
        self.assertEqual(stage.fit('car',body),(0.,'road'))
        # A sign straddling the path only during the end of the clip.
        stage.blocks = sh.STRtree([sh.box(4.,-.08,4.1,.08)])
        stage.zmin = np.array([0.])
        self.assertIsNotNone(stage.fit('car',sweep(origin,forward,'car',0.)))
        self.assertIsNone(stage.fit('car',body))
        stage.zmin[:] = 5.
        self.assertIsNotNone(stage.fit('car',body))
        self.assertIsNone(stage.fit('walk',body))
        self.assertIsNone(stage.fit('car',sweep(np.array([8.,0.]),forward,'car',4.)))
        stage.lanes['cycle']=sh.box(-5.,.6,9.,1.99)
        self.assertIsNone(stage.fit('car',body))
        stage.lanes['cycle']=sh.GeometryCollection()
        stage.reserved=[sweep(origin,forward,'walk',1.)]
        self.assertIsNone(stage.fit('car',body))

    def test_replay_stays_inside_checked_interval(self):
        with self.assertRaises(ValueError):
            sample_tracks(Path('.'),dict(seconds=[-CLIP,CLIP]),CLIP+.01)


if __name__=='__main__':
    unittest.main()

"""Run after ragdoll.py. Regression tests for unsupported motion, capture and release."""
import json
import unittest

import mujoco as mj
import numpy as np

from ragdoll import BUILD, DT, MASS, NAMES, RATE, dock, fall, lift, model, pack


class RagdollTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = json.loads((BUILD/'rig.json').read_text())
        cls.bake = json.loads((BUILD/'motion.json').read_text())

    def test_free_flight(self):
        # Put the runner clear of the belt. Internal forces cannot move the centre of mass.
        m,d = model(self.rig,2)
        np.testing.assert_allclose(m.opt.gravity,[0,-.980665,0])
        self.assertAlmostEqual(m.body_subtreemass[m.body('pelvis').id],sum(MASS),places=4)
        d.qpos[1] += .22
        mj.mj_forward(m,d)
        start = d.body('pelvis').subtree_com.copy()
        steps = round(.25/DT)
        for _ in range(steps):
            mj.mj_step(m,d)
        mj.mj_forward(m,d)
        expected = m.opt.gravity*DT**2*steps*(steps+1)/2
        np.testing.assert_allclose(d.body('pelvis').subtree_com-start,expected,atol=.0002)

    def test_replay(self):
        for i,stage in enumerate(self.rig['stages']):
            with self.subTest(station=i):
                m,d = model(self.rig,i)
                drop = fall(m,d,i)
                self.assertFalse(d.eq_active.any())
                self.assertGreater(np.ptp(drop[:,1]),.01)
                carry = lift(m,d,i,stage)
                np.testing.assert_allclose(drop[-1],carry[0],atol=1e-8)
                self.assertGreater(carry[:,1].max(),.96)
                self.assertFalse(d.eq_active.any())
                self.assertTrue(any(m.geom('pad').id in c.geom for c in d.contact))
                rest = dock(self.rig,i,d)
                self.assertGreater(rest[0,1]-rest[-1,1],.13)
                for name,rows in [('fall',drop),('lift',carry),('dock',rest)]:
                    self.assertTrue(self.bake['stages'][i][name]==pack(rows),name+' cache is stale')
                    q = rows[:,3:].reshape((len(rows),len(NAMES),4))
                    dots = np.abs((q[1:]*q[:-1]).sum(axis=2))
                    speed = 2*RATE*np.arccos(np.clip(dots,0,1))
                    # Catch opposite rotations of two harness points during a prone roll.
                    self.assertLess(speed[:,:3].max(),18)
                    self.assertLess(speed.max(),28)


if __name__ == '__main__':
    unittest.main()

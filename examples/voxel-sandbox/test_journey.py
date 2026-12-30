import tempfile
import unittest
from native import World
from journey import Controller, Journey, author, EXTENT


class Contact(unittest.TestCase):
    def setUp(self):
        self.w = self.enterContext(World(EXTENT))
        author(self.w)
        self.j = Journey(self.w,self.enterContext(Controller()),
                         self.enterContext(tempfile.TemporaryDirectory()))

    def test_gravity_jump_land(self):
        b = self.j.body
        b[:3] = (4.25,8.25,5)
        for _ in range(60):
            self.assertTrue(self.j.move(0,0,False))
        self.assertAlmostEqual(b[2],5-9.81*.5**2/2,places=10)
        for _ in range(80):
            self.j.move(0,0,False)
        self.assertAlmostEqual(b[2],2)
        self.assertEqual(b[6],1)
        self.j.move(0,0,True)
        vy = b[5]
        self.j.move(0,0,True)
        self.assertLess(b[5],vy)
        for _ in range(180):
            self.j.move(0,0,False)
        self.assertAlmostEqual(b[2],2)
        self.assertEqual(list(b[3:]),[0,0,0,1])

    def test_wall(self):
        b = self.j.body
        b[:3] = (4,7.75,2)
        for _ in range(120):
            self.j.move(1,0,False)
        self.assertAlmostEqual(b[0],5.5-.28)
        self.assertEqual(b[3],0)

    def test_seam_and_restore(self):
        j = self.j
        self.w.tick()
        self.w.put((8,14,9),4)
        ident = self.w.inspect((8,14,9))
        j.refresh()
        before = self.w.checkpoint()
        j.body[:3] = (23.72,13.75,2)
        self.assertTrue(j.move(1,0,False))
        self.assertEqual(j.key,(1,0))
        self.w.tick()
        j.prepare((2,0))
        self.assertTrue(j.path((0,0)).exists())
        self.assertEqual(len(self.w.resident),1)
        for _ in range(12):
            j.move(-1,0,False)
        self.assertEqual(j.key,(0,0))
        self.assertEqual(self.w.inspect((8,14,9)),ident)
        self.assertEqual(before,self.w.checkpoint())

    def test_blocked_entry_atomic(self):
        self.j.body[:3] = (23.72,14.25,2)
        self.assertTrue(self.j.crossing(0,1))
        self.w.put((0,28,4),4)
        self.assertTrue(self.j.crossing(0,-1))
        before = self.w.checkpoint()
        self.assertFalse(self.j.crossing(0,1))
        self.assertEqual(self.j.key,(0,0))
        self.assertEqual(before,self.w.checkpoint())

    def test_prefetch_parity(self):
        j = self.j
        j.body[:4] = (.5,13.75,2,-4)
        before = self.w.checkpoint()
        for _ in range(24):
            j.prefetch()
        self.assertEqual(before,self.w.checkpoint())
        self.assertTrue(j.crossing(0,-1))
        self.assertEqual(j.key,(-1,0))
        staged = self.w.checkpoint()
        self.assertTrue(j.crossing(0,1))
        self.assertEqual(before,self.w.checkpoint())
        j.prepare((0,-1))
        j.path((-1,0)).unlink()
        self.assertTrue(j.crossing(0,-1))
        self.assertEqual(staged,self.w.checkpoint())

    def test_ceiling_and_invalid_input(self):
        j = self.j
        b = j.body
        before = list(b)
        self.assertFalse(j.move(float("nan"),0,False))
        self.assertEqual(list(b),before)
        self.w.put((8,14,8),4)
        j.refresh()
        apex = 0
        for i in range(60):
            self.assertTrue(j.move(0,0,i==0))
            apex = max(apex,b[2])
        self.assertAlmostEqual(apex,2.2)
        self.assertAlmostEqual(b[2],2)

    def test_opaque_output(self):
        from coast import View
        v = View(self.w,129,97)
        words = v.frame()
        packed = self.j.native.bgra(words)
        self.assertEqual(list(packed),[0xff000000|rgb for rgb in words[::5]])

    def test_north_south_and_local_clocks(self):
        j = self.j
        j.body[:3] = (15.75,17.72,2)
        for key in ((0,1),(0,2),(0,3)):
            j.body[1] = 17.72
            self.assertTrue(j.move(0,1,False))
            self.assertEqual(j.key,key)
            self.assertEqual(self.w.time(self.w.handle),0)
            self.w.tick()
        for index in (2,1,0,-1):
            j.body[1] = .28
            self.assertTrue(j.move(0,-1,False))
            self.assertEqual(j.key,(0,index))
            self.assertEqual(self.w.time(self.w.handle),int(index>0))

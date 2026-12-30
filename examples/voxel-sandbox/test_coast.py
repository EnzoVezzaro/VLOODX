import unittest
from tidefall import run_trace, World, View, EXTENT, author


class CoastTest(unittest.TestCase):
    def test_exact_replay(self):
        a,b = [run_trace(192,108,6) for _ in range(2)]
        self.assertEqual(a["checkpoint"],b["checkpoint"])
        self.assertEqual([r["frame_sha256"] for r in a["rows"]],
                         [r["frame_sha256"] for r in b["rows"]])
        self.assertEqual(a["model_hz"],30)
        self.assertEqual(len({r["rgb_sha256"] for r in a["rows"]}),6)

    def test_camera_and_edit(self):
        with World(EXTENT) as w:
            author(w)
            v = View(w,193,109)
            hit = v.target()
            self.assertIsNotNone(hit)
            v.frame()
            self.assertEqual(w.time(w.handle),0)
            self.assertTrue(v.edit(hit))
            self.assertFalse(v.edit(hit))
            self.assertEqual(w.inspect(hit[0]),(0,0))
            v.fly(1,0,0,.1)
            self.assertFalse(v.edit(hit,1))
            self.assertEqual(w.time(w.handle),0)

    def test_falling_grain(self):
        with World(EXTENT) as w:
            author(w)
            w.put((15,16,14),2)
            grain = w.inspect((15,16,14))
            for _ in range(50):
                w.tick()
            self.assertEqual(w.inspect((15,16,4)),grain)
            self.assertEqual(w.inspect((15,16,14)),(0,0))
            w.tick()
            self.assertEqual(w.inspect((15,16,4)),grain)

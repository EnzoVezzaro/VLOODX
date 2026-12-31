import unittest
from coast import EXTENT, View, author
from native import World, RELEASE
from traverse import audit


class Oracle(unittest.TestCase):
    @unittest.skipUnless(RELEASE in ("v0.8.1","local-abi1"),"Apple Silicon SDK v0.8.0 lacks audit")
    def test_exhaustive_and_corrupted_repeat(self):
        with World(EXTENT) as w:
            author(w)
            w.tick()
            v = View(w,129,97)
            before = w.checkpoint()
            self.assertIsNotNone(w.audit)
            report = audit(v)
            self.assertEqual(report[:7],[1,3,0,129,97,1,129*97])
            self.assertEqual(report[11:17],[129*97,0,129*97,0,5,0])
            self.assertEqual(w.checkpoint(),before)
            render = v.frame

            def corrupt():
                buf = render()
                buf[0] ^= 1
                return buf

            v.frame = corrupt
            with self.assertRaises(RuntimeError):
                audit(v)
            self.assertEqual(w.checkpoint(),before)

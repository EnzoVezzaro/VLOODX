"""Exercise the full event-to-checkpoint path. Requires the desktop extra."""
from itertools import count
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile
try:
    import pygame as pg
except ImportError:
    pg = None


@unittest.skipUnless(pg, "requires pygame-ce")
class InputTest(unittest.TestCase):
    def setUp(self):
        if not os.environ.get("TIDE_WINDOW_TEST"):
            self.enterContext(patch.dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy"))

    def test_controls(self):
        from controls import stick
        self.assertEqual(stick(300, -220), (0, 0))
        x,y = stick(32767, 32767)
        self.assertAlmostEqual(x*x+y*y, 1)
        self.assertAlmostEqual(stick(-32768, 0)[0], -1)

    def test_menu_dig_move_pause_resume_and_save(self):
        import tidefall
        path = Path(self.enterContext(tempfile.TemporaryDirectory()))/"test.tide"
        args = SimpleNamespace(save=path, width=240, height=135, creative=False,
                               pacing=None, snapshot=None, metal_pack=None)
        def key(code, down=True):
            return pg.event.Event(pg.KEYDOWN if down else pg.KEYUP, key=code)
        def button(n):
            return pg.event.Event(pg.CONTROLLERBUTTONDOWN, button=n)
        def run(groups):
            stream=iter(groups)
            ticks=count()
            instant=[0]
            def events():
                instant[0]=next(ticks)*16666667
                pg.event.pump()
                return next(stream)
            with patch.object(pg.event, "get", events), patch.object(tidefall,"now",lambda: instant[0]):
                tidefall.play(args)
            with zipfile.ZipFile(path) as z:
                return json.loads(z.read("journey.json"))
        first=run([[], [key(pg.K_RETURN)], [],
                   [pg.event.Event(pg.MOUSEBUTTONDOWN,button=1),
                    pg.event.Event(pg.MOUSEBUTTONUP,button=1)]]+
                  [[] for _ in range(42)]+
                  [[key(pg.K_s),key(pg.K_LSHIFT),key(pg.K_SPACE)],
                   [pg.event.Event(pg.MOUSEMOTION,rel=(42,-32),pos=(10,10))]]+
                  [[] for _ in range(6)]+
                  [[pg.event.Event(pg.WINDOWFOCUSLOST)], [],
                   [button(pg.CONTROLLER_BUTTON_A)], [],
                   [key(pg.K_k)], [pg.event.Event(pg.QUIT)]])
        self.assertEqual(first["bag"][12], 1, first)
        self.assertLess(first["body"][0],4.25)
        self.assertGreater(first["body"][2],2.)
        self.assertLess(first["camera"][0],.24)
        second=run([[],[pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(120,285))],
                    [],[button(pg.CONTROLLER_BUTTON_RIGHTSHOULDER),key(pg.K_k)],
                    [pg.event.Event(pg.QUIT)]])
        self.assertEqual(second["slot"],first["slot"]+1)
        self.assertEqual(first["bag"],second["bag"])
        self.assertEqual(first["camera"],second["camera"])

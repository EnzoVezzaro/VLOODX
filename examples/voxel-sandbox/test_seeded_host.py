"""Real SDK travel and atomic host manifest publication, no simulated backend."""
import hashlib
import importlib.util
import os
import unittest
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from seeded_host import SeededWorld

A = (0, 0, 0, 0, 0, 0)
B = (1, 0, 0, 1, 0, 0)
C = (2, 0, 0, 2, 0, 0)

def main():
    with TemporaryDirectory(prefix="tidefall-seeded-") as tmp:
        root = Path(tmp)
        with SeededWorld(root, seed=7, bounds=A, quota=2, recipe_version=1) as w:
            try:
                with SeededWorld(root):
                    raise AssertionError("second writer acquired world")
            except RuntimeError as error:
                assert "already open" in str(error)
            original = w.inspect((1, 0, 0))
            cell = w.inspect((0, 0, 0))
            assert original[0] and cell[0]
            assert w.erase((0, 0, 0), cell[0])
            w.step()
            w.travel(B)
            assert w.inspect((0, 0, 0)) is None
            future = w.inspect((16, 0, 0))
            assert future[0] and future[0] != original[0]
            checkpoint = w.checkpoint()
            previous = w.manifest.read_bytes()
            # A simulated filesystem publication failure occurs only after
            # the real native region commit. The old save must survive.
            def fail(_):
                raise OSError("simulated manifest publication failure")
            w._commit_manifest = fail
            try:
                w.travel(C)
            except OSError:
                pass
            else:
                raise AssertionError("expected publication failure")
            assert w.manifest.read_bytes() == previous
            try:
                w.stats()
            except RuntimeError:
                pass
            else:
                raise AssertionError("unpublished state must require reopen")
        with SeededWorld(root) as w:
            assert w.bounds == B and w.checkpoint() == checkpoint and w.recipe_version==1
            assert w.inspect((16, 0, 0)) == future
            w.travel(A)
            assert w.inspect((0, 0, 0)) == (0, 0, 0)
            assert w.inspect((1, 0, 0)) == original
            final = w.checkpoint()
        with SeededWorld(root) as w:
            assert w.bounds == A and w.checkpoint() == final
        print("PASS Tidefall seeded host, original IDs, deleted cell, save/restart and failed-publication recovery",
              hashlib.sha256(final).hexdigest())

    with TemporaryDirectory(prefix="tidefall-seeded-view-") as tmp:
        bounds = (0, 0, 0, 1, 1, 2)
        with SeededWorld(tmp, seed=849, size=(48, 32, 33), bounds=bounds, quota=12, recipe_version=1) as w:
            camera=(4.25,4.25,16.25,0,0,-1,0,1,0,60,0,16.25)
            before=w.checkpoint()
            pixels, meta=w.frame(5,3,camera)
            rgb=bytes(pixels)
            reference, reference_meta=w.frame_reference(5,3,camera)
            assert rgb==bytes(reference) and meta==reference_meta
            assert len(rgb)==45 and meta[3]>0
            hit, geometry=w.pick(5,3,camera,2,1)
            assert hit[0]==1 and w.inspect(hit[1:4])[0]==hit[4]
            assert before==w.checkpoint()
            assert w.erase(hit[1:4],hit[4])
            new, distance=w.pick(5,3,camera,2,1)
            assert new[0]==1 and new[4]!=hit[4] and distance[0]==geometry[0]+.5
            assert bytes(w.frame(5,3,camera)[0])!=b""
        print("PASS Tidefall seeded native camera and ordinary voxel edit.")

@unittest.skipUnless(os.environ.get("TIDE_LOCAL_BUILD") == "1", "seeded world requires the new local ABI")
class NativeSeededHost(unittest.TestCase):
    def test_durable_travel_and_camera(self):
        main()

    @unittest.skipUnless(importlib.util.find_spec("pygame"), "pygame presentation dependency not installed")
    def test_seeded_survey_snapshot(self):
        with TemporaryDirectory(prefix="tidefall-survey-") as tmp:
            root=Path(tmp)
            shot=root/"survey.png"
            subprocess.run([sys.executable,"seeded_survey.py","--folder",str(root/"world"),"--snapshot",str(shot)],
                           cwd=Path(__file__).parent,
                           env=dict(os.environ,SDL_VIDEODRIVER="dummy",SDL_AUDIODRIVER="dummy",PYTHONDONTWRITEBYTECODE="1"),
                           check=True,timeout=45)
            assert shot.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
            with SeededWorld(root/"world") as w:
                assert w.stats()[6]==8796093022208
                assert w.stats()[3]<=16 and w.recipe_version==2

    @unittest.skipUnless(importlib.util.find_spec("pygame"), "pygame presentation dependency not installed")
    def test_native_walking_snapshot_and_resume(self):
        with TemporaryDirectory(prefix="tidefall-walking-") as tmp:
            root=Path(tmp);shot=root/"walk.png"
            subprocess.run([sys.executable,"seeded_survey.py","--folder",str(root/"world"),"--walk","--snapshot",str(shot)],
                           cwd=Path(__file__).parent,env=dict(os.environ,SDL_VIDEODRIVER="dummy",SDL_AUDIODRIVER="dummy",PYTHONDONTWRITEBYTECODE="1"),
                           check=True,timeout=45)
            assert shot.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
            with SeededWorld(root/"world") as w:
                assert w.player_state is not None and w.player_probe(w.player_state[:3])==1
                before=w.checkpoint()
                native=w.player_step(0.0,0.0)
                assert w.player_probe(native[:3])==1 and w.checkpoint()==before
                w.save()
            with SeededWorld(root/"world") as w:
                assert w.player_state==native and w.checkpoint()==before
                x,y,z=native[:3]
                inside=(int(x*2),int(y*2),int(z*2)+1)
                assert w.inspect(inside)==(0,0,0)
                assert not w.put_walk(inside,1) and w.checkpoint()==before
                target=None
                for dx in (3,-3,4,-4):
                    candidate=(inside[0]+dx,inside[1],inside[2])
                    if w.inspect(candidate)==(0,0,0):
                        target=candidate
                        break
                assert target is not None and w.put_walk(target,1)
                placed=w.inspect(target)
                assert placed[0] and placed[1]==1 and w.player_probe(native[:3])==1
                after=w.checkpoint()
            with SeededWorld(root/"world") as w:
                assert w.player_state==native and w.inspect(target)==placed and w.checkpoint()==after

if __name__=="__main__":
    unittest.main()

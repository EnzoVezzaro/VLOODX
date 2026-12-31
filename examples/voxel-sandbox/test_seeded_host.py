"""Real SDK travel and atomic host manifest publication, no simulated backend."""
import hashlib
import importlib.util
import json
import os
import unittest
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from seeded_host import SeededWorld, PublicationUncertain, bounded_read, durable_replace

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

    def test_durable_manifest_rename_boundaries(self):
        with TemporaryDirectory(prefix="tidefall-publication-") as tmp:
            root=Path(tmp)
            real_replace, real_fsync=os.replace,os.fsync
            with SeededWorld(root,seed=7,bounds=A,quota=2,recipe_version=1) as w:
                old_id=w.inspect((1,0,0))[0]
                erased=w.inspect((0,0,0))[0]
                assert w.erase((0,0,0),erased)
                w.travel(B)
                b_id=w.inspect((16,0,0))[0]
                before=w.checkpoint()
                old_manifest=w.manifest.read_bytes()
                # Native travel really commits; manifest rename fails before publication.
                def fail_before(src,dst):
                    if Path(dst)==w.manifest:
                        raise OSError("manifest rename refused")
                    real_replace(src,dst)
                with patch("seeded_host.os.replace",side_effect=fail_before):
                    with self.assertRaisesRegex(OSError,"manifest rename refused"):
                        w.travel(C)
                assert w.manifest.read_bytes()==old_manifest
                with self.assertRaises(RuntimeError):
                    w.stats()
            with SeededWorld(root) as w:
                assert w.bounds==B and w.checkpoint()==before and w.inspect((16,0,0))[0]==b_id
                renamed=False
                def track_rename(src,dst):
                    nonlocal renamed
                    real_replace(src,dst)
                    if Path(dst)==w.manifest:
                        renamed=True
                def fail_after(fd):
                    if renamed:
                        raise OSError("directory fsync refused after manifest rename")
                    real_fsync(fd)
                # The actual rename completes and the new generation becomes
                # visible, but a directory fsync error leaves crash durability uncertain.
                with patch("seeded_host.os.replace",side_effect=track_rename),patch("seeded_host.os.fsync",side_effect=fail_after):
                    with self.assertRaises(PublicationUncertain):
                        w.travel(C)
                assert renamed
                new_manifest=w.manifest.read_bytes()
                assert new_manifest!=old_manifest
                new_cp=json.loads(new_manifest)["checkpoint"].encode("utf-8")
                with self.assertRaises(RuntimeError):
                    w.stats()
            with SeededWorld(root) as w:
                assert w.bounds==C and w.checkpoint()==new_cp
                w.travel(A)
                assert w.inspect((0,0,0))==(0,0,0) and w.inspect((1,0,0))[0]==old_id
            # Model the other legal crash outcome: old manifest is intact and
            # the immutable packets referenced by it remain fully readable.
            durable_replace(root/"world.json",old_manifest)
            with SeededWorld(root) as w:
                assert w.bounds==B and w.checkpoint()==before and w.inspect((16,0,0))[0]==b_id
                w.travel(A)
                assert w.inspect((0,0,0))==(0,0,0) and w.inspect((1,0,0))[0]==old_id

    def test_retry_uncertain_page_publication(self):
        with TemporaryDirectory(prefix="tidefall-page-retry-") as tmp:
            root=Path(tmp)
            real_sync=os.fsync;real_replace=os.replace
            with SeededWorld(root,seed=7,bounds=A,quota=2,recipe_version=1) as w:
                before=w.checkpoint();old=w.manifest.read_bytes()
                renamed=False
                def track(src,dst):
                    nonlocal renamed
                    real_replace(src,dst)
                    if Path(dst).parent==w.pages:
                        renamed=True
                def fail(fd):
                    if renamed:
                        raise OSError("page directory sync refused")
                    real_sync(fd)
                with patch("seeded_host.os.replace",side_effect=track),patch("seeded_host.os.fsync",side_effect=fail):
                    with self.assertRaises(PublicationUncertain):
                        w.travel(B)
                assert renamed and w.checkpoint()==before and w.manifest.read_bytes()==old
                assert len(list(w.pages.iterdir()))==1
                # An existing content-addressed page is not assumed durable
                # after the failed sync. Verify it is synced on retry first.
                with patch("seeded_host.sync_directory",side_effect=OSError("retry refused")) as retry:
                    with self.assertRaisesRegex(OSError,"retry refused"):
                        w.travel(B)
                    retry.assert_called_once_with(w.pages)
                assert w.checkpoint()==before and w.manifest.read_bytes()==old
                w.travel(B)
                after=w.checkpoint()
            with SeededWorld(root) as w:
                assert w.bounds==B and w.checkpoint()==after
                w.travel(A)
                assert w.inspect((0,0,0))[0]!=0

    def test_bounded_actual_file_reads(self):
        with TemporaryDirectory(prefix="tidefall-read-bound-") as tmp:
            p=Path(tmp)/"packet";p.write_bytes(b"abcd")
            assert bounded_read(p,4)==b"abcd"
            with self.assertRaises(ValueError):
                bounded_read(p,3)
            p.write_bytes(b"")
            with self.assertRaises(ValueError):
                bounded_read(p,4)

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

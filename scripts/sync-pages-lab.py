#!/usr/bin/env python3
"""Generate the optional static-hosted Matter Lab UI from the canonical studio."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
studio=root/"studio"; dest=root/"docs"/"lab";dest.mkdir(parents=True,exist_ok=True)
for name in ("lab.js","style.css","brand.css","depth.mjs","native-frame.mjs"):
    shutil.copyfile(studio/name,dest/name)
for folder in ("thumbnails","previews"):
    shutil.copytree(studio/folder,dest/folder,dirs_exist_ok=True)
for src,target in (("vloodx.svg","brand.svg"),("favicon.svg","icon.svg"),("crimson-native.mp4","brand-motion.mp4")):
    shutil.copyfile(root/"docs"/"brand"/src,dest/target)
html=(studio/"index.html").read_text().replace("__SESSION_TOKEN__","__PAGES_PAIRING__").replace('href="/','href="').replace('src="/','src="')
html=html.replace('<span></span> Blood 0.0.26 / Native CPU','<span></span><b id="engineState">Preview · offline</b><button id="connectEngine" aria-haspopup="dialog">Connect engine</button>')
html=html.replace('<div class="viewport">','<div class="viewport"><div id="offlinePreview" hidden><img id="offlineSceneImage" alt=""><div id="offlineSceneNote"></div></div>')
dialog="""<dialog id="pairDialog" aria-labelledby="pairTitle">
<h2 id="pairTitle">Start your Blood engine.</h2>
<p>Matter Lab is a testing interface, not the Vloodx SDK. It runs the real native engine on your computer and displays its frames. No JavaScript physics fallback. A web page cannot start programs on your computer, so run this once:</p>
<pre>vloodx-agent lab --allow-pages</pre>
<p>It updates your installed engine to the latest published Vloodx release, starts it and opens this lab, which connects by itself. Install the <a href="../index.html#install">developer package</a> first if you don't have it. Allow local-network access if your browser asks. Commands stay on loopback.</p>
<p>If automatic pairing is blocked, paste the manual token printed in your terminal:</p>
<form id="pairForm"><label>Local port<input id="pairPort" type="number" value="4193" min="1024" max="65535" required></label><label>Pairing token<input id="pairToken" type="password" autocomplete="off" spellcheck="false" required></label><button id="pairConnect">Connect to native engine</button><button id="pairCancel" type="button">Cancel</button></form>
<p id="pairStatus" role="status"></p><p><a href="../index.html">← Back to Vloodx</a></p></dialog>"""
html=html.replace("</body>",dialog+"\n</body>")
(dest/"index.html").write_text(html)
print("Synchronized hosted lab",dest)

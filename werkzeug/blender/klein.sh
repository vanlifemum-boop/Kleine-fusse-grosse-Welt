#!/bin/sh
# Verkleinert fertige Figuren fuer die Webseite (etwa um zwei Drittel). Braucht: npm i -g @gltf-transform/cli
# Aufruf: sh werkzeug/blender/klein.sh assets/figuren/genua-mama.glb ...
for f in "$@"; do gltf-transform webp "$f" "$f.neu1.glb" --quality 88 >/dev/null && gltf-transform meshopt "$f.neu1.glb" "$f.neu2.glb" --level high >/dev/null && mv "$f.neu2.glb" "$f"; rm -f "$f.neu1.glb"; done

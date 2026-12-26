#!/bin/sh
# Verkleinert fertige Figuren fuer die Webseite (etwa 600 KB auf 250 KB). Braucht: npm i -g @gltf-transform/cli
# Aufruf: sh werkzeug/blender/klein.sh assets/figuren/genua-mama.glb ...
for f in "$@"; do gltf-transform meshopt "$f" "$f.neu.glb" --level high >/dev/null && mv "$f.neu.glb" "$f"; done

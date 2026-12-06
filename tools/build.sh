#!/bin/sh
# Rebuild figures.js from the pose author and the engine. Run from anywhere: sh tools/build.sh
set -e
cd "$(dirname "$0")"
python3 author.py
{ printf '/* Exercise figures for Ridgeline: pose data (from tools/author.py) + engine (tools/engine.js). Built by tools/build.sh. */\nwindow.RL_FIGS='; cat figs.json; printf ';\n'; cat engine.js; } > ../figures.js
rm figs.json
node --check ../figures.js
echo "figures.js rebuilt"

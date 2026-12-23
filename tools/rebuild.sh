#!/bin/sh
set -eu
mkdir -p site/assets master qa/plates docs
${CXX:-c++} -O3 -std=c++17 tools/bake.cpp -o tools/bake
${CXX:-c++} -O3 -std=c++17 tools/raster.cpp -o tools/raster
${CXX:-c++} -O3 -std=c++17 tools/bronze-plate.cpp -o tools/bronze-plate
python3 tools/surface.py
for density in web lite master; do python3 tools/sculpt.py "$density"; done
python3 tools/check-hands.py
python3 tools/check-orbits.py
python3 tools/revision.py
python3 tools/hair-comparison.py
sh tools/plates.sh
python3 tools/bronze-plate.py
node tools/compact.mjs
node tools/pack.mjs

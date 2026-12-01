#!/bin/sh
# Shining Helix: rebuilds every new-region map (layouts, then map data) and checks them all.
# Run from the repo root: sh dev_scripts/maps/build_all.sh
set -e
for b in build_tidemark build_tidemark_route1 build_tidemark_woods build_tidemark_point build_duskmurk build_duskmurk_marsh build_duskmurk_gym build_tidemark_woods_cave build_tidemark_gym; do
    python3 dev_scripts/maps/$b.py
done
for s in make_tidemark_maps make_tidemark_route1_map make_tidemark_woods_map make_tidemark_point_maps make_gloamreach_maps; do
    python3 dev_scripts/maps/$s.py > /dev/null
done
python3 dev_scripts/maps/check_all.py

#!/bin/sh
# Shining Helix: rebuilds every new-region map (layouts, then map data) and checks them all.
# Run from the repo root: sh dev_scripts/maps/build_all.sh
set -e
python3 dev_scripts/maps/make_biome_tilesets.py
for b in build_tidemark build_tidemark_route1 build_tidemark_woods build_tidemark_point build_duskmurk build_duskmurk_marsh build_duskmurk_gym build_tidemark_woods_cave build_tidemark_gym build_canyon_tunnel build_hollowed_canyon build_dig_site build_glacia build_frostbite_route build_frostbite_cavern build_glacia_gym build_dune_scar build_dune_scar_desert build_aegis_ruins build_dune_scar_gym build_lumara build_mainland_routes build_mainland_towns build_mainland_gyms build_magmaw; do
    python3 dev_scripts/maps/$b.py
done
for s in make_tidemark_maps make_tidemark_route1_map make_tidemark_woods_map make_tidemark_point_maps make_gloamreach_maps make_canyon_maps make_friskhold_maps make_dune_scar_maps make_mainland_maps make_ferry; do
    python3 dev_scripts/maps/$s.py > /dev/null
done
python3 dev_scripts/maps/check_all.py

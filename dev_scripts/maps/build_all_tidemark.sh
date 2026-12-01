#!/bin/sh
# Shining Helix: rebuilds every Tidemark Isle map (layouts, then map data) and checks them.
# Run from the repo root: sh dev_scripts/maps/build_all_tidemark.sh
set -e
python3 dev_scripts/maps/build_tidemark.py
python3 dev_scripts/maps/build_tidemark_route1.py
python3 dev_scripts/maps/build_tidemark_woods.py
python3 dev_scripts/maps/build_tidemark_point.py
python3 dev_scripts/maps/make_tidemark_maps.py
python3 dev_scripts/maps/make_tidemark_route1_map.py
python3 dev_scripts/maps/make_tidemark_woods_map.py
python3 dev_scripts/maps/make_tidemark_point_maps.py
python3 - <<'PY'
import sys
sys.path.insert(0, 'dev_scripts/maps')
import maptool as m, validate as v
V, H = v.pairs()
L = m.layouts()
lays = {n: L[n] for n in ('LAYOUT_TIDEMARK_TOWN', 'LAYOUT_TIDEMARK_ROUTE1', 'LAYOUT_TIDEMARK_WOODS', 'LAYOUT_TIDEMARK_POINT')}
for n, lay in lays.items():
    bad = [b for b in v.check(lay, V, H) if not (b[3] >= 0x280 or b[4] >= 0x280 or 0x89 in (b[3], b[4])
                                                 or 0x12b in (b[3], b[4]) or b[4] in (0x1c5, 0x1c6, 0x1c7) or (b[3], b[4]) == (0xdb, 0xb1))]
    print(n, len(bad), 'problems', [(x, y, d, hex(a), hex(c)) for x, y, d, a, c in bad[:8]])
print('route/town join', v.check_seam(lays['LAYOUT_TIDEMARK_ROUTE1'], lays['LAYOUT_TIDEMARK_TOWN'], 0, V))
print('woods/route join', v.check_seam_h(lays['LAYOUT_TIDEMARK_WOODS'], lays['LAYOUT_TIDEMARK_ROUTE1'], 12, H))
print('woods/point join', v.check_seam(lays['LAYOUT_TIDEMARK_WOODS'], lays['LAYOUT_TIDEMARK_POINT'], 0, V))
PY

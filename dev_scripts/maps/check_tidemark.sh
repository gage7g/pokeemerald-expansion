cd /home/claude/pokeemerald-expansion
python3 dev_scripts/maps/build_tidemark.py && python3 dev_scripts/maps/build_tidemark_route1.py && python3 dev_scripts/maps/build_tidemark_woods.py --png /tmp/w1.png
python3 - <<'PY'
import sys
sys.path.insert(0,'dev_scripts/maps'); import maptool as m, validate as v
V,H=v.pairs()
L=m.layouts()
lays={'town':L['LAYOUT_TIDEMARK_TOWN'],'route':L['LAYOUT_TIDEMARK_ROUTE1'],
      'woods':dict(L['LAYOUT_ONE_ISLAND'], id='X', width=32, height=32, blockdata_filepath='data/layouts/TidemarkWoods/map.bin')}
for n,lay in lays.items():
    bad=[b for b in v.check(lay,V,H) if not (b[3]>=0x280 or b[4]>=0x280 or 0x89 in (b[3],b[4]) or b[3] in (0x12b,) or b[4] in (0x1c5,0x1c6,0x1c7))]
    print(n,len(bad)); [print('  ',b[0],b[1],b[2],hex(b[3]),hex(b[4])) for b in bad[:12]]
print('seam route/town',v.check_seam(lays['route'],lays['town'],0,V))
print('seam woods/route',v.check_seam_h(lays['woods'],lays['route'],12,H))
PY

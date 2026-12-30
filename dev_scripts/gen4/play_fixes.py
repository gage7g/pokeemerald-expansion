"""Small fixes found while playing the finished maps. Last step of the rebuild order; safe to run twice."""
# The name sign when you walk into a cave that has its own name on the region map
for m in ('GloamreachTunnel', 'FrostbiteCavern', 'AegisRuins', 'PyroCave'):
    p = 'data/maps/%s/map.json' % m; s = open(p).read()
    open(p, 'w').write(s.replace('"show_map_name": false', '"show_map_name": true')); print('name sign:', m)

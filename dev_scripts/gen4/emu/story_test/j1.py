from drv import *
s=D('s80','j1'); s.do(go('MAP_HELIX_TOWER_1F',26,4,'UP')); s.do(['hold UP 40','wait 100']); settle(s,verbose=False)
s.do(['hold UP 40','wait 300']); print(s.walk(0,3)); s.do(['press UP 6 20','press A 6 90','press DOWN 6 30']); s.do(['press A 6 120']); settle(s)
s.walk(2,5); s.do(['hold DOWN 30','wait 300']); print(s.info())
if s.info()['map']=='HelixTower_B4F':
    print(s.walk(21,20))
    for i in range(6):
        s.do(['hold UP 60','wait 20']); f=settle(s); print(i,f['x'],f['y'],f['map'],f['story'])
        if f['story']: break
os.replace(s.st,'J1')
show('j1',12,13)

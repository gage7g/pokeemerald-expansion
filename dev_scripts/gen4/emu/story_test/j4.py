from drv import *
import drv
s=D('J4','j4')
def at(x,y,d,**k): f=s.walk(x,y); print('at',f['map'],f['x'],f['y']); s.do(['press %s 4 20'%d,'press A 6 60']); return settle(s,**k)
def door(x,y): drv.AVOID=set(); f=s.walk(x,y); s.do(['wait 250']); f=s.info(); print('->',f['map'],f['x'],f['y']); return f
s.do(go('MAP_LUMARA_CITY',48,57)); at(48,58,'DOWN')
door(14,32); 
if s.info()['map']=='Magmaw': s.do(['hold UP 30','wait 250']); print(s.info())
door(46,10); print(s.info())
at(27,21,'UP',pick=True)
print('--- back out'); door(9,9) if s.info()['map']=='PyroCave_B1F' else 0
if s.info()['map']=='PyroCave_B1F': s.do(['hold UP 20','wait 250'])
door(9,41); s.do(['hold DOWN 24','wait 250']) if s.info()['map']=='PyroCave' else 0
print(s.info()); s.walk(43,21); s.do(['hold UP 40','wait 250']); print(s.info()); drv.AVOID=set()
os.replace(s.st,'J5'); show('j4',12,95,.15)

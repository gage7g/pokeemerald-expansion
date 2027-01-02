from drv import *
import drv
s=D('J5','j5')
def at(x,y,d,**k): f=s.walk(x,y); print('at',f['map'],f['x'],f['y']); s.do(['press %s 4 20'%d,'press A 6 60']); return settle(s,**k)
def door(x,y): drv.AVOID=set(); f=s.walk(x,y); s.do(['hold UP 24','wait 250']); f=s.info(); print('->',f['map'],f['x'],f['y']); drv.AVOID=set(); return f
at(30,12,'UP',pick=True); door(30,11)
at(53,39,'UP',pick=True); door(53,38)
at(51,35,'UP',pick=True)
os.replace(s.st,'J6'); show('j5',14,0,.2)

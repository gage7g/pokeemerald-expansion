from drv import *
import drv
s=D('J6','j6')
def at(x,y,d,**k): f=s.walk(x,y); print('at',f['map'],f['x'],f['y']); s.do(['press %s 4 20'%d,'press A 6 60']); return settle(s,**k)
def door(x,y): drv.AVOID=set(); f=s.walk(x,y+1); s.do(['hold UP 40','wait 250']); f=s.info(); print('->',f['map'],f['x'],f['y'],f['script']); drv.AVOID=set(); return f
s.do(go('MAP_LUMARA_CITY',48,60,'DOWN')); s.do(['press A 6 90','press A 6 90']+['press B 6 90']*4); s.do(['press A 6 90']); settle(s)
at(22,13,'UP'); print(s.info()); door(22,11)
s.do(go('MAP_MAREA_LEAGUE_PLAZA',18,11)); door(18,9)
door(12,2)
for n,(x,y) in (('Hank',(8,7)),('Kaito',(9,7)),('Mira',(8,7)),('Lucien',(8,8))):
    settle(s,verbose=False); at(x,y,'UP'); door(x,2)
settle(s,maxn=900)
os.replace(s.st,'J7'); show('j6',14,0,.2)

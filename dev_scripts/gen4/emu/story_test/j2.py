from drv import *
s=D('J1','j2')
def talk(x,y,d,**k): f=s.walk(x,y); s.do(['press %s 4 20'%d,'press A 6 60']); return settle(s,**k)
for ev in range(3):
    f=s.info(); print('EVENING',ev,f['map'],f['x'],f['y'],f['story'])
    talk(41,21,'UP',verbose=False); talk(51,15,'UP')
f=s.info(); print('after bed',f)
# alarm, then belt at (14,29)
talk(14,30,'UP')
f=s.walk(55,11); s.do(['hold UP 20','wait 60']); settle(s)
os.replace(s.st,'J2'); show('j2',12,60,.15)

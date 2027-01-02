from drv import *
s=D('J3','j3')
def at(m,x,y,d,**k): s.do(go(m,x,y,d)); s.do(['press A 6 60']); f=settle(s,**k); return f
at('MAP_CLOUD_RIDGE_GYM',11,6,'UP')
at('MAP_DRAKESHIRE_GYM',12,6,'UP')
at('MAP_NIGHTFALL_CITY',47,16,'UP',verbose=False)
at('MAP_LUMARA_CITY',18,41,'UP')
at('MAP_NIGHTFALL_CITY_GYM',11,5,'UP')
os.replace(s.st,'J4'); show('j3',12,0,.08)

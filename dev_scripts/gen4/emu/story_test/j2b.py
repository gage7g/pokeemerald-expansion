from drv import *
s=D('J2','j2')
s.walk(48,21); f=s.walk(55,11); print(f); s.do(['hold UP 20','wait 60']); f=settle(s)
os.replace(s.st,'J3'); show('j2',12,0,.12)

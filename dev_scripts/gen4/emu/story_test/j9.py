from drv import *
s=D('J9','j9')
s.do(go('MAP_LUMARA_CITY',12,14)); s.walk(12,13); s.do(['press UP 4 20','press A 6 60']); settle(s)
f=s.info(); s.walk(12,12); s.do(['hold UP 40','wait 300']); print(s.info())
s2=D('J5','j9b'); s2.walk(30,12); s2.do(['press UP 4 20','press A 6 60'])
for i in range(40):
    f=s2.info()
    if (struct.unpack('<I',f['battle'])[0]&~1)==T.sy['CB2_UpdatePartyMenu']&~1: break
    s2.do(['press A 5 50'],shot=False)
s2.do(['peek *gSaveBlock1Ptr+490 4','wait 120','press A 6 60','press A 6 60','press START 6 60','press A 6 60','wait 700'])
for i in range(22): s2.do(lose(2)[:-1]+['press A 5 40'])
os.system('cp log/j9b/* log/j9/ 2>/dev/null'); 
import glob
for f in glob.glob('log/j9b/*'): os.replace(f,'log/j9/1'+f.split('/')[-1][1:])
show('j9',12,0,.06)

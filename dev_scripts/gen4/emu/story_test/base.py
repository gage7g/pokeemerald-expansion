import shutil; shutil.copy('test.gba','cur.gba'); shutil.copy('syms.txt','cur.txt')
import T
from kit import *
boot=open('boot.txt').read().strip().split('\n')
PRE='\tsetflag FLAG_BADGE07_GET\n\tsetflag FLAG_BADGE08_GET\n\tsetvar VAR_SH_FINALE, SHF_ST_GENE\n\tsetrespawn HEAL_LOCATION_MAGMAW_CAMP\n\twarp MAP_MAGMAW, 32, 54\n\twaitstate\n\tend'
for n,l,k in [x for x in (('80',80,6),)]:
    b=boot+['press UP 5 20','press A 5 200','shot 0bed',T.script(party(l,k)+SYS+'\tadditem ITEM_CARD_KEY\n\tsetflag FLAG_HELIX_TOWER_LIFT_UNLOCKED\n\tsetflag FLAG_HELIX_TOWER_GATE_OPEN\n\tsettrainerflag TRAINER_SUPER_NERD_LESLIE\n\tsettrainerflag TRAINER_SUPER_NERD_ZAC\n\tspecial HealPlayerParty\n\trelease\n\tend'),'wait 60','poke16 *gSaveBlock2Ptr+14 603','save s'+n,'save s5',T.script(PRE),'wait 330','shot camp','save camp'+n]
    print(T.run('b'+n,b)); uniq('b'+n,4)

from drv import *
s=D('J7','j7'); settle(s,maxn=60,stop=lambda f:f['map']!='MareaLeague_ChampionHall'); os.replace(s.st,'J8')
s=D('J8','j8'); f=settle(s,maxn=150); print(f); os.replace(s.st,'J9'); show('j8',12,0,.12)

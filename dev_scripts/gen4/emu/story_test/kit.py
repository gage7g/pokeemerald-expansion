import T
MONS=[('METAGROSS','METEOR_MASH','EARTHQUAKE','ZEN_HEADBUTT','BULLET_PUNCH'),('DRAGONITE','DRAGON_CLAW','EARTHQUAKE','FIRE_PUNCH','EXTREME_SPEED'),('CHARIZARD','FLAMETHROWER','AIR_SLASH','DRAGON_PULSE','HEAT_WAVE'),
('GYARADOS','WATERFALL','CRUNCH','EARTHQUAKE','ICE_FANG'),('TYRANITAR','CRUNCH','ROCK_SLIDE','EARTHQUAKE','FIRE_PUNCH'),('GARCHOMP','EARTHQUAKE','DRAGON_CLAW','CRUNCH','FIRE_FANG')]
def party(level,n=6): return ''.join('\tgivemon SPECIES_%s, %d, move1=MOVE_%s, move2=MOVE_%s, move3=MOVE_%s, move4=MOVE_%s\n'%((m[0],level)+m[1:]) for m in MONS[:n])
SYS='\tsetflag FLAG_SYS_POKEMON_GET\n\tsetflag FLAG_SYS_B_DASH\n\tsetflag FLAG_BEAT_RIVAL_IN_OAKS_LAB\n'+''.join('\tsetflag FLAG_BADGE0%d_GET\n'%i for i in range(1,6))
def go(m,x,y,d=None,w=330): return [T.script('\twarp %s, %d, %d\n\twaitstate\n\tend'%(m,x,y)),'wait %d'%w]+(['press %s 4 24'%d] if d else [])
def sv(**k): return [T.script(''.join('\tset%s %s%s\n'%('flag' if n.startswith('FLAG') else 'var',n,'' if n.startswith('FLAG') else ', %s'%v) for n,v in k.items())+'\tend'),'wait 6']
BM=T.sy['gBattleMons']
def win(n,gap=45,film=None,frm=0,every=1):
    r=[]
    for i in range(n):
        for b in (0,2):
            a=BM+140*b; r+=['poke16 %x 7D0'%(a+2),'poke16 %x 3E8'%(a+6),'poke16 %x 7D0'%(a+8)]+['poke8 %x 1E'%(a+37+k) for k in range(4)]+['poke16 %x 384'%(a+42),'poke16 %x 384'%(a+46)]
        r+=['poke16 %x 135'%(BM+12),'press A 5 %d'%gap]
        if film and i>=frm and i%every==0: r+=['shot %s_%03d'%(film,i)]
    return r
def lose(n,film=None,frm=0,every=2):
    r=[]
    for i in range(n):
        for b in (0,2): r+=['poke16 %x 1'%(BM+140*b+k) for k in (2,4,6,8,10)]
        r+=['press A 5 40']
        if film and i>=frm and i%every==0: r+=['shot %s_%03d'%(film,i)]
    return r
PICK=['press A 6 60','press A 6 60','press DOWN 6 30','press A 6 60','press A 6 60','press DOWN 6 30','press A 6 60','press A 6 60','press A 6 60','wait 700']
PICK1=['press A 6 60','press A 6 60','press START 6 60','press A 6 60','wait 800']
def uniq(name,cols=9,drop=.03):
    import glob, numpy as np
    from PIL import Image,ImageDraw
    fs=sorted(glob.glob('out/%s/*.png'%name)); keep=[]
    for f in fs:
        a=np.array(Image.open(f).convert('RGB')).astype(int)
        if keep and (np.abs(a-keep[-1][1]).sum(2)>30).mean()<drop: keep[-1]=(f,a); continue
        keep.append((f,a))
    o=Image.new('RGB',(242*cols,162*((len(keep)+cols-1)//cols)),(90,0,90)); d=ImageDraw.Draw(o)
    for i,(f,a) in enumerate(keep): o.paste(Image.fromarray(a.astype('uint8')),(i%cols*242,i//cols*162)); d.text((i%cols*242+2,i//cols*162+1),f.split('/')[-1][:-4],fill=(255,0,255))
    o.save(name+'.png'); print(name,len(fs),'->',len(keep))

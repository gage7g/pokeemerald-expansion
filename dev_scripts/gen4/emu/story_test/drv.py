import T,re,json,struct,collections,subprocess,os
from kit import *
R=T.R; L={l['id']:l for l in json.load(open(R+'data/layouts/layouts.json'))['layouts'] if 'id' in l}
def run1(st,lines,name='d'):
    out=T.run(name,['load '+st]+lines,sav='t.sav'); return out
def peeks(st,items):
    out=T.run('pk',['load '+st]+['peek %s %d'%i for i in items]); r=[]
    for l in out.split('\n'):
        m=re.search(r'[0-9a-f]{8}: ?((?:[0-9a-f]{2} ?)+)',l)
        if m: r.append(bytes.fromhex(m[1].replace(' ','')))
    return r
def varoff():
    T.run('vo',['load s5',T.script('\tsetvar VAR_0x40A9, 0x5AA5\n\tend'),'wait 6','save vo'])
    b=peeks('vo',[('*gSaveBlock1Ptr+%x'%(o),256) for o in range(0,0x3C00,256)]); d=b''.join(b); i=d.index(b'\xa5\x5a'); return i-0xA9*2
VO=None
GN={v:k for k,v in {n['id']:(gi,i) for gi,g in enumerate(json.load(open(R+'data/maps/map_groups.json'))['group_order']) for i,mn in enumerate(json.load(open(R+'data/maps/map_groups.json'))[g]) for n in [{'id':mn}]}.items()}
class D:
    def __init__(s,st,tag): s.st=st; s.tag=tag; s.n=0; os.makedirs('log/'+tag,exist_ok=True); [os.remove('log/%s/%s'%(tag,f)) for f in os.listdir('log/'+tag)]
    def do(s,lines,shot=True,name=None):
        o=T.run('d',['load '+s.st]+lines+['save tmpst']+(['shot %04d'%s.n] if shot else []))
        os.replace('tmpst','drv_'+s.tag); s.st='drv_'+s.tag
        for f in os.listdir('out/d'): os.replace('out/d/'+f,'log/%s/%s'%(s.tag,f if f[0].isdigit() else '%04d_%s'%(s.n,f)))
        s.n+=1; return o
    def info(s):
        global VO
        if VO is None:
            if os.path.exists('varoff.val'): VO=int(open('varoff.val').read())
            else: VO=varoff(); open('varoff.val','w').write(str(VO))
        v=lambda a:'*gSaveBlock1Ptr+%x'%(VO+2*(a-0x4000)); b=peeks(s.st,[('*gSaveBlock1Ptr+0',8),(v(0x4097),2),(v(0x40A1),2),(v(0x4094),2),('%x'%T.sy['sGlobalScriptContextStatus'],1),('%x'%T.sy['gMain'],8)])
        x,y=struct.unpack('<hh',b[0][:4]); g,n=b[0][4],b[0][5]
        return dict(map=GN.get((g,n)),x=x,y=y,story=b[1][0],fin=b[2][0],quest=b[3][0],script=b[4][0]!=2,battle=b[5][4:8])
    def press_through(s,maxn=60,until=None,key='A',chunk=6,quiet=2,b=False):
        """press A (boosting the team in battles) until `until(info)`, or until no script runs for a while"""
        idle=0
        for i in range(maxn):
            s.do(win(chunk,45) if key=='A' else ['mash %s %d 45'%(key,chunk)]); f=s.info()
            if until and until(f): return f
        return f
    def walk(s,tx,ty,run=False):
        """walk to a tile with a path search, checking on the way"""
        stuck=0
        for tr in range(60):
            f=s.info(); 
            if (f['x'],f['y'])==(tx,ty): return f
            p=path(f['map'],(f['x'],f['y']),(tx,ty))
            if not p: print('no path',f,(tx,ty)); return f
            r=[]; 
            for a,b in zip(p,p[1:]):
                d={(1,0):'RIGHT',(-1,0):'LEFT',(0,1):'DOWN',(0,-1):'UP'}[b[0]-a[0],b[1]-a[1]]
                if r and r[-1][0]==d: r[-1][1]+=1
                else: r.append([d,1])
            s.do(['hold %s %d\nwait 14'%(d,16*n-6) for d,n in r[:4]]); g=s.info()
            if g['map']!=f['map']: return g
            if (g['x'],g['y'])==(f['x'],f['y']):
                settle(s,verbose=False); g=s.info()
                if (g['x'],g['y'])==(f['x'],f['y']) and not stuck: stuck=1; continue
                if (g['x'],g['y'])==(f['x'],f['y']): AVOID.add(p[1]); stuck=0      # somebody stands there
            else: stuck=0
        return g
AVOID=set()
def path(m,a,b):
    j=json.load(open(R+f'data/maps/{m}/map.json')); l=L[j['layout']]; w,h=l['width'],l['height']; d=struct.unpack('<%dH'%(w*h),open(R+l['blockdata_filepath'],'rb').read())
    blk={(o['x'],o['y']) for o in j['object_events'] if o['flag']=='0' or ('BREAK' in o['graphics_id'] and m!='Magmaw_Cells') or 'PUSH' in o['graphics_id']}; blk|=AVOID; wp={(o['x'],o['y']) for o in j['warp_events']}
    q=collections.deque([a]); pr={a:None}
    while q:
        c=q.popleft()
        if c==b: break
        for dx,dy in((0,1),(0,-1),(1,0),(-1,0)):
            n=(c[0]+dx,c[1]+dy)
            if n in pr or not(0<=n[0]<w and 0<=n[1]<h): continue
            v=d[n[1]*w+n[0]]; e=v>>12; e0=d[c[1]*w+c[0]]>>12
            if n!=b and (v>>10&3 or n in blk or n in wp or e==1): continue
            if n==b and v>>10&3 and n not in wp: continue
            if e and e0 and e!=e0 and 15 not in(e,e0): continue
            pr[n]=c; q.append(n)
    if b not in pr: return None
    p=[];c=b
    while c: p.append(c); c=pr[c]
    return p[::-1]
def show(tag,cols=10,frm=0,drop=.03,out='log.png'):
    import glob,numpy as np
    from PIL import Image,ImageDraw
    fs=[f for f in sorted(glob.glob('log/%s/*.png'%tag)) if int(f.split('/')[-1][:4])>=frm]; keep=[]
    for f in fs:
        a=np.array(Image.open(f).convert('RGB')).astype(int)
        if keep and (np.abs(a-keep[-1][1]).sum(2)>30).mean()<drop: keep[-1]=(f,a); continue
        keep.append((f,a))
    o=Image.new('RGB',(242*cols,162*((len(keep)+cols-1)//cols)),(90,0,90)); d=ImageDraw.Draw(o)
    for i,(f,a) in enumerate(keep): o.paste(Image.fromarray(a.astype('uint8')),(i%cols*242,i//cols*162)); d.text((i%cols*242+2,i//cols*162+1),f.split('/')[-1][:-4],fill=(255,0,255))
    o.save(out); print(len(fs),'->',len(keep))
CB=T.sy['CB2_Overworld']&~1
def over(f): return (struct.unpack('<I',f['battle'])[0]&~1)==CB
def settle(s,key='A',maxn=400,stop=None,verbose=True,pick=False):
    """go on until nobody talks any more (3 looks in a row without a script)"""
    free=0; f=s.info(); last=None
    for i in range(maxn):
        if verbose and (f['map'],f['story'],f['fin'],over(f))!=last: last=(f['map'],f['story'],f['fin'],over(f)); print(' ',i,f['map'],(f['x'],f['y']),'story',f['story'],'fin',f['fin'],'quest',f['quest'],'' if over(f) else 'NOT FIELD')
        if stop and stop(f): return f
        if over(f):
            if not f['script']:
                free+=1
                if free>=3: return f
                s.do(['wait 60'],shot=False)
            else: free=0; s.do(['press %s 5 50'%key])
        elif (struct.unpack('<I',f['battle'])[0]&~1)==T.sy['CB2_UpdatePartyMenu']&~1 and pick: free=0; s.do(['wait 120','press A 6 60','press A 6 60','press START 6 60','press A 6 60','wait 700'])
        else: free=0; s.do(win(7,45))
        f=s.info()
    print('NOT SETTLED',f); return f

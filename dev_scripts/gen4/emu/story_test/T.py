import re,subprocess,os
R='/home/claude/wt/raid/'; W='/tmp/w/raid/'; sy={}
for l in open(W+'cur.txt'):
    p=l.split()
    if len(p)==3: sy[p[2]]=int(p[0],16)|(p[1] in 'Tt')
BUF=0x0203F000
CPP='arm-none-eabi-cpp -iquote include -I include -Wno-trigraphs -DMODERN=1 -DTESTING=0 -DFIRERED -std=gnu17'
AS='/usr/bin/arm-none-eabi-as -mcpu=arm7tdmi -march=armv4t -meabi=5 --defsym MODERN=1 --defsym FIRERED=1'
def asm(text):
    head=open(R+'data/event_scripts.s').read(); head=head[:head.index('gStdScripts::')]
    inc='\n'.join(l for l in head.split('\n') if re.match(r'\s*(#include|\.include "(asm|constants))',l))
    open(W+'w.s','w').write(inc+'\n\t.section .text\n\t.global _start\n_start:\n'+text+'\n')
    r=subprocess.run(f"cd {R} && tools/preproc/preproc {W}w.s charmap.txt | {CPP} - | tools/preproc/preproc -ie {W}w.s charmap.txt | {AS} -o {W}w.o -",shell=True,capture_output=True,text=True)
    if r.stderr: print(r.stderr[:1500])
    u=set(subprocess.run(f'arm-none-eabi-nm -u {W}w.o',shell=True,capture_output=True,text=True).stdout.split())-{'U'}
    d=''.join(' --defsym=%s=0x%x'%(s,sy[s]) for s in u)
    subprocess.run(f'arm-none-eabi-ld {d} -Ttext=0x{BUF:x} -o {W}w.elf {W}w.o && arm-none-eabi-objcopy -O binary -j .text {W}w.elf {W}w.bin',shell=True,check=True)
    return open(W+'w.bin','rb').read()
def script(text):
    b=asm(text); b+=b'\0'*(-len(b)%4)
    return '\n'.join(['poke32 %x %02x%02x%02x%02x'%(BUF+i,b[i+3],b[i+2],b[i+1],b[i]) for i in range(0,len(b),4)]+['script 05 w:%x'%BUF])
def run(name,lines,sav='t.sav'):
    os.makedirs(W+'out/'+name,exist_ok=True)
    for f in os.listdir(W+'out/'+name): os.remove(W+'out/'+name+'/'+f)
    open(W+name+'.txt','w').write('\n'.join(lines)+'\n')
    r=subprocess.run(['./gba','cur.gba',name+'.txt','out/'+name,sav],cwd=W,capture_output=True,text=True)
    return '\n'.join([l for l in (r.stdout+r.stderr).split('\n') if l.strip() and 'LOG 64' not in l][:200])

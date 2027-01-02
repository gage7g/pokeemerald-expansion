#!/bin/bash
# st.sh part first last secs cols out : one contact sheet of scenes, small
cd /tmp/w/video; python3 - "$@" <<'P'
import subprocess,sys
from PIL import Image
p,a,b,s,c,o=sys.argv[1:]; im=[]
for i in range(int(a),int(b)+1):
    try: subprocess.run(['./vsheet.sh',f'show/p{p}_{i}.mkv',f's{i}.png',s,c],check=True,capture_output=True); im.append(Image.open(f's{i}.png').convert('RGB'))
    except Exception as e: print('no',i)
r=Image.new('RGB',(max(i.width for i in im),sum(i.height+6 for i in im)),(150,0,150)); y=0
for i in im: r.paste(i,(0,y)); y+=i.height+6
k=min(1,1900/r.width); r.resize((int(r.width*k),int(r.height*k))).save(o)
P

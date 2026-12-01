from PIL import Image
R='/home/claude/pokeemerald-expansion/graphics/oak_speech/'
o=Image.open(R+'oak/pic.png'); px=o.load()
pp=o.getpalette()
lines=open(R+'oak/pal.pal').read().split('\n')
pal=[list(map(int,l.split())) for l in lines[3:35]]
print('png97',pp[97*3:97*3+3],'pal1',pal[1])
def setc(i,rgb): pal[i]=rgb
# hair 20-24 -> white/grays, pants 5-9 -> grays, shirt 17-19 -> blues
for i,c in zip(range(20,25),[[232,232,240],[206,206,218],[178,178,196],[148,148,168],[104,104,124]]): setc(i,c)
for i,c in zip(range(5,10),[[200,200,210],[170,170,182],[140,140,154],[108,108,122],[72,72,86]]): setc(i,c)
for i,c in zip(range(17,20),[[168,204,240],[118,160,216],[70,102,158]]): setc(i,c)
C={'.':0}
for k,v in {'1':1,'2':2,'3':3,'4':4,'e':14,'f':15,'k':20,'l':21,'m':22,'n':23,'o':24}.items(): C[k]=96+v
HAIR=set(96+i for i in range(20,25))
def P(x,y,ch): px[x,y]=C[ch]
# wipe old hair top
for y in range(0,13):
    for x in range(22,54): px[x,y]=0
for y in range(13,21):
    for x in list(range(22,32))+list(range(45,54)):
        if px[x,y] in HAIR or (y<17 and px[x,y]==96+15): px[x,y]=0
    for x in range(32,45):
        if px[x,y] in HAIR: px[x,y]=C['1' if x<42 else '2']
# bald dome
B={4:(35,40),5:(33,42),6:(32,43),7:(31,44),8:(30,45),9:(30,45),10:(29,46),11:(29,46),12:(29,46)}
for y,(l,r) in B.items():
    for x in range(l,r+1):
        if y==4 or x in (l,r): c='4'
        elif x>=r-1: c='3'
        elif x>=r-4: c='2'
        else: c='1'
        P(x,y,c)
for x,y in [(34,6),(35,6),(36,6),(33,7),(34,7),(35,7),(33,8),(34,8),(32,9)]: P(x,y,'e')
# side tufts, tight to head (left drawn x25..31, right mirrored x51..45)
tl=["...oo..","..okkoo",".okkkko","okkkkkl","okklkkl","okkkkml",".okklml","okkmmo.","okkmmo.",".olmo..",".omo...","..o...."]
tr=["...oo..","..okkoo",".okkkko","okkkkml","okkmkml","okkkmml",".okmmnl","okmmno.","okmnno.",".omno..",".ono...","..o...."]
for r,row in enumerate(tl):
    for j,ch in enumerate(row):
        if ch!='.': P(25+j,10+r,ch)
for r,row in enumerate(tr):
    for j,ch in enumerate(row):
        if ch!='.': P(51-j,10+r,ch)
# gray eyebrows
for x in (33,34,41,42,43): P(x,17,'m')
for x in (32,33,35,41,42,43,44): P(x,18,'n')
# mustache centered between the eyes (x 38.5)
for x in range(36,42): P(x,23,'k')
P(35,23,'m'); P(42,23,'m')
P(34,24,'n'); P(35,24,'k'); P(36,24,'k')
for x in range(37,41): P(x,24,'l')
P(41,24,'k'); P(42,24,'k'); P(43,24,'n')
P(34,25,'o'); P(35,25,'m'); P(36,25,'m')
for x in range(37,41): P(x,25,'n')
P(41,25,'m'); P(42,25,'m'); P(43,25,'o')
P(34,26,'o'); P(43,26,'o')
# age: forehead wrinkles, crow's feet, eye bags, age spot
for x in range(35,41): P(x,9,'2')
for x in list(range(34,38))+list(range(39,43)): P(x,11,'2')
for x in range(35,40): P(x,13,'2')
for (x,y,c) in [(32,20,'3'),(33,21,'2'),(34,21,'2'),(35,21,'2'),(41,21,'2'),(42,21,'2'),(43,21,'2'),(44,20,'3'),(41,6,'2')]:
    P(x,y,c)
for i,c in enumerate(pal): pp[(96+i)*3:(96+i)*3+3]=c
o.putpalette(pp)
import os
os.makedirs(R+'almond',exist_ok=True)
o.save(R+'almond/pic.png')
open(R+'almond/pal.pal','w').write('JASC-PAL\r\n0100\r\n32\r\n'+''.join('%d %d %d\r\n'%tuple(c) for c in pal))
o.convert('RGB').resize((320,480),Image.NEAREST).save('/tmp/almond/big_view.png')
o.convert('RGB').crop((22,0,54,30)).resize((32*10,30*10),Image.NEAREST).save('/tmp/almond/big_head.png')

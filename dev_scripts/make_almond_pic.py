from PIL import Image
src='/home/claude/pokeemerald-expansion/graphics/trainers/front_pics/professor_oak_frlg.png'
o=Image.open(src); px=o.load()
pal=o.getpalette()[:48]
def setc(i,rgb): pal[i*3:i*3+3]=rgb
setc(12,[226,226,234]); setc(13,[178,178,194]); setc(10,[124,124,142]); setc(8,[70,70,88])
setc(6,[168,204,240]); setc(7,[104,148,208])
M={'.':None,'0':0,'4':4,'1':1,'2':2,'3':3,'e':14,'W':12,'M':13,'D':10,'K':8}
X0=24
for y in range(0,9):
    for x in range(24,51): px[x,y]=0
head={
1:"..........4444444..........",
2:"........441ee111244........",
3:".......41ee111111234.......",
4:"......411e11111112234......",
5:".....4111111111112233 4.....".replace(' ',''),
6:"......4111111111111223 4....".replace(' ',''),
7:".......1111111111111223.....",
8:".......1111111111111223.....",
}
for y,row in head.items():
    row=row[:27].ljust(27,'.')
    for i,ch in enumerate(row):
        if M[ch] is not None: px[X0+i,y]=M[ch]
tuft=[".KK.K.","KWWKWK","KWWWWK","KWWMK.","KWWMK.","KWMK..",".KK..."]
tuftR=[".KK.K.","KWWKMK","KWWMMK","KWMMK.","KWMDK.","KMDK..",".KK..."]
for r,row in enumerate(tuft):
    for j,ch in enumerate(row):
        if M[ch] is not None: px[26+j,6+r]=M[ch]
for r,row in enumerate(tuftR):
    for j,ch in enumerate(row):
        if M[ch] is not None: px[48-j,6+r]=M[ch]
for x,y in [(31,9),(32,9),(39,9),(40,9)]: px[x,y]=13
keep={(31,9),(32,9),(39,9),(40,9),(33,10),(34,10),(37,10),(38,10)}
for y in range(9,14):
    for x in range(31,44):
        if px[x,y] in (8,10,12,13) and (x,y) not in keep:
            px[x,y]=1 if x<40 else (2 if x<43 else 3)
for x in range(33,39): px[x,14]=12
px[32,14]=13; px[39,14]=13
for x in range(33,39): px[x,15]=13
px[32,15]=10; px[39,15]=10; px[32,16]=10; px[39,16]=10
# age details: forehead wrinkles, crow's feet, eye bags, age spot
for x,y,c in [(34,5,2),(35,5,2),(36,5,2),(37,5,2),
              (33,7,2),(34,7,2),(35,7,2),(37,7,2),(38,7,2),(39,7,2),
              (31,11,2),(31,12,2),(41,12,3),(40,10,3),
              (32,13,2),(33,13,2),(38,13,2),(39,13,2),
              (34,13,2),(37,13,2),
              (39,3,2)]:
    px[x,y]=c
o.putpalette(pal+[0]*(768-48))
o.save('/tmp/almond/almond.png')
o.convert('RGB').resize((320,320),Image.NEAREST).save('/tmp/almond/view.png')
o.convert('RGB').crop((20,0,52,22)).resize((32*12,22*12),Image.NEAREST).save('/tmp/almond/head.png')

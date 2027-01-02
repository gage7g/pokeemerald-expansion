"""play.py PART [FIRST [LAST]] [--norec]: films a part of the game scene by scene with walk.py (run in the test folder, WT = worktree).
Every scene starts from a saved state (sv/p1_3) and makes one piece (show/p1_3.mkv), so a bad scene can be filmed again alone.
play.py PART join [FIRST LAST NAME]: joins the pieces into show/partPART.mp4 (or show/NAME.mp4). Help given off camera is printed as OFF CAMERA and kept in show/helpPART.txt."""
import glob, os, subprocess, sys
from walk import *


def until(g, cb, mx=9000, idle=100, press=True):
    """press through screens that are not the overworld until the screen `cb` is there"""
    f0 = g.f; k = 0
    while 1:
        t = g.st()
        if any(t.cb == a & ~1 for a in g.sy[cb]): return t
        p = g.printer(t)
        if p == 2: g.w(g.read); g.press('A', 6); k = 0
        elif p == 1: g.w(4); k = 0
        else:
            g.w(4); k += 4
            if k >= idle and press: g.press('A', 6); k = 0
        if g.f - f0 > mx: g.shot('stuck'); raise Stuck(cb)
def task(g, *n, mx=900):
    f0 = g.f
    while not g.active(*n):
        g.w(4)
        if g.f - f0 > mx: g.shot('stuck'); raise Stuck('no menu %s' % (n,))
    g.w(12)
def ks(g, s, d=10):
    for k in s.split(): g.press({'u': 'UP', 'd': 'DOWN', 'l': 'LEFT', 'r': 'RIGHT'}.get(k, k), d)
def fast(g): b = g.u32(g.a('gSaveBlock2Ptr')); v = g.rd((b + 0x14, 1))[0][0]; g.c('poke8 %x %x' % (b + 0x14, v & ~7 | 2)); g.sync()


ORAN = enum('include/constants/items.h', 'ITEM_NONE')['ITEM_ORAN_BERRY']


OPP = {a: int(b) for a, b in re.findall(r'#define (TRAINER_\w+)\s+(\d+)\b', open(WT + 'include/constants/opponents_frlg.h').read())}
def beaten(g, *names):
    """trainers fought off camera: they stand there, but do not fight again"""
    for n in names: g.call('FlagSet', 0x500 + OPP['TRAINER_' + n]); g.help.append('fought off camera: ' + n)


# ---------- part 1 ----------
def p1_title(g):
    until(g, 'CB2_TitleScreenHelixRun', press=False); g.w(260); g.press('START', 20); until(g, 'CB2_MainMenu', press=False); g.w(70); g.press('A', 20)
    until(g, 'CB2_NamingScreen'); g.w(70); ks(g, 'd d A', 14); g.w(30); ks(g, 'u r r A', 14); ks(g, 'r r r A', 14); ks(g, 'd l l l A', 14); g.w(30); ks(g, 'START', 16); g.press('A', 10)
    until(g, 'CB2_Overworld')
def p1_opening(g):
    M = 'Task_HandleScrollingMultichoiceInput'
    while 1:
        t = g.st(); g.step(t)
        if t.name.startswith('Pallet') and g.active(M): break
    def pick(row, n):
        ks(g, 'd ' * row, 14); g.w(14); g.press('A', 20); task(g, M); g.w(40)
        for _ in range(n): g.press('DOWN', 34)
        g.press('A', 20); task(g, M); g.w(30)
    g.w(40); pick(0, 2); pick(2, 3); pick(3, 2); ks(g, 'd d d d d'); g.w(20); g.press('A', 10); g.settle()
def p1_house(g):
    g.run = False; g.w(20); g.door('PalletTown_PlayersHouse_1F'); g.talk(1); g.door('TidemarkTown')
p1_house.pre = fast
def p1_lab(g):
    g.run = False; g.w(20); g.door('PalletTown_ProfessorOaksLab'); g.settle(); g.queue = ['A', 'B']; g.talk(5); g.settle()
def p1_tyler(g):
    g.trig = False; g.go(6, 7); g.go(6, 8); g.trig = True; g.settle()


def p1_route(g):
    g.trig = False; g.door('TidemarkTown'); g.trig = True; g.edge('up'); g.grass('SHINX', 3); g.talk(9); g.talk(7); g.w(20)
p1_route.tries = 25
def p1_woods(g):
    g.edge('left'); g.grass('SEWADDLE', 3); g.talk(1); g.w(60)
p1_woods.pre = lambda g: (g.setmon(0, exp=exp(16) - 120, level=15, moves=['VINE_WHIP', 'ROLLOUT', 'BITE', 'LEECH_SEED']), g.setmon(1, level=11, moves=['TACKLE', 'LEER', 'THUNDER_SHOCK', 'CHARGE']))
p1_woods.tries = 25; p1_woods.card = 'Some training later...'
def p1_gym(g):
    g.w(30); g.door('TidemarkTown_Gym'); g.talk(1); g.talk((7, 22)); g.talk((17, 14)); g.talk((7, 22)); g.talk(3); g.talk(4); g.w(40)
def p1_gym_pre(g):
    g.setmon(0, level=21, moves=['VINE_WHIP', 'SEED_BOMB', 'BITE', 'LEECH_SEED']); g.setmon(1, species='LUXIO', level=20, moves=['TACKLE', 'LEER', 'SPARK', 'BITE']); g.setmon(2, species='SWADLOON', level=20, moves=['PROTECT', 'STRING_SHOT', 'BUG_BITE', 'RAZOR_LEAF'])
    warp(g, 'TidemarkTown', 32, 27)
p1_gym.pre = p1_gym_pre; p1_gym.card = 'More training, then the GYM!'; p1_gym.tries = 4
def p1_brooks(g):
    g.team = ['QUILLADIN', 'LUXIO', 'SWADLOON']; g.prefer = {'KRABBY': ['QUILLADIN'], 'PYUKUMUKU': ['LUXIO', 'SWADLOON'], 'STARYU': ['LUXIO', 'SWADLOON'], 'LANTURN': ['QUILLADIN', 'SWADLOON']}
    g.w(20); g.talk(2); g.w(150)
p1_brooks.pre = lambda g: [g.setmon(i, item=ORAN) for i in range(3)]; p1_brooks.tries = 14
def warp(g, name, x, y):
    k = next(k for k, v in MAPS.items() if v == name); g.c('warp %d %d %d %d' % (*k, x, y)); g.w(200); g.settle(); g.say('OFF CAMERA warp', name)


# ---------- part 2 ----------
T2 = ['QUILLADIN', 'LUXIO', 'LEAVANNY', 'THIEVUL', 'NOCTOWL', 'DUGTRIO']
def p2_ferry(g): g.w(20); g.door('TidemarkTown_Harbor'); g.queue = ['A']; g.talk(2); g.w(10)
p2_ferry.pre = lambda g: (g.call('HealPlayerParty'), fast(g), warp(g, 'TidemarkTown', 34, 38))
def p2_bike(g):
    g.door('DuskmurkTown'); g.talk(12); g.w(20); g.press('START', 30); ks(g, 'd d', 14); g.press('A', 80); g.press('LEFT', 50); ks(g, 'd d', 16); g.press('A', 30); g.press('A', 60); g.settle()
    g.door('DuskmurkTown_Gym')
def p2_gym(g):
    g.team = T2; g.prefer = {'GLOOM': ['NOCTOWL'], 'ARBOK': ['DUGTRIO', 'NOCTOWL'], 'SHUPPET': ['THIEVUL'], 'HAUNTER': ['THIEVUL', 'DUGTRIO'], 'SKIPLOOM': ['NOCTOWL', 'LEAVANNY'], 'ROSELIA': ['NOCTOWL', 'LEAVANNY']}
    g.w(10); g.talk(2); g.talk((11, 17)); g.talk((4, 8)); g.talk((18, 8)); g.w(20)
def p2_gym_pre(g):
    g.setmon(0, level=27, moves=['VINE_WHIP', 'SEED_BOMB', 'BITE', 'PIN_MISSILE']); g.setmon(1, level=27, moves=['ROAR', 'CHARGE', 'SPARK', 'BITE']); g.setmon(2, species='LEAVANNY', level=27, moves=['SLASH', 'STRUGGLE_BUG', 'BUG_BITE', 'RAZOR_LEAF'])
    g.give('THIEVUL', 27, ['SNARL', 'ASSURANCE', 'THIEF', 'QUICK_ATTACK']); g.give('NOCTOWL', 27, ['EXTRASENSORY', 'AIR_SLASH', 'CONFUSION', 'REFLECT']); g.give('DUGTRIO', 27, ['BULLDOZE', 'SLASH', 'SUCKER_PUNCH', 'NIGHT_SLASH'])
p2_gym.pre = lambda g: (p2_gym_pre(g), beaten(g, 'LASS_KAY', 'BEAUTY_BRIDGET')); p2_gym.tries = 4; p2_gym.card = 'New friends and some training later...'
def p2_marley(g):
    g.team = T2; g.prefer = {'GLOOM': ['NOCTOWL', 'LEAVANNY'], 'ROSELIA': ['NOCTOWL', 'LEAVANNY'], 'MISDREAVUS': ['THIEVUL', 'NOCTOWL'], 'SEVIPER': ['NOCTOWL', 'DUGTRIO'], 'GENGAR': ['DUGTRIO', 'THIEVUL']}
    g.maxlen = 330; g.w(10); g.talk(1); g.w(60)
EV = {'QUILLADIN': ('HP', 'ATK'), 'LUXIO': ('ATK', 'SPEED'), 'LEAVANNY': ('HP', 'ATK'), 'THIEVUL': ('SPATK', 'SPEED'), 'NOCTOWL': ('HP', 'SPATK'), 'DUGTRIO': ('ATK', 'SPEED')}
RATE = {'THIEVUL': 'f', 'NOCTOWL': 'mf', 'DUGTRIO': 'mf'}
p2_marley.pre = lambda g: [g.setmon(i, item=ORAN, ev=EV[n], level=31, rate=RATE.get(n, 'ms')) for i, n in enumerate(T2)]; p2_marley.tries = 9; p2_marley.card = 'A lot more training for MARLEY...'


def menu(g, row):
    g.press('START', 30)
    while g.rd((g.a('sStartMenuCursorPos'), 1))[0][0] != row: g.press('DOWN', 14)
RIDE = lambda g: (menu(g, 2), g.press('A', 80), g.press('LEFT', 50), ks(g, 'd d', 16), g.press('A', 30), g.press('A', 60), g.settle())
def p2_marsh(g): g.w(10); g.door('DuskmurkTown'); g.w(10); g.edge('up'); g.door('GloamreachTunnel'); g.w(60)
p2_marsh.pre = lambda g: (g.call('HealPlayerParty'), g.enc(False), beaten(g, 'BUG_CATCHER_SAMMY', 'BUG_CATCHER_ANTHONY', 'BUG_CATCHER_GREG'))
def p2_canyon(g):
    g.w(20); g.talk(4); g.door('HollowedCanyon_DigSite'); g.w(20)
def p2_team(g):
    g.setmon(0, level=31, moves=['VINE_WHIP', 'SEED_BOMB', 'BITE', 'TAKE_DOWN']); g.setmon(1, species='LUXRAY', level=31, moves=['ROAR', 'CHARGE', 'SPARK', 'BITE']); g.setmon(2, level=31, moves=['SLASH', 'STRUGGLE_BUG', 'BUG_BITE', 'RAZOR_LEAF'])
    g.setmon(3, level=31, rate='f', moves=['SNARL', 'ASSURANCE', 'SUCKER_PUNCH', 'QUICK_ATTACK']); g.setmon(4, level=31, rate='mf', moves=['EXTRASENSORY', 'AIR_SLASH', 'TAKE_DOWN', 'REFLECT']); g.setmon(5, level=31, rate='mf', moves=['BULLDOZE', 'SLASH', 'SUCKER_PUNCH', 'NIGHT_SLASH'])
p2_canyon.pre = lambda g: (p2_team(g), warp(g, 'HollowedCanyon', 26, 14), g.enc(False)); p2_canyon.card = 'Through the tunnel, into HOLLOWED CANYON'
G2 = ['TEAM_ROCKET_GRUNT' + x for x in ('_2', '_13', '_14', '_15', '_16', '_17', '_18')]
def p2_dig(g):
    g.team = [x.replace('LUXIO', 'LUXRAY') for x in T2]; g.prefer = {'GOLBAT': ['LUXRAY', 'NOCTOWL'], 'DRILBUR': ['QUILLADIN', 'DUGTRIO'], 'GRIMER': ['DUGTRIO', 'NOCTOWL'], 'ONIX': ['QUILLADIN', 'LEAVANNY']}
    g.w(10); g.talk(1); g.door('HollowedCanyon_DigSite_B1F', 1); g.w(20)
p2_dig.pre = lambda g: beaten(g, *G2)
def p2_gene(g):
    g.team = [x.replace('LUXIO', 'LUXRAY') for x in T2]; g.prefer = {'GOLBAT': ['LUXRAY', 'NOCTOWL'], 'WHIRLIPEDE': ['NOCTOWL', 'DUGTRIO'], 'CROAGUNK': ['NOCTOWL', 'DUGTRIO'], 'NIDORINO': ['DUGTRIO', 'NOCTOWL']}
    g.w(10); g.talk(2); g.w(90)
p2_gene.pre = lambda g: (beaten(g, 'TEAM_ROCKET_GRUNT_3'), [g.setmon(i, item=ORAN) for i in range(6)]); p2_gene.tries = 8


# ---------- part 3 ----------
T3 = ['CHESNAUGHT', 'LUXRAY', 'LEAVANNY', 'THIEVUL', 'NOCTOWL', 'DUGTRIO']
RATE3 = {'THIEVUL': 'f', 'NOCTOWL': 'mf', 'DUGTRIO': 'mf'}
def p3_ferry(g): g.w(20); g.queue = ['B', 'A']; g.talk(2); g.door('GlaciaCity'); g.w(10); g.door('GlaciaCity_Gym')
p3_ferry.pre = lambda g: (g.call('HealPlayerParty'), warp(g, 'DuskmurkTown_Harbor', 8, 4))
def p3_gym(g): g.w(10); g.talk(2); g.talk(5); g.w(40)
def team3(g, lv, **k):
    mv = [['HAMMER_ARM', 'SEED_BOMB', 'BITE', 'TAKE_DOWN'], ['SPARK', 'BITE', 'VOLT_SWITCH', 'CHARGE'], ['SLASH', 'LEAF_BLADE', 'BUG_BITE', 'FELL_STINGER'], ['SNARL', 'NIGHT_SLASH', 'ASSURANCE', 'QUICK_ATTACK'], ['EXTRASENSORY', 'AIR_SLASH', 'TAKE_DOWN', 'REFLECT'], ['BULLDOZE', 'SLASH', 'NIGHT_SLASH', 'SUCKER_PUNCH']]
    for i, n in enumerate(T3): g.setmon(i, level=lv, rate=RATE3.get(n, 'ms'), moves=mv[i], item=ORAN, ev=EV[{'CHESNAUGHT': 'QUILLADIN', 'LUXRAY': 'LUXIO'}.get(n, n)], **k)
p3_gym.pre = lambda g: (g.setmon(0, level=33, moves=['VINE_WHIP', 'SEED_BOMB', 'BITE', 'TAKE_DOWN']), beaten(g, 'BEAUTY_TAMIA', 'HIKER_FRANKLIN')); p3_gym.tries = 3; p3_gym.card = 'The next badge: the ice GYM'
def p3_gideon(g):
    g.team = T3; c = ['CHESNAUGHT', 'LUXRAY']; g.prefer = {'SNORUNT': c, 'SNEASEL': c, 'VANILLISH': c, 'FROSLASS': ['THIEVUL', 'LUXRAY'], 'MAMOSWINE': ['CHESNAUGHT', 'LEAVANNY']}
    g.maxlen = 360; g.w(10); g.talk(1); g.w(60)
p3_gideon.pre = lambda g: (g.setmon(0, species='CHESNAUGHT'), team3(g, 43)); p3_gideon.tries = 8; p3_gideon.card = 'A lot more training...'
def p3_route(g): g.w(10); g.edge('up'); g.talk(9); g.door('FrostbiteCavern'); g.w(40)
p3_route.pre = lambda g: (g.call('HealPlayerParty'), warp(g, 'GlaciaCity', 24, 12), g.enc(False), beaten(g, 'HIKER_NOB', 'BEAUTY_LOLA', 'SUPER_NERD_JOVAN', 'HIKER_DUDLEY', 'LASS_DAWN', 'COOLTRAINER_WARREN'))
def p3_cavern(g): g.w(10); g.door('FrostbiteCavern_B1F'); g.talk((33, 10)); g.door('FrostbiteCavern_B2F'); g.w(20)
p3_cavern.pre = lambda g: (g.enc(False), beaten(g, 'COOLTRAINER_GILBERT', 'SCIENTIST_IVAN', *['TEAM_ROCKET_GRUNT_' + x for x in ('4', '5', '6', '26', '27')]))
def p3_locus(g):
    g.team = T3; g.prefer = {'DUGTRIO': ['CHESNAUGHT', 'LEAVANNY'], 'DONPHAN': ['CHESNAUGHT', 'LEAVANNY'], 'CLAYDOL': ['THIEVUL', 'LEAVANNY'], 'SANDACONDA': ['CHESNAUGHT', 'LEAVANNY', 'NOCTOWL']}
    g.w(10); g.talk(1); g.w(90)
p3_locus.pre = lambda g: team3(g, 43); p3_locus.tries = 8


PARTS = {'1': [p1_title, p1_opening, p1_house, p1_lab, p1_tyler, p1_route, p1_woods, p1_gym, p1_brooks],
         '2': [p2_ferry, p2_bike, p2_gym, p2_marley, p2_marsh, p2_canyon, p2_dig, p2_gene],
         '3': [p3_ferry, p3_gym, p3_gideon, p3_route, p3_cavern, p3_locus]}


def main():
    part = sys.argv[1]; a = [x for x in sys.argv[2:] if x[0] != '-']; rec = '--norec' not in sys.argv; S = PARTS[part]; os.makedirs('sv', exist_ok=True); os.makedirs('show', exist_ok=True)
    if a and a[0] == 'join': return join(part, S, int(a[1]) if len(a) > 1 else 0, int(a[2]) if len(a) > 2 else len(S) - 1, a[3] if len(a) > 3 else 'part' + part)
    i0 = int(a[0]) if a else 0; i1 = int(a[1]) if len(a) > 1 else len(S) - 1; g = G()
    if i0 or part != '1': g.load('sv/p%s_%d' % (part, i0))
    for i in range(i0, i1 + 1):
        F = S[i]; g.say('===== scene', i, F.__name__); g.help = []
        for k in range(getattr(F, 'first', 0), getattr(F, 'tries', 1)):
            try:
                if k: g.load('sv/p%s_%d' % (part, i)); g.w(7 * k)
                g.maxlen = 9999; g.queue = []; g.team = []; g.prefer = {}; g.last = None; g.run = True; g.trig = True; g.wilds = 0; g.caught = []; g.balls = 0 if F is p1_route else 1; g.thr = 0; g.k = k; g.help = []
                if hasattr(F, 'pre'): F.pre(g)
                g.sync(); f0 = g.f
                if rec: g.c('rec show/p%s_%d.mkv' % (part, i))
                F(g); break
            except Stuck as e:
                print('TRY', k, 'failed:', e, flush=True); g.save('sv/fail')
                if k + 1 >= getattr(F, 'tries', 1): raise
        g.sync(); g.say('===== %s: %d s' % (F.__name__, (g.f - f0) / 60))
        if rec: g.c('recstop'); g.sync()
        g.save('sv/p%s_%d' % (part, i + 1)); open('show/p%s_%d.help' % (part, i), 'w').write('\n'.join(map(str, g.help)))
    g.close()


def join(part, S, i0, i1, name):
    """joins the pieces; a scene with .card gets a short black card with that text before it"""
    o = open('show/list%s.txt' % part, 'w')
    for i, F in list(enumerate(S))[i0:i1 + 1]:
        if hasattr(F, 'card'):
            c = 'card%s_%d.mkv' % (part, i); o.write("file '%s'\n" % c)
            subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=black:s=720x480:r=16777216/280896:d=2.4', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-vf',
                            "drawtext=text='%s':fontcolor=white:fontsize=%d:x=(w-tw)/2:y=(h-th)/2:alpha='min(1,min(t/0.4,(2.4-t)/0.4))',format=yuv420p" % (F.card, min(34, 1150 // len(F.card))), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'animation', '-crf', '22', '-g', '240', '-c:a', 'pcm_s16le', '-t', '2.4', 'show/' + c], check=True)
        o.write("file 'p%s_%d.mkv'\n" % (part, i))
    o.close(); subprocess.run('ffmpeg -nostdin -y -v error -f concat -safe 0 -i show/list%s.txt -c:v copy -c:a aac -b:a 128k -movflags +faststart show/%s.mp4' % (part, name), shell=True, check=True)


if __name__ == '__main__': main()

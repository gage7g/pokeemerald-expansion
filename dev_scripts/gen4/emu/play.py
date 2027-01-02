"""play.py PART [FIRST [LAST]] [--norec]: films a part of the game scene by scene with walk.py (run in the test folder, WT = worktree).
Every scene starts from a saved state (sv/p1_3) and makes one piece (show/p1_3.mkv), so a bad scene can be filmed again alone.
play.py PART join: joins the pieces into show/partPART.mp4. Help given off camera is printed as OFF CAMERA and kept in show/helpPART.txt."""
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
def p1_lab(g):
    g.run = False; g.w(20); g.door('PalletTown_ProfessorOaksLab'); g.settle(); g.queue = ['A', 'B']; g.talk(7); g.settle()
def p1_tyler(g):
    g.trig = False; g.go(6, 7); g.go(6, 8); g.trig = True; g.settle()


PARTS = {'1': [p1_title, p1_opening, p1_house, p1_lab, p1_tyler]}


def main():
    part = sys.argv[1]; a = [x for x in sys.argv[2:] if x[0] != '-']; rec = '--norec' not in sys.argv; S = PARTS[part]; os.makedirs('sv', exist_ok=True); os.makedirs('show', exist_ok=True)
    if a and a[0] == 'join': return join(part, len(S))
    i0 = int(a[0]) if a else 0; i1 = int(a[1]) if len(a) > 1 else len(S) - 1; g = G()
    if i0 or part != '1': g.load('sv/p%s_%d' % (part, i0))
    for i in range(i0, i1 + 1):
        g.say('===== scene', i, S[i].__name__); g.help = []; f0 = g.f; g.film = lambda on=True, n='show/p%s_%d' % (part, i): None
        pre = getattr(S[i], 'pre', None)
        if pre: pre(g)
        if rec: g.c('rec show/p%s_%d.mkv' % (part, i))
        S[i](g); g.sync()
        if rec: g.c('recstop'); g.sync()
        g.say('===== %s: %d s' % (S[i].__name__, (g.f - f0) / 60)); g.save('sv/p%s_%d' % (part, i + 1))
        open('show/p%s_%d.help' % (part, i), 'w').write('\n'.join(map(str, g.help)))
    g.close()


def join(part, n):
    open('show/list.txt', 'w').write(''.join("file 'p%s_%d.mkv'\n" % (part, i) for i in range(n)))
    subprocess.run('ffmpeg -y -v error -f concat -safe 0 -i show/list.txt -c:v copy -c:a aac -b:a 128k -movflags +faststart show/part%s.mp4' % part, shell=True, check=True)


if __name__ == '__main__': main()

"""migrate.py STATE NEWSTATE: moves the game to a newer ROM. Saves in the game on the ROM in old/ (state STATE), then continues on test.gba and writes NEWSTATE."""
import os, sys
from play import *
a, b = (os.path.abspath(x) for x in sys.argv[1:3]); top = os.getcwd(); os.chdir('old')
if os.path.exists('m.sav'): os.remove('m.sav')
g = G(sav='m.sav'); g.load(a); g.settle(); p0 = g.party(); t0 = g.st(); g.press('START', 40)
while g.rd((g.a('sStartMenuCursorPos'), 1))[0][0] != 4: g.press('DOWN', 14)
g.shot('m0'); g.press('A', 60); g.press('A', 110); g.shot('m1'); g.press('A', 110); g.w(300); g.press('A', 60); g.shot('m2'); g.close(); os.chdir(top)
g = G(sav='old/m.sav'); until(g, 'CB2_TitleScreenHelixRun', press=False); g.w(120); g.press('START', 20); until(g, 'CB2_MainMenu', press=False); g.w(60); g.shot('m3'); g.press('A', 60)
until(g, 'CB2_Overworld'); g.w(200); t = g.settle(); g.shot('m4'); print(t0.name, t0.x, t0.y, p0, '->', t.name, t.x, t.y, g.party()); g.save(b); g.close()

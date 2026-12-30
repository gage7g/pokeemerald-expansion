# Build and test for real (workers: read all of it)
Your worktree is `/home/claude/wt/<you>` (a git worktree, detached). Your test folder is `/tmp/w/<you>`.
- **Build:** `dev_scripts/gen4/emu/wtbuild.sh <you>` = real `make firered` of your worktree (one build at a time on this machine, it waits its turn; about 15-60 s when little changed).
  It prints errors, or BUILD OK, and puts `test.gba` + `syms.txt` in your test folder. Changing a header that global.h includes means a 7 minute build: avoid it, or do it once.
- **Emulator:** `cd /tmp/w/<you> && ./gba test.gba script.txt outdir t.sav`. No window; screenshots as PNG. Script lines:
  `wait N` frames, `press KEY frames after`, `hold KEY frames`, `mash KEY times gap`, `shot name`, `film name count every [KEY]`,
  `save name` / `load name` (states, only valid for the same build), `peek addr len`, `poke8/16/32 addr value` (hex), `script ...` (runs script bytes), `echo text`.
  `warp group num x y` (decimal), `goto Label` (runs a script by its label), `setvar id value`, `setflag id` (hex), `pc`. A number may be a symbol: `peek gSaveBlock1Ptr 4`, `peek *gSaveBlock2Ptr+8 1` (* = follow the pointer). `script` takes hex bytes, `h:HEX` (2 bytes), `w:HEX-or-symbol` (4 bytes).
  Source: dev_scripts/gen4/emu/gba.c. New machine: run dev_scripts/gen4/emu/setup.sh. `python3 sheet.py 'out/*.png' sheet.png cols [step]` makes a contact sheet; Read it.
- **Start of a game:** `boot.txt` starts a new game and lands in the look menu in the bedroom; `tour.py` shows how to close that menu and how `warp()` jumps to any map
  (`python3 tour.py N [map prefixes]` writes tour.txt: N screenshots on each map).
- Write your own helpers on top (set a var or flag, give a strong party, warp, walk a path, press through a scene) in your test folder. Symbols are in syms.txt; gSaveBlock1Ptr etc. are pointers.
- Cheap static checks: `python3 dev_scripts/gen4/emu/audit.py` run from your worktree root (expected: 21, compare with a run before your change).
- **A thing is only done when you have seen it work in the emulator.** Look at the screenshots yourself: cut-off text, people in walls, wrong colors, black screens, soft locks.
# Rules
- Generated maps: change the generator in dev_scripts/gen4 (so a re-run keeps it) AND run it, or patch by a small new script added to the rebuild order in GUIDE.md. Do not hand-edit what a script will overwrite.
- **Save often: `dev_scripts/gen4/emu/save.sh <you> "message"`** commits everything in your worktree and backs it up on GitHub (branch backup/<you>). Machines can vanish: run it after every working step, at least every 20 minutes. Push nothing else, never touch other worktrees or the main tree. Another person merges your commits.
- No drawing of known characters, no copying other games' maps or text, no edits to graphics/trainers/front_pics or graphics/oak_speech (the owner rejected touch-ups).
- Dialogue: short, simple English, lines that fit the box (about 34 characters), names in CAPITALS like the rest of the game. Nothing graphic.
- Save slots: story flags/vars are in include/constants/helix_story.h. New ones only from the range your task names. FLAG_0x3C0-0x3CF are wiped daily: never use them for progress.
- Only 2 CPUs are shared by everyone. Do not run make yourself; use wtbuild.sh.
- Final report SHORT: what works (seen in the emulator), what does not, files, commit ids, screenshots worth showing the owner.

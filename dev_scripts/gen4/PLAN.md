# Work plan (Dec 30, 2026). Owner said "add everything" to the test branch maps-wip. new-region stays untouched until the owner says so.
Open story questions: use the picks in wip/story and wip/finale.
## Wave 1
- [x] capture: tower lab, capture, prison, escape, Shadow Lugia, home (wip/story)
- [x] raid: badge 7 to dawn, 4 admin fights with partners, Boss, Apex Deoxys (wip/finale scenes 1-12)
- [x] after: one year later, New Victory Road, League, Old Victory Road, Genesect (wip/finale scenes 13-19)
- [x] playA: play-test start to gym 3 and fix
- [x] playB: play-test gym 4 to gym 8 and fix
- [x] starters: Chespin, Fennekin, Mudkip (owner chose Fennekin and Mudkip, said no to Sceptile and Chikorita; Chespin is a pick, Bulbasaur offered); rival keeps Froakie
- [x] megas: a Mega Ring in the story (nothing gives one today), the starters' stones, more stones across the region
- [x] mapsC: Noxlight rooms, lighthouse and its inside, Ridge Hollow, Test Island banner
## Wave 2
- [x] levels: wild and trainer levels from start to gym 8 (Tidemark wild 2-8 against Brooks 20-22), items sold in Marts, money
- [ ] quest book: main steps for the new story; every quest can be finished
- [ ] credits: tile and sprite artists in the game; text proofreading of every map
- [ ] towns after the prison: Helix owns shops and harbors (FLAG_SH_HELIX_RULE), rain, people's lines
- [ ] healing place and ferry stop on Magmaw; boss levels that follow the player's highest level
- [ ] full play-through from New Game to the credits in the emulator
- [ ] polish: fossils, fog, Pokedex check, female player, every quest, all text
## Later
- easier mode; before release link_victory.py --no-test and SH_TEST_ALWAYS_OBEY FALSE

# Week plan (Jan 2 to Jan 8, 2027; two shifts a day, 10:05 and 18:05 Chicago)
**The owner wants the full playthrough video above everything else.** He is away: do not wait for answers, take the picks.
Every shift: 1. read the newest state here and on GitHub (backup/<worker>); if the machine is new, run dev_scripts/gen4/emu/setup.sh and recreate worktrees from the backup branches.
2. Resume stopped workers (SendMessage, they keep their memory). 3. Merge finished work into maps-wip, build, tour.py check, push. 4. Start the next job. 5. Tick off here, short message to the owner.
Usage: at most 2 workers at a time so the weekly limit lasts. Videos are never committed; send them to the owner at once (the machine can vanish).
- [x] story check, end to end on one save (worker raid)
- [x] levels, teams, shops (worker levels)
- [ ] VIDEO with sound, parts: 1 opening to gym 1; 2 gym 2; 3 gym 3; 4 gym 4; 5 gym 5 and tower; 6 prison break; 7 gyms 6-8; 8 raid and Apex Deoxys; 9 League, credits, Old Victory Road; then one joined file (worker video)
- [x] polish: quests, fossils, fog, female player, text (worker polish)
- [x] region map: own Marea map for Town Map and Fly (still Kanto), and a bike in the story (worker polish)
- [ ] towns under Helix after the prison: signs, prices, grunts, lines
- [ ] late game balance: raid, Boss, League, post-game with a normal team
- [ ] bugs found by the video; a second clean run of the weak spots
- [ ] wrap-up on Jan 8: what is in, what is left, the build command
Owner, Jan 2: "i pre approve everything" = the work in this plan goes into maps-wip without waiting for picture approval; still show pictures afterwards.
Not without the owner asking for it by name: new-region, battle or trainer pictures, releases.

## Video log and small bugs it found
- [x] Part 1 (part1a 8 min, part1b 17 min) sent Jan 2. 
- [x] Part 2 (part2, 18 min) sent Jan 2. Next: Part 3 (gym 3, Locus)
- [x] Marley made easier (robot lost 7 of 7 at the cap)
- [x] "gained 0 Exp. Points!" at the level cap: hide it
- [x] Brooks thanks the player for the PYUKUMUKU although that did not happen
- [x] title screen shows "SEL New Game" in the corner (test shortcut?)
- [ ] in battle the player's back picture is always the red cap boy, whatever look (owner's call: needs new pictures)
- [x] Brooks: robot wins 1 of 9 with three Pokemon; make him a bit easier

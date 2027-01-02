"""Shining Helix: puts the side quests into the map scripts, and fixes mistakes found in the map data.

Run it LAST, from the repo root, after every map / cave script (they write scripts.inc again and drop the hooks):
    python3 dev_scripts/gen4/quests.py            patch everything (safe to run again), then check it
    python3 dev_scripts/gen4/quests.py --check    only check: missing hooks, long text, shared flags, encounter slots

How it works
- Every line it adds ends in '@ quest book'. Each run takes those lines out and puts them back, found by script label.
- Quest texts are in src/data/quests.h, ids in include/constants/quests.h, helper scripts in data/scripts/quest_book.inc.
- The main quest needs no hooks: src/quest_book.c reads the badge / story flags (.done in src/data/quests.h).
- Fixes only touch text or data that is still the old, wrong version. If somebody rewrote it, it is left alone.
"""
import json, os, re, struct, sys
sys.path.insert(0, 'dev_scripts/maps')
import shmap

TAG = '\t@ quest book'
problems, notes = [], []
OURS = ('Tidemark', 'Duskmurk', 'Gloamreach', 'Hollowed', 'Glacia', 'Frostbite', 'Snowmelt', 'DuneScar', 'Whispering', 'Lumara',
        'Ridge', 'Cloud', 'Drake', 'Magmaw', 'Aegis', 'Pyro')
LAB = 'PalletTown_ProfessorOaksLab'

# (map, script label without '<map>_EventScript_', line to look for ('' = the label itself), lines to add after it)
# start = the person asks, ready = the thing is found, done = the reward is in the bag.
# 'Ready' for quests that ask for an ordinary item or Pokemon is worked out by the book itself (RefreshQuest in quest_book.c).
start, ready, done = (lambda q: 'startquest QUEST_' + q), (lambda q: 'questready QUEST_' + q), (lambda q: 'completequest QUEST_' + q)
HOOKS = [
    ('TidemarkTown_ShellHouse', 'CollectorAsk', '', start('SHELL_HOUSE_PEARL')),
    ('TidemarkTown_ShellHouse', 'CollectorNo', '', start('SHELL_HOUSE_PEARL')),
    ('TidemarkTown_ShellHouse', 'Collector', 'setflag FLAG_TIDEMARK_SHELL_QUEST_DONE', done('SHELL_HOUSE_PEARL')),
    ('TidemarkWoods', 'CamperAsk', '', start('WOODS_PAINTING')),
    ('TidemarkWoods', 'CamperNo', '', start('WOODS_PAINTING')),
    ('TidemarkWoods', 'Camper', 'setflag FLAG_TIDEMARK_WOODS_QUEST_DONE', done('WOODS_PAINTING')),
    ('DuskmurkTown', 'Herbalist', 'msgbox DuskmurkTown_Text_HerbalistAsk', start('FOG_TEA')),
    ('DuskmurkTown', 'HerbalistNo', '', start('FOG_TEA')),
    ('DuskmurkTown', 'HerbalistHave', 'setflag FLAG_DUSKMURK_HERBALIST_QUEST', done('FOG_TEA')),
    ('HollowedCanyon', 'Prospector', 'msgbox HollowedCanyon_Text_ProspectorAsk', start('LUCKY_SHARD')),
    ('HollowedCanyon', 'ProspectorNo', '', start('LUCKY_SHARD')),
    ('HollowedCanyon', 'ProspectorHave', 'setflag FLAG_HOLLOWED_CANYON_PROSPECTOR_QUEST', done('LUCKY_SHARD')),
    ('GlaciaCity_House3', 'OldWoman', 'msgbox GlaciaCity_House3_Text_Quest', start('SILVER_BELL')),
    ('FrostbiteRoute', 'Bell', 'setflag FLAG_FOUND_GLACIA_BELL', ready('SILVER_BELL')),
    ('GlaciaCity_House3', 'Give', 'setflag FLAG_GOT_GLACIA_BELL_REWARD', done('SILVER_BELL')),
    ('DuneScar', 'DiggerNo', '', start('DIGGERS_LENS')),
    ('DuneScarDesert', 'Lens', 'setflag FLAG_FOUND_DUNE_SCAR_LENS', ready('DIGGERS_LENS')),
    ('DuneScar', 'Digger', 'setflag FLAG_DUNE_SCAR_RETURNED_LENS', done('DIGGERS_LENS')),
    ('DuneScarDesert', 'TravelerNo', '', start('THIRSTY_TRAVELER')),
    ('DuneScarDesert', 'TravelerFull', '', start('THIRSTY_TRAVELER')),
    ('DuneScarDesert', 'Traveler', 'setflag FLAG_DUNE_SCAR_DESERT_GAVE_WATER', done('THIRSTY_TRAVELER')),
    ('LumaraCity', 'Fisher', 'msgbox LumaraCity_Text_FisherAsk', start('LOST_LOCKET')),
    ('LumaraCity', 'Locket', 'setflag FLAG_LUMARA_FOUND_LOCKET', ready('LOST_LOCKET')),
    ('LumaraCity', 'FisherGive', 'setflag FLAG_LUMARA_LOCKET_DONE', done('LOST_LOCKET')),
    ('CloudRidge', 'Keeper', 'msgbox CloudRidge_Text_KeeperAsk', start('SHRINE_OFFERING')),
    ('CloudRidge', 'KeeperFull', '', start('SHRINE_OFFERING')),
    ('CloudRidge', 'KeeperGive', 'setflag FLAG_CLOUD_RIDGE_OFFERING', done('SHRINE_OFFERING')),
    ('LumaraEastRoad', 'Girl', 'msgbox LumaraEastRoad_Text_GirlAsk', start('ALTARIAS_BELL')),
    ('LumaraEastRoad', 'Bell', 'setflag FLAG_LUMARA_EAST_BELL', ready('ALTARIAS_BELL')),
    ('LumaraEastRoad', 'GirlThanks', 'setflag FLAG_LUMARA_EAST_BELL_DONE', done('ALTARIAS_BELL')),
    ('Drakeshire', 'Smith', 'msgbox Drakeshire_Text_SmithAsk', start('SCALE_CHARM')),
    ('Drakeshire', 'Charm', 'setflag FLAG_DRAKESHIRE_CHARM', ready('SCALE_CHARM')),
    ('Drakeshire', 'SmithThanks', 'setflag FLAG_DRAKESHIRE_CHARM_DONE', done('SCALE_CHARM')),
    ('Magmaw', 'Deserter', 'msgbox Magmaw_Text_DeserterAsk', start('DATA_LOG')),
    ('Magmaw', 'DataLog', 'setflag FLAG_MAGMAW_DATA_LOG', ready('DATA_LOG')),
    ('Magmaw', 'DeserterThanks', 'setflag FLAG_MAGMAW_DESERTER_DONE', done('DATA_LOG')),
    # Nothing gave the player a Pokedex, Poke Balls, running or the quest book (it all hung on Viridian City, which is gone).
    (LAB + '_Frlg', 'EndRivalBattle', 'setflag FLAG_BEAT_RIVAL_IN_OAKS_LAB', 'call SH_EventScript_StarterKit'),
    (LAB + '_Frlg', 'ProfOak', 'faceplayer', 'call SH_EventScript_AlmondQuests'),
]
# No map gives the HMs either, so no cut tree, boulder, water or cracked rock could ever be passed. Set to False to turn it off.
HM_GIFTS = True
if HM_GIFTS:
    for m, leader, hm in (('DuskmurkTown_Gym', 'Marley', 'Cut'), ('GlaciaCity_Gym', 'Gideon', 'Fly'), ('DuneScar_Gym', 'Apollo', 'Strength'),
                          ('LumaraCity_Gym', 'Leader', 'Surf'), ('CloudRidge_Gym', 'Leader', 'RockSmash')):
        call = 'call SH_EventScript_GiveHm' + hm
        HOOKS += [(m, 'GiveTM', 'msgbox %s_Text_ExplainTM' % m, call), (m, leader, 'goto_if_unset FLAG_GOT_TM_FROM_', call)]


def path(m): return 'data/maps/%s/scripts.inc' % m


def load(m):
    if not os.path.exists(path(m)):
        return None
    return open(path(m), encoding='utf-8').read()


def save(m, t):
    if load(m) != t:
        open(path(m), 'w', encoding='utf-8').write(t)
        notes.append('wrote ' + path(m))


def strip(t):
    return ''.join(l for l in t.splitlines(True) if not l.rstrip('\n').endswith(TAG))


def hook_all():
    texts = {}
    for m, label, after, add in HOOKS:
        if m not in texts:
            texts[m] = load(m)
            if texts[m] is not None: texts[m] = strip(texts[m])
        t = texts[m]
        full = '%s_EventScript_%s' % (LAB if m.startswith(LAB) else m, label)
        if t is None:
            problems.append('no map %s: "%s" not added' % (m, add)); continue
        lines = t.split('\n')
        at = [i for i, l in enumerate(lines) if re.match(re.escape(full) + r'::?(\s|$)', l)]
        if not at:
            problems.append('no label %s: "%s" not added' % (full, add)); continue
        i = at[0]
        if after:
            i += 1
            while i < len(lines) and after not in lines[i] and not re.match(r'\w+:', lines[i]): i += 1
            if i >= len(lines) or after not in lines[i]:
                problems.append('%s has no "%s": "%s" not added' % (full, after, add)); continue
        lines.insert(i + 1, '\t' + add + TAG)
        texts[m] = '\n'.join(lines)
    for m, t in texts.items():
        if t is not None: save(m, t)


# ---------------------------------------------------------------- fixes
def text(m, label, old, new):
    """New text (shmap.s_ style: / new line, | new box) for a label, if the old words are still in it."""
    t = load(m)
    if t is None: return
    r = re.search(r'^%s_Text_%s:{1,2}\n((?:\t\.string "[^\n]*"\n?)+)' % (m, label), t, re.M)
    if not r:
        notes.append('text %s_Text_%s is gone, nothing to fix' % (m, label)); return
    if old in r[1]:
        save(m, t[:r.start(1)] + shmap.s_(new) + '\n' + t[r.end(1):])


def fix_text():
    # Apollo's past at Helix is a secret, and the sign outside his Gym called him a scientist.
    text('DuneScar', 'GymSign', 'scientist', 'DUNE SCAR POKéMON GYM/LEADER: APOLLO/The master of scorching sand!')
    # His battle starts with snow (stronger Ice types, no damage every turn), not hail.
    text('GlaciaCity_Gym', 'GymGuy', 'chipped', 'Hey, champ in the making!|GIDEON battles in falling SNOW. It/makes his ICE types much tougher!|FIRE, FIGHTING, ROCK and STEEL/hit his team hard!')
    # The note hangs on the house next to the Gym, and Gideon is in the Gym.
    text('GlaciaCity', 'LockedGym', 'Training on the lake', "GIDEON's house. A note says:/“I am at the GYM. Dress warm.”")
    # Lines over 36 letters.
    text('DuskmurkTown', 'TownSign', 'but the hearts are warm.', 'DUSKMURK TOWN/Low light, warm hearts.')
    text('DuskmurkTown_Gym', 'GymGuy', 'dark. The whole field turns to swamp,', "Hey, champ in the making!|MARLEY's team loves the damp and/the dark.|The whole field turns to swamp, so/your POKéMON will slow down!|Hit hard and hit fast!")
    text('DuskmurkTown_House2', 'OldMan', 'of the marsh. GRASS, POISON, GHOST...', "MARLEY's POKéMON feed on the gloom/of the marsh.|GRASS, POISON, GHOST...|FIRE and FLYING moves will serve/you well in that GYM.")
    text('TidemarkTown_Gym', 'BrooksIntro', 'Hey, little buddy! Thanks for', "BROOKS: Hey, little buddy! Thanks/for helping me with those PYUKUMUKU.|But don't think I'll go easy on you./The tide's coming in, and it's/bringing the rain with it!")


def fix_party():
    """The first two marsh trainers still had their level 7-9 teams from the original game (the marsh is level 14-17)."""
    p = open('src/data/trainers_frlg.party', encoding='utf-8').read()
    for tid, old, team in (('TRAINER_BUG_CATCHER_SAMMY', 'Weedle', [('Paras', 14), ('Yanma', 15)]),
                           ('TRAINER_BUG_CATCHER_ANTHONY', 'Caterpie', [('Dewpider', 14), ('Venonat', 15)])):
        a = p.index('=== %s ===' % tid)
        if '\n%s\n' % old in p[a:p.index('\n=== ', a + 5)]:
            shmap.set_party(tid, team); notes.append('new team for ' + tid)


def our_maps():
    return sorted(d for d in os.listdir('data/maps') if d.startswith(OURS) and os.path.exists('data/maps/%s/map.json' % d))


def map_json(m): return json.load(open('data/maps/%s/map.json' % m, encoding='utf-8'))


def flags_used():
    use = {}
    for m in our_maps():
        j = map_json(m)
        for o in j['object_events'] + [b for b in j['bg_events'] if b['type'] == 'hidden_item']:
            f = str(o['flag'])
            if f != '0' and not f.startswith('FLAG_TEMP_'): use.setdefault(f, []).append((m, o['x'], o['y']))
    return use


def fix_flags():
    """Two hidden items on one flag: taking one makes the other vanish. Move the Ridge Hollow one to a flag nobody uses."""
    f, m = 'FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_ETHER', 'RidgeHollow'
    use = flags_used()
    if len(use.get(f, [])) < 2 or m not in [u[0] for u in use[f]]: return
    names = re.findall(r'#define (FLAG_HIDDEN_ITEM_(?:TANOBY|SEVAULT|NAVEL|CERULEAN_CAVE)\w+)', open('include/constants/flags_frlg.h').read())
    free = [n for n in names if n not in use]
    if not free:
        problems.append('no free hidden item flag for Ridge Hollow'); return
    j = map_json(m)
    for b in j['bg_events']:
        if b.get('flag') == f: b['flag'] = free[0]
    shmap._dump('data/maps/%s/map.json' % m, j); notes.append('Ridge Hollow hidden item now uses ' + free[0])


def fix_early_items():
    """Snowmelt Grotto: Leftovers lay open at level 26-33 (its rocks do not close anything off). The bigger cave that is on
    its way puts them behind a cracked rock (badge 6), so only the old small cave is changed."""
    m = 'SnowmeltGrotto'
    t = load(m)
    if t is None: return
    old = [o for o in map_json(m)['object_events'] if o['script'] == m + '_EventScript_ItemLeftovers' and (o['x'], o['y']) == (22, 3)]
    if old: save(m, t.replace('finditem ITEM_LEFTOVERS', 'finditem ITEM_SCOPE_LENS'))


# ---------------------------------------------------------------- checks
def check():
    lab = open('data/scripts/quest_book.inc', encoding='utf-8').read()
    ids = set(re.findall(r'#define (QUEST_\w+)', open('include/constants/quests.h').read()))
    for m, label, after, add in HOOKS:
        t = load(m) or ''
        if '\t' + add + TAG not in t: problems.append('hook missing in %s: %s' % (m, add))
        w = add.split()[1]
        if add.startswith('call') and w + '::' not in lab: problems.append('no helper script ' + w)
        if not add.startswith('call') and w not in ids: problems.append('no quest id ' + w)
    for f, u in flags_used().items():
        if len(u) > 1: problems.append('%s is shared by %s' % (f, u))
    trainers = {}
    for m in our_maps():
        t = load(m) or ''
        for x in re.findall(r'trainerbattle\w* (TRAINER_\w+)', t): trainers.setdefault(x, set()).add(m)
        check_text(m, t)
        for g in re.finditer(r'\tgiveitem (\w+)(.*?)(?=\n\w|\Z)', t, re.S):
            before = t[:g.start()][-400:]
            if 'VAR_RESULT, FALSE' not in g[2] and 'checkitemspace ' + g[1] not in before: problems.append('%s: giveitem %s does not look at a full bag' % (m, g[1]))
    for x, u in trainers.items():
        if len(u) > 1: problems.append('%s is used on %s' % (x, sorted(u)))
    for n in ('quest_book', 'sh_ferry'): check_text(n, open('data/scripts/%s.inc' % n, encoding='utf-8').read())
    for i, s in enumerate(re.findall(r'COMPOUND_STRING\("(.*?)"\)', open('src/data/quests.h', encoding='utf-8').read())):
        check_boxes('quests.h', s, s, 34)
    for s in re.findall(r'\.where = COMPOUND_STRING\("(.*?)"\),\n\s+\.objective', open('src/data/quests.h', encoding='utf-8').read()):
        check_boxes('quests.h', s, 'Where: ' + s, 34)
    w = json.load(open('src/data/wild_encounters.json'))['wild_encounter_groups'][0]
    size = {f['type']: len(f['encounter_rates']) for f in w['fields']}
    ids = {map_json(m)['id'] for m in our_maps()}
    for e in w['encounters']:
        for k, n in size.items():
            if e['map'] in ids and k in e and len(e[k]['mons']) != n: problems.append('%s %s has %d slots, not %d' % (e['base_label'], k, len(e[k]['mons']), n))


def check_boxes(where, label, s, limit=36):
    for box in s.rstrip('$').split('\\p'):
        br = re.findall(r'\\([nl])', box)
        if br and (br[0] != 'n' or 'n' in br[1:]): problems.append('%s %s: wrong line breaks in "%s"' % (where, label, box))
        for l in re.split(r'\\[nl]', box):
            if len(re.sub(r'\{(PLAYER|RIVAL)\}', 'PLAYERX', l)) > limit: problems.append('%s %s: line too long: %s' % (where, label, l))


def check_text(m, t):
    for r in re.finditer(r'^(\w+):{1,2}\n((?:\s*\.string "[^\n]*"\n?)+)', t, re.M):
        s = ''.join(re.findall(r'\.string "(.*)"', r[2]))
        if not s.endswith('$'): problems.append('%s %s: text does not end in $' % (m, r[1]))
        check_boxes(m, r[1], s)


if __name__ == '__main__':
    if '--check' not in sys.argv:
        fix_text(); fix_party(); fix_flags(); fix_early_items(); hook_all()
    check()
    for n in notes: print(n)
    print('quests: %d hooks, %s' % (len(HOOKS), 'all good' if not problems else '%d PROBLEMS' % len(problems)))
    for p in dict.fromkeys(problems): print('  !', p)
    sys.exit(1 if problems else 0)

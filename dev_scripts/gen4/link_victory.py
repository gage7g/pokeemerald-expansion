"""Join both Victory Roads to the world, and put the TEST helper in Tidemark. Run after victory.py, then run victory.py again.
The two guards leave when the ending sets FLAG_OLD_VICTORY_ROAD_OPEN / FLAG_NEW_VICTORY_ROAD_OPEN.
BEFORE RELEASE: run with --no-test, which takes the test helper out again."""
import json, os, re, struct, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEST = '--no-test' not in sys.argv
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s):
    if rd(p) != s if os.path.exists(p) else True: open(p, 'w', encoding='utf-8').write(s); print('wrote', p)
jl = lambda m: json.loads(rd(f'data/maps/{m}/map.json'))
js = lambda m, j: wr(f'data/maps/{m}/map.json', json.dumps(j, indent=2, ensure_ascii=False) + '\n')
LAY = {l['id']: l for l in json.loads(rd('data/layouts/layouts.json'))['layouts'] if 'id' in l}

class Grid:
    def __init__(s, m):
        s.m = m; s.j = jl(m); s.l = LAY[s.j['layout']]; s.w, s.h = s.l['width'], s.l['height']; s.d = bytearray(open(s.l['blockdata_filepath'], 'rb').read())
    def v(s, x, y): return struct.unpack_from('<H', s.d, 2 * (y * s.w + x))[0]
    def free(s, x, y): return 0 <= x < s.w and 0 <= y < s.h and not s.v(x, y) >> 10 & 3 and not any((o['x'], o['y']) == (x, y) for k in ('object_events', 'warp_events', 'coord_events') for o in s.j[k] or [])
    def open_door(s, x, y):
        v = s.v(x, y) & 0x3ff | 3 << 12; struct.pack_into('<H', s.d, 2 * (y * s.w + x), v); open(s.l['blockdata_filepath'], 'wb').write(s.d)

def person(gfx, x, y, script, flag='0', move='MOVEMENT_TYPE_FACE_DOWN'):
    return dict(type='object', graphics_id=gfx, x=x, y=y, elevation=3, movement_type=move, movement_range_x=0, movement_range_y=0, trainer_type='TRAINER_TYPE_NONE',
                trainer_sight_or_berry_tree_id='0', script=script, flag=flag)

# flags
s = rd('include/constants/flags_frlg.h')
for a, b in (('0x38D', 'FLAG_OLD_VICTORY_ROAD_OPEN'), ('0x38E', 'FLAG_NEW_VICTORY_ROAD_OPEN')):
    s = re.sub(r'#define FLAG_%s +%s\n' % (a, a), '#define %s %s // the guard at its entrance is gone (link_victory.py)\n' % (b, a), s); assert b in s
wr('include/constants/flags_frlg.h', s)

# entrances
for m, (x, y), dest, flag in (('LumaraCity', (12, 11), 'MAP_OLD_VICTORY_ROAD_1F', 'FLAG_OLD_VICTORY_ROAD_OPEN'), ('Magmaw', (22, 11), 'MAP_NEW_VICTORY_ROAD_1F', 'FLAG_NEW_VICTORY_ROAD_OPEN')):
    g = Grid(m); assert g.v(x, y) & 0x3ff == 0xf6, (m, 'no cave mouth at', x, y); g.open_door(x, y); j = g.j
    if not any(w['dest_map'] == dest for w in j['warp_events']): j['warp_events'].append(dict(x=x, y=y, elevation=3, dest_map=dest, dest_warp_id='0'))
    E = f'{m}_EventScript_' + ('RoadGuard' if m == 'LumaraCity' else 'CraterGuard')
    o = next((o for o in j['object_events'] if o['script'] == E), None)
    if o is None: o = person('OBJ_EVENT_GFX_HIKER', x, y + 1, E); j['object_events'].append(o)
    assert (o['x'], o['y']) == (x, y + 1); o['flag'] = flag; js(m, j)
p = 'data/maps/Magmaw/scripts.inc'; s = rd(p)
if 'CraterGuard' not in s:
    wr(p, s.rstrip('\n') + '''

Magmaw_EventScript_CraterGuard::
	msgbox Magmaw_Text_CraterGuard, MSGBOX_NPC
	end

Magmaw_Text_CraterGuard:
	.string "This tunnel goes right through the\\n"
	.string "heart of the volcano.\\p"
	.string "It's far too hot in there. Maybe in\\n"
	.string "a year, when MAGMAW calms down.$"
''')

# ---------------------------------------------------------------- the test helper
def spot(m):
    """a free tile next to the first way in"""
    g = Grid(m); w = g.j['warp_events'][0]
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2)):
        if g.free(w['x'] + dx, w['y'] + dy): return w['x'] + dx, w['y'] + dy
    raise SystemExit(f'no free tile near the entrance of {m}')
PLACES = [('Test Island', 'TestIsland', (9, 7)), ('Duskmurk', 'DuskmurkTown', 0), ('Glacia', 'GlaciaCity', 0), ('Dune Scar', 'DuneScar', 0), ('Lumara', 'LumaraCity', 0), ('Helix tower', 'HelixTower_1F', 0),
          ('Cloud Ridge', 'CloudRidge', 0), ('Drakeshire', 'Drakeshire', 0), ('Noxlight', 'NightfallCity', 0), ('Magmaw', 'Magmaw', 0), ('New Victory Road', 'NewVictoryRoad_1F', 0),
          ('Marea League', 'MareaLeague_Lobby', 0), ('Old Victory Road', 'OldVictoryRoad_1F', 0)]
T = 'SH_EventScript_Test'; X = 'SH_Text_Test'
out = '''@ TEST ONLY, made by dev_scripts/gen4/link_victory.py: the helper in Tidemark. Take it out before release (--no-test).
%sHelper::
	lock
	faceplayer
	message %sHello
	waitmessage
	dynmultichoice 0, 0, FALSE, 6, 0, DYN_MULTICHOICE_CB_NONE, %sKit, %s, %sCancel
	closemessage
	switch VAR_RESULT
	case 0, %sKit
''' % (T, X, X, ', '.join(f'{X}{m}' for _, m, _ in PLACES), X, T)
out += ''.join(f'\tcase {i}, {T}{m}\n' for i, (_, m, _) in enumerate(PLACES, 1)) + '\trelease\n\tend\n\n'
const = lambda m: jl(m)['id']
for _, m, at in PLACES:
    x, y = at or spot(m); out += f'{T}{m}::\n\twarp {const(m)}, {x}, {y}\n\twaitstate\n\trelease\n\tend\n\n'
out += f'''{T}Kit::
	givemon SPECIES_METAGROSS, 80, move1=MOVE_METEOR_MASH, move2=MOVE_EARTHQUAKE, move3=MOVE_ZEN_HEADBUTT, move4=MOVE_BULLET_PUNCH
	givemon SPECIES_BIBAREL, 80, move1=MOVE_SURF, move2=MOVE_CUT, move3=MOVE_STRENGTH, move4=MOVE_ROCK_SMASH
	setflag FLAG_SYS_POKEMON_GET
	setflag FLAG_SYS_B_DASH
''' + ''.join(f'\tsetflag FLAG_BADGE0{i}_GET\n' for i in range(1, 8)) + f'''	giveitem ITEM_CARD_KEY
	giveitem ITEM_MAX_REPEL, 20
	special HealPlayerParty
	msgbox {X}KitDone, MSGBOX_DEFAULT
	release
	end

{X}Hello:
	.string "TEST HELPER: Use me on a test save\\n"
	.string "only. Where do you want to go?$"

{X}KitDone:
	.string "You got a strong team, 7 badges,\\n"
	.string "the keycard and Repels.\\p"
	.string "BIBAREL knows Cut, Surf, Strength\\n"
	.string "and Rock Smash.$"

{X}Kit:
	.string "Test team + badges$"

{X}Cancel:
	.string "Cancel$"

''' + ''.join(f'{X}{m}:\n\t.string "{n}$"\n\n' for n, m, _ in PLACES)
INC = '\t.include "data/scripts/sh_test_helper.inc"\n'; ev = rd('data/event_scripts.s'); ev = ev.replace(INC, '')
g = Grid('TidemarkTown'); j = g.j; j['object_events'] = [o for o in j['object_events'] if o['script'] != T + 'Helper']
if TEST:
    wr('data/scripts/sh_test_helper.inc', out); a = '\t.include "data/scripts/sh_ferry.inc"\n'; assert ev.count(a) == 1; ev = ev.replace(a, a + INC)
    d = next(w for w in j['warp_events'] if 'PLAYERS_HOUSE' in w['dest_map'])
    x, y = next((d['x'] + a, d['y'] + b) for a, b in ((3, 1), (-3, 1), (3, 2), (-3, 2), (4, 2), (-4, 2), (2, 2), (-2, 2)) if all(g.free(d['x'] + a + c, d['y'] + b + e) for c, e in ((0, 0), (0, 1), (1, 0), (-1, 0))))
    j['object_events'].append(person('OBJ_EVENT_GFX_SCIENTIST_1', x, y, T + 'Helper')); print('test helper at', (x, y), 'door', (d['x'], d['y']))
elif os.path.exists('data/scripts/sh_test_helper.inc'): os.remove('data/scripts/sh_test_helper.inc')
js('TidemarkTown', j); wr('data/event_scripts.s', ev)
# Test Island's way out led to the old Pallet Town
p = 'data/maps/TestIsland/scripts.inc'; s = rd(p); x, y = spot_home = (lambda w: (w['x'], w['y'] + 1))(next(w for w in j['warp_events'] if 'PLAYERS_HOUSE' in w['dest_map']))
wr(p, re.sub(r'(TestIsland_EventScript_WarpOut::\n\twarp )MAP_\w+, \d+, \d+', r'\g<1>MAP_TIDEMARK_TOWN, %d, %d' % (x, y), s))

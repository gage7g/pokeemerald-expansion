"""One fight against each leader with an ordinary team at the level cap (no items): python3 dev_scripts/gen4/emu/player/leaders.py /tmp/w/<you> STATE [name...]
STATE = a saved state of tidemark.py, for example r1_0"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import *
g = Bot(sys.argv[1], 'ld'); random.seed(3)
T = {  # leader: map, script, level cap, team with moves of that time
 'Marley': ('DUSKMURK_TOWN_GYM', 'DuskmurkTown_Gym_EventScript_Marley', 27, 'BRAIXEN PSYBEAM FLAME_CHARGE EMBER,STARAVIA WING_ATTACK QUICK_ATTACK,DRILBUR DIG METAL_CLAW ROCK_SLIDE,SWOOBAT CONFUSION AIR_CUTTER,LUXIO SPARK BITE'),
 'Gideon': ('GLACIA_CITY_GYM', 'GlaciaCity_Gym_EventScript_Gideon', 33, 'FLETCHINDER FLAME_CHARGE AERIAL_ACE STEEL_WING,BRAIXEN FLAMETHROWER PSYBEAM,EXCADRILL METAL_CLAW ROCK_SLIDE DRILL_RUN,LUXRAY SPARK CRUNCH,HARIYAMA BRICK_BREAK ROCK_TOMB KNOCK_OFF,CARKOL ROCK_TOMB FLAME_CHARGE'),
 'Apollo': ('DUNE_SCAR_GYM', 'DuneScar_Gym_EventScript_Apollo', 37, 'SWAMPERT SURF MUD_SHOT ROCK_TOMB,BRELOOM SEED_BOMB MACH_PUNCH,STARAPTOR AERIAL_ACE CLOSE_COMBAT,GOLDUCK WATER_PULSE CONFUSION,LUXRAY SPARK CRUNCH,GABITE DIG DRAGON_CLAW'),
 'Royce': ('LUMARA_CITY_GYM', 'LumaraCity_Gym_EventScript_Leader', 46, 'SWAMPERT EARTHQUAKE SURF ICE_PUNCH,EXCADRILL EARTHQUAKE IRON_HEAD ROCK_SLIDE,VILEPLUME GIGA_DRAIN SLUDGE_BOMB,GIGALITH ROCK_SLIDE EARTHQUAKE,KROOKODILE EARTHQUAKE CRUNCH,TALONFLAME FLARE_BLITZ AERIAL_ACE'),
 'Tobias': ('CLOUD_RIDGE_GYM', 'CloudRidge_Gym_EventScript_Leader', 53, 'DELPHOX FLAMETHROWER PSYCHIC SHADOW_BALL,STARAPTOR BRAVE_BIRD CLOSE_COMBAT,GENGAR SHADOW_BALL SLUDGE_BOMB DAZZLING_GLEAM,SWAMPERT EARTHQUAKE WATERFALL ICE_PUNCH,GARDEVOIR MOONBLAST PSYCHIC SHADOW_BALL,GOLURK SHADOW_PUNCH EARTHQUAKE'),
 'Venessa': ('DRAKESHIRE_GYM', 'Drakeshire_Gym_EventScript_Leader', 58, 'GARDEVOIR MOONBLAST PSYCHIC ICE_BEAM,MAMOSWINE ICICLE_CRASH EARTHQUAKE ICE_SHARD,WEAVILE ICE_PUNCH KNOCK_OFF BRICK_BREAK,SWAMPERT EARTHQUAKE ICE_PUNCH WATERFALL,LUCARIO CLOSE_COMBAT METEOR_MASH,CLEFABLE MOONBLAST ICE_BEAM'),
 'Tyler': ('NIGHTFALL_CITY_GYM', 'NightfallCity_Gym_EventScript_Leader', 62, 'LUCARIO CLOSE_COMBAT METEOR_MASH,GARDEVOIR MOONBLAST THUNDERBOLT,MACHAMP CROSS_CHOP ROCK_SLIDE,HERACROSS CLOSE_COMBAT MEGAHORN,CLEFABLE MOONBLAST THUNDERBOLT,CHESNAUGHT DRAIN_PUNCH WOOD_HAMMER')}
for who in [a for a in sys.argv[3:] if a != '-v'] or T:
    m, lab, cap, team = T[who]
    g.load(sys.argv[2]); j = MJ['MAP_' + m][1]; lab = lab.replace('Leader', 'Leader'); o = next(o for o in j['object_events'] if o['script'] == lab); g.warp('MAP_' + m, o['x'], o['y'] + 1)
    g.w16(g.sb1 + 5008 + 2 * (0x4097 - 0x4000), 17); [g.setflag('FLAG_BADGE0%d_GET' % i) for i in range(1, list(T).index(who) + 2)]; g.setflag(0x394)
    g.give([(x.split()[0], cap, x.split()[1:]) for x in team.split(',')]); g.quiet = True; n = len(g.battles)
    print('=====', who, 'team at', cap); g.person(lab.split('_')[-1])
    if len(g.battles) == n: print('no battle', g.log[-2:]); continue
    b = g.battles[-1]; print('\n'.join(' ' + l for l in b['log'] if l.startswith('--'))) if '-v' in sys.argv else None; print('>>>', who, {1: 'the player WON', 2: 'the player LOST'}.get(b['outcome'], b['outcome']), 'in', b['turns'], 'turns, saw', b['foes'], 'left', [m[1] for m in b['party']] if b['outcome'] == 1 else b['log'][-4:])

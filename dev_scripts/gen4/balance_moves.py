"""Helper of balance.py: reads the Pokemon and move data of this game (through the C preprocessor, so config switches count)
and picks four sensible moves for an ordinary trainer's Pokemon: strong attacks of its own types, one that covers something
else, one useful status move. Only moves the species can really know at that level (level-up, and TM/tutor moves later on)."""
import json, os, re, subprocess

CACHE = 'build/balance_data.json'
_D = None


def _val(e):
    """C constant expression (numbers, ? : and comparisons) -> number."""
    e = e.strip()
    m = re.match(r'^\(?\s*(.+?)\s*\?\s*(.+?)\s*:\s*(.+?)\s*\)?$', e)
    if m and '?' not in m[3]:
        c = m[1]
        if c.count('(') > c.count(')'): c += ')' * (c.count('(') - c.count(')'))
        if c.count(')') > c.count('('): c = '(' * (c.count(')') - c.count('(')) + c
        return _val(m[2] if eval(c.replace('&&', ' and ').replace('||', ' or ')) else m[3])
    m = re.search(r'-?\d+', e)
    return int(m[0]) if m else 0


def _cpp(f):
    return subprocess.run(['arm-none-eabi-cpp', '-P', '-iquote', 'include', '-DMODERN=1', '-DTESTING=0', '-DFIRERED', '-std=gnu17',
                           '-Wno-trigraphs', f], stdout=subprocess.PIPE, check=True).stdout.decode('utf-8')


def _blocks(t, kind):
    """[KIND_X] = { ... } entries (closing brace in column 4)."""
    for m in re.finditer(r'(?m)^    \[%s_(\w+)\] =\s*\{\n(.*?)^    \}' % kind, t, re.S | re.M): yield m[1], m[2]


def data():
    global _D
    if _D: return _D
    src = ['src/data/moves_info.h', 'src/data/pokemon/species_info.h', 'include/config/pokemon.h', 'include/config/battle.h', 'src/data/pokemon/teachable_learnsets.h']
    src = [s for s in src if os.path.exists(s)]
    if os.path.exists(CACHE) and all(os.path.getmtime(CACHE) > os.path.getmtime(s) for s in src):
        _D = json.load(open(CACHE)); return _D
    t = _cpp('src/pokemon.c'); mv = _cpp('src/move.c')
    f = lambda b, k: (re.search(r'\.%s = ([^\n]*?),(?: \.|\n)' % k, b) or ['', '0'])[1]
    lv = {m[1]: [(int(l), x) for x, l in re.findall(r'\.move = MOVE_(\w+), \.level = (\d+)', m[2])]
          for m in re.finditer(r'LevelUpMove (s\w+)\[\] = \{(.*?)\n\};', t, re.S)}
    te = {m[1]: re.findall(r'MOVE_(\w+)', m[2]) for m in re.finditer(r'const u16 (s\w+TeachableLearnset)\[\] = \{(.*?)\n\};', t, re.S)}
    S = {}
    for n, b in _blocks(t, 'SPECIES'):
        if '.baseHP' not in b: continue
        S[n] = {'name': (re.search(r'speciesName = _\("(.*?)"\)', b) or ['', n])[1], 'types': re.findall(r'TYPE_(\w+)', f(b, 'types'))[-2:],
                'st': [_val(f(b, k)) for k in ('baseHP', 'baseAttack', 'baseDefense', 'baseSpeed', 'baseSpAttack', 'baseSpDefense')],
                'exp': _val(f(b, 'expYield')), 'growth': f(b, 'growthRate'), 'abil': re.findall(r'ABILITY_(\w+)', f(b, 'abilities')),
                'lv': lv.get(f(b, 'levelUpLearnset'), []), 'tm': te.get(f(b, 'teachableLearnset'), []),
                'evo': [(a, int(p) if p.isdigit() else 0, s) for a, p, s in re.findall(r'\{(EVO_\w+), (\w+), SPECIES_(\w+)', f(b, 'evolutions'))]}
    for a, b in re.findall(r'SPECIES_(\w+)\s*=?\s+SPECIES_(\w+)', open('include/constants/species.h').read()):      # SPECIES_SHELLOS is SPECIES_SHELLOS_WEST
        if b in S: S.setdefault(a, S[b])
    M = {}
    for n, b in _blocks(mv, 'MOVE'):
        M[n] = {'name': (re.search(r'\.name = COMPOUND_STRING\("(.*?)"\)', b) or ['', n])[1], 'eff': f(b, 'effect'), 'pow': _val(f(b, 'power')), 'type': f(b, 'type')[5:],
                'acc': _val(f(b, 'accuracy')), 'cat': f(b, 'category')[16:], 'pri': _val(f(b, 'priority')), 'add': re.findall(r'MOVE_EFFECT_\w+', b), 'hits': _val(f(b, 'strikeCount'))}
    _D = {'S': S, 'M': M}; os.makedirs('build', exist_ok=True); json.dump(_D, open(CACHE, 'w')); return _D


def key(name):
    """'Mr. Mime', 'Hakamo-o' -> MR_MIME, HAKAMO_O"""
    return name.upper().replace("'", '').replace('.', '').replace('-', '_').replace(' ', '_')


# never on an ordinary trainer: they skip a turn, knock out their own user, or do not work alone
BAD = set('''SELF_DESTRUCT EXPLOSION MISTY_EXPLOSION MEMENTO FINAL_GAMBIT HYPER_BEAM GIGA_IMPACT FRENZY_PLANT BLAST_BURN HYDRO_CANNON ROCK_WRECKER PRISMATIC_LASER
METEOR_ASSAULT ETERNABEAM SOLAR_BEAM SOLAR_BLADE SKY_ATTACK SKULL_BASH RAZOR_WIND FREEZE_SHOCK ICE_BURN DREAM_EATER NIGHTMARE LAST_RESORT FOCUS_PUNCH SNORE SLEEP_TALK BELCH
SYNCHRONOISE NATURAL_GIFT FLING SPIT_UP DOOM_DESIRE FUTURE_SIGHT BIDE COUNTER MIRROR_COAT METAL_BURST UPROAR THRASH PETAL_DANCE OUTRAGE RAGING_FURY ICE_BALL ROLLOUT FURY_CUTTER RAGE
STEEL_BEAM MIND_BLOWN CHLOROBLAST BURN_UP DOUBLE_SHOCK HOLD_BACK FALSE_SWIPE FRUSTRATION RETURN HIDDEN_POWER SECRET_POWER TERA_BLAST NATURE_POWER SPECTRAL_THIEF STEEL_ROLLER POLTERGEIST
FLY DIG DIVE BOUNCE PHANTOM_FORCE SHADOW_FORCE GEOMANCY METEOR_BEAM ELECTRO_SHOT CEASELESS_EDGE HEAD_SMASH TAKE_DOWN SUBMISSION SHEER_COLD FISSURE HORN_DRILL GUILLOTINE LEAF_STORM OVERHEAT
DRACO_METEOR PSYCHO_BOOST FLEUR_CANNON SUPERPOWER HAMMER_ARM ZAP_CANNON INFERNO DYNAMIC_PUNCH PAY_DAY VENOSHOCK HEX ACROBATICS FAKE_OUT FIRST_IMPRESSION SUCKER_PUNCH UPPER_HAND SMACK_DOWN
SPLASH FACADE BRINE STORED_POWER POWER_TRIP REVENGE AVALANCHE PAYBACK ASSURANCE RETALIATE ROUND ECHOED_VOICE FOCUS_BLAST HEAVY_SLAM HEAT_CRASH LOW_KICK GRASS_KNOT GYRO_BALL ELECTRO_BALL
PURSUIT STOMPING_TANTRUM LASH_OUT BURNING_JEALOUSY GRASSY_GLIDE RISING_VOLTAGE EXPANDING_FORCE TERRAIN_PULSE WEATHER_BALL SKY_DROP SUPERCELL_SLAM HIGH_JUMP_KICK JUMP_KICK AXE_KICK
BEAT_UP FLAIL REVERSAL ENDEAVOR WRING_OUT CRUSH_GRIP ERUPTION WATER_SPOUT DRAGON_ENERGY TRUMP_CARD PRESENT MAGNITUDE'''.split())
STATUS = ['STICKY_WEB', 'STEALTH_ROCK', 'SPIKES', 'TOXIC_SPIKES', 'DRAGON_DANCE', 'QUIVER_DANCE', 'SHELL_SMASH', 'NASTY_PLOT', 'SWORDS_DANCE', 'CALM_MIND', 'SPORE', 'SLEEP_POWDER', 'HYPNOSIS', 'YAWN', 'SING',
          'WILL_O_WISP', 'THUNDER_WAVE', 'STUN_SPORE', 'GLARE', 'TOXIC', 'LEECH_SEED', 'BULK_UP', 'SHIFT_GEAR', 'COIL', 'AGILITY', 'ROCK_POLISH', 'RECOVER', 'ROOST', 'SLACK_OFF', 'SOFT_BOILED', 'MILK_DRINK',
          'AQUA_RING', 'REFLECT', 'LIGHT_SCREEN', 'CURSE', 'WORK_UP', 'CONFUSE_RAY', 'SUPERSONIC', 'PARTING_SHOT', 'SCREECH', 'SCARY_FACE', 'CHARM', 'STRING_SHOT', 'SAND_ATTACK', 'SMOKESCREEN', 'LEER', 'GROWL', 'TAIL_WHIP']
PHYS_UP = {'DRAGON_DANCE', 'SWORDS_DANCE', 'BULK_UP', 'SHIFT_GEAR', 'COIL', 'CURSE'}
SPEC_UP = {'NASTY_PLOT', 'CALM_MIND', 'QUIVER_DANCE'}


def pick(name, level, tms):
    """Four move names. tms: may it know TM and tutor moves too (later in the game)."""
    d = data(); s = d['S'][key(name)]; M = d['M']; hp, atk, de, spe, spa, spd = s['st']
    lvl = [m for l, m in s['lv'] if l <= level]
    cap = 60 if level < 16 else 80 if level < 24 else 95 if level < 34 else 130          # no monster moves early
    pool = list(dict.fromkeys(lvl + (list(s['tm']) if tms else [])))

    def score(m):
        x = M[m]
        if x['cat'] == 'STATUS' or m in BAD or x['pow'] < 15: return 0
        p = x['pow'] * max(1, x['hits'])
        if x['eff'] == 'EFFECT_MULTI_HIT': p *= 3
        if x['eff'] == 'EFFECT_TRIPLE_KICK': p *= 5
        if p > cap: return 0
        v = p * (x['acc'] or 100) / 100 * ((atk if x['cat'] == 'PHYSICAL' else spa) / max(atk, spa)) ** 1.6
        if x['type'] in s['types']: v *= 1.5
        if x['eff'] == 'EFFECT_RECOIL' or 'MOVE_EFFECT_RECHARGE' in x['add']: v *= .8
        if x['pri'] < 0: v *= .6
        if x['pri'] > 0: v += 12
        if x['add'] or x['eff'] == 'EFFECT_ABSORB': v += 4
        return v
    best = sorted((m for m in pool if score(m)), key=lambda m: (-score(m), m)); out = []
    for m in best:                                            # one attack for each of its own types
        if M[m]['type'] in s['types'] and M[m]['type'] not in [M[o]['type'] for o in out]: out.append(m)
    seen = {M[o]['type'] for o in out}
    for m in best:                                            # other types
        if len(out) >= 3: break
        if M[m]['type'] not in seen and M[m]['type'] != 'NORMAL' and score(m) > 25: out.append(m); seen.add(M[m]['type'])
    for m in best:
        if len(out) >= (3 if level > 12 else 2): break
        if m not in out and M[m]['type'] not in seen: out.append(m); seen.add(M[m]['type'])
    phys = atk >= spa
    for m in STATUS:
        if m in pool and not (m in PHYS_UP and not phys) and not (m in SPEC_UP and phys) and not (m in ('STEALTH_ROCK', 'SPIKES', 'TOXIC_SPIKES', 'STICKY_WEB', 'TOXIC') and m not in lvl):
            out.append(m); break
    for m in best:                                            # room left: next best attack
        if len(out) >= 4: break
        if m not in out: out.append(m)
    return [M[m]['name'] for m in out[:4]]

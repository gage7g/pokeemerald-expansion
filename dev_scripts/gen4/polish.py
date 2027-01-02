"""Last polish over the finished maps: the bone digger in Almond's lab, town weather, the desert traveler, small text fixes.
Runs right before balance; safe to run twice. Every fix looks the thing up first and stops if it is gone.
  python3 dev_scripts/gen4/polish.py [fossils bike weather traveler ropes texts]      (no name = all)"""
import json, sys
sys.path.insert(0, 'dev_scripts/maps')
import shmap
MP, SC = 'data/maps/%s/map.json', 'data/maps/%s/scripts.inc'


def rd(p): return open(p, encoding='utf-8').read()


def wr(p, s):
    if rd(p) != s: open(p, 'w', encoding='utf-8').write(s); print('  changed', p)


def mapj(n): return json.loads(rd(MP % n))


def save(n, j): wr(MP % n, json.dumps(j, indent=2, ensure_ascii='\\u' in rd(MP % n)) + '\n')


# Somebody who wakes up fossils (data/scripts/sh_fossils.inc)
def fossils():
    n = 'PalletTown_ProfessorOaksLab_Frlg'; j = mapj(n)
    if not any(o['script'] == 'SH_EventScript_FossilDigger' for o in j['object_events']):
        j['object_events'].append(shmap.obj('OBJ_EVENT_GFX_HIKER_FRLG', 11, 6, 'SH_EventScript_FossilDigger', 'MOVEMENT_TYPE_LOOK_AROUND')); save(n, j)
    p = 'data/event_scripts.s'; s = rd(p); a = '\t.include "data/scripts/quest_book.inc"\n'; assert a in s
    if 'sh_fossils.inc' not in s: wr(p, s.replace(a, a + '\t.include "data/scripts/sh_fossils.inc"\n', 1))


# The bike: a bike maker on the way up from the Duskmurk harbor (data/scripts/sh_bike.inc)
def bike():
    n = 'DuskmurkTown'; j = mapj(n)
    if not any(o['script'] == 'SH_EventScript_BikeMaker' for o in j['object_events']):
        j['object_events'].append(shmap.obj('OBJ_EVENT_GFX_CYCLING_TRIATHLETE_F', 30, 27, 'SH_EventScript_BikeMaker', 'MOVEMENT_TYPE_FACE_LEFT')); save(n, j)
    p = 'data/event_scripts.s'; s = rd(p); a = '\t.include "data/scripts/quest_book.inc"\n'; assert a in s
    if 'sh_bike.inc' not in s: wr(p, s.replace(a, a + '\t.include "data/scripts/sh_bike.inc"\n', 1))


# Fog only covers the lower tile layer, so houses looked cut in half. The wetland town gets the same grey light as the marsh.
def weather():
    for n, w in (('DuskmurkTown', 'WEATHER_SHADE'), ('CloudRidge', 'WEATHER_NONE')):
        j = mapj(n); j['weather'] = w; save(n, j)


# "I'm going home!" ... and off they go
def traveler():
    n = 'DuneScarDesert'; j = mapj(n); o = [o for o in j['object_events'] if o['script'] == n + '_EventScript_Traveler']; assert len(o) == 1
    o[0]['flag'] = 'FLAG_DUNE_SCAR_DESERT_GAVE_WATER'; save(n, j)
    s = rd(SC % n)
    a = '\tcompletequest QUEST_THIRSTY_TRAVELER\t@ quest book\n\tmsgbox DuneScarDesert_Text_TravelerDone\n'; assert a in s
    b = '\tclosemessage\n\tfadescreen FADE_TO_BLACK\n\tremoveobject VAR_LAST_TALKED\n\tplayse SE_EXIT\n\tdelay 30\n\tfadescreen FADE_FROM_BLACK\n'
    if a + b not in s: s = s.replace(a, a + b)
    wr(SC % n, s)


# ESCAPE ROPE and DIG work in every real cave, like on the later islands
def ropes():
    for n in ('TidemarkWoods_Cave', 'TidemarkWoods_CaveSecret', 'GloamreachTunnel', 'GloamreachTunnel_B1F', 'HollowedCanyon_DigSite', 'HollowedCanyon_DigSite_B1F'):
        j = mapj(n); j['allow_escaping'] = True; save(n, j)


# (map, old, new): spelling, names in capitals, texts about things this game does not have
TEXT = [
    ('Drakeshire_Gym', 'The colour does not match', 'The color does not match'),
    ('HollowedCanyon_DigSite_B1F', 'Colour changed.', 'Color changed.'),
    ('PyroCave', '1200 metres', '1200 meters'),
    ('DuskmurkTown_Gym', 'Your bag is full.', 'Your BAG is full.'),
    ('TidemarkTown_Gym', "Your bag's full!", "Your BAG's full!"),
    ('HelixOpening_Crater', 'CODON: Octavian! Get back!', 'CODON: OCTAVIAN! Get back!'),
    ('HelixOpening_Lab', 'Deoxys DNA', 'DEOXYS DNA'),
    ('HelixOpening_Lab', "It's Deoxys!", "It's DEOXYS!"),
    ('HelixOpening_Lab', 'shiny Pokémon!', 'shiny POKéMON!'),
    ('HelixOpening_Lab', 'where Helix', 'where HELIX'),
    ('HelixOpening_Sea', 'Azura Sea', 'AZURA SEA'),
    ('PalletTown_PlayersHouse_2F_Frlg', '"If you\'re confused, ask for HELP!\\n"\n\t.string "Press the L or R Button!$"',
     '"If you\'re lost, open the QUEST BOOK\\n"\n\t.string "in your KEY ITEMS.$"'),
]


def texts():
    for n, a, b in TEXT:
        s = rd(SC % n); assert a in s or b in s, (n, a); wr(SC % n, s.replace(a, b))


if __name__ == '__main__':
    for f in sys.argv[1:] or ('fossils', 'bike', 'weather', 'traveler', 'ropes', 'texts'): globals()[f]()
    print('polish: done')

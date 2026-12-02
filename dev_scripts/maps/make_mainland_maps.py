#!/usr/bin/env python3
"""Shining Helix: mainland map data (Lumara City, Lumara North/East Roads, Cloud Ridge, Drakeshire,
gyms 5-7) and Magmaw (island 5: the island, Pyro Cave, the Helix hideout). Safe to re-run."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from shmap import (obj, trainer, warp, sign, header, save_map, add_layout, add_to_group, add_script_include, add_flag,
                   mons, set_encounters, rename_mapsec, set_party, set_heal, town_interiors, house, s_, trainer_block,
                   npc_block, gym_map)

SECS = {'LUMARA': ('MAPSEC_CELADON_CITY', 'LUMARA CITY'), 'NORTH': ('MAPSEC_ROUTE_7', 'LUMARA NORTH ROAD'),
        'EAST': ('MAPSEC_ROUTE_8', 'LUMARA EAST ROAD'), 'CLOUD': ('MAPSEC_SAFFRON_CITY', 'CLOUD RIDGE'),
        'DRAKE': ('MAPSEC_FUCHSIA_CITY', 'DRAKESHIRE'), 'MAGMAW': ('MAPSEC_CINNABAR_ISLAND', 'MAGMAW'),
        'PYRO': ('MAPSEC_SEAFOAM_ISLANDS', 'PYRO CAVE')}
for sec, name in SECS.values():
    rename_mapsec(sec, name)
sec = lambda k: SECS[k][0]
LAYOUT_SEC = {'LumaraCity': 'gTileset_SaffronCity', 'CloudRidge': 'gTileset_SaffronCity', 'Drakeshire': 'gTileset_SeviiIslands123'}

prev = ['AegisRuins']


def include(name, group='gMapGroup_TownsAndRoutes_Frlg'):
    add_to_group(name, group)
    add_script_include(name, prev[0])
    prev[0] = name


def interiors(prefix, mid, town_map, key, heal, warps, houses):
    """PC + Mart (+ houses). warps: (pc, mart) town warp ids; houses: [(warp id, layout, gfx, text)]."""
    names, _hb = town_interiors(prefix, mid, town_map, sec(key), heal, (warps[0], warps[1], 0), prefix)
    names = names[:2]   # the mainland has no harbor building
    for i, (wid, layout, gfx, text) in enumerate(houses, 1):
        n = 'House%d' % i
        names.append(house(prefix, n, '%s_HOUSE%d' % (mid, i), town_map, wid, sec(key), layout,
                           [obj(gfx, 4, 4, '%s_%s_EventScript_Person' % (prefix, n))],
                           '%s_%s_MapScripts::\n\t.byte 0\n\n' % (prefix, n) + npc_block('%s_%s' % (prefix, n), 'Person', text)))
    for n in names:
        include(n, 'gMapGroup_IndoorTidemark')


# ================================================================ Lumara City
set_heal('HEAL_LOCATION_CELADON_CITY', 'MAP_LUMARA_CITY', 10, 27, 'MAP_LUMARA_CITY_POKEMON_CENTER_1F')
P = 'LumaraCity'
m = header('MAP_LUMARA_CITY', P, 'LAYOUT_LUMARA_CITY', 'MUS_RG_CELADON', 'MAP_TYPE_CITY', True, mapsec=sec('LUMARA'))
m['connections'] = [{'map': 'MAP_LUMARA_NORTH_ROAD', 'offset': 14, 'direction': 'up'},
                    {'map': 'MAP_LUMARA_EAST_ROAD', 'offset': 0, 'direction': 'right'}]
m['object_events'] = [
    obj('OBJ_EVENT_GFX_ROCKET_M', 24, 21, P + '_EventScript_TowerGuard', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_WORKER_M', 8, 9, P + '_EventScript_RoadGuard', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_SAILOR_FRLG', 31, 43, P + '_EventScript_Sailor', 'MOVEMENT_TYPE_FACE_UP'),
    obj('OBJ_EVENT_GFX_GENTLEMAN', 28, 23, P + '_EventScript_Gentleman', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=1),
    obj('OBJ_EVENT_GFX_WOMAN_1_FRLG', 18, 21, P + '_EventScript_Woman', 'MOVEMENT_TYPE_FACE_UP'),
    obj('OBJ_EVENT_GFX_YOUNGSTER', 28, 27, P + '_EventScript_Kid', 'MOVEMENT_TYPE_WANDER_AROUND', rx=1, ry=1),
]
m['warp_events'] = [warp(10, 26, 'MAP_LUMARA_CITY_POKEMON_CENTER_1F', 0), warp(16, 26, 'MAP_LUMARA_CITY_MART', 0),
                    warp(37, 28, 'MAP_LUMARA_CITY_GYM', 0), warp(13, 15, 'MAP_LUMARA_CITY_HOUSE1', 0),
                    warp(39, 15, 'MAP_LUMARA_CITY_HOUSE2', 0)]
m['coord_events'] = []
m['bg_events'] = [sign(33, 20, P + '_EventScript_CitySign'), sign(10, 9, P + '_EventScript_RoadSign'),
                  sign(39, 28, P + '_EventScript_GymSign')]
save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
         + P + '_EventScript_Sailor::\n\tlock\n\tfaceplayer\n\tsetvar VAR_0x8004, 5\n\tgoto SH_EventScript_Ferry\n\n'
         + npc_block(P, 'CitySign', 'LUMARA CITY/The bright heart of MAREA.', 'MSGBOX_SIGN')
         + npc_block(P, 'RoadSign', 'VICTORY ROAD/Closed for repairs.', 'MSGBOX_SIGN')
         + npc_block(P, 'GymSign', 'LUMARA CITY POKéMON GYM/LEADER: ROYCE/The current that never stops!', 'MSGBOX_SIGN')
         + npc_block(P, 'TowerGuard', 'This is HELIX CORPORATION\'s/head office. Staff only!|The shinies we sell? The best/in all of MAREA. Ha ha!')
         + npc_block(P, 'RoadGuard', 'Whoa there! VICTORY ROAD is/closed. Rocks keep falling.|Come back when you have all/eight badges. Maybe.')
         + npc_block(P, 'Gentleman', 'HELIX built that tower in one/year. Their shiny business is/booming.|Everyone in town works for/them now, one way or another.')
         + npc_block(P, 'Woman', 'The ferry leaves from the pier/on the beach. It goes to every/island!')
         + npc_block(P, 'Kid', 'ROYCE\'s gym is full of sparks!/My hair stood straight up!'))
add_layout('LAYOUT_LUMARA_CITY', 'LumaraCity_Layout', 50, 46, P, secondary='gTileset_SaffronCity')
include(P)
interiors(P, 'MAP_LUMARA_CITY', 'MAP_LUMARA_CITY', 'LUMARA', 'HEAL_LOCATION_CELADON_CITY', (0, 1),
          [(3, 'LAYOUT_HOUSE3_FRLG', 'OBJ_EVENT_GFX_OLD_MAN_1', 'I sold my old shiny to HELIX./They paid a fortune.|Now they sell them back at/twice the price…'),
           (4, 'LAYOUT_THREE_ISLAND_HOUSE1', 'OBJ_EVENT_GFX_WOMAN_1_FRLG', 'My husband works in the tower./He won\'t tell me what floor.')])
add_layout('LAYOUT_LUMARA_CITY_GYM', 'LumaraCity_Gym_Layout', 17, 22, 'LumaraCity_Gym', primary='gTileset_BuildingFrlg',
           secondary='gTileset_CeladonGymSteel')
add_flag('FLAG_GOT_TM_FROM_ROYCE', 'FLAG_UNUSED_0x4C2')
include(gym_map('LumaraCity_Gym', 'MAP_LUMARA_CITY_GYM', 'LAYOUT_LUMARA_CITY_GYM', 17, 22, 'MAP_LUMARA_CITY', 2, sec('LUMARA'),
                dict(gfx='OBJ_EVENT_GFX_ROCKER', x=8, y=3, tid='TRAINER_LEADER_ROYCE', badge_flag='FLAG_BADGE05_GET',
                     badge='SPARK BADGE', name='ROYCE', tm='ITEM_TM_SHOCK_WAVE', tm_flag='FLAG_GOT_TM_FROM_ROYCE',
                     intro='ROYCE: You feel that? The air/hums in here!|My POKéMON never stop moving./Try to keep up!',
                     defeat='ROYCE: Whoa! You short-circuited/my whole team!|Here, the SPARK BADGE!',
                     post='ROYCE: Keep your eyes on that/tower, kid. Something\'s off.',
                     tm_text='SHOCK WAVE never misses./Handy, right?'),
                [('Dalton', 'OBJ_EVENT_GFX_YOUNGSTER', 9, 9, 'MOVEMENT_TYPE_FACE_LEFT', 4, 'TRAINER_JUGGLER_DALTON',
                  'Bzzt! You walked right into/my circuit!', 'Overloaded…', 'The coils go back and forth./Follow the gaps.',
                  [('Magnemite', 42), ('Pawmi', 42), ('Voltorb', 43)]),
                 ('Braxton', 'OBJ_EVENT_GFX_SCIENTIST', 3, 13, 'MOVEMENT_TYPE_FACE_RIGHT', 4, 'TRAINER_ENGINEER_BRAXTON',
                  'I wired this whole gym myself!', 'My wiring failed!', 'GROUND types shrug off/ROYCE\'s shocks.',
                  [('Elekid', 43), ('Magneton', 43)])],
                (5, 18, 'Hey, champ in the making!|ROYCE fights with ELECTRIC/TERRAIN up the whole battle.|GROUND types are your best/bet. They don\'t mind shocks!',
                 'You stopped the current!')))
set_heal('HEAL_LOCATION_SAFFRON_CITY', 'MAP_CLOUD_RIDGE', 9, 28, 'MAP_CLOUD_RIDGE_POKEMON_CENTER_1F')
set_heal('HEAL_LOCATION_FUCHSIA_CITY', 'MAP_DRAKESHIRE', 10, 17, 'MAP_DRAKESHIRE_POKEMON_CENTER_1F')

# ================================================================ Lumara North Road
P = 'LumaraNorthRoad'
m = header('MAP_LUMARA_NORTH_ROAD', P, 'LAYOUT_LUMARA_NORTH_ROAD', 'MUS_RG_ROUTE3', 'MAP_TYPE_ROUTE', True, mapsec=sec('NORTH'))
m['connections'] = [{'map': 'MAP_LUMARA_CITY', 'offset': -14, 'direction': 'down'},
                    {'map': 'MAP_CLOUD_RIDGE', 'offset': 0, 'direction': 'up'}]
m['object_events'] = [trainer('OBJ_EVENT_GFX_HIKER', 12, 25, P + '_EventScript_Clark', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
                      trainer('OBJ_EVENT_GFX_BIKER', 9, 14, P + '_EventScript_Jared', 'MOVEMENT_TYPE_FACE_DOWN', 4),
                      trainer('OBJ_EVENT_GFX_COOLTRAINER_M', 20, 34, P + '_EventScript_Cameron', 'MOVEMENT_TYPE_FACE_LEFT', 3),
                      obj('OBJ_EVENT_GFX_ITEM_BALL', 28, 12, P + '_EventScript_ItemMaxEther', flag='FLAG_ITEM_LUMARA_NORTH_MAX_ETHER')]
m['warp_events'] = []
m['coord_events'] = []
m['bg_events'] = [sign(21, 33, P + '_EventScript_Sign')]
add_flag('FLAG_ITEM_LUMARA_NORTH_MAX_ETHER', 'FLAG_UNUSED_0x4C3')
save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
         + npc_block(P, 'Sign', 'LUMARA NORTH ROAD/LUMARA CITY - CLOUD RIDGE', 'MSGBOX_SIGN')
         + P + '_EventScript_ItemMaxEther::\n\tfinditem ITEM_MAX_ETHER\n\tend\n\n'
         + trainer_block(P, 'Clark', 'TRAINER_HIKER_CLARK', 'The air gets thin up here!/Let\'s see your stamina!', 'Out of breath…', 'CLOUD RIDGE sits right/above the clouds.')
         + trainer_block(P, 'Jared', 'TRAINER_BIKER_JARED', 'This hill is my racetrack!', 'Crashed and burned!', 'The stairs are the only way/up past the ledge.')
         + trainer_block(P, 'Cameron', 'TRAINER_PSYCHIC_CAMERON', 'I foresaw you coming./And losing.', 'My vision was wrong!', 'TOBIAS trains mind and body/at the old dojo.'))
add_layout('LAYOUT_LUMARA_NORTH_ROAD', 'LumaraNorthRoad_Layout', 36, 44, P)
include(P)
set_party('TRAINER_HIKER_CLARK', [('Graveler', 44), ('Steelix', 45)])
set_party('TRAINER_BIKER_JARED', [('Weezing', 44), ('Scrafty', 45)])
set_party('TRAINER_PSYCHIC_CAMERON', [('Kadabra', 45), ('Meditite', 45)])
set_encounters('MAP_LUMARA_NORTH_ROAD', 'sLumaraNorthRoad', land_mons={'encounter_rate': 21, 'mons': mons(
    [('MACHOKE', 42, 44), ('GRAVELER', 42, 44), ('KADABRA', 42, 44), ('MEDICHAM', 42, 44), ('SKARMORY', 43, 45), ('GIRAFARIG', 43, 45),
     ('HAWLUCHA', 43, 45), ('SWABLU', 43, 45), ('TOGEDEMARU', 44, 46), ('STARAVIA', 44, 46), ('RIOLU', 45, 47), ('ESPEON', 45, 47)])})

# ================================================================ Cloud Ridge
P = 'CloudRidge'
m = header('MAP_CLOUD_RIDGE', P, 'LAYOUT_CLOUD_RIDGE', 'MUS_RG_SEVII_45', 'MAP_TYPE_TOWN', True, weather='WEATHER_FOG_DIAGONAL', mapsec=sec('CLOUD'))
m['connections'] = [{'map': 'MAP_LUMARA_NORTH_ROAD', 'offset': 0, 'direction': 'down'}]
m['object_events'] = [obj('OBJ_EVENT_GFX_OLD_MAN_1', 24, 29, P + '_EventScript_Elder', 'MOVEMENT_TYPE_FACE_DOWN'),
                      obj('OBJ_EVENT_GFX_BLACK_BELT_FRLG', 23, 13, P + '_EventScript_Student', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=0),
                      obj('OBJ_EVENT_GFX_LITTLE_GIRL', 30, 20, P + '_EventScript_Girl', 'MOVEMENT_TYPE_FACE_LEFT')]
m['warp_events'] = [warp(9, 27, 'MAP_CLOUD_RIDGE_POKEMON_CENTER_1F', 0), warp(28, 27, 'MAP_CLOUD_RIDGE_MART', 0),
                    warp(18, 10, 'MAP_CLOUD_RIDGE_GYM', 0), warp(13, 27, 'MAP_CLOUD_RIDGE_HOUSE1', 0),
                    warp(22, 27, 'MAP_CLOUD_RIDGE_HOUSE2', 0)]
m['coord_events'] = []
m['bg_events'] = [sign(20, 10, P + '_EventScript_GymSign'), sign(19, 30, P + '_EventScript_TownSign')]
save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
         + npc_block(P, 'TownSign', 'CLOUD RIDGE/The town above the clouds.', 'MSGBOX_SIGN')
         + npc_block(P, 'GymSign', 'CLOUD RIDGE POKéMON GYM/LEADER: TOBIAS/Still mind, strong fist!', 'MSGBOX_SIGN')
         + npc_block(P, 'Elder', 'On clear days you can see every/island from up here.|Long ago LUGIA flew over this/ridge to drive back the storm.')
         + npc_block(P, 'Student', 'Hyah! TOBIAS says to train the/mind before the body!')
         + npc_block(P, 'Girl', 'The fog rolls in every morning./It\'s like living in the sky!'))
add_layout('LAYOUT_CLOUD_RIDGE', 'CloudRidge_Layout', 40, 36, P, secondary='gTileset_SaffronCity')
include(P)
interiors(P, 'MAP_CLOUD_RIDGE', 'MAP_CLOUD_RIDGE', 'CLOUD', 'HEAL_LOCATION_SAFFRON_CITY', (0, 1),
          [(3, 'LAYOUT_HOUSE3_FRLG', 'OBJ_EVENT_GFX_OLD_WOMAN', 'My grandson went to work for/HELIX. He never writes anymore.'),
           (4, 'LAYOUT_THREE_ISLAND_HOUSE1', 'OBJ_EVENT_GFX_BLACK_BELT_FRLG', 'I lost to TOBIAS ten times./Ten! Next time for sure.')])
from build_tidemark_gym import W as PW, H as PH
add_layout('LAYOUT_CLOUD_RIDGE_GYM', 'CloudRidge_Gym_Layout', PW, PH, 'CloudRidge_Gym', primary='gTileset_BuildingFrlg',
           secondary='gTileset_CeruleanGymPsychic')
add_flag('FLAG_GOT_TM_FROM_TOBIAS', 'FLAG_UNUSED_0x4C4')
include(gym_map('CloudRidge_Gym', 'MAP_CLOUD_RIDGE_GYM', 'LAYOUT_CLOUD_RIDGE_GYM', PW, PH, 'MAP_CLOUD_RIDGE', 2, sec('CLOUD'),
                dict(gfx='OBJ_EVENT_GFX_BLACK_BELT_FRLG', x=9, y=6, tid='TRAINER_LEADER_TOBIAS', badge_flag='FLAG_BADGE06_GET',
                     badge='MIND BADGE', name='TOBIAS', tm='ITEM_TM_BULK_UP', tm_flag='FLAG_GOT_TM_FROM_TOBIAS',
                     intro='TOBIAS: Breathe in. Breathe out.|A calm mind sees every move/before it comes. Begin!',
                     defeat='TOBIAS: …Your mind was clearer/than mine today.|The MIND BADGE is yours.',
                     post='TOBIAS: Train both mind and body./Never only one.',
                     tm_text='BULK UP raises ATTACK and/DEFENSE together.'),
                [('Luke', 'OBJ_EVENT_GFX_BLACK_BELT_FRLG', 4, 9, 'MOVEMENT_TYPE_FACE_UP', 2, 'TRAINER_CUE_BALL_LUKE',
                  'Walk the path, take the punch!', 'Knocked out cold…', 'The walkway winds a lot./Don\'t rush it.',
                  [('Machoke', 49), ('Hitmonchan', 49)]),
                 ('Preston', 'OBJ_EVENT_GFX_COOLTRAINER_M', 11, 11, 'MOVEMENT_TYPE_FACE_UP', 2, 'TRAINER_PSYCHIC_PRESTON',
                  'I read your thoughts./You\'re nervous.', 'Okay, I misread you.', 'DARK and GHOST moves/confuse TOBIAS\'s team.',
                  [('Gallade', 50), ('Medicham', 50)])],
                (8, 19, 'Hey, champ in the making!|TOBIAS mixes PSYCHIC and/FIGHTING POKéMON.|FLYING and GHOST moves work/on most of his team!',
                 'You out-thought TOBIAS!'), door_x=9))

# ================================================================ Lumara East Road
P = 'LumaraEastRoad'
m = header('MAP_LUMARA_EAST_ROAD', P, 'LAYOUT_LUMARA_EAST_ROAD', 'MUS_RG_ROUTE11', 'MAP_TYPE_ROUTE', True, mapsec=sec('EAST'))
m['connections'] = [{'map': 'MAP_LUMARA_CITY', 'offset': 0, 'direction': 'left'},
                    {'map': 'MAP_DRAKESHIRE', 'offset': 0, 'direction': 'right'}]
m['object_events'] = [trainer('OBJ_EVENT_GFX_BIKER', 13, 17, P + '_EventScript_Malik', 'MOVEMENT_TYPE_FACE_DOWN', 4),
                      trainer('OBJ_EVENT_GFX_BEAUTY_FRLG', 24, 12, P + '_EventScript_Grace', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
                      trainer('OBJ_EVENT_GFX_BLACK_BELT_FRLG', 36, 9, P + '_EventScript_Koji', 'MOVEMENT_TYPE_FACE_DOWN', 3),
                      obj('OBJ_EVENT_GFX_ITEM_BALL', 32, 6, P + '_EventScript_ItemDragonFang', flag='FLAG_ITEM_LUMARA_EAST_DRAGON_FANG')]
m['warp_events'] = []
m['coord_events'] = []
m['bg_events'] = [sign(3, 20, P + '_EventScript_Sign')]
add_flag('FLAG_ITEM_LUMARA_EAST_DRAGON_FANG', 'FLAG_UNUSED_0x4C5')
save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
         + npc_block(P, 'Sign', 'LUMARA EAST ROAD/LUMARA CITY - DRAKESHIRE', 'MSGBOX_SIGN')
         + P + '_EventScript_ItemDragonFang::\n\tfinditem ITEM_DRAGON_FANG\n\tend\n\n'
         + trainer_block(P, 'Malik', 'TRAINER_BIKER_MALIK', 'Out of my lane, kid!', 'Flat tire…', 'DRAKESHIRE folks hate HELIX./They poach dragons, you know.')
         + trainer_block(P, 'Grace', 'TRAINER_BEAUTY_GRACE', 'The lake is so pretty at dusk./Battle me while we wait!', 'You ruined the view!', 'Dragons drink from the lake/up ahead. Be quiet near it.')
         + trainer_block(P, 'Koji', 'TRAINER_CUE_BALL_KOJI', 'Nobody passes without a fight!', 'You passed. Fine.', 'VENESSA is tougher than me./Way tougher.'))
add_layout('LAYOUT_LUMARA_EAST_ROAD', 'LumaraEastRoad_Layout', 50, 26, P)
include(P)
set_party('TRAINER_BIKER_MALIK', [('Toxicroak', 51), ('Weezing', 51)])
set_party('TRAINER_BEAUTY_GRACE', [('Altaria', 51), ('Milotic', 52)])
set_party('TRAINER_CUE_BALL_KOJI', [('Hariyama', 52), ('Pangoro', 52)])
set_encounters('MAP_LUMARA_EAST_ROAD', 'sLumaraEastRoad', land_mons={'encounter_rate': 21, 'mons': mons(
    [('DRATINI', 48, 50), ('SWABLU', 48, 50), ('BAGON', 48, 50), ('AXEW', 48, 50), ('NOIBAT', 49, 51), ('DEINO', 49, 51),
     ('GOOMY', 49, 51), ('JANGMO_O', 49, 51), ('ALTARIA', 50, 52), ('DRAGONAIR', 50, 52), ('FRAXURE', 51, 53), ('SLIGGOO', 51, 53)])},
    water_mons={'encounter_rate': 4, 'mons': mons([('DRATINI', 45, 50), ('HORSEA', 45, 50), ('DRAGONAIR', 48, 53), ('SEADRA', 48, 53), ('KINGDRA', 52, 55)])})

# ================================================================ Drakeshire
P = 'Drakeshire'
m = header('MAP_DRAKESHIRE', P, 'LAYOUT_DRAKESHIRE', 'MUS_RG_FUCHSIA', 'MAP_TYPE_TOWN', True, mapsec=sec('DRAKE'))
m['connections'] = [{'map': 'MAP_LUMARA_EAST_ROAD', 'offset': 0, 'direction': 'left'}]
m['object_events'] = [obj('OBJ_EVENT_GFX_OLD_WOMAN', 27, 20, P + '_EventScript_Keeper', 'MOVEMENT_TYPE_FACE_RIGHT'),
                      obj('OBJ_EVENT_GFX_COOLTRAINER_F', 22, 10, P + '_EventScript_ClanMember', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=0),
                      obj('OBJ_EVENT_GFX_YOUNGSTER', 12, 20, P + '_EventScript_Kid', 'MOVEMENT_TYPE_FACE_UP')]
m['warp_events'] = [warp(10, 16, 'MAP_DRAKESHIRE_POKEMON_CENTER_1F', 0), warp(19, 16, 'MAP_DRAKESHIRE_MART', 0),
                    warp(30, 6, 'MAP_DRAKESHIRE_GYM', 0), warp(24, 18, 'MAP_DRAKESHIRE_HOUSE1', 0)]
m['coord_events'] = []
m['bg_events'] = [sign(32, 7, P + '_EventScript_GymSign'), sign(6, 9, P + '_EventScript_TownSign')]
save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
         + npc_block(P, 'TownSign', 'DRAKESHIRE/Home of the dragon clan.', 'MSGBOX_SIGN')
         + npc_block(P, 'GymSign', 'DRAKESHIRE POKéMON GYM/LEADER: VENESSA/Heir of the dragon clan!', 'MSGBOX_SIGN')
         + npc_block(P, 'Keeper', 'This lake is the dragons\'/sanctuary. Nobody may harm them.|HELIX poachers came last month./VENESSA chased them all off!')
         + npc_block(P, 'ClanMember', 'VENESSA will lead our clan one/day. She guards the sanctuary/with her life.')
         + npc_block(P, 'Kid', 'When I grow up I\'m gonna ride/a dragon over the whole sea!'))
add_layout('LAYOUT_DRAKESHIRE', 'Drakeshire_Layout', 44, 30, P)
include(P)
interiors(P, 'MAP_DRAKESHIRE', 'MAP_DRAKESHIRE', 'DRAKE', 'HEAL_LOCATION_FUCHSIA_CITY', (0, 1),
          [(3, 'LAYOUT_THREE_ISLAND_HOUSE1', 'OBJ_EVENT_GFX_OLD_MAN_1', 'The dragon clan has guarded/this lake for 500 years.|Money can\'t buy a dragon\'s/trust. HELIX will learn that.')])
add_layout('LAYOUT_DRAKESHIRE_GYM', 'Drakeshire_Gym_Layout', 17, 22, 'Drakeshire_Gym', primary='gTileset_BuildingFrlg',
           secondary='gTileset_CeladonGymEmber')
add_flag('FLAG_GOT_TM_FROM_VENESSA', 'FLAG_UNUSED_0x4C6')
include(gym_map('Drakeshire_Gym', 'MAP_DRAKESHIRE_GYM', 'LAYOUT_DRAKESHIRE_GYM', 17, 22, 'MAP_DRAKESHIRE', 2, sec('DRAKE'),
                dict(gfx='OBJ_EVENT_GFX_COOLTRAINER_F', x=8, y=3, tid='TRAINER_LEADER_VENESSA', badge_flag='FLAG_BADGE07_GET',
                     badge='DRAKE BADGE', name='VENESSA', tm='ITEM_TM_DRAGON_CLAW', tm_flag='FLAG_GOT_TM_FROM_VENESSA',
                     intro='VENESSA: I am VENESSA, heir of the/dragon clan.|Only those my dragons respect/may pass. Prove yourself!',
                     defeat='VENESSA: …My dragons bow to you.|Take the DRAKE BADGE, with/the clan\'s respect.',
                     post='VENESSA: If HELIX comes for our/dragons again, I\'ll be ready./I hope you will be too.',
                     tm_text='DRAGON CLAW slashes with/a dragon\'s full power.'),
                [('Phil', 'OBJ_EVENT_GFX_BLACK_BELT_FRLG', 2, 7, 'MOVEMENT_TYPE_FACE_RIGHT', 4, 'TRAINER_TAMER_PHIL',
                  'The clan\'s dragons answer only/to the worthy!', 'You\'re worthy, I guess.', 'ICE and FAIRY moves are a/dragon\'s worst fear.',
                  [('Shelgon', 55), ('Gabite', 55)]),
                 ('Edgar', 'OBJ_EVENT_GFX_COOLTRAINER_M', 13, 11, 'MOVEMENT_TYPE_FACE_LEFT', 4, 'TRAINER_TAMER_EDGAR',
                  'Feel the dragon\'s fire!', 'Burnt out…', 'VENESSA\'s ace can MEGA EVOLVE./Be ready.',
                  [('Flygon', 55), ('Hakamo-o', 56)])],
                (5, 18, 'Hey, champ in the making!|VENESSA\'s dragons hit hard and/fast. Bring ICE and FAIRY moves!',
                 'A real dragon tamer!')))

# ================================================================ Magmaw
P = 'Magmaw'
m = header('MAP_MAGMAW', P, 'LAYOUT_MAGMAW', 'MUS_RG_CINNABAR', 'MAP_TYPE_ROUTE', True, weather='WEATHER_VOLCANIC_ASH', mapsec=sec('MAGMAW'))
m['object_events'] = [obj('OBJ_EVENT_GFX_ROCKET_M', 20, 8, P + '_EventScript_Guard', 'MOVEMENT_TYPE_FACE_DOWN'),
                      obj('OBJ_EVENT_GFX_ITEM_BALL', 33, 26, P + '_EventScript_ItemFireStone', flag='FLAG_ITEM_MAGMAW_FIRE_STONE')]
m['warp_events'] = [warp(8, 19, 'MAP_PYRO_CAVE', 0), warp(20, 7, 'MAP_MAGMAW_HIDEOUT', 0)]
m['coord_events'] = []
m['bg_events'] = []
add_flag('FLAG_ITEM_MAGMAW_FIRE_STONE', 'FLAG_UNUSED_0x4C7')
save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
         + npc_block(P, 'Guard', 'This island belongs to HELIX./Turn back while you still can.')
         + P + '_EventScript_ItemFireStone::\n\tfinditem ITEM_FIRE_STONE\n\tend\n\n')
add_layout('LAYOUT_MAGMAW', 'Magmaw_Layout', 40, 40, P, primary='gTileset_GeneralCanyon')
include(P)
set_encounters('MAP_MAGMAW', 'sMagmaw', land_mons={'encounter_rate': 21, 'mons': mons(
    [('SLUGMA', 52, 54), ('NUMEL', 52, 54), ('TORKOAL', 52, 54), ('HOUNDOUR', 52, 54), ('MAGBY', 53, 55), ('SIZZLIPEDE', 53, 55),
     ('SALANDIT', 53, 55), ('ROLYCOLY', 53, 55), ('CAMERUPT', 54, 56), ('HEATMOR', 54, 56), ('LARVESTA', 55, 57), ('TURTONATOR', 55, 57)])})

P = 'PyroCave'
m = header('MAP_PYRO_CAVE', P, 'LAYOUT_PYRO_CAVE', 'MUS_RG_MT_MOON', 'MAP_TYPE_UNDERGROUND', mapsec=sec('PYRO'))
m['object_events'] = [trainer('OBJ_EVENT_GFX_HIKER', 14, 7, P + '_EventScript_Trent', 'MOVEMENT_TYPE_FACE_DOWN', 4),
                      obj('OBJ_EVENT_GFX_ITEM_BALL', 2, 4, P + '_EventScript_ItemCharcoal', flag='FLAG_ITEM_PYRO_CAVE_CHARCOAL'),
                      obj('OBJ_EVENT_GFX_ITEM_BALL', 24, 3, P + '_EventScript_ItemMagmarizer', flag='FLAG_ITEM_PYRO_CAVE_MAGMARIZER')]
m['warp_events'] = [warp(9, 14, 'MAP_MAGMAW', 0)]
m['coord_events'] = []
m['bg_events'] = []
add_flag('FLAG_ITEM_PYRO_CAVE_CHARCOAL', 'FLAG_UNUSED_0x4C8')
add_flag('FLAG_ITEM_PYRO_CAVE_MAGMARIZER', 'FLAG_UNUSED_0x4C9')
save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
         + P + '_EventScript_ItemCharcoal::\n\tfinditem ITEM_CHARCOAL\n\tend\n\n'
         + P + '_EventScript_ItemMagmarizer::\n\tfinditem ITEM_MAGMARIZER\n\tend\n\n'
         + trainer_block(P, 'Trent', 'TRAINER_HIKER_TRENT', 'It\'s hot enough to cook an egg/in here! Let\'s battle!', 'I\'m melting…', 'The rock glows deeper in./Don\'t touch it!'))
add_layout('LAYOUT_PYRO_CAVE', 'PyroCave_Layout', 28, 16, P, secondary='gTileset_RockTunnelLava')
include(P, 'gMapGroup_IndoorTidemark')
set_party('TRAINER_HIKER_TRENT', [('Coalossal', 55), ('Camerupt', 56)])
set_encounters('MAP_PYRO_CAVE', 'sPyroCave', land_mons={'encounter_rate': 7, 'mons': mons(
    [('SLUGMA', 53, 55), ('MAGCARGO', 53, 55), ('GRAVELER', 53, 55), ('TORKOAL', 53, 55), ('MAGMAR', 54, 56), ('CARKOL', 54, 56),
     ('GOLBAT', 54, 56), ('DURANT', 54, 56), ('HEATMOR', 55, 57), ('SALAZZLE', 55, 57), ('MAGMORTAR', 56, 58), ('CENTISKORCH', 56, 58)])})

P = 'Magmaw_Hideout'
m = header('MAP_MAGMAW_HIDEOUT', P, 'LAYOUT_MAGMAW_HIDEOUT', 'MUS_RG_ROCKET_HIDEOUT', 'MAP_TYPE_UNDERGROUND', mapsec=sec('MAGMAW'))
m['object_events'] = [trainer('OBJ_EVENT_GFX_ROCKET_M', 6, 9, P + '_EventScript_Grunt1', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
                      trainer('OBJ_EVENT_GFX_ROCKET_F', 27, 9, P + '_EventScript_Grunt2', 'MOVEMENT_TYPE_FACE_LEFT', 4),
                      trainer('OBJ_EVENT_GFX_SCIENTIST', 17, 5, P + '_EventScript_Grunt3', 'MOVEMENT_TYPE_FACE_DOWN', 4)]
m['warp_events'] = [warp(16, 17, 'MAP_MAGMAW', 1)]
m['coord_events'] = []
m['bg_events'] = []
save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
         + trainer_block(P, 'Grunt1', 'TRAINER_TEAM_ROCKET_GRUNT_10', 'How did you get here?!', 'Sound the alarm!', 'The BOSS is not here./You\'re too late, kid.')
         + trainer_block(P, 'Grunt2', 'TRAINER_TEAM_ROCKET_GRUNT_11', 'This is HELIX\'s real home!/You don\'t belong!', 'Impossible…', 'The cells are down below./Nobody gets out of them.')
         + trainer_block(P, 'Grunt3', 'TRAINER_TEAM_ROCKET_GRUNT_12', 'The lab is off limits!', 'My samples!', 'The lab goes deeper than you/could ever imagine.'))
add_layout('LAYOUT_MAGMAW_HIDEOUT', 'Magmaw_Hideout_Layout', 34, 19, P, secondary='gTileset_RockTunnelLava')
include(P, 'gMapGroup_IndoorTidemark')
set_party('TRAINER_TEAM_ROCKET_GRUNT_10', [('Houndoom', 56), ('Muk', 56)], cls='Helix Grunt')
set_party('TRAINER_TEAM_ROCKET_GRUNT_11', [('Weezing', 56), ('Crobat', 57)], cls='Helix Grunt')
set_party('TRAINER_TEAM_ROCKET_GRUNT_12', [('Magnezone', 57), ('Porygon-Z', 57)], cls='Helix Grunt')

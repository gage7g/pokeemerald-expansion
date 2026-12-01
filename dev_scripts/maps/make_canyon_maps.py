#!/usr/bin/env python3
"""Shining Helix: Gloamreach's badlands: Gloamreach Tunnel (from Duskmurk Marsh), Hollowed Canyon,
and the Helix Dig Site (Gene's satellite base). Safe to re-run. Run from the repo root after the builders."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_tidemark_maps import obj, warp, sign, header  # noqa: E402
from make_tidemark_point_maps import save_map, add_layout, add_to_group, add_script_include, add_flag, mons, set_encounters  # noqa: E402


def rename_mapsec(sec, name):
    p = 'src/data/region_map/region_map_sections.json'
    j = json.load(open(p))
    for s in j['map_sections']:
        if s['id'] == sec:
            s['name'] = name
    json.dump(j, open(p, 'w'), indent=2)
    open(p, 'a').write('\n')


def trainer(gfx, x, y, script, move, sight=3, **kw):
    return dict(obj(gfx, x, y, script, move, **kw), trainer_type='TRAINER_TYPE_NORMAL', trainer_sight_or_berry_tree_id=str(sight))


def set_party(tid, mons_, cls=None):
    p = 'src/data/trainers_frlg.party'
    t = open(p).read()
    a = t.index('=== %s ===' % tid)
    b = t.index('\n=== ', a + 5)
    head = t[a:b].split('\n\n')[0]
    if cls:
        head = '\n'.join(('Class: ' + cls) if l.startswith('Class:') else l for l in head.split('\n'))
    t = t[:a] + head + '\n\n' + '\n\n'.join('%s\nLevel: %d' % m for m in mons_) + '\n' + t[b:]
    open(p, 'w').write(t)


rename_mapsec('MAPSEC_ROUTE_4', 'HOLLOWED CANYON')
rename_mapsec('MAPSEC_MT_MOON', 'GLOAMREACH TUNNEL')

# ---------------------------------------------------------------- Duskmurk Marsh gets the tunnel mouth
mj = json.load(open('data/maps/DuskmurkMarsh/map.json'))
mj['warp_events'] = [warp(26, 3, 'MAP_GLOAMREACH_TUNNEL', 0, 3)]
json.dump(mj, open('data/maps/DuskmurkMarsh/map.json', 'w'), indent=2)
open('data/maps/DuskmurkMarsh/map.json', 'a').write('\n')

# ---------------------------------------------------------------- Gloamreach Tunnel
m = header('MAP_GLOAMREACH_TUNNEL', 'GloamreachTunnel', 'LAYOUT_GLOAMREACH_TUNNEL', 'MUS_RG_MT_MOON', 'MAP_TYPE_UNDERGROUND')
m['region_map_section'] = 'MAPSEC_MT_MOON'
m['object_events'] = [
    obj('OBJ_EVENT_GFX_HIKER', 13, 4, 'GloamreachTunnel_EventScript_Hiker', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 4, 13, 'GloamreachTunnel_EventScript_ItemEscapeRope', flag='FLAG_ITEM_GLOAMREACH_TUNNEL_ESCAPE_ROPE'),
]
m['warp_events'] = [warp(5, 14, 'MAP_DUSKMURK_MARSH', 0, 3), warp(22, 14, 'MAP_HOLLOWED_CANYON', 0, 3)]
m['coord_events'] = []
m['bg_events'] = []
save_map('GloamreachTunnel', m, '''GloamreachTunnel_MapScripts::
	.byte 0

GloamreachTunnel_EventScript_Hiker::
	msgbox GloamreachTunnel_Text_Hiker, MSGBOX_NPC
	end

GloamreachTunnel_EventScript_ItemEscapeRope::
	finditem ITEM_ESCAPE_ROPE
	end

GloamreachTunnel_Text_Hiker:
	.string "This tunnel cuts under the ridge.\\n"
	.string "Past it, the whole land turns red.\\p"
	.string "Men in white coats have been\\n"
	.string "digging out there. Day and night!$"
''')
add_layout('LAYOUT_GLOAMREACH_TUNNEL', 'GloamreachTunnel_Layout', 27, 16, 'GloamreachTunnel', secondary='gTileset_RockTunnel')
add_to_group('GloamreachTunnel')
add_script_include('GloamreachTunnel', 'DuskmurkMarsh')
add_flag('FLAG_ITEM_GLOAMREACH_TUNNEL_ESCAPE_ROPE', 'FLAG_UNUSED_0x4AE')
set_encounters('MAP_GLOAMREACH_TUNNEL', 'sGloamreachTunnel', land_mons={'encounter_rate': 7, 'mons': mons(
    [('ZUBAT', 16, 18), ('GEODUDE', 16, 18), ('ROGGENROLA', 16, 18), ('WOOBAT', 16, 18), ('NOSEPASS', 17, 19), ('DIGLETT', 17, 19),
     ('ZUBAT', 17, 19), ('GEODUDE', 17, 19), ('DRILBUR', 18, 20), ('CARBINK', 18, 20), ('ROLYCOLY', 18, 20), ('ROLYCOLY', 18, 20)])})

# ---------------------------------------------------------------- Hollowed Canyon
m = header('MAP_HOLLOWED_CANYON', 'HollowedCanyon', 'LAYOUT_HOLLOWED_CANYON', 'MUS_RG_ROUTE11', 'MAP_TYPE_ROUTE', True, weather='WEATHER_SUNNY')
m['region_map_section'] = 'MAPSEC_ROUTE_4'
hiker = 'OBJ_EVENT_GFX_HIKER'
m['object_events'] = [
    trainer(hiker, 20, 37, 'HollowedCanyon_EventScript_Hiker', 'MOVEMENT_TYPE_FACE_LEFT', 4),
    trainer('OBJ_EVENT_GFX_PICNICKER_FRLG', 36, 25, 'HollowedCanyon_EventScript_Picnicker', 'MOVEMENT_TYPE_FACE_DOWN', 3),
    trainer('OBJ_EVENT_GFX_CAMPER', 14, 24, 'HollowedCanyon_EventScript_Camper', 'MOVEMENT_TYPE_FACE_RIGHT', 3),
    obj('OBJ_EVENT_GFX_ROCKET_M', 23, 7, 'HollowedCanyon_EventScript_Guard', 'MOVEMENT_TYPE_FACE_DOWN', flag='FLAG_HIDE_HOLLOWED_CANYON_GUARD'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 4, 24, 'HollowedCanyon_EventScript_ItemSuperPotion', flag='FLAG_ITEM_HOLLOWED_CANYON_SUPER_POTION'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 40, 23, 'HollowedCanyon_EventScript_ItemHyperPotion', flag='FLAG_ITEM_HOLLOWED_CANYON_HYPER_POTION'),
]
m['warp_events'] = [warp(5, 34, 'MAP_GLOAMREACH_TUNNEL', 1, 3), warp(22, 6, 'MAP_HOLLOWED_CANYON_DIG_SITE', 0, 3)]
m['coord_events'] = []
m['bg_events'] = [sign(7, 35, 'HollowedCanyon_EventScript_Sign')]
save_map('HollowedCanyon', m, '''HollowedCanyon_MapScripts::
	.byte 0

HollowedCanyon_EventScript_Sign::
	msgbox HollowedCanyon_Text_Sign, MSGBOX_SIGN
	end

HollowedCanyon_EventScript_Hiker::
	trainerbattle_single TRAINER_HIKER_MARCOS, HollowedCanyon_Text_HikerIntro, HollowedCanyon_Text_HikerDefeat
	msgbox HollowedCanyon_Text_HikerPost, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_EventScript_Picnicker::
	trainerbattle_single TRAINER_PICNICKER_ALMA, HollowedCanyon_Text_PicnickerIntro, HollowedCanyon_Text_PicnickerDefeat
	msgbox HollowedCanyon_Text_PicnickerPost, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_EventScript_Camper::
	trainerbattle_single TRAINER_CAMPER_FLINT, HollowedCanyon_Text_CamperIntro, HollowedCanyon_Text_CamperDefeat
	msgbox HollowedCanyon_Text_CamperPost, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_EventScript_Guard::
	lock
	faceplayer
	goto_if_set FLAG_BADGE02_GET, HollowedCanyon_EventScript_GuardMoves
	msgbox HollowedCanyon_Text_GuardNoBadge
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

HollowedCanyon_EventScript_GuardMoves::
	msgbox HollowedCanyon_Text_GuardMoves
	closemessage
	applymovement VAR_LAST_TALKED, HollowedCanyon_Movement_GuardAside
	waitmovement 0
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_HOLLOWED_CANYON_GUARD
	release
	end

HollowedCanyon_Movement_GuardAside:
	walk_right
	walk_right
	walk_up
	step_end

HollowedCanyon_EventScript_ItemSuperPotion::
	finditem ITEM_SUPER_POTION
	end

HollowedCanyon_EventScript_ItemHyperPotion::
	finditem ITEM_HYPER_POTION
	end

HollowedCanyon_Text_Sign:
	.string "HOLLOWED CANYON\\n"
	.string "Watch your step on the ledges.$"

HollowedCanyon_Text_HikerIntro:
	.string "These red rocks are older than\\n"
	.string "anyone! Let's rock and roll!$"

HollowedCanyon_Text_HikerDefeat:
	.string "Crumbled like sandstone…$"

HollowedCanyon_Text_HikerPost:
	.string "Those white-coat folks dug into the\\n"
	.string "big mesa up north. What for?$"

HollowedCanyon_Text_PicnickerIntro:
	.string "A picnic in the canyon! Want to\\n"
	.string "battle before lunch?$"

HollowedCanyon_Text_PicnickerDefeat:
	.string "I lost my appetite…$"

HollowedCanyon_Text_PicnickerPost:
	.string "Jump down the ledges and you're\\n"
	.string "back on the canyon floor fast.$"

HollowedCanyon_Text_CamperIntro:
	.string "I'm camping out here all week!\\n"
	.string "My POKéMON are tough as stone!$"

HollowedCanyon_Text_CamperDefeat:
	.string "Not tough enough, I guess.$"

HollowedCanyon_Text_CamperPost:
	.string "At night you can hear drilling\\n"
	.string "from inside the rocks…$"

HollowedCanyon_Text_GuardNoBadge:
	.string "HELIX CORPORATION dig site.\\n"
	.string "No visitors. Scram, kid!$"

HollowedCanyon_Text_GuardMoves:
	.string "Huh? That's MARLEY's badge…\\p"
	.string "…Fine. ADMIN GENE will deal with\\n"
	.string "you herself. Go on in, if you dare.$"
''')
add_layout('LAYOUT_HOLLOWED_CANYON', 'HollowedCanyon_Layout', 44, 42, 'HollowedCanyon', primary='gTileset_GeneralCanyon', secondary='gTileset_SeviiIslands123')
add_to_group('HollowedCanyon')
add_script_include('HollowedCanyon', 'GloamreachTunnel')
add_flag('FLAG_ITEM_HOLLOWED_CANYON_SUPER_POTION', 'FLAG_UNUSED_0x4AF')
add_flag('FLAG_ITEM_HOLLOWED_CANYON_HYPER_POTION', 'FLAG_UNUSED_0x4B0')
add_flag('FLAG_HIDE_HOLLOWED_CANYON_GUARD', 'FLAG_UNUSED_0x4B1')
set_encounters('MAP_HOLLOWED_CANYON', 'sHollowedCanyon', land_mons={'encounter_rate': 21, 'mons': mons(
    [('SANDSHREW', 18, 20), ('TRAPINCH', 18, 20), ('HIPPOPOTAS', 18, 20), ('SILICOBRA', 18, 20), ('RHYHORN', 19, 21), ('SANDILE', 19, 21),
     ('NUMEL', 19, 21), ('CUBONE', 19, 21), ('SKARMORY', 20, 22), ('GLIGAR', 20, 22), ('LARVITAR', 20, 22), ('ROCKRUFF', 20, 22)])})
set_party('TRAINER_HIKER_MARCOS', [('Roggenrola', 21), ('Rhyhorn', 22)])
set_party('TRAINER_PICNICKER_ALMA', [('Sandshrew', 21), ('Cubone', 21)])
set_party('TRAINER_CAMPER_FLINT', [('Numel', 21), ('Trapinch', 22)])

# ---------------------------------------------------------------- Helix Dig Site (Gene)
m = header('MAP_HOLLOWED_CANYON_DIG_SITE', 'HollowedCanyon_DigSite', 'LAYOUT_HOLLOWED_CANYON_DIG_SITE', 'MUS_RG_ROCKET_HIDEOUT', 'MAP_TYPE_UNDERGROUND')
m['region_map_section'] = 'MAPSEC_ROUTE_4'
m['object_events'] = [
    trainer('OBJ_EVENT_GFX_ROCKET_M', 9, 16, 'HollowedCanyon_DigSite_EventScript_Grunt1', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
    trainer('OBJ_EVENT_GFX_ROCKET_F', 20, 16, 'HollowedCanyon_DigSite_EventScript_Grunt2', 'MOVEMENT_TYPE_FACE_LEFT', 4),
    trainer('OBJ_EVENT_GFX_ROCKET_M', 15, 8, 'HollowedCanyon_DigSite_EventScript_Grunt3', 'MOVEMENT_TYPE_FACE_DOWN', 3),
    obj('OBJ_EVENT_GFX_HELIX_GENE', 15, 3, 'HollowedCanyon_DigSite_EventScript_Gene', flag='FLAG_HIDE_DIG_SITE_GENE'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 3, 9, 'HollowedCanyon_DigSite_EventScript_ItemRevive', flag='FLAG_ITEM_DIG_SITE_REVIVE'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 26, 9, 'HollowedCanyon_DigSite_EventScript_ItemNugget', flag='FLAG_ITEM_DIG_SITE_NUGGET'),
]
m['warp_events'] = [warp(14, 20, 'MAP_HOLLOWED_CANYON', 1, 3)]
m['coord_events'] = []
m['bg_events'] = []
save_map('HollowedCanyon_DigSite', m, '''HollowedCanyon_DigSite_MapScripts::
	.byte 0

HollowedCanyon_DigSite_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT, HollowedCanyon_DigSite_Text_Grunt1Intro, HollowedCanyon_DigSite_Text_GruntDefeat
	msgbox HollowedCanyon_DigSite_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_2, HollowedCanyon_DigSite_Text_Grunt2Intro, HollowedCanyon_DigSite_Text_GruntDefeat
	msgbox HollowedCanyon_DigSite_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_3, HollowedCanyon_DigSite_Text_Grunt3Intro, HollowedCanyon_DigSite_Text_GruntDefeat
	msgbox HollowedCanyon_DigSite_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_EventScript_Gene::
	lock
	faceplayer
	msgbox HollowedCanyon_DigSite_Text_GeneIntro
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_GENE_1, HollowedCanyon_DigSite_Text_GeneDefeat
	msgbox HollowedCanyon_DigSite_Text_GeneAfter
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_DIG_SITE_GENE
	fadescreen FADE_FROM_BLACK
	release
	end

HollowedCanyon_DigSite_EventScript_ItemRevive::
	finditem ITEM_REVIVE
	end

HollowedCanyon_DigSite_EventScript_ItemNugget::
	finditem ITEM_NUGGET
	end

HollowedCanyon_DigSite_Text_GruntDefeat:
	.string "Ugh! The boss won't like this.$"

HollowedCanyon_DigSite_Text_Grunt1Intro:
	.string "A kid in the dig site?\\n"
	.string "HELIX doesn't do visitors!$"

HollowedCanyon_DigSite_Text_Grunt1Post:
	.string "We're digging up old fossils.\\n"
	.string "Their DNA is worth a fortune!$"

HollowedCanyon_DigSite_Text_Grunt2Intro:
	.string "You can't be down here!\\n"
	.string "This is company property!$"

HollowedCanyon_DigSite_Text_Grunt2Post:
	.string "ADMIN GENE is in the back.\\n"
	.string "She'll put you in your place.$"

HollowedCanyon_DigSite_Text_Grunt3Intro:
	.string "Last line before ADMIN GENE!\\n"
	.string "You're not getting past me!$"

HollowedCanyon_DigSite_Text_Grunt3Post:
	.string "Go on, then. It's your funeral.$"

HollowedCanyon_DigSite_Text_GeneIntro:
	.string "GENE: So you're the kid who keeps\\n"
	.string "poking around our business.\\p"
	.string "Every fossil in this canyon holds\\n"
	.string "old DNA. Our shinies need it.\\p"
	.string "I can't let you mess that up!$"

HollowedCanyon_DigSite_Text_GeneDefeat:
	.string "GENE: Tch… Not bad at all.$"

HollowedCanyon_DigSite_Text_GeneAfter:
	.string "GENE: Fine. We already took what\\n"
	.string "we came for.\\p"
	.string "HELIX has bases on every island.\\n"
	.string "You can't stop all of them!$"
''')
add_layout('LAYOUT_HOLLOWED_CANYON_DIG_SITE', 'HollowedCanyon_DigSite_Layout', 30, 22, 'HollowedCanyon_DigSite', secondary='gTileset_RockTunnel')
add_to_group('HollowedCanyon_DigSite', 'gMapGroup_IndoorTidemark')
add_script_include('HollowedCanyon_DigSite', 'HollowedCanyon')
add_flag('FLAG_HIDE_DIG_SITE_GENE', 'FLAG_UNUSED_0x4B2')
add_flag('FLAG_ITEM_DIG_SITE_REVIVE', 'FLAG_UNUSED_0x4B3')
add_flag('FLAG_ITEM_DIG_SITE_NUGGET', 'FLAG_UNUSED_0x4B4')
set_party('TRAINER_TEAM_ROCKET_GRUNT', [('Zubat', 23), ('Drilbur', 24)], cls='Helix Grunt')
set_party('TRAINER_TEAM_ROCKET_GRUNT_2', [('Koffing', 23), ('Sandile', 24)], cls='Helix Grunt')
set_party('TRAINER_TEAM_ROCKET_GRUNT_3', [('Grimer', 24), ('Golbat', 24), ('Onix', 25)], cls='Helix Grunt')

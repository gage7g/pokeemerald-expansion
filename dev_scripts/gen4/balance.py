#!/usr/bin/env python3
"""Shining Helix difficulty: wild POKéMON, trainer teams, gym leaders and shops, from start to gym 8.
CHANGE THE NUMBERS IN THE TABLES BELOW, then run from the repo root (safe to run again) and build:
    python3 dev_scripts/gen4/balance.py            write everything
    python3 dev_scripts/gen4/balance.py --check    only check the tables (names, moves, order of the levels)
It runs LAST in the rebuild order: the map scripts write their own, older teams and wild lists first.

The plan (hard but fair, no grinding): the level cap is 1 below the next leader's ace (src/caps.c), and a player who fights the
trainers on the way arrives 1-3 levels below that ace. Do not change the levels of the eight leaders without changing caps.c.
Not touched here: Codon, the raid teams of Gene, Locus and Vector, Octavian, the prison guards, the league and both Victory Roads."""
import json, os, re, sys
sys.path[:0] = ['dev_scripts/maps', 'dev_scripts/gen4']
import shmap, balance_moves

# ====================================================================== 1. PLACES
# place: (tier, wild levels, wild species, {trainer: team})
#   wild species: 12 slots, how often you meet them: 20% 20% 10% 10% 10% 10% 5% 5% 4% 4% 1% 1%.   '' = keep the list of the map script
#   a team is 'Name level, Name level'. Moves are chosen by balance_moves.py from what the POKéMON can know at that level.
# tier: how clever trainers are and how good their POKéMON are born, see TIERS
PLACES = {
    # ---- Tidemark Isle: cap 21, Brooks 20-22 (Water). Shinx, Mareep, Pichu, Joltik, Helioptile, Fomantis, Bounsweet, Smoliv... help
    'TidemarkRoute1':       (0, (3, 5), 'WINGULL PIKIPEK SKWOVET LECHONK BUNNELBY SHINX WOOPER PICHU CRABRAWLER MAREEP CORPHISH PYUKUMUKU',
                             {'YOUNGSTER_BEN': 'Pikipek 4, Skwovet 4', 'SWIMMER_MALE_REECE': 'Shellder 11, Staryu 12'}),
    'TidemarkWoods':        (0, (7, 10), 'GRUBBIN SEWADDLE CUTIEFLY FOMANTIS BLIPBUG HOOTHOOT BOUNSWEET NICKIT MORELULL SMOLIV SPINARAK HERACROSS',
                             {'BUG_CATCHER_RICK': 'Weedle 8, Sewaddle 9', 'BUG_CATCHER_DOUG': 'Grubbin 9, Kakuna 10, Cutiefly 11', 'BUG_CATCHER_JAMES': 'Spinarak 12, Dottler 12'}),
    'TidemarkPoint':        (0, (11, 14), 'WINGULL CRABRAWLER WATTREL PSYDUCK SHELLOS HELIOPTILE BUIZEL PICHU WOOPER CORPHISH MAREANIE SANDYGAST',
                             {'YOUNGSTER_CALVIN': 'Crabrawler 14, Wattrel 15'}),
    'TidemarkWoods_Cave':   (0, (13, 16), 'WOOBAT GEODUDE ROGGENROLA DIGLETT JOLTIK ROLYCOLY DWEBBLE NACLI NOIBAT NOSEPASS CARBINK TIMBURR', {}),
    'TidemarkWoods_CaveSecret': (0, (14, 17), 'WOOBAT DWEBBLE JOLTIK BINACLE ROLYCOLY NACLI NOSEPASS SHUCKLE NOIBAT GLIMMET CARBINK MAWILE', {}),
    'TidemarkTown':         (0, None, '', {'SWIMMER_MALE_RICHARD': 'Wingull 15, Shellos 16', 'SWIMMER_FEMALE_NORA': 'Finneon 15, Luvdisc 15, Corphish 16'}),
    'TidemarkTown_Gym':     (0, None, '', {'SWIMMER_MALE_LUIS': 'Wingull 17, Tentacool 18, Buizel 18', 'PICNICKER_DIANA': 'Marill 18, Lombre 18, Shellder 19'}),
    # ---- Gloamreach: cap 27, Marley 26-28 (Grass, Poison, Ghost); the canyon and Gene come after her (cap 33)
    'DuskmurkMarsh':        (1, (20, 23), 'ODDISH CROAGUNK LOMBRE SHROOMISH WOOPER_PALDEA TYMPOLE GASTLY SKORUPI BUDEW YANMA CARNIVINE GOOMY',
                             {'BUG_CATCHER_SAMMY': 'Paras 21, Yanma 22', 'BUG_CATCHER_ANTHONY': 'Dewpider 21, Venonat 22', 'BUG_CATCHER_COLTON': 'Surskit 21, Ariados 22',
                              'BUG_CATCHER_GREG': 'Volbeat 22, Illumise 22', 'POKEMANIAC_MARK': 'Goomy 24, Croagunk 25'}),
    'GloamreachTunnel':     (1, (22, 24), 'ZUBAT DRILBUR WOOBAT MAKUHITA CARKOL CUFANT ELGYEM DIGLETT ONIX SABLEYE CARBINK MAWILE',
                             {'HIKER_LENNY': 'Geodude 23, Roggenrola 23', 'HIKER_LUCAS': 'Rhyhorn 23, Machop 24', 'HIKER_OLIVER': 'Palpitoad 25, Cufant 23, Nosepass 24'}),
    'GloamreachTunnel_B1F': (1, (23, 25), 'PARAS MORELULL FOONGUS SHROOMISH ZUBAT TOEDSCOOL SWOOBAT INKAY SHIINOTIC HATENNA GOOMY CARBINK',
                             {'HIKER_JEREMY': 'Parasect 24, Shiinotic 24, Breloom 25'}),
    'DuskmurkTown_Gym':     (1, None, '', {'PICNICKER_TINA': 'Gloom 24, Arbok 24', 'LASS_KAY': 'Shuppet 25, Haunter 25', 'BEAUTY_BRIDGET': 'Skiploom 25, Roselia 26'}),
    'HollowedCanyon':       (1, (25, 28), 'SANDILE NUMEL ROCKRUFF FLETCHINDER RHYHORN TRAPINCH CUBONE GLIGAR SKARMORY SILICOBRA VULLABY LARVITAR',
                             {'HIKER_MARCOS': 'Boldore 26, Rhyhorn 27', 'PICNICKER_ALMA': 'Sandslash 26, Cubone 27', 'CAMPER_FLINT': 'Numel 26, Trapinch 26, Fletchinder 27',
                              'CAMPER_LIAM': 'Sandile 27, Houndoom 28', 'POKEMANIAC_HERMAN': 'Cranidos 28, Shieldon 28'}),
    'HollowedCanyon_DigSite': (1, None, '', {'TEAM_ROCKET_GRUNT': 'Golbat 28, Drilbur 28', 'TEAM_ROCKET_GRUNT_2': 'Koffing 28, Krokorok 29', 'TEAM_ROCKET_GRUNT_3': 'Grimer 28, Golbat 28, Onix 29',
                              'TEAM_ROCKET_GRUNT_13': 'Raticate 28, Rhyhorn 28', 'TEAM_ROCKET_GRUNT_14': 'Mightyena 28, Koffing 28', 'TEAM_ROCKET_GRUNT_15': 'Marowak 28, Grimer 29'}),
    'HollowedCanyon_DigSite_B1F': (1, (27, 30), 'KOFFING RHYHORN GRIMER SANDSLASH CUBONE ONIX MAGNEMITE KLINK GOLBAT DRILBUR TYRUNT AMAURA',
                             {'TEAM_ROCKET_GRUNT_16': 'Drilbur 29, Koffing 29', 'TEAM_ROCKET_GRUNT_17': 'Golbat 29, Krokorok 30', 'TEAM_ROCKET_GRUNT_18': 'Magneton 30, Porygon 29'}),
    # ---- Friskhold: cap 33, Gideon 32-34 (Ice); the cavern and Locus come after him (cap 37)
    'FrostbiteRoute':       (2, (29, 31), 'SNOVER SWINUB SNORUNT CUBCHOO SNOM SANDSHREW_ALOLA SNEASEL DELIBIRD VULPIX_ALOLA EISCUE CETODDLE ABSOL',
                             {'HIKER_NOB': 'Swinub 30, Snorunt 30, Cryogonal 31', 'BEAUTY_LOLA': 'Snom 30, Jynx 31', 'SUPER_NERD_JOVAN': 'Vanillite 30, Bergmite 31',
                              'HIKER_DUDLEY': 'Cubchoo 30, Swinub 30, Spheal 31', 'LASS_DAWN': 'Snover 30, Vulpix-Alola 30, Delibird 31', 'COOLTRAINER_WARREN': 'Sneasel 31, Froslass 31, Piloswine 33'}),
    'SnowmeltGrotto':       (2, (30, 32), 'SWINUB SPHEAL SNORUNT BERGMITE SMOOCHUM SNEASEL CRYOGONAL VULPIX_ALOLA SEALEO FROSMOTH JYNX LAPRAS',
                             {'COOLTRAINER_ALEXA': 'Glaceon 32, Ninetales-Alola 32, Weavile 33'}),
    'GlaciaCity_Gym':       (2, None, '', {'BEAUTY_TAMIA': 'Snover 31, Snorunt 32', 'HIKER_FRANKLIN': 'Bergmite 32, Sandslash-Alola 32', 'BEAUTY_LORI': 'Vanillite 32, Sealeo 32'}),
    'FrostbiteCavern':      (2, (32, 34), 'GOLBAT BERGMITE SNORUNT SWINUB SNEASEL VANILLITE CRYOGONAL SEALEO JYNX DARUMAKA_GALAR FROSLASS GLALIE',
                             {'TEAM_ROCKET_GRUNT_4': 'Sneasel 34, Koffing 34', 'TEAM_ROCKET_GRUNT_5': 'Golbat 34, Froslass 34', 'TEAM_ROCKET_GRUNT_6': 'Grimer 34, Cryogonal 35',
                              'COOLTRAINER_GILBERT': 'Sealeo 34, Weavile 35, Piloswine 36'}),
    'FrostbiteCavern_B1F':  (2, (33, 35), 'PILOSWINE GOLBAT BERGMITE CUBCHOO CRYOGONAL SNEASEL MR_MIME_GALAR JYNX GLALIE FROSLASS BEARTIC FRIGIBAX',
                             {'SCIENTIST_IVAN': 'Vanillish 35, Magneton 35, Porygon2 36', 'TEAM_ROCKET_GRUNT_26': 'Weavile 35, Weezing 36', 'TEAM_ROCKET_GRUNT_27': 'Crobat 35, Mamoswine 36'}),
    'FrostbiteCavern_B2F':  (2, (33, 35), 'CRYOGONAL PILOSWINE GLALIE SNEASEL BERGMITE JYNX DARUMAKA_GALAR VANILLISH FROSLASS BEARTIC LAPRAS FRIGIBAX', {}),
    # ---- Dune Scar: cap 37, Apollo 36-38 (Fire, Ground, Rock); the ruins and Vector come after him (cap 46)
    'DuneScarDesert':       (2, (33, 35), 'CACNEA SANDSLASH KROKOROK TRAPINCH BALTOY HIPPOPOTAS BRAMBLIN MARACTUS SIGILYPH DARUMAKA VIBRAVA GIBLE',
                             {'HIKER_ALAN': 'Hippowdon 35, Onix 35, Krokorok 35', 'BEAUTY_SHEILA': 'Cacturne 35, Maractus 36', 'PSYCHIC_TYRON': 'Claydol 36, Sigilyph 35',
                              'RUIN_MANIAC_STANLY': 'Baltoy 35, Nosepass 35, Cofagrigus 36', 'BIRD_KEEPER_SEBASTIAN': 'Vibrava 35, Swellow 36', 'SUPER_NERD_AIDAN': 'Magneton 35, Sandslash 36'}),
    'WhisperingHollow':     (2, (34, 36), 'LOUDRED SANDSLASH BOLDORE YAMASK GOLETT DRILBUR DUSKULL GREAVARD SIGILYPH EXCADRILL ORTHWORM GIBLE',
                             {'RUIN_MANIAC_FOSTER': 'Golett 35, Onix 35, Bronzong 36', 'RUIN_MANIAC_LAWSON': 'Sigilyph 36, Golett 36, Claydol 37'}),
    'DuneScar_Gym':         (2, None, '', {'HIKER_WAYNE': 'Rhyhorn 36, Camerupt 36', 'ENGINEER_BAILY': 'Magneton 36, Torkoal 36', 'BURGLAR_QUINN': 'Arcanine 36, Sandslash 36'}),
    'AegisRuins':           (3, (37, 39), 'YAMASK BRONZOR CLAYDOL SIGILYPH GOLBAT GOLETT NOSEPASS KLANG BRONZONG COFAGRIGUS RUNERIGUS GOLURK',
                             {'TEAM_ROCKET_GRUNT_7': 'Weezing 38, Krookodile 40', 'TEAM_ROCKET_GRUNT_8': 'Crobat 39, Drapion 40', 'TEAM_ROCKET_GRUNT_9': 'Magneton 39, Claydol 39',
                              'TEAM_ROCKET_GRUNT_19': 'Skuntank 38, Weezing 39', 'RUIN_MANIAC_LARRY': 'Sandslash 38, Cofagrigus 39, Excadrill 39'}),
    'AegisRuins_B1F':       (3, (38, 40), 'BRONZONG CLAYDOL GOLETT SIGILYPH HONEDGE KLANG COFAGRIGUS DUSCLOPS DOUBLADE RUNERIGUS GOLURK SPIRITOMB',
                             {'TEAM_ROCKET_GRUNT_20': 'Krookodile 40, Muk 40', 'TEAM_ROCKET_GRUNT_21': 'Crobat 39, Houndoom 40', 'TEAM_ROCKET_GRUNT_22': 'Magneton 40, Porygon2 40'}),
    'AegisRuins_Shrine':    (3, (39, 41), 'BRONZONG SIGILYPH CLAYDOL HONEDGE COFAGRIGUS DUSCLOPS LUNATONE SOLROCK RUNERIGUS GOLURK DOUBLADE SPIRITOMB',
                             {'TEAM_ROCKET_GRUNT_23': 'Klang 40, Scrafty 40'}),
    # ---- Lumara: cap 46, Royce 45-47 (Electric)
    'LumaraCity':           (3, None, '', {'JUGGLER_KIRK': 'Electrode 43, Mr. Mime 43, Alakazam 44', 'GENTLEMAN_WALTER': 'Persian 44, Arcanine 45'}),
    'LumaraCity_Gym':       (3, None, '', {'JUGGLER_DALTON': 'Magneton 44, Pawmot 44, Electrode 45', 'ENGINEER_BRAXTON': 'Electabuzz 44, Magnezone 45'}),
    # ---- the Helix tower: cap 53. Same levels as tower.py, with real moves
    'HelixTower':           (3, None, '', {'TEAM_ROCKET_GRUNT_36': 'Golbat 46, Drapion 47', 'ROCKER_RANDALL': 'Electrode 46, Toxtricity 47', 'TEAM_ROCKET_GRUNT_37': 'Houndoom 46, Swalot 46, Golbat 47',
                              'TEAM_ROCKET_GRUNT_42': 'Skuntank 47, Cacturne 47', 'SUPER_NERD_GLENN': 'Magneton 46, Porygon2 47, Electrode 46', 'SUPER_NERD_ZAC': 'Klang 47, Bronzong 48, Magnezone 48',
                              'SUPER_NERD_ERIK': 'Starmie 47, Raichu 47', 'SUPER_NERD_AVERY': 'Muk 47, Weezing 48', 'TEAM_ROCKET_GRUNT_39': 'Scrafty 48, Pangoro 49', 'SUPER_NERD_DEREK': 'Alakazam 48, Claydol 48',
                              'SUPER_NERD_LESLIE': 'Porygon-Z 49, Reuniclus 49, Metang 49', 'TEAM_ROCKET_GRUNT_40': 'Honchkrow 49, Houndoom 49, Drapion 49', 'TEAM_ROCKET_GRUNT_41': 'Crobat 50, Krookodile 50',
                              'SUPER_NERD_MIGUEL': 'Aegislash 50, Metang 49, Bronzong 50', 'TEAM_ROCKET_GRUNT_43': 'Machamp 50, Skuntank 49', 'TEAM_ROCKET_GRUNT_44': 'Weezing 50, Honchkrow 50, Krookodile 51',
                              'SUPER_NERD_GLENN_2': 'Alakazam 51, Vikavolt 50, Magnezone 51', 'TEAM_ROCKET_GRUNT_45': 'Drapion 50, Machamp 51', 'TEAM_ROCKET_GRUNT_46': 'Swalot 50, Houndoom 51, Honchkrow 51',
                              'TEAM_ROCKET_GRUNT_47': 'Crobat 51, Scrafty 51, Bisharp 52'}),
    # ---- after the prison: cap 53, Tobias 52-54 (Fighting, Psychic)
    'LumaraNorthRoad':      (4, (48, 51), 'MACHOKE STARAPTOR KADABRA MEDICHAM GIRAFARIG TOGEDEMARU HAWLUCHA SKARMORY LYCANROC_MIDDAY BOMBIRDIER RIOLU ESPEON',
                             {'HIKER_CLARK': 'Golem 49, Steelix 50', 'BIKER_JARED': 'Weezing 49, Toxtricity 49, Scrafty 50', 'PSYCHIC_CAMERON': 'Medicham 50, Alakazam 50',
                              'BLACK_BELT_AARON': 'Primeape 50, Hariyama 50, Breloom 51'}),
    'RidgeHollow':          (4, (48, 51), 'GOLBAT GRAVELER MACHOKE BOLDORE SWOOBAT LAIRON CARBINK STEELIX MEDICHAM GARGANACL SABLEYE NOIVERN',
                             {'BLACK_BELT_KOICHI': 'Hitmonlee 50, Machamp 51', 'HIKER_DARYL': 'Gigalith 50, Golem 50, Aggron 51', 'CRUSH_GIRL_TANYA': 'Medicham 50, Hitmontop 51'}),
    'RidgeHollow_B1F':      (4, (49, 51), 'BOLDORE BRONZONG LUNATONE SOLROCK CHIMECHO SWOOBAT CARBINK LAIRON MEDICHAM GLIMMORA GARGANACL NOIVERN',
                             {'PSYCHIC_LAURA': 'Chimecho 50, Bronzong 51, Alakazam 51'}),
    'CloudRidge':           (4, None, '', {'BLACK_BELT_HIDEKI': 'Hitmontop 51, Machamp 51, Mienshao 52'}),
    'CloudRidge_Gym':       (4, None, '', {'CUE_BALL_LUKE': 'Hitmonchan 51, Poliwrath 51, Machamp 52', 'PSYCHIC_PRESTON': 'Medicham 51, Reuniclus 52, Gallade 52'}),
    # ---- the dragon road: cap 58, Venessa 57-59 (Dragon)
    'LumaraEastRoad':       (4, (52, 54), 'ALTARIA FRAXURE TAUROS CYCLIZAR TROPIUS DRAGONAIR NOIBAT SLIGGOO HAKAMO_O BAGON JANGMO_O DEINO',
                             {'BIKER_MALIK': 'Weezing 54, Toxicroak 54, Drapion 55', 'BEAUTY_GRACE': 'Altaria 54, Gardevoir 54, Milotic 55', 'CUE_BALL_KOJI': 'Hariyama 54, Scrafty 54, Pangoro 55',
                              'FISHERMAN_NOLAN': 'Seaking 53, Whiscash 54, Gyarados 55', 'TAMER_COLE': 'Arbok 54, Ursaring 54, Tauros 55'}),
    'DrakesPass':           (4, (53, 55), 'NOIBAT CROBAT GRAVELER FRAXURE GABITE RHYDON STEELIX DEINO SHELGON DRUDDIGON NOIVERN DURALUDON',
                             {'COOLTRAINER_NAOMI': 'Altaria 55, Kingdra 55, Haxorus 56', 'COOLTRAINER_GEORGE': 'Flygon 55, Noivern 55, Drampa 56'}),
    'Drakeshire':           (4, (53, 55), 'ALTARIA HAKAMO_O FRAXURE CYCLIZAR FLAPPLE SLIGGOO GABITE SHELGON DRUDDIGON DRAMPA APPLETUN ZWEILOUS', {}),
    'Drakeshire_Gym':       (4, None, '', {'TAMER_PHIL': 'Shelgon 55, Drampa 56, Tyrantrum 56', 'TAMER_EDGAR': 'Gabite 55, Flygon 56, Kommo-o 57'}),
    # ---- Noxlight: cap 62, Tyler 61-63 (Dark)
    'DuskRoad':             (4, (57, 60), 'MIGHTYENA WEEZING LIEPARD CROBAT SKUNTANK THIEVUL GRAFAIAI MURKROW HOUNDOOM SCRAFTY ABSOL HONCHKROW',
                             {'BIKER_JAXON': 'Weezing 59, Garbodor 59, Toxtricity 60', 'CUE_BALL_COREY': 'Scrafty 59, Machamp 60', 'BIKER_LAO': 'Pelipper 59, Umbreon 59, Mienshao 60',
                              'BIKER_RUBEN': 'Crobat 59, Revavroom 60, Skuntank 60'}),
    'HarborTunnel':         (4, None, '', {'BIKER_VIRGIL': 'Weezing 60, Toxicroak 60, Muk 61', 'CUE_BALL_RAUL': 'Pangoro 60, Obstagoon 61'}),
    'NightfallCity_Gym':    (4, None, '', {'COOLTRAINER_BERKE': 'Liepard 61, Drapion 61', 'COOLTRAINER_JULIE': 'Umbreon 61, Honchkrow 62', 'BIKER_ERNEST': 'Mightyena 60, Houndoom 61, Skuntank 61',
                              'COOLTRAINER_LEROY_2': 'Malamar 62, Sharpedo 62', 'COOLTRAINER_MICHELLE_2': 'Scrafty 61, Absol 62', 'CUE_BALL_ZEEK': 'Obstagoon 62, Incineroar 62'}),
    # ---- Magmaw: side trips at cap 62, and the raid after badge 8 on the hideout floors
    'Magmaw':               (4, (57, 60), 'CAMERUPT TORKOAL HOUNDOOM MAGMAR CENTISKORCH CARKOL SALANDIT HEATMOR TALONFLAME DARMANITAN LARVESTA TURTONATOR',
                             {'BURGLAR_ARNIE': 'Magcargo 59, Houndoom 60', 'BURGLAR_SIMON': 'Ninetales 60, Salazzle 60', 'TAMER_JASON': 'Turtonator 60, Pyroar 61', 'BURGLAR_LEWIS': 'Heatmor 60, Coalossal 61'}),
    'PyroCave':             (4, (58, 60), 'MAGCARGO TORKOAL GRAVELER CROBAT MAGMAR CARKOL DURANT CLODSIRE HEATMOR SALAZZLE CENTISKORCH MAGMORTAR',
                             {'HIKER_TRENT': 'Coalossal 60, Camerupt 61', 'COOLTRAINER_LEROY': 'Torkoal 60, Magmortar 61, Emboar 61'}),
    'PyroCave_B1F':         (4, (59, 61), 'MAGCARGO TORKOAL CARKOL MAGMAR LAMPENT SALANDIT HEATMOR COALOSSAL SALAZZLE MAGMORTAR LARVESTA TURTONATOR',
                             {'COOLTRAINER_AUSTINA': 'Chandelure 61, Salazzle 61, Volcarona 62', 'COOLTRAINER_COLBY': 'Coalossal 61, Arcanine 61, Ceruledge 62'}),
    'Magmaw_Hideout':       (5, (60, 62), '', {'TEAM_ROCKET_GRUNT_10': 'Houndoom 62, Muk 62, Krookodile 63', 'TEAM_ROCKET_GRUNT_11': 'Weezing 62, Drapion 62, Crobat 63', 'TEAM_ROCKET_GRUNT_12': 'Magnezone 62, Porygon-Z 63',
                              'TEAM_ROCKET_GRUNT_28': 'Seviper 62, Arbok 62, Scolipede 63'}),
    'Magmaw_Hideout_B1F':   (5, (61, 63), '', {'TEAM_ROCKET_GRUNT_29': 'Rotom 63, Electivire 63', 'SCIENTIST_GIDEON': 'Electrode 63, Magnezone 64, Porygon-Z 64', 'TEAM_ROCKET_GRUNT_30': 'Muk 63, Snorlax 64',
                              'TEAM_ROCKET_GRUNT_31': 'Swalot 63, Houndoom 64, Gengar 64'}),
    'Magmaw_Hideout_B2F':   (5, (62, 64), '', {'TEAM_ROCKET_GRUNT_32': 'Krookodile 64, Machamp 64, Bisharp 64', 'TEAM_ROCKET_GRUNT_33': 'Weavile 64, Toxicroak 64, Honchkrow 64', 'SCIENTIST_JERRY': 'Clefable 64, Reuniclus 65, Metagross 65'}),
}
#        AI (names as in trainers.party)                                       IVs   TM moves?  item of the last POKéMON
BASIC = 'Check Bad Move / Try To Faint / Check Viability'
SMART = BASIC + ' / Smart Mon Choices'
BOSS = BASIC + ' / Smart Switching / Smart Mon Choices / HP Aware / Ace Pokemon'
TIERS = {0: ('Check Bad Move / Try To Faint',                                  8,    False,     None),
         1: (BASIC,                                                            14,   False,     'Oran Berry'),
         2: (BASIC,                                                            18,   True,      'Oran Berry'),
         3: (SMART,                                                            20,   True,      'Sitrus Berry'),
         4: (SMART,                                                            25,   True,      'Sitrus Berry'),
         5: (SMART + ' / Smart Switching',                                     28,   True,      'Sitrus Berry')}
GENTLE = ['YOUNGSTER_BEN']                                                     # the very first trainer: IVs 0, simplest AI

# ====================================================================== 2. LEADERS (levels belong to caps.c!)
# name: (IVs, AI, team). One line per POKéMON: Name @ item | level | ability | nature | EVs | four moves
ATK, SPA, HP_A, HP_S = '252 Atk / 4 SpD / 252 Spe', '252 SpA / 4 SpD / 252 Spe', '252 HP / 252 Atk / 4 SpD', '252 HP / 252 SpA / 4 SpD'
LEADERS = {
    'BROOKS': (20, SMART + ' / Ace Pokemon', '''
        Krabby @ Oran Berry      | 20 | Hyper Cutter  | Adamant | 60 HP / 40 Spe             | Bubble Beam / Metal Claw / Rock Tomb / Protect
        Staryu @ Oran Berry      | 20 | Natural Cure  | Timid   | 100 Spe                    | Water Pulse / Psybeam / Confuse Ray / Rapid Spin
        Pyukumuku @ Oran Berry   | 21 | Innards Out   | Impish  | 20 HP                      | Soak / Counter / Mirror Coat / Taunt
        Lanturn @ Oran Berry     | 22 | Volt Absorb   | Calm    | 20 HP                      | Water Pulse / Charge Beam / Icy Wind / Confuse Ray'''),
    'MARLEY': (22, BOSS, '''
        Gloom @ Oran Berry       | 26 | Chlorophyll   | Bold    | 100 HP / 80 Def            | Giga Drain / Acid / Stun Spore / Toxic
        Roselia @ Focus Sash     | 26 | Natural Cure  | Timid   | 100 SpA / 80 Spe           | Toxic Spikes / Giga Drain / Leech Seed / Venoshock
        Misdreavus @ Eviolite    | 27 | Levitate      | Bold    | 100 HP / 80 Def            | Will-O-Wisp / Hex / Dazzling Gleam / Confuse Ray
        Seviper @ Sitrus Berry   | 27 | Shed Skin     | Adamant | 100 Atk / 80 Spe           | Poison Jab / Night Slash / Glare / Sucker Punch
        Gengar @ Spell Tag       | 28 | Cursed Body   | Timid   | 100 SpA / 80 Spe           | Shadow Ball / Sludge Bomb / Icy Wind / Confuse Ray'''),
    'GIDEON': (24, BOSS, '''
        Snorunt @ Focus Sash     | 32 | Inner Focus   | Timid   | 128 HP / 128 Spe           | Spikes / Icy Wind / Hex / Protect
        Sneasel @ Never-Melt Ice | 32 | Inner Focus   | Jolly   | 128 Atk / 128 Spe          | Fake Out / Ice Punch / Knock Off / Brick Break
        Vanillish @ Eviolite     | 33 | Snow Cloak    | Calm    | 128 HP / 128 SpD           | Aurora Veil / Ice Beam / Flash Cannon / Taunt
        Froslass @ Spell Tag     | 33 | Cursed Body   | Timid   | 128 SpA / 128 Spe          | Ice Beam / Shadow Ball / Will-O-Wisp / Confuse Ray
        Mamoswine @ Sitrus Berry | 34 | Thick Fat     | Adamant | 128 HP / 128 Atk           | Icicle Crash / Bulldoze / Ice Shard / Rock Slide'''),
    'APOLLO': (26, BOSS, '''
        Rhyhorn @ Eviolite       | 36 | Rock Head     | Impish  | 200 HP / 128 Def           | Stealth Rock / Earthquake / Rock Slide / Fire Fang
        Coalossal @ Passho Berry | 36 | Steam Engine  | Modest  | 200 SpA / 128 Spe          | Flamethrower / Power Gem / Earth Power / Will-O-Wisp
        Torkoal @ Leftovers      | 37 | Drought       | Bold    | 200 HP / 128 Def           | Lava Plume / Solar Beam / Earth Power / Yawn
        Runerigus @ Sitrus Berry | 37 | Wandering Spirit | Impish | 200 HP / 128 Def         | Shadow Claw / Earthquake / Will-O-Wisp / Protect
        Camerupt @ Cameruptite   | 38 | Solid Rock    | Modest  | 200 HP / 128 SpA           | Flamethrower / Earth Power / Ancient Power / Yawn'''),
    'ROYCE': (28, BOSS, '''
        Emolga @ Electric Seed   | 45 | Motor Drive   | Jolly   | 252 Atk / 4 SpD / 252 Spe  | Acrobatics / Nuzzle / Taunt / Volt Switch
        Kilowattrel @ Sharp Beak | 45 | Volt Absorb   | Timid   | 252 SpA / 4 SpD / 252 Spe  | Thunderbolt / Hurricane / Volt Switch / Roost
        Electrode @ Light Clay   | 45 | Static        | Timid   | 252 HP / 4 SpA / 252 Spe   | Light Screen / Thunderbolt / Foul Play / Taunt
        Eelektross @ Eelektrossite | 46 | Levitate    | Modest  | 252 HP / 252 SpD / 4 SpA   | Thunderbolt / Crunch / Giga Drain / Drain Punch
        Toxtricity @ Throat Spray | 47 | Punk Rock    | Modest  | 252 SpA / 4 SpD / 252 Spe  | Overdrive / Sludge Bomb / Hyper Voice / Shift Gear'''),
    'TOBIAS': (30, BOSS, '''
        Hitmontop @ Leftovers    | 52 | Intimidate    | Impish  | 252 HP / 4 Atk / 252 Def   | Close Combat / Triple Axel / Stone Edge / Rapid Spin
        Lucario @ Life Orb       | 52 | Inner Focus   | Timid   | 252 SpA / 4 SpD / 252 Spe  | Nasty Plot / Aura Sphere / Flash Cannon / Dark Pulse
        Conkeldurr @ Flame Orb   | 53 | Guts          | Adamant | 252 HP / 252 Atk / 4 SpD   | Drain Punch / Facade / Knock Off / Ice Punch
        Metagross @ Assault Vest | 53 | Clear Body    | Adamant | 252 HP / 252 Atk / 4 SpD   | Meteor Mash / Zen Headbutt / Earthquake / Rock Slide
        Alakazam @ Focus Sash    | 53 | Magic Guard   | Timid   | 252 SpA / 4 SpD / 252 Spe  | Psychic / Focus Blast / Shadow Ball / Dazzling Gleam
        Gallade @ Galladite      | 54 | Justified     | Jolly   | 252 Atk / 4 SpD / 252 Spe  | Swords Dance / Psycho Cut / Close Combat / Night Slash'''),
}
# Leaders 7 and 8 keep their teams, items and moves; they only get IVs, EVs and natures: name: (IVs, AI, {POKéMON: (nature, EVs)})
POLISH = {
    'VENESSA': (31, BOSS, {'Archaludon': ('Modest', HP_S), 'Noivern': ('Timid', SPA), 'Hydrapple': ('Modest', HP_S), 'Dragalge': ('Modest', HP_S), 'Haxorus': ('Jolly', ATK), 'Garchomp': ('Naive', '4 Atk / 252 SpA / 252 Spe')}),
    'TYLER': (31, BOSS, {'Grimmsnarl': ('Careful', '252 HP / 4 Atk / 252 SpD'), 'Zoroark': ('Timid', SPA), 'Kingambit': ('Adamant', HP_A), 'Weavile': ('Jolly', ATK), 'Krookodile': ('Jolly', ATK), 'Greninja': ('Timid', SPA)}),
}
# Vector in the Aegis Ruins: only his levels, in the order of the team
ADMINS = {'HELIX_ADMIN_GENE_1': (29, 30, 30, 31), 'HELIX_ADMIN_LOCUS_1': (34, 35, 35, 36), 'HELIX_ADMIN_VECTOR_1': (41, 42, 42, 43)}

# ====================================================================== 3. WATER (levels for the five surf slots; rods: old 2 slots, good 3, super 5)
SEA = 'TENTACOOL WINGULL FINNEON PYUKUMUKU MANTYKE'
FISH = 'MAGIKARP FINNEON REMORAID CHINCHOU LUVDISC WISHIWASHI_SOLO REMORAID LUVDISC CLAUNCHER BRUXISH'
#         place: (surf levels, species, (old rod, good rod, super rod) levels, species)         None = leave alone
WATER = {'TidemarkRoute1': ((35, 40), SEA, ((8, 11), (13, 17), (35, 40)), FISH), 'TidemarkTown': ((35, 40), SEA, ((8, 11), (13, 17), (35, 40)), FISH),
         'TidemarkPoint': ((35, 40), SEA, ((8, 11), (13, 17), (35, 40)), FISH),
         'DuskmurkTown': ((35, 40), 'TENTACOOL WINGULL FINNEON PELIPPER MANTYKE', ((14, 17), (21, 24), (35, 40)), FISH),
         'TidemarkWoods_Cave': ((35, 40), '', None, ''), 'TidemarkWoods_CaveSecret': ((35, 40), '', None, ''), 'GloamreachTunnel': ((35, 40), '', None, ''), 'GloamreachTunnel_B1F': ((35, 40), '', None, ''),
         'FrostbiteRoute': ((38, 42), '', None, ''), 'FrostbiteCavern': ((38, 42), '', None, ''), 'FrostbiteCavern_B1F': ((38, 42), '', None, ''), 'SnowmeltGrotto': ((38, 42), '', None, ''),
         'DuneScarDesert': ((38, 42), '', None, ''), 'RidgeHollow': ((47, 50), '', None, ''), 'RidgeHollow_B1F': ((47, 50), '', None, ''),
         'LumaraEastRoad': ((51, 54), '', None, ''), 'Drakeshire': ((52, 55), '', None, ''), 'DrakesPass': ((52, 55), '', None, ''), 'DuskRoad': ((56, 59), '', None, '')}

# ====================================================================== 4. SHOPS: each town sells more than the one before it. TMs: 3000 each, one use.
SHOPS = {
    'TidemarkTown_Mart':  'POKE_BALL POTION ANTIDOTE PARALYZE_HEAL AWAKENING REPEL',
    'DuskmurkTown_Mart':  'POKE_BALL GREAT_BALL POTION SUPER_POTION ANTIDOTE PARALYZE_HEAL AWAKENING BURN_HEAL REVIVE REPEL TM_ROCK_TOMB TM_AERIAL_ACE TM_THIEF',
    'GlaciaCity_Mart':    'GREAT_BALL DUSK_BALL SUPER_POTION REVIVE ANTIDOTE PARALYZE_HEAL AWAKENING BURN_HEAL ICE_HEAL SUPER_REPEL TM_BRICK_BREAK TM_STEEL_WING TM_REFLECT TM_LIGHT_SCREEN',
    'DuneScar_Mart':      'GREAT_BALL ULTRA_BALL SUPER_POTION HYPER_POTION REVIVE FULL_HEAL SUPER_REPEL TM_DIG TM_FACADE TM_BULK_UP TM_CALM_MIND',
    'LumaraCity_Mart':    'ULTRA_BALL QUICK_BALL HYPER_POTION REVIVE FULL_HEAL SUPER_REPEL MAX_REPEL LINKING_CORD FIRE_STONE WATER_STONE THUNDER_STONE LEAF_STONE MOON_STONE SUN_STONE TM_ICE_BEAM TM_THUNDERBOLT TM_FLAMETHROWER TM_SHADOW_BALL',
    'CloudRidge_Mart':    'ULTRA_BALL TIMER_BALL HYPER_POTION MAX_POTION REVIVE FULL_HEAL MAX_REPEL METAL_COAT DRAGON_SCALE KINGS_ROCK UPGRADE DUBIOUS_DISC TM_PSYCHIC TM_SLUDGE_BOMB TM_SHADOW_BALL TM_TAUNT',
    'Drakeshire_Mart':    'ULTRA_BALL DUSK_BALL HYPER_POTION MAX_POTION FULL_RESTORE REVIVE FULL_HEAL MAX_REPEL TM_EARTHQUAKE TM_DRAGON_CLAW TM_ICE_BEAM TM_FIRE_BLAST TM_BLIZZARD TM_THUNDER',
}

# ====================================================================== 5. EXP. SHARE: Almond gives it with the Pokedex. It can be switched off in the KEY ITEMS pocket.
EXP_SHARE = True
EXP_FLAG = '0x256'      # FLAG_GOT_EXP_SHARE_FROM_OAKS_AIDE, from a Kanto map that is not in this game

# ====================================================================== the work
PARTY, WILD_JSON, TAG = 'src/data/trainers_frlg.party', 'src/data/wild_encounters.json', '\t@ balance'
problems = []


def mons(team): return [(m[1], int(m[2])) for m in (re.match(r'\s*(.+?) (\d+)\s*$', x) for x in team.split(','))]
def spread(n): return ' / '.join('%d %s' % (n, k) for k in ('HP', 'Atk', 'Def', 'SpA', 'SpD', 'Spe'))


class Party:
    def __init__(self): self.t = open(PARTY, encoding='utf-8').read()
    def save(self): open(PARTY, 'w', encoding='utf-8').write(self.t)

    def block(self, tid):
        """(start, end, header, list of POKéMON texts)"""
        a = self.t.index('=== TRAINER_%s ===\n' % tid)
        m = re.compile(r'\n(?=/\*|=== )').search(self.t, a + 5); b = m.start() if m else len(self.t)
        parts = [p.strip('\n') for p in re.split(r'\n\s*\n', self.t[a:b]) if p.strip()]
        return a, b, parts[0], parts[1:]

    def put(self, tid, head, team, ai):
        a, b, _, _ = self.block(tid)
        head = re.sub(r'(?m)^AI: .*$', 'AI: ' + ai, head)
        self.t = self.t[:a] + head + '\n\n' + '\n\n'.join(team) + '\n\n' + self.t[b:]


def trainers(p):
    for place, (tier, _, _, teams) in PLACES.items():
        ai, iv, tms, item = TIERS[tier]
        for tid, team in teams.items():
            _, _, head, old = p.block(tid)
            shiny = {re.split(r' @|\n', o)[0].strip() for o in old if 'Shiny: Synthetic' in o}
            head = head.replace('Class: Team Rocket Frlg', 'Class: Helix Grunt'); out = []; team = mons(team)
            for i, (name, lv) in enumerate(team):
                last = i == len(team) - 1
                t = name + (' @ ' + item if item and last else '') + '\nLevel: %d\nIVs: %s\n' % (lv, spread(0 if tid in GENTLE else iv))
                if name in shiny: t += 'Shiny: Synthetic\n'
                out.append(t + '\n'.join('- ' + m for m in balance_moves.pick(name, lv, tms)))
            cool = 'Class: Cooltrainer' in head and tier >= 2 and 'Smart Switching' not in ai
            p.put(tid, head, out, 'Check Bad Move' if tid in GENTLE else ai + (' / Smart Switching' if cool else ''))


def leaders(p):
    for who, (iv, ai, rows) in LEADERS.items():
        tid = 'LEADER_' + who; _, _, head, old = p.block(tid); out = []
        shiny = {re.split(r' @|\n', o)[0].strip(): re.search(r'Shiny: .*', o)[0] for o in old if 'Shiny:' in o}
        for r in rows.strip().split('\n'):
            n, lv, ab, nat, ev, mv = [x.strip() for x in r.split('|')]; sp = n.split(' @ ')[0]
            out.append('%s\nLevel: %s\nAbility: %s\nIVs: %s\nEVs: %s\nNature: %s\n' % (n, lv, ab, spread(iv), ev, nat) + (shiny[sp] + '\n' if sp in shiny else '') + '\n'.join('- ' + m.strip() for m in mv.split(' / ')))
        p.put(tid, head, out, ai)
    for who, (iv, ai, rows) in POLISH.items():
        tid = 'LEADER_' + who; _, _, head, old = p.block(tid); out = []
        for o in old:
            sp = re.split(r' @|\n', o)[0].strip(); nat, ev = rows[sp]
            lines = [l for l in o.split('\n') if not re.match(r'(IVs|EVs|Nature): ', l)]
            k = next(i for i, l in enumerate(lines) if l.startswith('- '))
            out.append('\n'.join(lines[:k] + ['IVs: ' + spread(iv), 'EVs: ' + ev, 'Nature: ' + nat] + lines[k:]))
        p.put(tid, head, out, ai)
    for tid, lv in ADMINS.items():
        _, _, head, old = p.block(tid); assert len(old) == len(lv), tid
        p.put(tid, head, [re.sub(r'(?m)^Level: \d+$', 'Level: %d' % l, o) for o, l in zip(old, lv)], re.search(r'(?m)^AI: (.*)$', head)[1])


def wild():
    w = json.load(open(WILD_JSON)); enc = w['wild_encounter_groups'][0]['encounters']
    ids = {json.load(open('data/maps/%s/map.json' % m))['id']: m for m in set(PLACES) | set(WATER) if os.path.exists('data/maps/%s/map.json' % m)}
    def row(sp, lo, hi): return {'min_level': lo, 'max_level': hi, 'species': 'SPECIES_' + sp}
    def fill(old, sp, bands): sp = sp.split() or [m['species'][8:] for m in old]; assert len(sp) == len(bands), sp; return [row(s, *b) for s, b in zip(sp, bands)]
    done = set()
    for e in enc:
        m = ids.get(e['map']); done.add(m)
        if m in PLACES and PLACES[m][1]:
            lo, hi = PLACES[m][1]
            e['land_mons']['mons'] = fill(e['land_mons']['mons'], PLACES[m][2], [(lo, hi - 1)] * 4 + [(lo, hi)] * 4 + [(lo + 1, hi)] * 4)
        if m in WATER:
            (lo, hi), sp, rods, fish = WATER[m]
            e['water_mons']['mons'] = fill(e['water_mons']['mons'], sp, [(lo, hi - 1)] * 3 + [(lo + 1, hi)] * 2)
            if rods: e['fishing_mons']['mons'] = fill(e['fishing_mons']['mons'], fish, [rods[0]] * 2 + [rods[1]] * 3 + [rods[2]] * 5)
    for m in PLACES:
        if PLACES[m][1] and m not in done: problems.append('no wild list for ' + m)
    shmap._dump(WILD_JSON, w)


def shops():
    for m, items in SHOPS.items():
        f = 'data/maps/%s/scripts.inc' % m; t = open(f, encoding='utf-8').read()
        t, n = re.subn(r'(%s_Items::\n)(?:\t\.2byte ITEM_\w+\n)+' % m, lambda r: r[1] + ''.join('\t.2byte ITEM_%s\n' % i for i in items.split() + ['NONE']), t)
        if n != 1: problems.append('no shop list in ' + m)
        open(f, 'w', encoding='utf-8').write(t)


def exp_share():
    f = 'include/config/item.h'; t = old = open(f, encoding='utf-8').read()
    t = re.sub(r'(#define I_EXP_SHARE_FLAG +)\w+( *)', lambda m: m[1] + (EXP_FLAG if EXP_SHARE else '0').ljust(len(m[0]) - len(m[1])), t)
    t = re.sub(r'(#define I_EXP_SHARE_ITEM +)\w+', r'\g<1>' + ('GEN_6' if EXP_SHARE else 'GEN_5'), t)
    if t != old: open(f, 'w', encoding='utf-8').write(t)                 # only when it changed: every C file is built again after this
    f = 'data/scripts/quest_book.inc'; t = open(f, encoding='utf-8').read()
    t = re.sub(r'@ balance >>>.*?@ balance <<<\n', '', t, flags=re.S); t = ''.join(l for l in t.splitlines(True) if not l.rstrip('\n').endswith(TAG))
    if EXP_SHARE:
        at = '\tgiveitem ITEM_POKE_BALL, 5\n\tgoto SH_EventScript_StarterKitBook\n'; assert t.count(at) == 1
        t = t.replace(at, '\tcall SH_EventScript_KitExpShare%s\n%s' % (TAG, at))
        at = 'SH_EventScript_StarterKitBook::\n'; assert t.count(at) == 1
        t = t.replace(at, '''@ balance >>> made by dev_scripts/gen4/balance.py
SH_EventScript_KitExpShare::
	msgbox SH_Text_KitExpShare
	giveitem ITEM_EXP_SHARE
	setflag FLAG_GOT_EXP_SHARE_FROM_OAKS_AIDE
	return

SH_Text_KitExpShare:
%s

@ balance <<<
''' % shmap.s_('ALMOND: And this gadget. With it,/your whole team learns in battle.|It is switched on. Use it in the/KEY ITEMS to switch it off.') + at)
    open(f, 'w', encoding='utf-8').write(t)


def check():
    all_moves = json.load(open('src/data/pokemon/all_learnables.json')); species = set(re.findall(r'\bSPECIES_\w+', open('include/constants/species.h').read()))
    d = balance_moves.data(); names = {m['name'] for m in d['M'].values()}; tm_list = open('include/constants/tms_hms.h').read()
    items = open('include/constants/items.h').read(); caps = [int(x) for x in re.findall(r'FLAG_BADGE0\d_GET, (\d+)', open('src/caps.c').read())]
    for pl, (_, lv, sp, teams) in PLACES.items():
        for s in sp.split():
            if 'SPECIES_' + s not in species: problems.append('%s: no such wild POKéMON %s' % (pl, s))
        if sp and len(sp.split()) != 12: problems.append('%s: %d wild slots, not 12' % (pl, len(sp.split())))
        for tid, team in teams.items():
            for n, l in mons(team):
                k = balance_moves.key(n)
                if k not in d['S']: problems.append('%s: no such POKéMON %s' % (tid, n)); continue
                low = [int(e[1]) for q in d['S'].values() for e in q['evo'] if e[2] == k and e[0] == 'EVO_LEVEL']
                if low and l < min(low): problems.append('%s: %s %d is not evolved yet (%d)' % (tid, n, l, min(low)))
    for who, (_, _, rows) in LEADERS.items():
        top = 0
        for r in rows.strip().split('\n'):
            n, lv, ab, nat, ev, mv = [x.strip() for x in r.split('|')]; sp, it = n.split(' @ '); s = d['S'][balance_moves.key(sp)]; top = max(top, int(lv))
            k = balance_moves.key(sp); learn = all_moves.get(k) or all_moves[k + '_AMPED']
            know = {d['M'][m]['name'] for m in [x for l, x in s['lv']] + s['tm'] + [x[5:] for x in learn] if m in d['M']}
            for m in mv.split(' / '):
                if m not in names: problems.append('%s: no such move %s' % (who, m))
                elif m not in know: problems.append('%s: %s can not learn %s' % (who, sp, m))
            if balance_moves.key(ab) not in s['abil']: problems.append('%s: %s has no %s (%s)' % (who, sp, ab, s['abil']))
            if 'ITEM_' + balance_moves.key(it) not in items: problems.append('%s: no item %s' % (who, it))
        if top != caps[list(LEADERS).index(who)] + 1: problems.append('%s: ace %d does not fit the level cap in caps.c' % (who, top))
    for m, l in SHOPS.items():
        for i in l.split():
            if not re.search(r'\bITEM_%s\b' % i, items) and not (i.startswith('TM_') and 'F(%s)' % i[3:] in tm_list): problems.append('%s: no item %s' % (m, i))


if __name__ == '__main__':
    check()
    if not problems and '--check' not in sys.argv:
        p = Party(); trainers(p); leaders(p); p.save(); wild(); shops(); exp_share()
        print('balance: %d trainers, %d leaders, %d places' % (sum(len(x[3]) for x in PLACES.values()), len(LEADERS) + len(POLISH), len(PLACES)))
    for x in problems: print('  !', x)
    print('balance:', 'all good' if not problems else '%d PROBLEMS' % len(problems)); sys.exit(1 if problems else 0)

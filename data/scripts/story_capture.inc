@ Shining Helix: the central story part (tower lab, the loss, two years on Magmaw, breakout, Shadow Lugia, way home).
@ Stages: VAR_SH_STORY = SH_ST_* in include/constants/helix_story.h. Story text for the owner: dev_scripts/gen4/wip/story/script.md.
@ Hooked into the maps by dev_scripts/gen4/story_capture.py (it also makes the maps Magmaw_Cells and HelixLab_Flashback).
@ Small C helpers: src/helix_story.c.
@ Objects hidden by FLAG_TEMP_* start hidden: the map's OnTransition sets the flag, the scene clears it and adds the object.
@ Order of the maps in this file: tower lab, cells, Cloud Ridge, flashback lab, Magmaw pier, Lumara pier, gym leaders.

@ ============================================================ shared helpers

SH_EventScript_Shake::
	setvar VAR_0x8004, 1  @ vertical pan
	setvar VAR_0x8005, 2  @ horizontal pan
	setvar VAR_0x8006, 8  @ num shakes
	setvar VAR_0x8007, 4  @ shake delay
	special ShakeCamera
	waitstate
	return

@ VAR_TEMP_3 = local id of the Pokemon that comes with you (cells map only)
SH_EventScript_PartnerLocalId::
	call_if_eq VAR_SH_PARTNER, 1, SH_EventScript_PartnerIs1
	call_if_eq VAR_SH_PARTNER, 2, SH_EventScript_PartnerIs2
	call_if_eq VAR_SH_PARTNER, 3, SH_EventScript_PartnerIs3
	call_if_eq VAR_SH_PARTNER, 4, SH_EventScript_PartnerIs4
	return

SH_EventScript_PartnerIs1::
	setvar VAR_TEMP_3, LOCALID_CELL_WORKER_1
	bufferspeciesname STR_VAR_2, SPECIES_LAIRON
	return

SH_EventScript_PartnerIs2::
	setvar VAR_TEMP_3, LOCALID_CELL_WORKER_2
	bufferspeciesname STR_VAR_2, SPECIES_LUCARIO
	return

SH_EventScript_PartnerIs3::
	setvar VAR_TEMP_3, LOCALID_CELL_WORKER_3
	bufferspeciesname STR_VAR_2, SPECIES_PUPITAR
	return

SH_EventScript_PartnerIs4::
	setvar VAR_TEMP_3, LOCALID_CELL_WORKER_4
	bufferspeciesname STR_VAR_2, SPECIES_MEDICHAM
	return

@ Highest bond wins. A tie goes to whoever you sat with last. Nobody visited at all: Lairon.
SH_EventScript_PickPartner::
	setvar VAR_SH_PARTNER, 1
	copyvar VAR_TEMP_4, VAR_SH_BOND_1
	call_if_gt VAR_SH_BOND_2, VAR_TEMP_4, SH_EventScript_Pick2
	call_if_gt VAR_SH_BOND_3, VAR_TEMP_4, SH_EventScript_Pick3
	call_if_gt VAR_SH_BOND_4, VAR_TEMP_4, SH_EventScript_Pick4
	call_if_eq VAR_SH_BOND_LAST, 1, SH_EventScript_Tie1
	call_if_eq VAR_SH_BOND_LAST, 2, SH_EventScript_Tie2
	call_if_eq VAR_SH_BOND_LAST, 3, SH_EventScript_Tie3
	call_if_eq VAR_SH_BOND_LAST, 4, SH_EventScript_Tie4
	return

SH_EventScript_Pick2::
	setvar VAR_SH_PARTNER, 2
	copyvar VAR_TEMP_4, VAR_SH_BOND_2
	return

SH_EventScript_Pick3::
	setvar VAR_SH_PARTNER, 3
	copyvar VAR_TEMP_4, VAR_SH_BOND_3
	return

SH_EventScript_Pick4::
	setvar VAR_SH_PARTNER, 4
	copyvar VAR_TEMP_4, VAR_SH_BOND_4
	return

SH_EventScript_Tie1::
	goto_if_ne VAR_SH_BOND_1, VAR_TEMP_4, SH_EventScript_TieEnd
	setvar VAR_SH_PARTNER, 1
	return

SH_EventScript_Tie2::
	goto_if_ne VAR_SH_BOND_2, VAR_TEMP_4, SH_EventScript_TieEnd
	setvar VAR_SH_PARTNER, 2
	return

SH_EventScript_Tie3::
	goto_if_ne VAR_SH_BOND_3, VAR_TEMP_4, SH_EventScript_TieEnd
	setvar VAR_SH_PARTNER, 3
	return

SH_EventScript_Tie4::
	goto_if_ne VAR_SH_BOND_4, VAR_TEMP_4, SH_EventScript_TieEnd
	setvar VAR_SH_PARTNER, 4
	return

SH_EventScript_TieEnd::
	return

@ ============================================================ SCENE 1: the elevator (its own script is in HelixTower_Elevator)
SH_Tower_EventScript_PanelDead::
	msgbox SH_Tower_Text_PanelDead, MSGBOX_DEFAULT
	goto HelixTower_Elevator_EventScript_Exit

SH_Tower_Text_PanelDead:
	.string "The card slot has been welded\n"
	.string "shut.$"

@ ============================================================ SCENES 2-4: the hidden lab
@ The room, the walk to Codon and the battle are in data/maps/HelixTower_B4F (made by tower.py, changed by story_capture.py).
@ After the battle: player (21,11) facing up, Codon (21,9) facing down.
@ Objects added for this: Locus, Vector (21,17), Gene (22,17), facing up, FLAG_TEMP_2/4/3; the chosen Pokemon (21,12),
@ OBJ_EVENT_GFX_VAR_0, facing down, FLAG_TEMP_5. Row 13 at the end, left to right: Locus, Vector, Codon, Gene.

SH_TowerLab_OnTransition::
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	setflag FLAG_TEMP_5
	return

SH_TowerLab_EventScript_AfterCodon::
	setvar VAR_SH_STORY, SH_ST_CODON_BEATEN
	special HealPlayerParty
	fadeoutbgm 4
	msgbox SH_TowerLab_Text_CodonAfter, MSGBOX_DEFAULT

@ SCENE 3: the question. The player is not told why it matters.
SH_TowerLab_EventScript_Question::
	msgbox SH_TowerLab_Text_Question, MSGBOX_DEFAULT
SH_TowerLab_EventScript_Choose::
	closemessage
	special ChoosePartyMon
	waitstate
	goto_if_ge VAR_0x8004, PARTY_SIZE, SH_TowerLab_EventScript_NoAnswer
	copyvar VAR_TEMP_2, VAR_0x8004
	specialvar VAR_RESULT, ScriptGetPartyMonSpecies
	goto_if_eq VAR_RESULT, SPECIES_EGG, SH_TowerLab_EventScript_Egg
	copyvar VAR_SH_LOST_SPECIES, VAR_RESULT
	bufferpartymonnick STR_VAR_1, VAR_TEMP_2
	msgbox SH_TowerLab_Text_Answer, MSGBOX_DEFAULT
	closemessage
	delay 40
	goto SH_TowerLab_EventScript_Ambush

SH_TowerLab_EventScript_NoAnswer::
	msgbox SH_TowerLab_Text_NoAnswer, MSGBOX_DEFAULT
	goto SH_TowerLab_EventScript_Choose

SH_TowerLab_EventScript_Egg::
	msgbox SH_TowerLab_Text_Egg, MSGBOX_DEFAULT
	goto SH_TowerLab_EventScript_Choose

@ SCENE 4: the ambush
SH_TowerLab_EventScript_Ambush::
	playse SE_DING_DONG
	applymovement LOCALID_PLAYER, SH_TowerLab_Movement_PlayerTurns
	waitmovement 0
	waitse
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	playse SE_SLIDING_DOOR
	clearflag FLAG_TEMP_2
	addobject LOCALID_HELIX_TOWER_LOCUS
	applymovement LOCALID_HELIX_TOWER_LOCUS, SH_TowerLab_Movement_LocusIn
	waitmovement 0
	clearflag FLAG_TEMP_3
	addobject LOCALID_HELIX_TOWER_GENE
	applymovement LOCALID_HELIX_TOWER_GENE, SH_TowerLab_Movement_GeneIn
	waitmovement 0
	clearflag FLAG_TEMP_4
	addobject LOCALID_HELIX_TOWER_VECTOR
	applymovement LOCALID_HELIX_TOWER_VECTOR, SH_TowerLab_Movement_VectorIn
	waitmovement 0
	msgbox SH_TowerLab_Text_Gene1, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Vector1, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_HELIX_TOWER_CODON, SH_TowerLab_Movement_CodonJoins
	waitmovement 0
	playse SE_NOT_EFFECTIVE
	msgbox SH_TowerLab_Text_BallsJammed, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Vector2, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Codon4, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Locus1, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Codon5, MSGBOX_DEFAULT
	closemessage
	fadeoutbgm 4
	playse SE_M_VITAL_THROW2
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 0
	callnative Script_RestoreMapColors
	waitse
	delay 60
	msgbox SH_TowerLab_Text_Down1, MSGBOX_DEFAULT
	closemessage
	delay 60
	playse SE_BALL_OPEN
	waitse
	msgbox SH_TowerLab_Text_Down2, MSGBOX_DEFAULT
	closemessage
	copyvar VAR_0x8004, VAR_TEMP_2
	callnative Script_SH_SetChosenMonGfx
	clearflag FLAG_TEMP_5
	addobject LOCALID_HELIX_TOWER_CHOSEN
	fadescreenspeed FADE_FROM_BLACK, 2
	playmoncry VAR_SH_LOST_SPECIES, CRY_MODE_ENCOUNTER
	applymovement LOCALID_HELIX_TOWER_CODON, SH_Movement_Exclaim
	applymovement LOCALID_HELIX_TOWER_LOCUS, SH_Movement_Exclaim
	applymovement LOCALID_HELIX_TOWER_GENE, SH_Movement_Exclaim
	waitmovement 0
	waitmoncry
	bufferpartymonnick STR_VAR_1, VAR_TEMP_2
	msgbox SH_TowerLab_Text_Stand1, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Gene2, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Vector3, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Locus2, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Stand2, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Codon6, MSGBOX_DEFAULT
	closemessage
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 4
	callnative Script_RestoreMapColors
	delay 60
	playmoncry VAR_SH_LOST_SPECIES, CRY_MODE_WEAK
	waitmoncry
	delay 90
	msgbox SH_TowerLab_Text_Lost, MSGBOX_DEFAULT
	closemessage
	removeobject LOCALID_HELIX_TOWER_CHOSEN
	delay 60
	fadescreenspeed FADE_FROM_BLACK, 4
	delay 60
	applymovement LOCALID_HELIX_TOWER_LOCUS, SH_Movement_StepUp
	waitmovement 0
	msgbox SH_TowerLab_Text_Locus3, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Gene3, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Vector4, MSGBOX_DEFAULT
	msgbox SH_TowerLab_Text_Codon7, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_BLACK, 6
	copyvar VAR_0x8004, VAR_TEMP_2
	callnative Script_SH_LoseChosenMon
	copyvar VAR_SH_LOST_ITEM, VAR_RESULT
	special HealPlayerParty
	clearflag FLAG_SYS_POKEMON_GET  @ hides POKEMON in the start menu; the rest of the team stays where it is
	setflag FLAG_SH_PRISON
	setvar VAR_SH_BOND_1, 0
	setvar VAR_SH_BOND_2, 0
	setvar VAR_SH_BOND_3, 0
	setvar VAR_SH_BOND_4, 0
	setvar VAR_SH_BOND_LAST, 0
	setvar VAR_SH_PARTNER, 0
	setmainquest MAIN_QUEST_ESCAPE
	delay 60
	msgbox SH_Cells_Text_WakeUp, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_STORY, SH_ST_FIRST_DAY
	setrespawn HEAL_LOCATION_MAGMAW_CELLS
	warpsilent MAP_MAGMAW_CELLS, 52, 16
	waitstate
	releaseall
	end

SH_TowerLab_Movement_PlayerTurns:
	delay_16
	face_down
	emote_exclamation_mark
	delay_16
	step_end

SH_TowerLab_Movement_LocusIn:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_left
	face_up
	step_end

SH_TowerLab_Movement_GeneIn:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_right
	face_up
	step_end

SH_TowerLab_Movement_VectorIn:
	walk_up
	walk_up
	walk_up
	walk_up
	face_up
	step_end

SH_TowerLab_Movement_CodonJoins:
	walk_right
	walk_down
	walk_down
	walk_down
	walk_down
	face_up
	step_end

SH_Movement_FaceDown:
	face_down
	step_end

SH_Movement_Exclaim:
	emote_exclamation_mark
	delay_16
	delay_16
	step_end

SH_Movement_StepUp:
	walk_slow_up
	step_end

SH_TowerLab_Text_Codon1:
	.string "CODON: B4F. No sign, no stairs.\n"
	.string "Not on any plan.\p"
	.string "And still, you found the button.$"

SH_TowerLab_Text_Codon2:
	.string "CODON: You beat GENE in the\n"
	.string "canyon. You beat LOCUS on the ice.\p"
	.string "You even made VECTOR restart.\n"
	.string "I had to read that report twice.$"

SH_TowerLab_Text_Codon3:
	.string "CODON: Upstairs we sell shinies.\n"
	.string "Down here, we make them.\p"
	.string "One drop from a fallen star. One\n"
	.string "flash of light. New colors.\p"
	.string "It is the best business in the\n"
	.string "world. And you keep costing me.$"

SH_TowerLab_Text_CodonDefeat:
	.string "CODON: …I see. So it's true.$"

SH_TowerLab_Text_CodonAfter:
	.string "CODON: Five badges. Four admins.\n"
	.string "And you are not even tired.$"

SH_TowerLab_Text_Question:
	.string "CODON: One question, and then you\n"
	.string "may go.\p"
	.string "All those partners on your belt.\n"
	.string "Which one do you trust the most?$"

SH_TowerLab_Text_NoAnswer:
	.string "CODON: Take your time.\n"
	.string "I would like an honest answer.$"

SH_TowerLab_Text_Egg:
	.string "CODON: That is an EGG.\n"
	.string "Please be serious.$"

SH_TowerLab_Text_Answer:
	.string "CODON: {STR_VAR_1}.\p"
	.string "…Yes. I thought so. Thank you.$"

SH_TowerLab_Text_Gene1:
	.string "GENE: Aww, you started the party\n"
	.string "without us!$"

SH_TowerLab_Text_Vector1:
	.string "VECTOR: Elevator: locked.\n"
	.string "Exits: zero.$"

SH_TowerLab_Text_BallsJammed:
	.string "You reach for your POKé BALLS.\p"
	.string "Not one of them opens!$"

SH_TowerLab_Text_Vector2:
	.string "VECTOR: Ball locks: jammed.\n"
	.string "Range: this room.$"

SH_TowerLab_Text_Codon4:
	.string "CODON: We keep a list. Everything\n"
	.string "that could bring HELIX down.\p"
	.string "The police. The gym leaders.\n"
	.string "The CHAMPION.\p"
	.string "Your name was at the very bottom.\n"
	.string "Every week, it moved up a line.\p"
	.string "This morning it was at the top.$"

SH_TowerLab_Text_Locus1:
	.string "LOCUS: You should have stayed\n"
	.string "home, child. I mean that kindly.$"

SH_TowerLab_Text_Codon5:
	.string "CODON: No more battles. You are\n"
	.string "far too good at those.$"

SH_TowerLab_Text_Down1:
	.string "The floor is cold.\p"
	.string "You can't get up. You hear boots,\n"
	.string "coming closer.$"

SH_TowerLab_Text_Down2:
	.string "…Click.\p"
	.string "A POKé BALL has opened.\n"
	.string "Nobody touched it.$"

SH_TowerLab_Text_Stand1:
	.string "{STR_VAR_1} stands between you\n"
	.string "and the four of them!$"

SH_TowerLab_Text_Gene2:
	.string "GENE: But the balls are jammed!\n"
	.string "How did it get out?!$"

SH_TowerLab_Text_Vector3:
	.string "VECTOR: Ball lock: closed.\n"
	.string "Ball lock: …broken. From inside.$"

SH_TowerLab_Text_Locus2:
	.string "LOCUS: Child, if you can hear me,\n"
	.string "call it back. Please! Call it!$"

SH_TowerLab_Text_Stand2:
	.string "You try to say its name.\n"
	.string "No sound comes out.\p"
	.string "{STR_VAR_1} looks back at you,\n"
	.string "once. Then it turns around again.$"

SH_TowerLab_Text_Codon6:
	.string "CODON: …Then go through it.$"

SH_TowerLab_Text_Lost:
	.string "{STR_VAR_1} never took a single\n"
	.string "step back.\p"
	.string "When the room went quiet, it was\n"
	.string "still there, in front of you.\p"
	.string "It did not wake up again.$"

SH_TowerLab_Text_Locus3:
	.string "LOCUS: Stop.\p"
	.string "Everybody, stop. It's over.$"

SH_TowerLab_Text_Gene3:
	.string "GENE: …Yeah. I… I'm done here.$"

SH_TowerLab_Text_Vector4:
	.string "VECTOR: Question. It could run.\n"
	.string "Why did it not run?\p"
	.string "…No data.$"

SH_TowerLab_Text_Codon7:
	.string "CODON: Nobody touches this one\n"
	.string "again. That is an order.\p"
	.string "Bring {PLAYER} to MAGMAW.\n"
	.string "The mountain always needs hands.$"

@ ============================================================ SCENES 5-10: two years in the cells
@ Map: Magmaw_Cells = prison version of Magmaw_Hideout_B2F (same layout), no wild encounters, no escaping, no ladder warp.
@ Objects 1-4 (workers): OBJ_EVENT_GFX_VAR_1 to _VAR_4, always there. Evening places: 1 (57,22) behind the crates, 2 (41,20) facing up,
@ 3 (25,29) in the dirt, 4 (29,31) by the lava.
@ Object 5 old man (45,18), always. 6 guard (52,21) FLAG_TEMP_2. 7 Locus (52,20) FLAG_TEMP_3. 8 Tyler (38,21) FLAG_TEMP_4.
@ 9 Octavian (51,34) facing up FLAG_TEMP_5. 10 Vector (51,40) FLAG_TEMP_6. 11 breakable rock (55,13) FLAG_TEMP_7;
@ it must use SH_Cells_EventScript_Rock, NOT the normal rock script: the hidden party would still count for Rock Smash.
@ 12, 13 breakout grunts, trainers, way out of the guard room (13,23) and mouth of cell six (54,20), FLAG_TEMP_8 (cleared = they appear when the camera gets there).
@ Background events: bed in cell six, beam of cell five (45,19) for the old man, belt (14,29) in the guard room.
@ Coord events (VAR_SH_STORY): tunnel tiles (55,10) and (56,10), at SH_ST_GET_BELT -> HoleNoBelt, at SH_ST_RUN -> Hole.

@ The beam gates of cell six (yours) and cell five (the old man's). Cell five is shut in the layout, cell six is open.
SH_Cells_OnLoad::
	call_if_eq VAR_SH_STORY, SH_ST_FIRST_DAY, SH_Cells_EventScript_GateShut
	call_if_eq VAR_SH_STORY, SH_ST_ALARM, SH_Cells_EventScript_GateShut
	call_if_ge VAR_SH_STORY, SH_ST_GET_BELT, SH_Cells_EventScript_OldManGateOpen
	end

SH_Cells_EventScript_GateShut::
	setmetatile 50, 19, 0x156, TRUE
	setmetatile 51, 19, 0x15B, TRUE
	setmetatile 52, 19, 0x15E, TRUE
	setmetatile 53, 19, 0x15F, TRUE
	setmetatile 54, 19, 0x160, TRUE
	return

SH_Cells_EventScript_GateOpen::
	setmetatile 50, 19, 0x281, FALSE
	setmetatile 51, 19, 0x281, FALSE
	setmetatile 52, 19, 0x281, FALSE
	setmetatile 53, 19, 0x281, FALSE
	setmetatile 54, 19, 0x281, FALSE
	return

SH_Cells_EventScript_OldManGateOpen::
	setmetatile 43, 19, 0x281, FALSE
	setmetatile 44, 19, 0x281, FALSE
	setmetatile 45, 19, 0x281, FALSE
	setmetatile 46, 19, 0x281, FALSE
	setmetatile 47, 19, 0x281, FALSE
	return

SH_Cells_OnTransition::
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	setflag FLAG_TEMP_5
	setflag FLAG_TEMP_6
	setflag FLAG_TEMP_8
	call_if_ge VAR_SH_STORY, SH_ST_ALARM, SH_Cells_EventScript_RockGone
	call_if_ge VAR_SH_STORY, SH_ST_ALARM, SH_Cells_EventScript_GuardsGone
	call_if_eq VAR_SH_STORY, SH_ST_RED_DOOR, SH_Cells_EventScript_GuardsGone
	call_if_ge VAR_SH_STORY, SH_ST_RUN, SH_Cells_EventScript_GruntsHere
	call_if_lt VAR_SH_STORY, SH_ST_EVENING_3, SH_Cells_EventScript_YoungGfx
	call_if_ge VAR_SH_STORY, SH_ST_EVENING_3, SH_Cells_EventScript_GrownGfx
	call_if_eq VAR_SH_STORY, SH_ST_ALARM, SH_Cells_EventScript_AlarmPlaces
	call_if_ge VAR_SH_STORY, SH_ST_GET_BELT, SH_Cells_EventScript_EveryoneGone
	end

SH_Cells_EventScript_RockGone::
	setflag FLAG_TEMP_7
	return

@ The two guards at the stairs and the ladder
SH_Cells_EventScript_GuardsGone::
	setflag FLAG_TEMP_9
	return

@ At this stage the map only loads again after a loss. After two losses the guards have run away: nobody gets stuck here.
SH_Cells_EventScript_GruntsHere::
	addvar VAR_SH_LOSSES, 1
	goto_if_ge VAR_SH_LOSSES, 2, SH_Cells_EventScript_GruntsRanAway
	clearflag FLAG_TEMP_8
	return

SH_Cells_EventScript_GruntsRanAway::
	setflag FLAG_TEMP_8
	return

SH_Cells_EventScript_YoungGfx::
	setvar VAR_OBJ_GFX_ID_1, OBJ_EVENT_GFX_SPECIES_SHINY(ARON)
	setvar VAR_OBJ_GFX_ID_2, OBJ_EVENT_GFX_SPECIES_SHINY(RIOLU)
	setvar VAR_OBJ_GFX_ID_3, OBJ_EVENT_GFX_SPECIES_SHINY(LARVITAR)
	setvar VAR_OBJ_GFX_ID_4, OBJ_EVENT_GFX_SPECIES_SHINY(MEDITITE)
	return

SH_Cells_EventScript_GrownGfx::
	setvar VAR_OBJ_GFX_ID_1, OBJ_EVENT_GFX_SPECIES_SHINY(LAIRON)
	setvar VAR_OBJ_GFX_ID_2, OBJ_EVENT_GFX_SPECIES_SHINY(LUCARIO)
	setvar VAR_OBJ_GFX_ID_3, OBJ_EVENT_GFX_SPECIES_SHINY(PUPITAR)
	setvar VAR_OBJ_GFX_ID_4, OBJ_EVENT_GFX_SPECIES_SHINY(MEDICHAM)
	return

@ Your partner waits at the mouth of cell six, the other three stand at cell five.
SH_Cells_EventScript_AlarmPlaces::
	setobjectxyperm LOCALID_CELL_WORKER_1, 43, 20
	setobjectxyperm LOCALID_CELL_WORKER_2, 44, 20
	setobjectxyperm LOCALID_CELL_WORKER_3, 46, 20
	setobjectxyperm LOCALID_CELL_WORKER_4, 47, 20
	call SH_EventScript_PartnerLocalId
	setobjectxyperm VAR_TEMP_3, 52, 20
	return

@ After the alarm the others wait at the boat: move them out of sight, into the rock at the map's edge.
SH_Cells_EventScript_EveryoneGone::
	setobjectxyperm LOCALID_CELL_WORKER_1, 0, 0
	setobjectxyperm LOCALID_CELL_WORKER_2, 1, 0
	setobjectxyperm LOCALID_CELL_WORKER_3, 2, 0
	setobjectxyperm LOCALID_CELL_WORKER_4, 3, 0
	setobjectxyperm LOCALID_CELL_OLD_MAN, 4, 0
	return

SH_Cells_OnWarp::
	map_script_2 VAR_SH_STORY, SH_ST_RED_DOOR, SH_Cells_EventScript_HidingTurn
	.2byte 0

SH_Cells_EventScript_HidingTurn::
	turnobject LOCALID_PLAYER, DIR_EAST
	end

SH_Cells_OnFrame::
	map_script_2 VAR_SH_STORY, SH_ST_FIRST_DAY, SH_Cells_EventScript_FirstDay
	map_script_2 VAR_SH_STORY, SH_ST_RED_DOOR, SH_Cells_EventScript_RedDoor
	map_script_2 VAR_SH_STORY, SH_ST_ALARM, SH_Cells_EventScript_Alarm
	.2byte 0

@ ---- SCENE 5: the first day
SH_Cells_EventScript_FirstDay::
	lockall
	delay 60
	msgbox SH_Cells_Text_OldMan1, MSGBOX_DEFAULT
	closemessage
	playse SE_EXIT
	clearflag FLAG_TEMP_3
	addobject LOCALID_CELL_LOCUS
	applymovement LOCALID_PLAYER, SH_Movement_FaceDown
	waitmovement 0
	call SH_Cells_EventScript_GateOpen
	special DrawWholeMapView
	playse SE_UNLOCK
	waitse
	applymovement LOCALID_CELL_LOCUS, SH_Cells_Movement_LocusIn
	waitmovement 0
	msgbox SH_Cells_Text_Locus1, MSGBOX_DEFAULT
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SH_Cells_Text_EmptyBall, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Locus2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CELL_LOCUS, SH_Cells_Movement_LocusOut
	waitmovement 0
	removeobject LOCALID_CELL_LOCUS
	playse SE_EXIT
	delay 40
	msgbox SH_Cells_Text_OldMan2, MSGBOX_DEFAULT
	closemessage
	playse SE_PIN
	clearflag FLAG_TEMP_2
	addobject LOCALID_CELL_GUARD
	applymovement LOCALID_CELL_GUARD, SH_Movement_FaceUp
	waitmovement 0
	msgbox SH_Cells_Text_Guard1, MSGBOX_DEFAULT
	closemessage
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 4
	callnative Script_RestoreMapColors
	removeobject LOCALID_CELL_GUARD
	msgbox SH_Cells_Text_FirstShift, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_TIME, SH_EVENING_VISITS
	setvar VAR_SH_STORY, SH_ST_EVENING_1
	fadescreenspeed FADE_FROM_BLACK, 4
	msgbox SH_Cells_Text_EveningHint, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

@ ---- SCENES 6, 7, 9: the evenings. Every visit costs 1 of 3; bond +1 a visit, +2 more for sharing your bread once an evening.
@ VAR_TEMP_5 to 8 = visits to worker 1-4 this evening, VAR_TEMP_9 = bread already shared (temp vars reset when the map reloads).

SH_Cells_EventScript_Worker1::
	lock
	faceplayer
	goto_if_eq VAR_SH_TIME, 0, SH_Cells_EventScript_TooTired
	goto_if_ge VAR_TEMP_5, 2, SH_Cells_EventScript_Asleep
	call SH_Cells_EventScript_Worker1Story
	addvar VAR_TEMP_5, 1
	addvar VAR_SH_BOND_1, 1
	setvar VAR_SH_BOND_LAST, 1
	call SH_Cells_EventScript_ShareBread
	call_if_eq VAR_RESULT, YES, SH_Cells_EventScript_Bread1
	goto SH_Cells_EventScript_TimePasses

SH_Cells_EventScript_Bread1::
	addvar VAR_SH_BOND_1, 2
	return

SH_Cells_EventScript_Worker1Story::
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_1, SH_Cells_EventScript_Worker1_E1
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_2, SH_Cells_EventScript_Worker1_E2
	playmoncry SPECIES_LAIRON, CRY_MODE_NORMAL
	goto_if_eq VAR_TEMP_5, 1, SH_Cells_EventScript_Worker1_E3b
	msgbox SH_Cells_Text_Lairon_E3a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker1_E3b::
	msgbox SH_Cells_Text_Lairon_E3b, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker1_E1::
	playmoncry SPECIES_ARON, CRY_MODE_WEAK
	goto_if_eq VAR_TEMP_5, 1, SH_Cells_EventScript_Worker1_E1b
	msgbox SH_Cells_Text_Aron_E1a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker1_E1b::
	msgbox SH_Cells_Text_Aron_E1b, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker1_E2::
	playmoncry SPECIES_ARON, CRY_MODE_NORMAL
	goto_if_eq VAR_TEMP_5, 1, SH_Cells_EventScript_Worker1_E2b
	msgbox SH_Cells_Text_Aron_E2a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker1_E2b::
	msgbox SH_Cells_Text_Aron_E2b, MSGBOX_DEFAULT
	return

SH_Cells_EventScript_Worker2::
	lock
	call_if_ne VAR_SH_STORY, SH_ST_EVENING_1, SH_Cells_EventScript_FacePlayer
	goto_if_eq VAR_SH_TIME, 0, SH_Cells_EventScript_TooTired
	goto_if_ge VAR_TEMP_6, 2, SH_Cells_EventScript_Asleep
	call SH_Cells_EventScript_Worker2Story
	addvar VAR_TEMP_6, 1
	addvar VAR_SH_BOND_2, 1
	setvar VAR_SH_BOND_LAST, 2
	call SH_Cells_EventScript_ShareBread
	call_if_eq VAR_RESULT, YES, SH_Cells_EventScript_Bread2
	goto SH_Cells_EventScript_TimePasses

SH_Cells_EventScript_FacePlayer::
	faceplayer
	return

SH_Cells_EventScript_Bread2::
	addvar VAR_SH_BOND_2, 2
	return

SH_Cells_EventScript_Worker2Story::
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_1, SH_Cells_EventScript_Worker2_E1
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_2, SH_Cells_EventScript_Worker2_E2
	playmoncry SPECIES_LUCARIO, CRY_MODE_NORMAL
	goto_if_eq VAR_TEMP_6, 1, SH_Cells_EventScript_Worker2_E3b
	msgbox SH_Cells_Text_Lucario_E3a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker2_E3b::
	msgbox SH_Cells_Text_Lucario_E3b, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker2_E1::
	playmoncry SPECIES_RIOLU, CRY_MODE_WEAK
	goto_if_eq VAR_TEMP_6, 1, SH_Cells_EventScript_Worker2_E1b
	msgbox SH_Cells_Text_Riolu_E1a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker2_E1b::
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SH_Cells_Text_Riolu_E1b, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker2_E2::
	playmoncry SPECIES_RIOLU, CRY_MODE_NORMAL
	goto_if_eq VAR_TEMP_6, 1, SH_Cells_EventScript_Worker2_E2b
	msgbox SH_Cells_Text_Riolu_E2a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker2_E2b::
	msgbox SH_Cells_Text_Riolu_E2b, MSGBOX_DEFAULT
	return

SH_Cells_EventScript_Worker3::
	lock
	faceplayer
	goto_if_eq VAR_SH_TIME, 0, SH_Cells_EventScript_TooTired
	goto_if_ge VAR_TEMP_7, 2, SH_Cells_EventScript_Asleep
	call SH_Cells_EventScript_Worker3Story
	addvar VAR_TEMP_7, 1
	addvar VAR_SH_BOND_3, 1
	setvar VAR_SH_BOND_LAST, 3
	call SH_Cells_EventScript_ShareBread
	call_if_eq VAR_RESULT, YES, SH_Cells_EventScript_Bread3
	goto SH_Cells_EventScript_TimePasses

SH_Cells_EventScript_Bread3::
	addvar VAR_SH_BOND_3, 2
	return

SH_Cells_EventScript_Worker3Story::
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_1, SH_Cells_EventScript_Worker3_E1
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_2, SH_Cells_EventScript_Worker3_E2
	playmoncry SPECIES_PUPITAR, CRY_MODE_NORMAL
	goto_if_eq VAR_TEMP_7, 1, SH_Cells_EventScript_Worker3_E3b
	msgbox SH_Cells_Text_Pupitar_E3a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker3_E3b::
	msgbox SH_Cells_Text_Pupitar_E3b, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker3_E1::
	playmoncry SPECIES_LARVITAR, CRY_MODE_WEAK
	goto_if_eq VAR_TEMP_7, 1, SH_Cells_EventScript_Worker3_E1b
	msgbox SH_Cells_Text_Larvitar_E1a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker3_E1b::
	msgbox SH_Cells_Text_Larvitar_E1b, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker3_E2::
	playmoncry SPECIES_LARVITAR, CRY_MODE_NORMAL
	goto_if_eq VAR_TEMP_7, 1, SH_Cells_EventScript_Worker3_E2b
	msgbox SH_Cells_Text_Larvitar_E2a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker3_E2b::
	msgbox SH_Cells_Text_Larvitar_E2b, MSGBOX_DEFAULT
	return

SH_Cells_EventScript_Worker4::
	lock
	faceplayer
	goto_if_eq VAR_SH_TIME, 0, SH_Cells_EventScript_TooTired
	goto_if_ge VAR_TEMP_8, 2, SH_Cells_EventScript_Asleep
	call SH_Cells_EventScript_Worker4Story
	addvar VAR_TEMP_8, 1
	addvar VAR_SH_BOND_4, 1
	setvar VAR_SH_BOND_LAST, 4
	call SH_Cells_EventScript_ShareBread
	call_if_eq VAR_RESULT, YES, SH_Cells_EventScript_Bread4
	goto SH_Cells_EventScript_TimePasses

SH_Cells_EventScript_Bread4::
	addvar VAR_SH_BOND_4, 2
	return

SH_Cells_EventScript_Worker4Story::
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_1, SH_Cells_EventScript_Worker4_E1
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_2, SH_Cells_EventScript_Worker4_E2
	playmoncry SPECIES_MEDICHAM, CRY_MODE_NORMAL
	goto_if_eq VAR_TEMP_8, 1, SH_Cells_EventScript_Worker4_E3b
	msgbox SH_Cells_Text_Medicham_E3a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker4_E3b::
	msgbox SH_Cells_Text_Medicham_E3b, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker4_E1::
	playmoncry SPECIES_MEDITITE, CRY_MODE_WEAK
	goto_if_eq VAR_TEMP_8, 1, SH_Cells_EventScript_Worker4_E1b
	msgbox SH_Cells_Text_Meditite_E1a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker4_E1b::
	msgbox SH_Cells_Text_Meditite_E1b, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker4_E2::
	playmoncry SPECIES_MEDITITE, CRY_MODE_NORMAL
	goto_if_eq VAR_TEMP_8, 1, SH_Cells_EventScript_Worker4_E2b
	msgbox SH_Cells_Text_Meditite_E2a, MSGBOX_DEFAULT
	return
SH_Cells_EventScript_Worker4_E2b::
	msgbox SH_Cells_Text_Meditite_E2b, MSGBOX_DEFAULT
	return

@ VAR_RESULT = YES if the bread was shared now
SH_Cells_EventScript_ShareBread::
	goto_if_eq VAR_TEMP_9, 1, SH_Cells_EventScript_NoBread
	msgbox SH_Cells_Text_ShareBread, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_Cells_EventScript_NoBread
	setvar VAR_TEMP_9, 1
	msgbox SH_Cells_Text_BreadShared, MSGBOX_DEFAULT
	setvar VAR_RESULT, YES
	return

SH_Cells_EventScript_NoBread::
	setvar VAR_RESULT, NO
	return

SH_Cells_EventScript_TimePasses::
	subvar VAR_SH_TIME, 1
	goto_if_ge VAR_SH_TIME, 1, SH_Cells_EventScript_VisitEnd
	playse SE_DING_DONG
	msgbox SH_Cells_Text_Bell, MSGBOX_DEFAULT
SH_Cells_EventScript_VisitEnd::
	closemessage
	release
	end

SH_Cells_EventScript_TooTired::
	msgbox SH_Cells_Text_TooTired, MSGBOX_DEFAULT
	release
	end

SH_Cells_EventScript_Asleep::
	msgbox SH_Cells_Text_Asleep, MSGBOX_DEFAULT
	release
	end

@ Talking to the old man is free. It is how the player learns the lore.
SH_Cells_EventScript_OldMan::
	lockall
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_1, SH_Cells_EventScript_OldManE1
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_2, SH_Cells_EventScript_OldManE2
	goto_if_ge VAR_SH_STORY, SH_ST_ALARM, SH_Cells_EventScript_OldManGone
	msgbox SH_Cells_Text_OldManE3, MSGBOX_DEFAULT
	releaseall
	end

SH_Cells_EventScript_OldManE1::
	msgbox SH_Cells_Text_OldManE1, MSGBOX_DEFAULT
	releaseall
	end

SH_Cells_EventScript_OldManE2::
	msgbox SH_Cells_Text_OldManE2, MSGBOX_DEFAULT
	releaseall
	end

SH_Cells_EventScript_OldManGone::
	msgbox SH_Cells_Text_OldManGone, MSGBOX_DEFAULT
	releaseall
	end

SH_Cells_EventScript_Rock::
	lockall
	msgbox SH_Cells_Text_Rock, MSGBOX_DEFAULT
	releaseall
	end

@ The bed ends the evening.
SH_Cells_EventScript_Bed::
	lockall
	goto_if_ge VAR_SH_STORY, SH_ST_ALARM, SH_Cells_EventScript_BedNever
	goto_if_eq VAR_SH_TIME, 0, SH_Cells_EventScript_Sleep
	msgbox SH_Cells_Text_BedEarly, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, SH_Cells_EventScript_Sleep
	closemessage
	releaseall
	end

SH_Cells_EventScript_BedNever::
	msgbox SH_Cells_Text_BedNever, MSGBOX_DEFAULT
	releaseall
	end

SH_Cells_EventScript_Sleep::
	closemessage
	fadescreenspeed FADE_TO_BLACK, 4
	setvar VAR_SH_TIME, SH_EVENING_VISITS
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_1, SH_Cells_EventScript_AfterE1
	goto_if_eq VAR_SH_STORY, SH_ST_EVENING_2, SH_Cells_EventScript_AfterE2
	call SH_EventScript_PickPartner
	setvar VAR_SH_STORY, SH_ST_ALARM
	delay 60
	goto SH_Cells_EventScript_BackToCell

SH_Cells_EventScript_AfterE1::
	msgbox SH_Cells_Text_Card8Months, MSGBOX_DEFAULT
	setvar VAR_SH_STORY, SH_ST_EVENING_2
SH_Cells_EventScript_BackToCell::
	closemessage
	warpsilent MAP_MAGMAW_CELLS, 52, 16
	waitstate
	releaseall
	end

SH_Cells_EventScript_AfterE2::
	msgbox SH_Cells_Text_CardRedDoor, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_STORY, SH_ST_RED_DOOR
	warpsilent MAP_MAGMAW_CELLS, 45, 35
	waitstate
	releaseall
	end

@ ---- SCENE 7: the red door
SH_Cells_EventScript_RedDoor::
	lockall
	playbgm MUS_SEALED_CHAMBER, FALSE
	clearflag FLAG_TEMP_5
	addobject LOCALID_CELL_OCTAVIAN
	applymovement LOCALID_CELL_OCTAVIAN, SH_Movement_FaceUp
	waitmovement 0
	delay 40
	msgbox SH_Cells_Text_Door1, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Octavian1, MSGBOX_DEFAULT
	playse SE_RG_DEOXYS_MOVE
	msgbox SH_Cells_Text_Deoxys1, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Octavian2, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Octavian3, MSGBOX_DEFAULT
	playse SE_RG_DEOXYS_MOVE
	msgbox SH_Cells_Text_Deoxys2, MSGBOX_DEFAULT
	playse SE_RG_DEOXYS_MOVE
	msgbox SH_Cells_Text_Deoxys3, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Octavian4, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CELL_OCTAVIAN, SH_Movement_FaceDown
	waitmovement 0
	msgbox SH_Cells_Text_Octavian5, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_6
	addobject LOCALID_CELL_VECTOR
	applymovement LOCALID_CELL_VECTOR, SH_Cells_Movement_VectorIn
	waitmovement 0
	msgbox SH_Cells_Text_Vector1, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Octavian6, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Vector2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CELL_OCTAVIAN, SH_Movement_FaceUp
	applymovement LOCALID_CELL_VECTOR, SH_Cells_Movement_VectorLooks
	waitmovement 0
	applymovement LOCALID_PLAYER, SH_Movement_Exclaim
	waitmovement 0
	msgbox SH_Cells_Text_Vector3, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_BLACK, 4
	delay 30
	msgbox SH_Cells_Text_Tell1, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Tell2, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Tell3, MSGBOX_DEFAULT
	closemessage
	delay 30
	playmoncry SPECIES_LUGIA, CRY_MODE_WEAK
	waitmoncry
	msgbox SH_Cells_Text_Tell4, MSGBOX_DEFAULT
	closemessage
	setflag FLAG_SH_ETERNAL_RAIN
	setvar VAR_SH_STORY, SH_ST_RAIN_SHOT
	warpsilent MAP_CLOUD_RIDGE, 45, 5
	waitstate
	releaseall
	end

@ ---- SCENE 10: the alarm
SH_Cells_EventScript_Alarm::
	lockall
	delay 60
	playse SE_M_EXPLOSION
	call SH_EventScript_Shake
	applymovement LOCALID_PLAYER, SH_Movement_Exclaim
	waitmovement 0
	playbgm MUS_MT_CHIMNEY, FALSE
	msgbox SH_Cells_Text_Alarm1, MSGBOX_DEFAULT
	playse SE_PC_ON
	msgbox SH_Cells_Text_TylerSpeaker, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_GuardsRun, MSGBOX_DEFAULT
	closemessage
	playse SE_PC_OFF
	delay 40
	call SH_EventScript_PartnerLocalId
	switch VAR_SH_PARTNER
	case 1, SH_Cells_EventScript_Free1
	case 2, SH_Cells_EventScript_Free2
	case 3, SH_Cells_EventScript_Free3
	case 4, SH_Cells_EventScript_Free4
SH_Cells_EventScript_Free1::
	playmoncry SPECIES_LAIRON, CRY_MODE_ENCOUNTER
	msgbox SH_Cells_Text_Free1, MSGBOX_DEFAULT
	goto SH_Cells_EventScript_AlarmGo
SH_Cells_EventScript_Free2::
	playmoncry SPECIES_LUCARIO, CRY_MODE_ENCOUNTER
	msgbox SH_Cells_Text_Free2, MSGBOX_DEFAULT
	goto SH_Cells_EventScript_AlarmGo
SH_Cells_EventScript_Free3::
	playmoncry SPECIES_PUPITAR, CRY_MODE_ENCOUNTER
	msgbox SH_Cells_Text_Free3, MSGBOX_DEFAULT
	goto SH_Cells_EventScript_AlarmGo
SH_Cells_EventScript_Free4::
	playmoncry SPECIES_MEDICHAM, CRY_MODE_ENCOUNTER
	msgbox SH_Cells_Text_Free4, MSGBOX_DEFAULT
SH_Cells_EventScript_AlarmGo::
	waitmoncry
	closemessage
	playse SE_BREAKABLE_DOOR
	call SH_Cells_EventScript_GateOpen
	special DrawWholeMapView
	waitse
	delay 20
	applymovement VAR_TEMP_3, SH_Cells_Movement_PartnerSteps
	applymovement LOCALID_PLAYER, SH_Cells_Movement_PlayerOut
	waitmovement 0
	playse SE_BREAKABLE_DOOR
	call SH_Cells_EventScript_OldManGateOpen
	special DrawWholeMapView
	waitse
	applymovement LOCALID_CELL_OLD_MAN, SH_Cells_Movement_OldManOut
	waitmovement 0
	msgbox SH_Cells_Text_OldManFree, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_4
	addobject LOCALID_CELL_TYLER
	applymovement LOCALID_CELL_TYLER, SH_Cells_Movement_TylerIn
	waitmovement 0
	applymovement LOCALID_PLAYER, SH_Movement_FaceLeft
	waitmovement 0
	fadeoutbgm 4
	delay 60
	msgbox SH_Cells_Text_Tyler1, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Tyler2, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Tyler3, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Tyler4, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_Tyler5, MSGBOX_DEFAULT
	playse SE_M_EXPLOSION
	call SH_EventScript_Shake
	playbgm MUS_MT_CHIMNEY, FALSE
	msgbox SH_Cells_Text_Tyler6, MSGBOX_DEFAULT
	msgbox SH_Cells_Text_OldManGo, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CELL_TYLER, SH_Cells_Movement_TylerOut
	waitmovement 0
	fadescreen FADE_TO_BLACK
	setvar VAR_SH_STORY, SH_ST_GET_BELT
	warpsilent MAP_MAGMAW_CELLS, 52, 21
	waitstate
	releaseall
	end

@ ---- SCENE 11: the belt (background event in the guard room)
SH_Cells_EventScript_Belt::
	lockall
	goto_if_ne VAR_SH_STORY, SH_ST_GET_BELT, SH_Cells_EventScript_BeltNothing
	fadeoutbgm 4
	msgbox SH_Cells_Text_Belt1, MSGBOX_DEFAULT
	clearflag FLAG_SH_PRISON
	setflag FLAG_SYS_POKEMON_GET
	special HealPlayerParty
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message SH_Cells_Text_Belt2
	waitmessage
	waitfanfare
	waitbuttonpress
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SH_Cells_Text_Belt3, MSGBOX_DEFAULT
	call_if_ne VAR_SH_LOST_ITEM, ITEM_NONE, SH_Cells_EventScript_LostItem
	closemessage
	callnative Script_KeepMapColors
	fadescreen FADE_TO_BLACK
	callnative Script_RestoreMapColors
	call SH_EventScript_PartnerLocalId
	setobjectxyperm VAR_TEMP_3, 15, 30
	addobject VAR_TEMP_3
	fadescreen FADE_FROM_BLACK
	applymovement LOCALID_PLAYER, SH_Movement_FaceRight
	applymovement VAR_TEMP_3, SH_Movement_FaceLeft
	waitmovement 0
	msgbox SH_Cells_Text_Join1, MSGBOX_DEFAULT
	callnative Script_SH_SetLevels  @ VAR_0x8002 = 3 below your level cap (50 after badge 5): too low for Pupitar to evolve at once
	switch VAR_SH_PARTNER
	case 2, SH_Cells_EventScript_Join2
	case 3, SH_Cells_EventScript_Join3
	case 4, SH_Cells_EventScript_Join4
	givemon SPECIES_LAIRON, VAR_0x8002, shinyMode=TRUE
	goto SH_Cells_EventScript_Joined
SH_Cells_EventScript_Join2::
	givemon SPECIES_LUCARIO, VAR_0x8002, shinyMode=TRUE
	goto SH_Cells_EventScript_Joined
SH_Cells_EventScript_Join3::
	givemon SPECIES_PUPITAR, VAR_0x8002, shinyMode=TRUE
	goto SH_Cells_EventScript_Joined
SH_Cells_EventScript_Join4::
	givemon SPECIES_MEDICHAM, VAR_0x8002, shinyMode=TRUE
SH_Cells_EventScript_Joined::
	@ There is always a free place in the party, because one Pokemon is gone.
	call_if_eq VAR_RESULT, MON_GIVEN_TO_PARTY, SH_Cells_EventScript_JoinColors
	playfanfare MUS_EVOLVED
	message SH_Cells_Text_Join2
	waitmessage
	waitfanfare
	waitbuttonpress
	closemessage
	removeobject VAR_TEMP_3
	setobjectxyperm VAR_TEMP_3, 0, 0  @ or it would come back as soon as the camera moves
	clearflag FLAG_TEMP_8
	setvar VAR_SH_STORY, SH_ST_RUN
	setvar VAR_SH_LOSSES, 0
	playbgm MUS_MT_CHIMNEY, FALSE
	msgbox SH_Cells_Text_RunHint, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SH_Cells_EventScript_JoinColors::
	setvar VAR_0x8004, PARTY_SIZE  @ = the last Pokemon in the party
	callnative Script_MakePartyMonSynthetic
	return

SH_Cells_EventScript_LostItem::
	bufferitemname STR_VAR_2, VAR_SH_LOST_ITEM
	msgbox SH_Cells_Text_LostItem, MSGBOX_DEFAULT
	giveitem VAR_SH_LOST_ITEM
	call_if_eq VAR_RESULT, FALSE, SH_Cells_EventScript_LostItemToPC
	setvar VAR_SH_LOST_ITEM, ITEM_NONE
	return

SH_Cells_EventScript_LostItemToPC::
	addpcitem VAR_SH_LOST_ITEM
	msgbox SH_Cells_Text_LostItemPC, MSGBOX_DEFAULT
	return

@ Two guards who keep the player on this floor (gone on the alarm night), and what the stairs say after that
SH_Cells_EventScript_StairsGuard::
	msgbox SH_Cells_Text_StairsGuard, MSGBOX_NPC
	end

SH_Cells_EventScript_LadderGuard::
	msgbox SH_Cells_Text_LadderGuard, MSGBOX_NPC
	end

SH_Cells_EventScript_Stairs::
	lockall
	msgbox SH_Cells_Text_Stairs, MSGBOX_DEFAULT
	releaseall
	end

SH_Cells_EventScript_BeltNothing::
	msgbox SH_Cells_Text_BeltNothing, MSGBOX_DEFAULT
	releaseall
	end

SH_Cells_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_34, SH_Cells_Text_Grunt1Intro, SH_Cells_Text_Grunt1Defeat
	msgbox SH_Cells_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

SH_Cells_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_35, SH_Cells_Text_Grunt2Intro, SH_Cells_Text_Grunt2Defeat
	msgbox SH_Cells_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

@ Coord event in the dug-out room behind cell six
SH_Cells_EventScript_Hole::
	lockall
	msgbox SH_Cells_Text_Hole, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_STORY, SH_ST_PIER
	setvar VAR_SH_LOSSES, 0
	setrespawn HEAL_LOCATION_MAGMAW
	special HealPlayerParty  @ Shadow Lugia comes right after the two guards
	warp MAP_MAGMAW, 32, 50
	waitstate
	releaseall
	end

SH_Cells_EventScript_HoleNoBelt::
	lockall
	msgbox SH_Cells_Text_HoleNoBelt, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, SH_Movement_WalkDown
	waitmovement 0
	releaseall
	end

SH_Movement_FaceUp:
	face_up
	step_end

SH_Movement_FaceLeft:
	face_left
	step_end

SH_Movement_FaceRight:
	face_right
	step_end

SH_Movement_WalkDown:
	walk_down
	step_end

SH_Cells_Movement_LocusIn:
	walk_slow_up
	walk_slow_up
	walk_slow_up
	step_end

SH_Cells_Movement_LocusOut:
	face_down
	delay_16
	walk_slow_down
	walk_slow_down
	walk_slow_down
	step_end

SH_Cells_Movement_VectorIn:
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

SH_Cells_Movement_VectorLooks:
	walk_down
	delay_16
	face_left
	delay_16
	delay_16
	step_end

SH_Cells_Movement_PartnerSteps:
	walk_right
	face_left
	step_end

SH_Cells_Movement_PlayerOut:
	delay_16
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

SH_Cells_Movement_OldManOut:
	walk_slow_down
	walk_slow_down
	face_right
	step_end

SH_Cells_Movement_TylerIn:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	emote_exclamation_mark
	delay_16
	delay_16
	walk_slow_up
	face_right
	step_end

SH_Cells_Movement_TylerOut:
	walk_fast_down
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

SH_Cells_Text_WakeUp:
	.string "…\p"
	.string "Heat. Smoke. A long, low rumble,\n"
	.string "deep under the floor.$"

SH_Cells_Text_OldMan1:
	.string "OLD MAN: Awake? Good. You slept\n"
	.string "three days.\p"
	.string "Don't look for a door. This is\n"
	.string "MAGMAW. The ferry skips it.\p"
	.string "Six in the morning to six at\n"
	.string "night, we dig for HELIX.$"

SH_Cells_Text_Locus1:
	.string "LOCUS: …I shouldn't be here.\p"
	.string "This was on the floor of the lab.\n"
	.string "It belongs to you.$"

SH_Cells_Text_EmptyBall:
	.string "LOCUS put a POKé BALL in your\n"
	.string "hand. It weighs almost nothing.\p"
	.string "It was your {STR_VAR_1}'s.$"

SH_Cells_Text_Locus2:
	.string "LOCUS: Twenty years I have studied\n"
	.string "genes. Not one is for that.\p"
	.string "We buried it by the sea. Properly.\n"
	.string "I made sure of it.$"

SH_Cells_Text_OldMan2:
	.string "OLD MAN: Huh. That one never\n"
	.string "comes down here.\p"
	.string "Hold on to that ball, kid. They\n"
	.string "take everything else.$"

SH_Cells_Text_Guard1:
	.string "GUARD: On your feet, number six!\n"
	.string "You haul rocks with the runts.$"

SH_Cells_Text_FirstShift:
	.string "You carried rocks until your hands\n"
	.string "stopped hurting.\p"
	.string "Four small POKéMON worked beside\n"
	.string "you. Their colors were all wrong.$"

SH_Cells_Text_EveningHint:
	.string "Six o'clock. The guards let you\n"
	.string "stretch your legs until the bell.\p"
	.string "You have a piece of bread, and\n"
	.string "a little time.$"

SH_Cells_Text_Aron_E1a:
	.string "ARON is hiding behind a crate,\n"
	.string "chewing on an old nail.\p"
	.string "You sit down beside it. After a\n"
	.string "while, it stops shaking.$"

SH_Cells_Text_Aron_E1b:
	.string "ARON pushes the nail over to you.\p"
	.string "You pretend to take a bite.\n"
	.string "It looks very proud.$"

SH_Cells_Text_Aron_E2a:
	.string "ARON has eaten a guard's belt\n"
	.string "buckle, his keys and his cup.\p"
	.string "It saved you the handle.$"

SH_Cells_Text_Aron_E2b:
	.string "You tap a song on the pipe.\n"
	.string "ARON taps it back with its head.\p"
	.string "Tock. Tock-tock. Tock.$"

SH_Cells_Text_Lairon_E3a:
	.string "LAIRON is too big to hide behind\n"
	.string "the crate now. It still tries.\p"
	.string "It carries your rocks when the\n"
	.string "guards look away.$"

SH_Cells_Text_Lairon_E3b:
	.string "Tock. Tock-tock. Tock.\p"
	.string "LAIRON starts the song first now.$"

SH_Cells_Text_Riolu_E1a:
	.string "RIOLU stares at the wall. It does\n"
	.string "not turn around.\p"
	.string "You stare at the wall together.$"

SH_Cells_Text_Riolu_E1b:
	.string "RIOLU puts a paw on the empty\n"
	.string "ball of your {STR_VAR_1}.\p"
	.string "It seems to know everything.\n"
	.string "It leans against your arm.$"

SH_Cells_Text_Riolu_E2a:
	.string "RIOLU lifts its ears. Seconds\n"
	.string "later, a guard walks in.\p"
	.string "It always knows. Now it always\n"
	.string "tugs your sleeve, too.$"

SH_Cells_Text_Riolu_E2b:
	.string "You practice punches together,\n"
	.string "without a sound.\p"
	.string "You are terrible at it.\n"
	.string "RIOLU is very patient.$"

SH_Cells_Text_Lucario_E3a:
	.string "RIOLU became LUCARIO in the night.\n"
	.string "It stood guard at your cell.\p"
	.string "It looks at you as if to say:\n"
	.string "we don't stare at walls anymore.$"

SH_Cells_Text_Lucario_E3b:
	.string "LUCARIO closes its eyes and points\n"
	.string "at the sea.\p"
	.string "Somebody out there is angry, and\n"
	.string "getting closer. It smiles.$"

SH_Cells_Text_Larvitar_E1a:
	.string "LARVITAR eats dirt. It looks at\n"
	.string "you. It eats more dirt.\p"
	.string "It does not go away, though.$"

SH_Cells_Text_Larvitar_E1b:
	.string "LARVITAR brings you a red stone\n"
	.string "and waits.\p"
	.string "You say thank you. It runs off to\n"
	.string "find a bigger one.$"

SH_Cells_Text_Larvitar_E2a:
	.string "LARVITAR has started eating the\n"
	.string "rock in the corner of your cell.\p"
	.string "You hang your blanket over the\n"
	.string "hole. Nobody has to know.$"

SH_Cells_Text_Larvitar_E2b:
	.string "LARVITAR falls asleep on your\n"
	.string "feet. It is as heavy as a stove.\p"
	.string "You don't move for an hour.$"

SH_Cells_Text_Pupitar_E3a:
	.string "PUPITAR can hardly move in its\n"
	.string "hard new shell.\p"
	.string "You carry its rocks today. You\n"
	.string "think it is embarrassed.$"

SH_Cells_Text_Pupitar_E3b:
	.string "A cold draft comes from the hole\n"
	.string "in the corner of your cell.\p"
	.string "It smells like the sea.\n"
	.string "PUPITAR hums, very pleased.$"

SH_Cells_Text_Meditite_E1a:
	.string "MEDITITE sits very still on one\n"
	.string "leg, eyes closed.\p"
	.string "You try it, too. You fall over.\n"
	.string "One of its eyes opens.$"

SH_Cells_Text_Meditite_E1b:
	.string "MEDITITE breathes in. It breathes\n"
	.string "out. You do the same.\p"
	.string "For one minute, there is no\n"
	.string "mountain and no cell.$"

SH_Cells_Text_Meditite_E2a:
	.string "MEDITITE gave its dinner to a sick\n"
	.string "worker again.\p"
	.string "You call it stubborn. It bows, as\n"
	.string "if that was a compliment.$"

SH_Cells_Text_Meditite_E2b:
	.string "You can stand on one leg for a\n"
	.string "whole minute now.\p"
	.string "MEDITITE claps. Twice.\n"
	.string "That is a lot, for MEDITITE.$"

SH_Cells_Text_Medicham_E3a:
	.string "MEDICHAM dances slowly in the\n"
	.string "light of the lava.\p"
	.string "Even the guards forget to shout.$"

SH_Cells_Text_Medicham_E3b:
	.string "MEDICHAM puts its hand on your\n"
	.string "forehead.\p"
	.string "You dream of home that night. It\n"
	.string "is the first good dream here.$"

SH_Cells_Text_ShareBread:
	.string "You still have your bread.\n"
	.string "Share it?$"

SH_Cells_Text_BreadShared:
	.string "It eats half, and pushes the other\n"
	.string "half back to you.$"

SH_Cells_Text_Bell:
	.string "The bell! Everybody back to the\n"
	.string "cells.$"

SH_Cells_Text_TooTired:
	.string "The bell has rung. You can hardly\n"
	.string "keep your eyes open.$"

SH_Cells_Text_Asleep:
	.string "It is fast asleep.\n"
	.string "You let it dream.$"

SH_Cells_Text_BedEarly:
	.string "There is still a little time until\n"
	.string "the bell. Go to sleep now?$"

SH_Cells_Text_BedNever:
	.string "You are never sleeping in that\n"
	.string "bed again.$"

SH_Cells_Text_OldManE1:
	.string "OLD MAN: Know what those four are?\n"
	.string "HELIX shinies that didn't sell.\p"
	.string "Each one was somebody's partner.\n"
	.string "Taken, painted, thrown out.\p"
	.string "Be good to them, kid. They forgot\n"
	.string "what that feels like.$"

SH_Cells_Text_OldManE2:
	.string "OLD MAN: I taught history once.\n"
	.string "I asked HELIX one question.\p"
	.string "A company that rich, why does it\n"
	.string "dig in a volcano all night?\p"
	.string "The next day, I had a shovel.$"

SH_Cells_Text_OldManE3:
	.string "OLD MAN: Still raining out there.\n"
	.string "The new guards bring it in on\l"
	.string "their boots.\p"
	.string "Over a year now. Whole harbors\n"
	.string "are under water, they say.\p"
	.string "And HELIX sells the umbrellas.$"

SH_Cells_Text_OldManGone:
	.string "The cell is empty. Good.$"

SH_Cells_Text_Rock:
	.string "Solid rock. Far too heavy to move\n"
	.string "with bare hands.$"

SH_Cells_Text_Card8Months:
	.string "Days turned into weeks.\p"
	.string "EIGHT MONTHS LATER$"

SH_Cells_Text_CardRedDoor:
	.string "That night, the guards wake you.\n"
	.string "Barrels for the red door. Now.$"

SH_Cells_Text_Door1:
	.string "Someone is here. You freeze behind\n"
	.string "the barrels.$"

SH_Cells_Text_Octavian1:
	.string "OCTAVIAN: Four thousand sold this\n"
	.string "year. One in every town.\p"
	.string "…Yes. I know. It isn't enough.$"

SH_Cells_Text_Deoxys1:
	.string "…MORE COLORS. MORE EYES.$"

SH_Cells_Text_Octavian2:
	.string "OCTAVIAN: They all think it is\n"
	.string "about money. GENE counts it.\p"
	.string "CODON stacks it. Let them.$"

SH_Cells_Text_Octavian3:
	.string "OCTAVIAN: Every shiny we sell has\n"
	.string "one drop of you inside, DEOXYS.$"

SH_Cells_Text_Deoxys2:
	.string "…EVERY DROP SEES. EVERY DROP\n"
	.string "LEARNS. EVERY DROP COMES HOME.$"

SH_Cells_Text_Deoxys3:
	.string "…SOON WE ARE PERFECT.\n"
	.string "SOON WE ARE EVERYTHING.$"

SH_Cells_Text_Octavian4:
	.string "OCTAVIAN: Soon we are perfect.\n"
	.string "Soon we are everything.$"

SH_Cells_Text_Octavian5:
	.string "OCTAVIAN: …Did I say that?\n"
	.string "Or did you?$"

SH_Cells_Text_Vector1:
	.string "VECTOR: Sir. Voice scan: two\n"
	.string "speakers. Humans: one.$"

SH_Cells_Text_Octavian6:
	.string "OCTAVIAN: Delete that.$"

SH_Cells_Text_Vector2:
	.string "VECTOR: …Deleted.$"

SH_Cells_Text_Vector3:
	.string "VECTOR: Behind barrels: one\n"
	.string "heartbeat.\p"
	.string "…Not logged.$"

SH_Cells_Text_Tell1:
	.string "You tell the OLD MAN everything,\n"
	.string "in a whisper, through the wall.$"

SH_Cells_Text_Tell2:
	.string "OLD MAN: So the money is only the\n"
	.string "bait. People pay to carry it home.\p"
	.string "And the BOSS isn't the boss.$"

SH_Cells_Text_Tell3:
	.string "OLD MAN: The old stones speak of a\n"
	.string "thing that fell from the sky.\p"
	.string "One guardian put it to sleep.\n"
	.string "LUGIA.\p"
	.string "If I were that thing, I know whom\n"
	.string "I would go after first.$"

SH_Cells_Text_Tell4:
	.string "Far away, something cried out.\p"
	.string "That night, it began to rain.$"

SH_Cells_Text_Alarm1:
	.string "The whole mountain shakes!\n"
	.string "Half of the lights go out.$"

SH_Cells_Text_TylerSpeaker:
	.string "SPEAKER: Krrk… Is this on?\n"
	.string "HEY! HELIX!\p"
	.string "I just parked a ship in your\n"
	.string "front door! Come and get me!$"

SH_Cells_Text_GuardsRun:
	.string "Boots, shouting, running.\n"
	.string "The guards are gone.\p"
	.string "You know that voice.$"

SH_Cells_Text_Free1:
	.string "Tock. Tock-tock. Tock.\p"
	.string "LAIRON stands in the dark. There\n"
	.string "is a bite in the beam gate.$"

SH_Cells_Text_Free2:
	.string "A blue light in the dark: LUCARIO!\p"
	.string "It holds out a hand to you. It\n"
	.string "knew this night was coming.$"

SH_Cells_Text_Free3:
	.string "Boom! The beam gate flies right\n"
	.string "out of the wall.\p"
	.string "PUPITAR rolls out of the dust,\n"
	.string "humming.$"

SH_Cells_Text_Free4:
	.string "The beam gate bends like grass.\n"
	.string "Behind it stands MEDICHAM.\p"
	.string "It bows. Then it points at the\n"
	.string "way out.$"

SH_Cells_Text_OldManFree:
	.string "The others have broken the next\n"
	.string "gate already!\p"
	.string "OLD MAN: Ha! Six years down here.\n"
	.string "And my knees hurt TONIGHT?!$"

SH_Cells_Text_Tyler1:
	.string "TYLER: …$"

SH_Cells_Text_Tyler2:
	.string "TYLER: You look awful.\p"
	.string "You… You're alive. You idiot.\n"
	.string "You're really alive.$"

SH_Cells_Text_Tyler3:
	.string "TYLER: Two years! I turned over\n"
	.string "every rock in this stupid sea!\p"
	.string "They all told me you ran away.\n"
	.string "I told them you don't run.\p"
	.string "I tried to make you run since we\n"
	.string "were six. You never did.$"

SH_Cells_Text_Tyler4:
	.string "TYLER: I was wrong about you.\n"
	.string "All those years. All of it.\p"
	.string "There. I said it. If you tell\n"
	.string "anyone, I'll lock you back in.$"

SH_Cells_Text_Tyler5:
	.string "TYLER: What? Where did I get a\n"
	.string "ship? …None of your business.$"

SH_Cells_Text_Tyler6:
	.string "TYLER: Guard room, down the hall!\n"
	.string "Your POKéMON are in there.\p"
	.string "Get them! I'll keep the stairs\n"
	.string "busy. I'm good at being annoying.$"

SH_Cells_Text_OldManGo:
	.string "OLD MAN: The hole in your cell\n"
	.string "goes to the shore. We'll go ahead!\p"
	.string "The little ones know the way.\n"
	.string "They dug it.$"

SH_Cells_Text_Belt1:
	.string "Your belt hangs on a hook, between\n"
	.string "an umbrella and a coffee cup.$"

SH_Cells_Text_Belt2:
	.string "You got your POKéMON back!$"

SH_Cells_Text_Belt3:
	.string "Every ball starts to shake. They\n"
	.string "never stopped waiting for you.\p"
	.string "One place on the belt is empty.\p"
	.string "You put the ball of your\n"
	.string "{STR_VAR_1} back where it belongs.$"

SH_Cells_Text_LostItem:
	.string "Its {STR_VAR_2} is still\n"
	.string "in the drawer.$"

SH_Cells_Text_LostItemPC:
	.string "Your BAG is full. You will find it\n"
	.string "in your PC at home.$"

SH_Cells_Text_Join1:
	.string "{STR_VAR_2} did not go ahead with\n"
	.string "the others.\p"
	.string "It sits down next to you, just\n"
	.string "like every evening.$"

SH_Cells_Text_Join2:
	.string "{STR_VAR_2} joined you!$"

SH_Cells_Text_RunHint:
	.string "Back to your cell, and out through\n"
	.string "the hole. Hurry!$"

SH_Cells_Text_BeltNothing:
	.string "Umbrellas. Coffee cups.\n"
	.string "Nothing of yours.$"

SH_Cells_Text_Grunt1Intro:
	.string "Number six is loose! Back in your\n"
	.string "cell!$"

SH_Cells_Text_Grunt1Defeat:
	.string "Two years without one battle, and\n"
	.string "you still…?!$"

SH_Cells_Text_Grunt1Post:
	.string "Go. I didn't see you.\n"
	.string "I never liked this job.$"

SH_Cells_Text_Grunt2Intro:
	.string "Nobody leaves MAGMAW!\n"
	.string "It's in my contract!$"

SH_Cells_Text_Grunt2Defeat:
	.string "I should have read the rest of\n"
	.string "that contract.$"

SH_Cells_Text_Grunt2Post:
	.string "CODON just woke it up. The thing\n"
	.string "outside. I'd stay in here.$"

SH_Cells_Text_StairsGuard:
	.string "Nobody goes up. Stretch your legs\n"
	.string "down here, number six.$"

SH_Cells_Text_LadderGuard:
	.string "The ladder? Ha! Nice try,\n"
	.string "number six.$"

SH_Cells_Text_Stairs:
	.string "Shouts and crashes from above.\n"
	.string "TYLER keeps them very busy.\p"
	.string "The way out is the hole in your\n"
	.string "cell!$"

SH_Cells_Text_Hole:
	.string "Two years. You take one last look\n"
	.string "back. Then you crawl.$"

SH_Cells_Text_HoleNoBelt:
	.string "The sea! But your POKéMON are\n"
	.string "still in the guard room.$"

@ ============================================================ SCENE 8: the rain begins (one shot at the Cloud Ridge shrine)
@ The rain itself comes from C: FLAG_SH_ETERNAL_RAIN = thunderstorm on every outdoor map (SetSavedWeatherFromCurrMapHeader).
@ The player is hidden: this is a camera shot.

SH_CloudRidge_OnWarp::
	map_script_2 VAR_SH_STORY, SH_ST_RAIN_SHOT, SH_CloudRidge_EventScript_HidePlayer
	.2byte 0

SH_CloudRidge_EventScript_HidePlayer::
	callnative Script_SH_Daytime
	hideobjectat LOCALID_PLAYER, MAP_CLOUD_RIDGE
	end

SH_CloudRidge_OnFrame::
	map_script_2 VAR_SH_STORY, SH_ST_RAIN_SHOT, SH_CloudRidge_EventScript_RainShot
	.2byte 0

SH_CloudRidge_EventScript_RainShot::
	lockall
	playbgm MUS_ABNORMAL_WEATHER, FALSE
	delay 90
	applymovement LOCALID_CLOUD_RIDGE_KEEPER, SH_Movement_FaceUp
	waitmovement 0
	msgbox SH_CloudRidge_Text_Keeper1, MSGBOX_DEFAULT
	closemessage
	playse SE_M_HEAL_BELL
	waitse
	delay 60
	msgbox SH_CloudRidge_Text_Keeper2, MSGBOX_DEFAULT
	closemessage
	delay 30
	fadescreenspeed FADE_TO_BLACK, 6
	msgbox SH_CloudRidge_Text_Card, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_TIME, SH_EVENING_VISITS
	setvar VAR_SH_STORY, SH_ST_EVENING_3
	warpsilent MAP_MAGMAW_CELLS, 52, 16
	waitstate
	releaseall
	end

@ Party and PC were full on the day of the fight: LUGIA waits at the shrine until there is room.
SH_CloudRidge_EventScript_LugiaWaits::
	msgbox SH_CloudRidge_Text_Waits, MSGBOX_DEFAULT
	callnative Script_SH_SetLevels
	givemon SPECIES_LUGIA_SHADOW, VAR_0x8001
	copyvar VAR_0x8002, VAR_RESULT
	goto_if_eq VAR_0x8002, MON_CANT_GIVE, SH_CloudRidge_EventScript_StillNoRoom
	closemessage
	clearflag FLAG_SH_LUGIA_WAITS
	playmoncry SPECIES_LUGIA, CRY_MODE_NORMAL
	waitmoncry
	playfanfare MUS_EVOLVED
	message SH_Magmaw_Text_Caught
	waitmessage
	waitfanfare
	waitbuttonpress
	call_if_eq VAR_0x8002, MON_GIVEN_TO_PC, SH_CloudRidge_EventScript_WaitedToPC
	closemessage
	release
	end

SH_CloudRidge_EventScript_WaitedToPC::
	msgbox SH_Magmaw_Text_ToPC, MSGBOX_DEFAULT
	return

SH_CloudRidge_EventScript_StillNoRoom::
	msgbox SH_CloudRidge_Text_NoRoom, MSGBOX_DEFAULT
	release
	end

SH_CloudRidge_Text_Waits:
	.string "KEEPER: It came back to us.\n"
	.string "It sits in the clouds and hums.\p"
	.string "I think it is waiting for you.$"

SH_CloudRidge_Text_NoRoom:
	.string "KEEPER: But you have no room for\n"
	.string "it, not even in your PC.\p"
	.string "Go and make some. It will wait.$"

SH_CloudRidge_Text_Keeper1:
	.string "KEEPER: Nine days of rain…\n"
	.string "LUGIA, why don't you answer?\p"
	.string "I ring the bell every morning.\n"
	.string "I will ring it again.$"

SH_CloudRidge_Text_Keeper2:
	.string "KEEPER: …No song. Only the rain.\p"
	.string "Old friend, what have they done\n"
	.string "to you?$"

SH_CloudRidge_Text_Card:
	.string "The rain did not stop. Not that\n"
	.string "month. Not that year.\p"
	.string "TWO YEARS AFTER THE TOWER$"

@ ============================================================ SCENE 12b: flashback, how they broke Lugia
@ Small lab map with OBJ_EVENT_GFX_DEOXYS_CHAMBER. Objects: Octavian, Codon, Vector, Lugia (OBJ_EVENT_GFX_SPECIES(LUGIA)),
@ Shadow Lugia on the same tile (OBJ_EVENT_GFX_SPECIES(LUGIA_SHADOW)) hidden by FLAG_TEMP_2. Player hidden = camera.

SH_Flashback_OnTransition::
	setflag FLAG_TEMP_2
	end

SH_Flashback_OnWarp::
	map_script_2 VAR_SH_STORY, SH_ST_FLASHBACK, SH_Flashback_EventScript_HidePlayer
	.2byte 0

SH_Flashback_EventScript_HidePlayer::
	hideobjectat LOCALID_PLAYER, MAP_HELIX_LAB_FLASHBACK
	end

SH_Flashback_OnFrame::
	map_script_2 VAR_SH_STORY, SH_ST_FLASHBACK, SH_Flashback_EventScript_Scene
	.2byte 0

SH_Flashback_EventScript_Scene::
	lockall
	playbgm MUS_SEALED_CHAMBER, FALSE
	delay 40
	msgbox SH_Flashback_Text_Vector1, MSGBOX_DEFAULT
	msgbox SH_Flashback_Text_Codon1, MSGBOX_DEFAULT
	playmoncry SPECIES_LUGIA, CRY_MODE_WEAK
	waitmoncry
	msgbox SH_Flashback_Text_Vector2, MSGBOX_DEFAULT
	msgbox SH_Flashback_Text_Octavian1, MSGBOX_DEFAULT
	playse SE_RG_DEOXYS_MOVE
	msgbox SH_Flashback_Text_Deoxys, MSGBOX_DEFAULT
	msgbox SH_Flashback_Text_Octavian2, MSGBOX_DEFAULT
	closemessage
	playse SE_THUNDER
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_WHITE, 2
	callnative Script_RestoreMapColors
	removeobject LOCALID_FLASHBACK_LUGIA
	clearflag FLAG_TEMP_2
	addobject LOCALID_FLASHBACK_SHADOW
	fadescreenspeed FADE_FROM_WHITE, 2
	waitse
	playmoncry SPECIES_LUGIA_SHADOW, CRY_MODE_ROAR_1
	waitmoncry
	msgbox SH_Flashback_Text_Vector3, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_WHITE, 4
	setvar VAR_SH_STORY, SH_ST_LUGIA
	warpsilent MAP_MAGMAW, 32, 54
	waitstate
	releaseall
	end

SH_Flashback_Text_Vector1:
	.string "VECTOR: Shrine data complete. The\n"
	.string "song of LUGIA: copied.\p"
	.string "We played it under the sea for\n"
	.string "nine days.$"

SH_Flashback_Text_Codon1:
	.string "CODON: And it came. It thought\n"
	.string "somebody was calling for help.$"

SH_Flashback_Text_Vector2:
	.string "VECTOR: It will not obey. It is a\n"
	.string "guardian. Give it one drop?$"

SH_Flashback_Text_Octavian1:
	.string "OCTAVIAN: One drop, yes. Like the\n"
	.string "others.$"

SH_Flashback_Text_Deoxys:
	.string "…NO. THIS ONE HURT US.\n"
	.string "GIVE IT EVERYTHING.$"

SH_Flashback_Text_Octavian2:
	.string "OCTAVIAN: …Give it everything.$"

SH_Flashback_Text_Vector3:
	.string "VECTOR: Warning. Rain on every\n"
	.string "island. End of rain: unknown.$"

@ ============================================================ SCENE 12: Shadow Lugia at the pier of Magmaw
@ New objects at the end of the list: Tyler (31,54) FLAG_TEMP_2, Codon (36,54) FLAG_TEMP_3,
@ Shadow Lugia (32,58) on the pier FLAG_TEMP_4, OBJ_EVENT_GFX_SPECIES(LUGIA_SHADOW).

SH_Magmaw_OnTransition::
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	call_if_eq VAR_SH_STORY, SH_ST_PIER, SH_Magmaw_EventScript_ShowTyler
	call_if_eq VAR_SH_STORY, SH_ST_LUGIA, SH_Magmaw_EventScript_ShowAll
	call_if_eq VAR_SH_STORY, SH_ST_LUGIA_RETRY, SH_Magmaw_EventScript_ShowTylerLugia
	return

SH_Magmaw_EventScript_ShowAll::
	clearflag FLAG_TEMP_3
SH_Magmaw_EventScript_ShowTylerLugia::
	clearflag FLAG_TEMP_4
SH_Magmaw_EventScript_ShowTyler::
	callnative Script_SH_Daytime
	clearflag FLAG_TEMP_2
	return

@ Coming back from the flashback the player faces the pier; the two people who normally stand here are not in the scene.
SH_Magmaw_OnWarp::
	map_script_2 VAR_SH_STORY, SH_ST_PIER, SH_Magmaw_EventScript_HideLocals
	map_script_2 VAR_SH_STORY, SH_ST_LUGIA, SH_Magmaw_EventScript_HideLocals
	map_script_2 VAR_SH_STORY, SH_ST_LUGIA_RETRY, SH_Magmaw_EventScript_HideLocals
	.2byte 0

SH_Magmaw_EventScript_HideLocals::
	turnobject LOCALID_PLAYER, DIR_SOUTH
	hideobjectat LOCALID_MAGMAW_DESERTER, MAP_MAGMAW
	hideobjectat LOCALID_MAGMAW_BOATMAN, MAP_MAGMAW
	end

SH_Magmaw_OnFrame::
	map_script_2 VAR_SH_FINALE, SHF_ST_CAMP, SHF_Magmaw_EventScript_Landing	@ raid
	map_script_2 VAR_SH_FINALE, SHF_ST_DAWN, SHF_Magmaw_EventScript_Dawn	@ raid
	map_script_2 VAR_SH_STORY, SH_ST_PIER, SH_Magmaw_EventScript_Pier
	map_script_2 VAR_SH_STORY, SH_ST_LUGIA, SH_Magmaw_EventScript_Lugia
	map_script_2 VAR_SH_STORY, SH_ST_LUGIA_RETRY, SH_Magmaw_EventScript_LugiaAgain
	.2byte 0

SH_Magmaw_EventScript_Pier::
	lockall
	applymovement LOCALID_PLAYER, SH_Magmaw_Movement_PlayerToPier
	waitmovement 0
	applymovement LOCALID_MAGMAW_TYLER, SH_Movement_FaceRight
	waitmovement 0
	msgbox SH_Magmaw_Text_Tyler1, MSGBOX_DEFAULT
	closemessage
	fadeoutbgm 4
	playse SE_THUNDER
	call SH_EventScript_Shake
	playmoncry SPECIES_LUGIA_SHADOW, CRY_MODE_ENCOUNTER
	waitmoncry
	playbgm MUS_RAYQUAZA_APPEARS, FALSE
	playse SE_THUNDER2
	callnative Script_SH_KeepColors
	fadescreenspeed FADE_TO_WHITE, 0
	clearflag FLAG_TEMP_4
	addobject LOCALID_MAGMAW_LUGIA
	clearflag FLAG_TEMP_3
	addobject LOCALID_MAGMAW_CODON
	callnative Script_SH_RestoreColors
	fadescreenspeed FADE_FROM_WHITE, 1
	call SH_EventScript_Shake
	applymovement LOCALID_PLAYER, SH_Movement_Exclaim
	applymovement LOCALID_MAGMAW_TYLER, SH_Movement_Exclaim
	waitmovement 0
	call SH_Magmaw_EventScript_CameraDown
	msgbox SH_Magmaw_Text_Tyler2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_MAGMAW_CODON, SH_Movement_FaceLeft
	applymovement LOCALID_PLAYER, SH_Movement_FaceRight
	waitmovement 0
	msgbox SH_Magmaw_Text_Codon1, MSGBOX_DEFAULT
	msgbox SH_Magmaw_Text_Codon2, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_WHITE, 4
	special RemoveCameraObject
	setvar VAR_SH_STORY, SH_ST_FLASHBACK
	warpsilent MAP_HELIX_LAB_FLASHBACK, 7, 14
	waitstate
	releaseall
	end

SH_Magmaw_EventScript_Lugia::
	lockall
	playbgm MUS_RAYQUAZA_APPEARS, FALSE
	call SH_Magmaw_EventScript_CameraDown
	msgbox SH_Magmaw_Text_Codon3, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_MAGMAW_CODON, SH_Magmaw_Movement_CodonLeaves
	waitmovement 0
	removeobject LOCALID_MAGMAW_CODON
	msgbox SH_Magmaw_Text_Tyler3, MSGBOX_DEFAULT
	msgbox SH_Magmaw_Text_Eyes, MSGBOX_DEFAULT
	closemessage
	call SH_Magmaw_EventScript_CameraUp
	@ From here a loss brings the player back to the short version.
	setvar VAR_SH_STORY, SH_ST_LUGIA_RETRY
	goto SH_Magmaw_EventScript_LugiaBattle

SH_Magmaw_EventScript_LugiaAgain::
	lockall
	applymovement LOCALID_PLAYER, SH_Magmaw_Movement_PlayerToPier
	waitmovement 0
	call SH_Magmaw_EventScript_CameraDown
	addvar VAR_SH_LOSSES, 1  @ from the second loss on, Script_SH_SetLevels makes LUGIA weaker
	msgbox SH_Magmaw_Text_Again, MSGBOX_DEFAULT
	call_if_ge VAR_SH_LOSSES, 2, SH_Magmaw_EventScript_LugiaTires
	closemessage
	call SH_Magmaw_EventScript_CameraUp

@ The fight. Same recipe as EventScript_ApexDeoxysBattle (data/scripts/apex_deoxys.inc): balls and running are blocked,
@ it must faint, then it is given to the player without a ball. A loss is a normal whiteout, which clears both block flags.
SH_Magmaw_EventScript_LugiaBattle::
	callnative Script_SH_SetLevels  @ VAR_0x8000 = level of the boss, VAR_0x8001 = your level cap (53 after badge 5)
	setflag FLAG_NO_CATCHING
	setflag FLAG_NO_RUNNING
	playmoncry SPECIES_LUGIA_SHADOW, CRY_MODE_ENCOUNTER
	waitmoncry
	seteventmon SPECIES_LUGIA_SHADOW, 1
	createmon 1, 0, SPECIES_LUGIA_SHADOW, VAR_0x8000, nature=NATURE_MODEST, abilityNum=0, hpEv=252, atkEv=0, defEv=0, speedEv=6, spAtkEv=252, spDefEv=0, hpIv=31, atkIv=31, defIv=31, speedIv=31, spAtkIv=31, spDefIv=31, move1=MOVE_SHADOW_BLAST, move2=MOVE_SHADOW_STORM, move3=MOVE_AEROBLAST, move4=MOVE_RECOVER
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_NO_CATCHING
	clearflag FLAG_NO_RUNNING
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, SH_Magmaw_EventScript_LugiaWon
	@ any other way out of the battle (it should not happen): fight on
	goto SH_Magmaw_EventScript_LugiaBattle

SH_Magmaw_EventScript_LugiaTires::
	msgbox SH_Magmaw_Text_Tires, MSGBOX_DEFAULT
	return

SH_Magmaw_EventScript_LugiaWon::
	setvar VAR_SH_STORY, SH_ST_HOME
	fadeoutbgm 4
	call SH_Magmaw_EventScript_CameraDown
	msgbox SH_Magmaw_Text_Won1, MSGBOX_DEFAULT
	playmoncry SPECIES_LUGIA, CRY_MODE_NORMAL
	waitmoncry
	msgbox SH_Magmaw_Text_Won2, MSGBOX_DEFAULT
	closemessage
	callnative Script_SH_SetLevels
	givemon SPECIES_LUGIA_SHADOW, VAR_0x8001
	copyvar VAR_0x8002, VAR_RESULT
	setflag FLAG_SH_CAUGHT_LUGIA
	callnative Script_SH_KeepColors
	fadescreenspeed FADE_TO_WHITE, 4
	removeobject LOCALID_MAGMAW_LUGIA
	special RemoveCameraObject
	clearflag FLAG_SH_ETERNAL_RAIN
	callnative Script_SH_RestoreColors
	fadescreenspeed FADE_FROM_WHITE, 4
	switch VAR_0x8002
	case MON_GIVEN_TO_PC, SH_Magmaw_EventScript_LugiaToPC
	case MON_CANT_GIVE, SH_Magmaw_EventScript_LugiaWaits
	playfanfare MUS_EVOLVED
	message SH_Magmaw_Text_Caught
	waitmessage
	waitfanfare
	waitbuttonpress
	goto SH_Magmaw_EventScript_RainStops

SH_Magmaw_EventScript_LugiaToPC::
	playfanfare MUS_EVOLVED
	message SH_Magmaw_Text_Caught
	waitmessage
	waitfanfare
	waitbuttonpress
	msgbox SH_Magmaw_Text_ToPC, MSGBOX_DEFAULT
	goto SH_Magmaw_EventScript_RainStops

@ Party and all PC boxes full: SH_CloudRidge_EventScript_LugiaWaits gives it to you later.
SH_Magmaw_EventScript_LugiaWaits::
	setflag FLAG_SH_LUGIA_WAITS
	msgbox SH_Magmaw_Text_Waits, MSGBOX_DEFAULT

@ The weather changes on the visible screen: under a white fade the dark of the rain would stay.
SH_Magmaw_EventScript_RainStops::
	closemessage
	setweather WEATHER_SUNNY
	doweather
	delay 120
	playbgm MUS_RG_SLOW_PALLET, FALSE
	msgbox SH_Magmaw_Text_RainStops, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, SH_Movement_FaceLeft
	waitmovement 0
	msgbox SH_Magmaw_Text_Tyler4, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_BLACK, 4
	msgbox SH_Magmaw_Text_BoatHome, MSGBOX_DEFAULT
	closemessage
	setflag FLAG_SH_HELIX_RULE
	setrespawn HEAL_LOCATION_CELADON_CITY  @ = Lumara City
	warpsilent MAP_LUMARA_CITY, 49, 59
	waitstate
	releaseall
	end

@ LUGIA stands on the pier below you: the camera moves two tiles down, or the text box would cover it.
SH_Magmaw_EventScript_CameraDown::
	special SpawnCameraObject
	applymovement LOCALID_CAMERA, SH_Magmaw_Movement_CameraDown
	waitmovement LOCALID_CAMERA
	return

SH_Magmaw_EventScript_CameraUp::
	applymovement LOCALID_CAMERA, SH_Magmaw_Movement_CameraUp
	waitmovement LOCALID_CAMERA
	special RemoveCameraObject
	return

SH_Magmaw_Movement_CameraDown:
	walk_down
	walk_down
	step_end

SH_Magmaw_Movement_CameraUp:
	walk_up
	walk_up
	step_end

SH_Magmaw_Movement_PlayerToPier:
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

SH_Magmaw_Movement_CodonLeaves:
	walk_up
	walk_up
	walk_up
	step_end

SH_Magmaw_Text_Tyler1:
	.string "TYLER: There you are! Everybody's\n"
	.string "on the ship.\p"
	.string "The old guy won't stop singing.\n"
	.string "Let's get out of h…$"

SH_Magmaw_Text_Tyler2:
	.string "TYLER: What IS that?!\p"
	.string "…No. Those wings. That's LUGIA.\n"
	.string "What did they do to it?$"

SH_Magmaw_Text_Codon1:
	.string "CODON: Two years of quiet. And one\n"
	.string "loud boy ruins it.$"

SH_Magmaw_Text_Codon2:
	.string "CODON: The guardian of MAREA.\n"
	.string "The best thing we ever made.\p"
	.string "Let me tell you how it was done.$"

SH_Magmaw_Text_Codon3:
	.string "CODON: It has been crying ever\n"
	.string "since. That is all the rain is.\p"
	.string "SHADOW LUGIA. Nobody leaves\n"
	.string "this island.$"

SH_Magmaw_Text_Tyler3:
	.string "TYLER: My team's done. They fought\n"
	.string "the whole staircase.\p"
	.string "It has to be you, {PLAYER}.\p"
	.string "…It was always going to be you.\n"
	.string "Go on!$"

SH_Magmaw_Text_Eyes:
	.string "Behind the shadow, two eyes look\n"
	.string "at you.\p"
	.string "It isn't angry.\n"
	.string "It is asking for help.$"

SH_Magmaw_Text_Again:
	.string "TYLER: It's still blocking the\n"
	.string "ship! Come on, one more time!$"

SH_Magmaw_Text_Tires:
	.string "TYLER: Look at it! It gets weaker\n"
	.string "every time. Don't stop now!$"

SH_Magmaw_Text_Won1:
	.string "Something dark runs off its wings\n"
	.string "like black rain. The scars stay.\p"
	.string "LUGIA lies still. Then it lifts\n"
	.string "its head.$"

SH_Magmaw_Text_Won2:
	.string "A deep, low song. It hasn't been\n"
	.string "heard in MAREA for over a year.\p"
	.string "LUGIA bows its head to you.$"

SH_Magmaw_Text_Caught:
	.string "SHADOW LUGIA chose to go with\n"
	.string "{PLAYER}!$"

SH_Magmaw_Text_ToPC:
	.string "Your party is full, so it was sent\n"
	.string "to your PC.$"

SH_Magmaw_Text_Waits:
	.string "You have no room for it. LUGIA\n"
	.string "turns toward CLOUD RIDGE.\p"
	.string "It will wait for you at the\n"
	.string "shrine.$"

SH_Magmaw_Text_RainStops:
	.string "One last drop falls on the planks.\p"
	.string "Then, for the first time in over a\n"
	.string "year, the sun comes out.$"

SH_Magmaw_Text_Tyler4:
	.string "TYLER: …\p"
	.string "You stopped the rain. You just…\n"
	.string "You stopped the RAIN.\p"
	.string "Get on the ship before I say\n"
	.string "something nice.$"

SH_Magmaw_Text_BoatHome:
	.string "The ship called at every island.\p"
	.string "At every pier, somebody was\n"
	.string "waiting. A girl. An old couple.\p"
	.string "The colors were wrong. Nobody\n"
	.string "cared. They ran to each other.\p"
	.string "One by one, your friends went\n"
	.string "home.\p"
	.string "The one beside you stayed.$"

@ ============================================================ SCENE 13: Lumara, owned by Helix
@ New object at the end: Tyler (48,59), FLAG_TEMP_2.

SH_Lumara_OnTransition::
	setflag FLAG_TEMP_2
	call_if_eq VAR_SH_STORY, SH_ST_HOME, SH_Lumara_EventScript_ShowTyler
	return

SH_Lumara_EventScript_ShowTyler::
	callnative Script_SH_Daytime
	clearflag FLAG_TEMP_2
	return

SH_Lumara_OnFrame::
	map_script_2 VAR_SH_STORY, SH_ST_HOME, SH_Lumara_EventScript_Home
	.2byte 0

SH_Lumara_EventScript_Home::
	lockall
	delay 40
	playse SE_DING_DONG
	waitse
	msgbox SH_Lumara_Text_Speaker, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_LUMARA_TYLER, SH_Movement_FaceRight
	applymovement LOCALID_PLAYER, SH_Movement_FaceLeft
	waitmovement 0
	msgbox SH_Lumara_Text_Tyler1, MSGBOX_DEFAULT
	msgbox SH_Lumara_Text_Tyler2, MSGBOX_DEFAULT
	msgbox SH_Lumara_Text_Tyler3, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_LUMARA_TYLER, SH_Lumara_Movement_TylerStops
	waitmovement 0
	msgbox SH_Lumara_Text_Tyler4, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_LUMARA_TYLER, SH_Lumara_Movement_TylerLeaves
	waitmovement 0
	removeobject LOCALID_LUMARA_TYLER
	setvar VAR_SH_STORY, SH_ST_DONE
	setmainquest MAIN_QUEST_GYM_6
	releaseall
	end

SH_Lumara_Movement_TylerStops:
	walk_up
	walk_up
	walk_up
	delay_16
	delay_16
	face_down
	step_end

SH_Lumara_Movement_TylerLeaves:
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end

SH_Lumara_Text_Speaker:
	.string "SPEAKER: Good morning, LUMARA!\n"
	.string "This is GENE from HELIX.\p"
	.string "The sun is back, thanks to HELIX!\n"
	.string "The sun fee is due on Friday.$"

SH_Lumara_Text_Tyler1:
	.string "TYLER: Hear that? Welcome home.\p"
	.string "While it rained, people went\n"
	.string "broke. HELIX bought everything.\p"
	.string "Shops. Harbors. Whole streets.\n"
	.string "All paid for with shiny money.$"

SH_Lumara_Text_Tyler2:
	.string "TYLER: And that thing behind the\n"
	.string "red door is in every shiny?\p"
	.string "Nobody will believe two kids.\n"
	.string "Not against HELIX.$"

SH_Lumara_Text_Tyler3:
	.string "TYLER: But they listen to someone\n"
	.string "with eight badges. They have to.\p"
	.string "You've got five. CLOUD RIDGE is\n"
	.string "next. Straight north.$"

SH_Lumara_Text_Tyler4:
	.string "TYLER: Hey. I've got somewhere\n"
	.string "to be.\p"
	.string "Don't you dare get caught again,\n"
	.string "loser.$"

@ ============================================================ gyms 6 and 7 wait until you are home again
SH_EventScript_TobiasWaits::
	msgbox SH_Text_TobiasWaits, MSGBOX_NPC
	end

SH_EventScript_VenessaWaits::
	msgbox SH_Text_VenessaWaits, MSGBOX_NPC
	end

SH_Text_TobiasWaits:
	.string "TOBIAS: Your mind is not here. It\n"
	.string "is in that tower in LUMARA.\p"
	.string "HELIX. The keycard. Finish that\n"
	.string "first, then come back to me.$"

SH_Text_VenessaWaits:
	.string "VENESSA: Not yet, traveler.\p"
	.string "HELIX sends its poachers from the\n"
	.string "tower in LUMARA. You have the key.\p"
	.string "Use it. Then I will fight you.$"

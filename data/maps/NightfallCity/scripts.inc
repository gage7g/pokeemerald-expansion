NightfallCity_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SHF_NightfallCity_OnTransition	@ raid
	.byte 0

NightfallCity_EventScript_TownSign::
	msgbox NightfallCity_Text_TownSign, MSGBOX_SIGN
	end

NightfallCity_Text_TownSign:
	.string "NOXLIGHT CITY\n"
	.string "A HELIX COMMUNITY\p"
	.string "Under it, scratched out:\n"
	.string "“Harbor of a thousand lamps.”$"

NightfallCity_EventScript_GymSign::
	msgbox NightfallCity_Text_GymSign, MSGBOX_SIGN
	end

NightfallCity_Text_GymSign:
	.string "NOXLIGHT CITY POKéMON GYM\n"
	.string "LEADER: ???\p"
	.string "Stay out of the light.$"

NightfallCity_EventScript_ShopSign::
	msgbox NightfallCity_Text_ShopSign, MSGBOX_SIGN
	end

NightfallCity_Text_ShopSign:
	.string "HELIX MARKET STREET\n"
	.string "One owner. One price. Ours.$"

NightfallCity_EventScript_ShrineSign::
	msgbox NightfallCity_Text_ShrineSign, MSGBOX_SIGN
	end

NightfallCity_Text_ShrineSign:
	.string "OLD TIDE SHRINE\n"
	.string "Closed by order of HELIX.\p"
	.string "People still leave flowers at\n"
	.string "the hedge.$"

NightfallCity_EventScript_DockSign::
	msgbox NightfallCity_Text_DockSign, MSGBOX_SIGN
	end

NightfallCity_Text_DockSign:
	.string "HELIX DOCKS\n"
	.string "Workers only. No resting.$"

NightfallCity_EventScript_ShopDoor::
	msgbox NightfallCity_Text_ShopDoor, MSGBOX_SIGN
	end

NightfallCity_Text_ShopDoor:
	.string "It's locked. A note says:\p"
	.string "“HELIX members shop first.\n"
	.string "Everyone else: tomorrow.”$"

NightfallCity_EventScript_CafeDoor::
	msgbox NightfallCity_Text_CafeDoor, MSGBOX_SIGN
	end

NightfallCity_Text_CafeDoor:
	.string "CAFE\n"
	.string "One cup per worker per shift.$"

NightfallCity_EventScript_Boards::
	msgbox NightfallCity_Text_Boards, MSGBOX_SIGN
	end

NightfallCity_Text_Boards:
	.string "The windows are boarded up.\p"
	.string "A faded sign says BAKERY.$"

NightfallCity_EventScript_TowerGuard::
	msgbox NightfallCity_Text_TowerGuard, MSGBOX_NPC
	end

NightfallCity_Text_TowerGuard:
	.string "HELIX TOWER is closed to\n"
	.string "visitors. Smile and move on.$"

NightfallCity_EventScript_TowerGuard2::
	msgbox NightfallCity_Text_TowerGuard2, MSGBOX_NPC
	end

NightfallCity_Text_TowerGuard2:
	.string "Every town on the mainland\n"
	.string "flies our banner now.\p"
	.string "Two years. That's all it took.$"

NightfallCity_EventScript_Patrol::
	msgbox NightfallCity_Text_Patrol, MSGBOX_NPC
	end

NightfallCity_Text_Patrol:
	.string "No standing around! Standing\n"
	.string "around costs 50 a minute.\p"
	.string "…I don't make the rules.$"

NightfallCity_EventScript_DockGuard::
	msgbox NightfallCity_Text_DockGuard, MSGBOX_NPC
	end

NightfallCity_Text_DockGuard:
	.string "These crates hold shinies for\n"
	.string "rich folks. Hands off!$"

NightfallCity_EventScript_Docker::
	msgbox NightfallCity_Text_Docker, MSGBOX_NPC
	end

NightfallCity_Text_Docker:
	.string "Load, unload, load, unload.\p"
	.string "I haven't seen the sun since\n"
	.string "I signed that contract.$"

NightfallCity_EventScript_Docker2::
	msgbox NightfallCity_Text_Docker2, MSGBOX_NPC
	end

NightfallCity_Text_Docker2:
	.string "Psst. A grunt dropped some\n"
	.string "shiny gadget by the bollards,\l"
	.string "at the edge of the dock.\p"
	.string "I didn't see it. You didn't\n"
	.string "hear it.$"

NightfallCity_EventScript_Sailor::
	msgbox NightfallCity_Text_Sailor, MSGBOX_NPC
	end

NightfallCity_Text_Sailor:
	.string "This freighter sails at dawn.\n"
	.string "It never says where to.\p"
	.string "Whole crews come back pale\n"
	.string "and won't say a word.$"

NightfallCity_EventScript_ShrineLady::
	msgbox NightfallCity_Text_ShrineLady, MSGBOX_NPC
	end

NightfallCity_Text_ShrineLady:
	.string "We prayed to LUGIA here, for\n"
	.string "safe boats and calm seas.\p"
	.string "HELIX locked the garden. They\n"
	.string "can't lock up a prayer.$"

NightfallCity_EventScript_Boy::
	msgbox NightfallCity_Text_Boy, MSGBOX_NPC
	end

NightfallCity_Text_Boy:
	.string "I'm counting the lit windows\n"
	.string "in the tower.\p"
	.string "They never, ever turn off.$"

NightfallCity_EventScript_Shopper::
	msgbox NightfallCity_Text_Shopper, MSGBOX_NPC
	end

NightfallCity_Text_Shopper:
	.string "I've been in line since noon.\p"
	.string "The POTIONS cost triple, but\n"
	.string "where else can I go?$"

NightfallCity_EventScript_CafeMan::
	msgbox NightfallCity_Text_CafeMan, MSGBOX_NPC
	end

NightfallCity_Text_CafeMan:
	.string "Zzz… huh? Third shift already?$"

NightfallCity_EventScript_Sleepy::
	msgbox NightfallCity_Text_Sleepy, MSGBOX_NPC
	end

NightfallCity_Text_Sleepy:
	.string "Everyone here has two jobs.\n"
	.string "Both of them are HELIX.$"

NightfallCity_EventScript_Office::
	msgbox NightfallCity_Text_Office, MSGBOX_NPC
	end

NightfallCity_Text_Office:
	.string "The new GYM LEADER? Nobody has\n"
	.string "seen a face. Not even HELIX.\p"
	.string "All I know is that HELIX hates\n"
	.string "whoever it is. Ha!$"

NightfallCity_EventScript_Fisher::
	msgbox NightfallCity_Text_Fisher, MSGBOX_NPC
	end

NightfallCity_Text_Fisher:
	.string "The islet out there is the\n"
	.string "only place with no cameras.\p"
	.string "You'd have to SURF, though.$"

NightfallCity_EventScript_OldMan::
	msgbox NightfallCity_Text_OldMan, MSGBOX_NPC
	end

NightfallCity_Text_OldMan:
	.string "These three houses are all\n"
	.string "that's left of the old town.\p"
	.string "They keep offering me money.\n"
	.string "I keep my front door.$"

NightfallCity_EventScript_Challenger::
	msgbox NightfallCity_Text_Challenger, MSGBOX_NPC
	end

NightfallCity_Text_Challenger:
	.string "I got caught by a spotlight\n"
	.string "and thrown out. Again!\p"
	.string "Flip a switch and the YELLOW\n"
	.string "and BLUE lights trade places.$"

NightfallCity_EventScript_Whisper::
	msgbox NightfallCity_Text_Whisper, MSGBOX_NPC
	end

NightfallCity_Text_Whisper:
	.string "Are you a friend of the tide?\p"
	.string "Then look behind the red boxes\n"
	.string "on the dock, between the two\l"
	.string "warehouses. Mind the crates.$"

NightfallCity_EventScript_ItemIslet::
	finditem ITEM_ABILITY_CAPSULE
	end

NightfallCity_EventScript_RadioPart::
	lock
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message NightfallCity_Text_RadioPart
	waitfanfare
	waitmessage
	waitbuttonpress
	closemessage
	removeobject VAR_LAST_TALKED
	setflag FLAG_NIGHTFALL_FOUND_RADIO_PART
	release
	end

NightfallCity_Text_RadioPart:
	.string "You found a RADIO CRYSTAL\n"
	.string "behind the bollard!\p"
	.string "It hums very quietly.$"

@ ---- raid (dev_scripts/gen4/story_raid.py), keep this block at the end of the file
SHF_NightfallCity_OnTransition:
	call SHF_Noxlight_Setup
	end

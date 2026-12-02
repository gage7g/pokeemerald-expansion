Drakeshire_MapScripts::
	.byte 0

Drakeshire_EventScript_TownSign::
	msgbox Drakeshire_Text_TownSign, MSGBOX_SIGN
	end

Drakeshire_Text_TownSign:
	.string "DRAKESHIRE\n"
	.string "Home of the dragon clan.$"

Drakeshire_EventScript_GymSign::
	msgbox Drakeshire_Text_GymSign, MSGBOX_SIGN
	end

Drakeshire_Text_GymSign:
	.string "DRAKESHIRE POKéMON GYM\n"
	.string "LEADER: VENESSA\l"
	.string "Heir of the dragon clan!$"

Drakeshire_EventScript_Keeper::
	msgbox Drakeshire_Text_Keeper, MSGBOX_NPC
	end

Drakeshire_Text_Keeper:
	.string "This lake is the dragons'\n"
	.string "sanctuary. Nobody may harm them.\p"
	.string "HELIX poachers came last month.\n"
	.string "VENESSA chased them all off!$"

Drakeshire_EventScript_ClanMember::
	msgbox Drakeshire_Text_ClanMember, MSGBOX_NPC
	end

Drakeshire_Text_ClanMember:
	.string "VENESSA will lead our clan one\n"
	.string "day. She guards the sanctuary\l"
	.string "with her life.$"

Drakeshire_EventScript_Kid::
	msgbox Drakeshire_Text_Kid, MSGBOX_NPC
	end

Drakeshire_Text_Kid:
	.string "When I grow up I'm gonna ride\n"
	.string "a dragon over the whole sea!$"


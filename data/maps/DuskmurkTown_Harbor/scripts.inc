DuskmurkTown_Harbor_MapScripts::
	.byte 0

DuskmurkTown_Harbor_EventScript_Sailor::
	lock
	faceplayer
	msgbox DuskmurkTown_Harbor_Text_Sail, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, DuskmurkTown_Harbor_EventScript_Stay
	msgbox DuskmurkTown_Harbor_Text_AllAboard
	closemessage
	warp MAP_TIDEMARK_TOWN_HARBOR, 8, 5
	waitstate
	release
	end

DuskmurkTown_Harbor_EventScript_Stay::
	msgbox DuskmurkTown_Harbor_Text_Stay
	release
	end

DuskmurkTown_Harbor_Text_Sail:
	.string "Want to sail back to TIDEMARK?$"

DuskmurkTown_Harbor_Text_AllAboard:
	.string "All aboard! Next stop, TIDEMARK!$"

DuskmurkTown_Harbor_Text_Stay:
	.string "Come back anytime.$"

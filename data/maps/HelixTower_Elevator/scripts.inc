HelixTower_Elevator_MapScripts::
	.byte 0

HelixTower_Elevator_EventScript_Panel::
	lockall
	copyvar VAR_0x8005, VAR_ELEVATOR_FLOOR
	special DrawElevatorCurrentFloorWindow
	message gText_WantWhichFloor
	waitmessage
	dynmultipush HelixTower_Elevator_Text_4F, 3
	dynmultipush HelixTower_Elevator_Text_3F, 2
	dynmultipush HelixTower_Elevator_Text_2F, 1
	dynmultipush HelixTower_Elevator_Text_1F, 0
	checkitem ITEM_CARD_KEY
	goto_if_eq VAR_RESULT, FALSE, HelixTower_Elevator_EventScript_Menu
	dynmultipush HelixTower_Elevator_Text_B4F, 4
HelixTower_Elevator_EventScript_Menu::
	dynmultipush HelixTower_Elevator_Text_Exit, 5
	dynmultistack 0, 0, FALSE, 6, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	copyvar VAR_TEMP_1, VAR_RESULT
	special CloseElevatorCurrentFloorWindow
	closemessage
	switch VAR_TEMP_1
	case 0, HelixTower_Elevator_EventScript_To1F
	case 1, HelixTower_Elevator_EventScript_To2F
	case 2, HelixTower_Elevator_EventScript_To3F
	case 3, HelixTower_Elevator_EventScript_To4F
	case 4, HelixTower_Elevator_EventScript_ToB4F
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_To1F::
	goto_if_eq VAR_ELEVATOR_FLOOR, 4, HelixTower_Elevator_EventScript_Exit
	setdynamicwarp MAP_HELIX_TOWER_1F, 255, 26, 2
	setvar VAR_0x8006, 4
	call HelixTower_Elevator_EventScript_Move
	setvar VAR_ELEVATOR_FLOOR, 4
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_To2F::
	goto_if_eq VAR_ELEVATOR_FLOOR, 5, HelixTower_Elevator_EventScript_Exit
	setdynamicwarp MAP_HELIX_TOWER_2F, 255, 30, 2
	setvar VAR_0x8006, 5
	call HelixTower_Elevator_EventScript_Move
	setvar VAR_ELEVATOR_FLOOR, 5
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_To3F::
	goto_if_not_defeated TRAINER_SUPER_NERD_ZAC, HelixTower_Elevator_EventScript_NoPass3F
	goto_if_eq VAR_ELEVATOR_FLOOR, 6, HelixTower_Elevator_EventScript_Exit
	setdynamicwarp MAP_HELIX_TOWER_3F, 255, 29, 2
	setvar VAR_0x8006, 6
	call HelixTower_Elevator_EventScript_Move
	setvar VAR_ELEVATOR_FLOOR, 6
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_To4F::
	goto_if_not_defeated TRAINER_SUPER_NERD_LESLIE, HelixTower_Elevator_EventScript_NoPass4F
	goto_if_eq VAR_ELEVATOR_FLOOR, 7, HelixTower_Elevator_EventScript_Exit
	setdynamicwarp MAP_HELIX_TOWER_4F, 255, 27, 2
	setvar VAR_0x8006, 7
	call HelixTower_Elevator_EventScript_Move
	setvar VAR_ELEVATOR_FLOOR, 7
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_ToB4F::
	goto_if_ge VAR_SH_STORY, SH_ST_CODON_BEATEN, SH_Tower_EventScript_PanelDead	@ capture
	goto_if_eq VAR_ELEVATOR_FLOOR, 0, HelixTower_Elevator_EventScript_Exit
	goto_if_unset FLAG_HELIX_TOWER_LIFT_UNLOCKED, HelixTower_Elevator_EventScript_Locked
	specialvar VAR_RESULT, CountPartyNonEggMons
	goto_if_lt VAR_RESULT, 2, HelixTower_Elevator_EventScript_TooFew
	playse SE_CARD
	waitse
	msgbox HelixTower_Elevator_Text_Card, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HelixTower_Elevator_EventScript_Exit
	goto_if_eq VAR_ELEVATOR_FLOOR, 0, HelixTower_Elevator_EventScript_Exit
	setdynamicwarp MAP_HELIX_TOWER_B4F, 255, 6, 30
	setvar VAR_0x8006, 0
	call HelixTower_Elevator_EventScript_Move
	setvar VAR_ELEVATOR_FLOOR, 0
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_Move::
	closemessage
	copyvar VAR_0x8005, VAR_ELEVATOR_FLOOR
	waitse
	special AnimateElevator
	waitstate
	return

HelixTower_Elevator_EventScript_NoPass3F::
	msgbox HelixTower_Elevator_Text_NoPass3F
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_NoPass4F::
	msgbox HelixTower_Elevator_Text_NoPass4F
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_Locked::
	playse SE_FAILURE
	waitse
	msgbox HelixTower_Elevator_Text_Locked
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_TooFew::
	msgbox HelixTower_Elevator_Text_TooFew
	goto HelixTower_Elevator_EventScript_Exit

HelixTower_Elevator_EventScript_Exit::
	closemessage
	releaseall
	end

HelixTower_Elevator_Text_4F:
	.string "4F EXECUTIVES$"

HelixTower_Elevator_Text_3F:
	.string "3F COLOR LAB$"

HelixTower_Elevator_Text_2F:
	.string "2F SALES$"

HelixTower_Elevator_Text_1F:
	.string "1F SHOWROOM$"

HelixTower_Elevator_Text_B4F:
	.string "KEYCARD SLOT$"

HelixTower_Elevator_Text_Exit:
	.string "EXIT$"

HelixTower_Elevator_Text_NoPass3F:
	.string "3F needs a pass from the manager\n"
	.string "of the sales floor.$"

HelixTower_Elevator_Text_NoPass4F:
	.string "4F needs a pass from the chief\n"
	.string "of the color lab.$"

HelixTower_Elevator_Text_Locked:
	.string "The keycard fits, but the panel\n"
	.string "flashes red:\p"
	.string "“LOWER LEVEL LOCKED FROM THE\n"
	.string "VICE PRESIDENT'S DESK.”$"

HelixTower_Elevator_Text_TooFew:
	.string "Something down there makes your\n"
	.string "neck prickle.\p"
	.string "Better not go with fewer than\n"
	.string "two POKéMON.$"

HelixTower_Elevator_Text_Card:
	.string "A button without a number lights\n"
	.string "up at the very bottom.\p"
	.string "Go down?$"

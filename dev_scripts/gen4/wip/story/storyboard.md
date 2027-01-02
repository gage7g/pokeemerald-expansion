# Shining Helix: central story part, storyboard (approved; IN THE GAME)
Live files: data/scripts/story_capture.inc, src/helix_story.c, dev_scripts/gen4/story_capture.py. scenes.inc and placeholders.h here are only the old draft.
Short version of script.md for whoever writes the parts before and after. Full dialogue: script.md. Code: scenes.inc (not hooked in).
D = decided by the owner. P = proposed by me, may still change.

| # | Place | What happens | |
|---|---|---|---|
| 1 | Lumara, Helix tower elevator | After badge 5 the player uses the keycard on the elevator panel and goes to the secret lab floor. Needs 2+ Pokemon that are not eggs. | D |
| 2 | Hidden lab | Codon alone. "Upstairs we sell shinies. Down here, we make them." Battle, player wins. | D |
| 3 | Hidden lab | Codon asks: which partner do you trust the most? The player picks one from the party and is not told why. | D (that it is Codon who asks: P) |
| 4 | Hidden lab | Locus, Gene and Vector step out of the elevator. Vector jams the Poke Balls. "Your name is at the top of our list." Black screen. The chosen ball opens by itself; the Pokemon stands between them and the player and dies. Not shown. Locus stops it. Codon: nobody touches this one again, take them to Magmaw. | D (jammed balls, Locus's doubt: P) |
| 5 | Magmaw, cell six | Player wakes. An OLD MAN in cell five (used to teach history). Locus brings the empty ball: "We buried it by the sea." | P |
| 6 | Cells, evening 1 | Bond part: 3 visits an evening with four worker Pokemon (failed shinies, once somebody's partners): Aron, Riolu, Larvitar, Meditite. No menu. | D (which four, and visits: P) |
| 7 | Cells, 8 months later: evening 2, then the red door | Player overhears Octavian talking to Deoxys behind the red door. | D (staging: P) |
| 8 | Cloud Ridge shrine | One shot: the keeper rings the bell, no answer, rain does not stop. | D (staging: P) |
| 9 | Cells, 2 years after the tower: evening 3 | Workers have grown: Lairon, Lucario, Pupitar, Medicham. | P |
| 10 | Cells, alarm | Tyler crashes a ship into the front door. The most bonded Pokemon frees the player. Tyler arrives, apologises badly. | D (lines: P) |
| 11 | Guard room, corridor, hole | Player gets party, bag and the lost Pokemon's item back. The most bonded one joins. Two grunts. Out through the hole behind cell six. | D |
| 12 | Magmaw pier | Shadow Lugia lands with Codon. Flashback: Helix copied Lugia's song, called it, and Deoxys had everything poured into it. Boss fight, it faints, joins without a ball, rain stops. | D |
| 13 | Ship, then Lumara pier | The workers and prisoners go home (told in text). Helix owns the towns: "the sun fee is due on Friday". Tyler leaves for "somewhere to be". Next: gym 6. | D (lines: P) |

## What is true when this part ends
- Badges: 5. Party: one Pokemon gone for good, one worker Pokemon new, Shadow Lugia new (party or PC).
- Rain over. Helix owns shops, harbors, streets. The people blame the rain on nature and thank Helix.
- The player and Tyler KNOW: every synthetic shiny carries a drop of Deoxys; what it sees and learns goes back to Deoxys; Octavian is steered by it. They have no proof.
- The player does NOT know that Tyler is the gym 8 leader. Hints only: where did he get a ship, "somewhere to be".
- Still free: Octavian, Codon, Gene, Locus, Vector. Deoxys is still behind the red door on Magmaw.

## Threads left open for the ending (use or drop)
- Octavian repeats Deoxys word for word and asks "Did I say that? Or did you?"
- Deoxys wants to be "perfect" and "everything" (leads to the Apex form).
- Vector logs "two speakers, humans: one", obeys the order to delete it, but does not report the player's heartbeat. Vector also could not explain why the Pokemon did not run.
- Locus buried the lost Pokemon by the sea and is the one with a conscience. Gene is shaken too. Codon is not.
- The old man (lore, Lugia against the thing from the sky) is free and can speak up at the raid.
- The empty ball stays on the player's belt.
- Tyler: rude, warm underneath, hates being thanked. Froakie line.

## Names used in code
Stages are in VAR_SH_STORY (last one SH_ST_DONE = 17). Flags: FLAG_SH_CAUGHT_LUGIA, FLAG_SH_LUGIA_WAITS (party and PC were full), FLAG_SH_HELIX_RULE (Helix owns the towns). Lost Pokemon's species: VAR_SH_LOST_SPECIES. Partner 1-4 (Lairon, Lucario, Pupitar, Medicham): VAR_SH_PARTNER.

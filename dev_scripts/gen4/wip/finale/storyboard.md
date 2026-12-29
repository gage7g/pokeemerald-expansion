# Shining Helix: the ending (DRAFT, nothing is in the game yet)

From badge 7 to the last post-game fight. The dialogue below is copied from the script file, so what you read is what the game would show.
Each line starting with ">" is one text box. {PLAYER} = the player's name, {STR_VAR_1} = the Pokémon the player lost in the tower.

**The idea in three lines.** In the tower the player stood alone against four admins. In the raid nobody stands alone. The admins fall in the order the player met them, each beside the gym leader whose life they touched. The Boss turns out to be a passenger. And one year later the Boss gets a second chance to be sorry, and says no.

| # | Scene | Place | Fight |
|---|---|---|---|
| 1 | One drop: Chief Pike, Kairi, the leaders | Lumara | |
| 2 | Number eight | gym 8 | |
| 3 | Eight leaders, one ship | Lumara pier | |
| 4 | The landing | Magmaw pier | |
| 5 | Gene + **Marley** | Pyro Cave B1F | 3+3 against 6 |
| 6 | Locus + **Gideon** | Hideout 1F | 3+3 against 6 |
| 7 | Vector + **Apollo** | Hideout B1F | 3+3 against 6 |
| 8 | Codon + **Tyler** | Hideout B2F, red door | 3+3 against 6 |
| 9 | Octavian | the core (new map) | 6 against 6 |
| 10 | The switch | the core | |
| 11 | Apex Deoxys | the core | boss, then it joins |
| 12 | Dawn, the year card, the white stone | Magmaw pier | |
| 13 | One year later | home | |
| 14 | Victory Road opens | Magmaw | |
| 15 | Kairi | champion's hall | 6 against 6 |
| 16 | The old road | Lumara | |
| 17 | Gene, Locus, Vector, Codon again | old Elite Four rooms | 4 solo double battles |
| 18 | Octavian, then Genesect | old champion's room | solo double battle, then boss |
| 19 | Five pairs of handcuffs | old champion's room | |

## Who fights beside you, and why
| Admin | Leader | Why this pair | In battle |
|---|---|---|---|
| Gene | Marley | Gene's dig site was on Marley's island | Sleep Powder, Will-O-Wisp, Mega Gengar with Psychic against a Poison team |
| Locus | Gideon | Locus's base was under Gideon's ice; the honest one against the one who lies to themself | Ice against a Ground team |
| Vector | Apollo | both worked in the same lab; Apollo was at the funeral | Ground and sun against Electric and Steel |
| Codon | Tyler | Codon locked the player up, Tyler broke the player out; first time the rivals fight side by side | Prankster screens, Dark moves, Mega Greninja; deliberately not an easy match-up |

The other four also do something you can see: **Tobias** holds the gate, **Royce** cuts the power, **Brooks** opens the cells, **Venessa** and Kairi draw the guards away.

## What the player can lose
| Fight | If you lose |
|---|---|
| Four admins with a partner | No blackout. The partner heals you and asks again. "No" lets you walk away and change your team. The long talk is not repeated. |
| Octavian (raid) | Blackout, you wake up at Almond's camp on the pier. Almond's elevator takes you straight back to the red door. Short version of the talk. |
| Apex Deoxys | Same. You go straight to the fight, Kairi heals you first. Octavian stays beaten. |
| Kairi | Blackout as in any League. |
| Old Victory Road | Blackout to the last Center. Every admin you beat stays beaten. If you lose to Genesect, Octavian stays beaten. |

- During the whole raid: Almond heals for free, a laptop next to Almond is a PC, the boatman sails to Lumara and back.
- Nothing here takes a Pokémon, an item or money (apart from the normal blackout money).
- If party and PC are both full when Deoxys or Genesect joins, Almond keeps it in the lab.
- Double battles alone need two Pokémon; the script checks this before the fight, not after.

---

## Scene 1a. After the seventh badge (Drakeshire gym)
Venessa sends the player on. No movement, works where the badge is given.

> VENESSA: One drop of a star, in every shiny they sell…  
> HELIX came for my dragons twice. Now I know what they wanted.  
> VENESSA: This is too big for one trainer. Even for you.  
> Go to LUMARA. Tell CHIEF PIKE what you told me. All of it.  

## Scene 1. One drop (Lumara, between Center and Mart) · picture 01
**Stands:** Pike (18,40), Rookie (19,40), the Rookie's shiny Eevee (20,40), all facing down. The player talks to Pike. Kairi later walks in from the right to (19,41).
**Music:** town music fades out; Sealed Chamber when Eevee turns; Gym Leader Encounter when Kairi comes.

> PIKE: {PLAYER}? CHIEF PIKE, MAREA police.  
> You were on my missing list for two years. I kept your picture on my desk.  
> Start at the beginning. Rookie, write this down.  

*Black screen.*

> You tell them everything. The tower. The cells. The rain. The voice behind the red door.  
> It takes an hour. Nobody interrupts you once.  

*The picture comes back.*

> ROOKIE: Chief, five people from those cells said the same thing.  
> One is an old history teacher. He drew us a map of the whole place.  
> PIKE: And HELIX has forty lawyers. I need something I can hold up.  

*The Rookie turns to Eevee.*

> ROOKIE: …I might have something.  
> I saved two years for my EEVEE. It's a HELIX shiny.  
> Every night it sits at the window and looks at MAGMAW. Every night.  

*Eevee slowly turns to the player. Weak cry.*

> EEVEE looks at you.  
> And for one second, something else looks at you, too.  
> PIKE: …There's one in every town. It has been watching all of us.  
> I can't put handcuffs on that. Get me the CHAMPION.  

*Kairi walks in.*

> KAIRI: No need. I was on my way.  
> Seven gym leaders called me about you, {PLAYER}. They never agree on anything.  
> Let's see if they mean it.  

*Her phone: one beep for each group.*

> BROOKS: The sea is calm, little buddy. Just say when.  
> MARLEY: Shh… Yes. I'll come.  
> GIDEON: HELIX dug up my ice. I have been waiting.  
> APOLLO: …I knew this day would come. There is something I must tell you all. In person.  
> ROYCE: Finally! I've been staring at that tower for years!  
> TOBIAS: I am already packed.  
> VENESSA: My dragons are hungry.  
> KAIRI: Seven. MAGMAW needs eight.  
> And number eight never picks up. A new leader. Dark type. Left the name on the form empty.  
> KAIRI: That door only opens for a challenger. So that's you.  
> Win your last badge, and bring me number eight. Then we go.  

*Fade; everybody leaves. Quest book: gym 8.* Gym 8 must stay closed until this scene is done.

## Scene 2. Number eight (gym 8, right after the badge)

> TYLER: You wanted to know where I got that ship?  
> Nobody lends a ship to some loud kid. But a gym leader can ask.  
> So I became one. Took me a year. Don't make a face.  

*Tyler's phone rings twice.*

> KAIRI: This is KAIRI. Am I talking to number eight?  
> TYLER: Depends. Is this about HELIX?  
> KAIRI: Tonight. LUMARA pier.  
> TYLER: Then yes.  
> TYLER: Last time I went to MAGMAW to get you out.  
> This time we lock the door behind us. See you there, loser.  

*Quest book: The Raid.*

## Scene 3. Eight leaders, one ship (Lumara pier, night) · picture 03
**Stands:** Pike (47,59), Kairi (48,59), Tyler (50,59). Talk to Kairi. **Music:** Gym Leader Encounter.

> KAIRI: There you are. That makes eight leaders, and you.  
> MAGMAW has one gate. It runs on the heat of PYRO CAVE, and GENE sits on the switch.  
> KAIRI: So: first the cave. Then the gate. Three floors of HELIX. And then the red door.  
> KAIRI: Four admins. Last time you stood alone against all of them.  
> Not tonight. Every admin gets you AND a gym leader.  
> KAIRI: Once we land, there's no sneaking anymore. Ready?  

*No:*

> KAIRI: Take your time. That mountain isn't going anywhere.  

*Yes: black screen.*

> One ship. No lights. Nobody says much.  

*If you talk to the others first:*

> PIKE: My boats go around the back. Nobody swims home tonight.  
> TYLER: BROOKS made me wear a life vest. If you laugh, I swim.  

## Scene 4. The landing (Magmaw pier) · picture 04
**Stands:** Kairi (32,51), Venessa (33,51), Apollo (31,52), Gideon (30,53), Tyler (33,53), Almond (35,54) with the laptop (36,54). The player walks up the pier to (32,54). **Music:** Rocket Hideout.

> ALMOND: Watch your step! Bandages on the left, soup on the right.  
> You didn't think I would stay at home, did you?  
> KAIRI: TOBIAS and ROYCE are at the gate. BROOKS dives to the cells.  
> MARLEY went ahead into the cave. She said the rock was crying.  

*Apollo steps in front of the player.*

> APOLLO: Before we go in. I have to say this.  
> Before I was a gym leader, I wore a white coat. A HELIX coat.  

*Pause.*

> APOLLO: I was in the lab when they cut the first drop out of that star. I quit the next morning.  
> And I told nobody. That was worse than the cut.  
> GIDEON: Cold is honest. So was that. Stand with us.  
> TYLER: Everybody here was late for something, old man. Come on.  
> KAIRI: VENESSA and I fly to the crater and make noise.  
> They will all look up. That's when you go. {PLAYER}? Come back out.  

*Garchomp's cry, the ground shakes, fade. The team is gone, Almond stays.*

> ALMOND: PYRO CAVE is to the west, past the lava. GENE is on the lower floor.  
> Come back to me if you need rest. As often as you want.  

**Later at the camp.** Almond: 

> ALMOND: Sit. Drink. Give me those POKé BALLS for a minute.  
> ALMOND: The gate stays shut until GENE's machine stops. Go through PYRO CAVE, to the west.  
> ALMOND: The gate is open! It's up the mountain, in the north-east.  
> ALMOND: ROYCE got an old elevator to work. It stops at the red door.  
> Shall we take it?  

Boatman:

> I row, I wait, I row. Do you need something from the mainland?  

The gate (43,21) before and after Gene, with Tobias at (44,22):

> A steel gate, hot as an oven. It hums. It won't move.  
> The heat comes from PYRO CAVE.  
> TOBIAS: Breathe in. Breathe out.  
> The gate drinks the heat of the cave. Stop the machine below, and it will open by itself.  
> TOBIAS: Forty guards came to close the gate again.  
> Forty guards are sitting down now. Go. Your back is safe.  

## Scene 5. Gene and Marley (Pyro Cave B1F, the statues) · picture 05
**Stands:** Gene (27,20) under the Heart statue, facing the wall. After the first line the player always ends up at (27,21). Marley runs in from below to (28,21). **Music:** silence, then Rocket Encounter. Fight: Aqua/Magma battle theme (already set for Helix admins).

> GENE: No, no, NO! The drill stays on! I don't care what the rock says!  

*Gene turns around.*

> GENE: …You. Number six!  
> Do you know what you cost me? NOBODY carried rocks like you!  

*Marley arrives.*

> MARLEY: Shh… You'll wake it.  
> GENE: MARLEY? Go home and water your weeds!  
> MARLEY: You dug a hole in my island, GENE.  
> Nothing grows there now. Not one flower.  
> GENE: Flowers don't sell!  
> Fine. Two of you? Then I'll charge double!  
> MARLEY: Three of yours, three of mine. Are you ready?  

*Pick 3 Pokémon. Battle: Gene (6) against you (3) and Marley (3).*
Gene loses:

> GENE: You know what this COSTS?!  
> GENE: Take it! Take the switch!  
> I only sold them. I never asked whose voice was in the rock.  
> MARLEY: But you heard it.  
> GENE: …It sold really well.  

*Gene runs off. The machine stops, the cave shakes.*

> MARLEY: Feel that? The mountain just breathed out.  
> The gate is open. Go. I'll stay and keep this machine asleep.  

Not ready / you lost / talk again:

> MARLEY: I'll wait. I'm good at waiting.  
> MARLEY: Shh. Rest. My herbs are bitter, but they work.  
> Even cut flowers grow back.  
> GENE: Back for more? The price just went up!  

## Scene 6. Locus and Gideon (Hideout 1F) · picture 06
**Stands:** Locus (30,11), blocking the way down, back to the player. Gideon comes in to (31,12). **Music:** silence, then Rocket Encounter.

> LOCUS: I heard you coming. I hoped I wouldn't.  

*Locus turns.*

> LOCUS: Your {STR_VAR_1} lies by the sea, on this island. I told you that once.  
> I go there on Sundays. I don't know why I am telling you.  

*Gideon arrives.*

> GIDEON: Because it's true. Cold is honest, LOCUS. Be honest.  
> You don't want to stand there.  
> LOCUS: Every gene has its place. Mine is in front of this door.  
> I never found another one.  
> GIDEON: Three of yours, three of mine. Shall we?  

*Battle.* Locus loses:

> LOCUS: …In the right order, at last.  
> LOCUS: Go down, then. But listen.  
> What waits below is not a machine and not a treasure. It is hungry.  
> We thought we were studying it.  
> LOCUS: The white stone is on the south shore, right by the pier.  
> Go there when this is over. It should be you. Not me.  

*Locus steps aside and looks at the wall.*

> GIDEON: I'll stay with this one. Somebody should.  
> Go on. The ladder is free.  
> LOCUS looks at the wall.  
> LOCUS: …Go, child.  

Not ready / lost / again:

> GIDEON: Think first. Ice does nothing in a hurry.  
> GIDEON: A crack is not a break. Stand up. I've got you.  
> LOCUS: Still here, child? …So am I.  

## Scene 7. Vector and Apollo (Hideout B1F) · picture 07
**Stands:** Royce (36,25) in the engine hall, on the way. Vector (53,38), blocking the way down. Apollo comes in to (54,39). **Music:** silence, then Rocket Encounter.

Royce:

> ROYCE: Hear that? That's right! Nothing! No hum!  
> I cut the lights, the lab and the coffee machine.  
> The red door still pulls power, but not from any cable I know.  

Vector:

> VECTOR: Number six. Heartbeat: 96.  
> Behind the barrels it was 140.  
> VECTOR: I saw you that night. I did not log it.  
> I still can not find the error that made me do that.  

*Apollo arrives.*

> APOLLO: It wasn't an error, old friend.  
> VECTOR: Dr. APOLLO. Status: left. Reason: blank.  
> You were at my funeral.  
> APOLLO: I was. I said goodbye.  
> And the next morning, CODON switched you on.  

*The screen face flickers.*

> VECTOR: This body never sleeps. It was not asked if it wants to.  
> Order: guard the ladder. Orders come first. Starting.  
> APOLLO: Three of yours, three of mine. Ready?  

*Battle.* Vector loses:

> VECTOR: Result: as hoped. Error. As… hoped?  
> VECTOR: One question is open. It slows down everything else.  
> VECTOR: In the tower, your {STR_VAR_1} could run. Why did it not run?  

*You choose: "We were friends." / "It was brave." / "I don't know." Every answer is right.*

> VECTOR: …Saved.  
> Not under DATA. Under MINE.  
> VECTOR: Voice scan, red door. Two speakers.  
> Share of OCTAVIAN: 4 percent. And falling.  
> Door code: sent to you. This is not logged, either.  
> APOLLO: Come with us.  
> VECTOR: I run on the same system as the red door, doctor.  
> When it stops, I stop.  
> Shut it down anyway.  

*Vector goes out like a screen.*

> APOLLO: …  
> Go ahead, {PLAYER}. I need one minute.  

Not ready / lost / again:

> APOLLO: Of course. Preparation is half of any experiment.  
> APOLLO: A failed test still teaches you something.  
> There. Your team is well again.  
> VECTOR: Second attempt. …Good.  

## Scene 8. Codon and Tyler (Hideout B2F, the red door) · picture 08
**Stands:** Brooks (18,20) at the first cell. Codon (51,34) in front of the red door, facing the player. Tyler comes in to (52,35). **Music:** Suspicious Encounter.

Brooks:

> BROOKS: Hey, little buddy! Five cells, all open, all out!  
> HELIX had filled them up again. But not number six.  
> The draft in there scared them. Your draft! Ha!  

Codon:

> CODON: “Cell six has a draft.” I read that report. I filed it.  
> A hole in the wall, and I filed it under HEATING.  
> CODON: In the tower I asked you one question. You remember.  
> I took the one you trusted most. That should have been the end.  
> CODON: And you come back with eight gym leaders and a CHAMPION.  
> That is not how losing works.  

*Tyler arrives.*

> TYLER: It is with this one.  
> Trust me. I've tried since we were six.  
> CODON: The boy with the ship. You broke my front door.  
> TYLER: I'm here for the back one.  

*Tyler and the player look at each other.*

> TYLER: Hey. We never fought on the same side before.  
> …Don't get used to it.  
> TYLER: Three of yours, three of mine. Ready, loser?  

*Battle.* Codon loses:

> CODON: The numbers were right. The numbers were RIGHT!  
> CODON: HELIX was the best business in the world.  
> Do you know what is behind that door? The only customer.  
> The rest of MAREA was just the delivery.  
> CODON: OCTAVIAN went in nine days ago. The orders still come out.  
> It is OCTAVIAN's voice. I don't think it is OCTAVIAN.  
> TYLER: You knew that, and you kept counting?  
> CODON: …It is what I do.  

*Codon walks away. The door unlocks.*

> The door code from VECTOR works. The red door opens, very slowly.  
> TYLER: Somebody has to hold the stairs. I'm good at being annoying.  
> TYLER: And you come back out. That's an order from a gym leader.  
> Going in now?  

Not ready / lost / again / guarding the door:

> TYLER: Now?! You need a break NOW? …Fine. Hurry up.  
> TYLER: Get up. That didn't count. I had something in my eye.  
> Here, POTIONS. Don't tell anyone I carry POTIONS.  
> CODON: Again? You people never learn to count.  
> TYLER: Nobody gets past me. Go and finish it.  

## Scene 9. Octavian (the core, NEW MAP)
**Room:** round hall. From the entrance (X,Y) going up: Octavian (X,Y-7) with the back to the player, the Deoxys chamber (X,Y-9), a console (X+3,Y-7). **Music:** Sealed Chamber; fight: Aqua/Magma Leader theme (already set for the Helix Boss). Capital letters without a name = Deoxys, as in the prison part.

> OCTAVIAN: Ninety-seven. Ninety-eight.  
> …ALMOST.  
> OCTAVIAN: Almost. Yes. We can feel it.  

*Octavian turns around.*

> OCTAVIAN: Number six. We watched you carry stones for two years.  
> …I. I watched you.  
> OCTAVIAN: One night a star fell from the sky.  
> Everyone else saw a rock. But it said my name.  
> OCTAVIAN: Every living thing gets one shape, and then it ends.  
> This one spreads. It learns. It never has to end.  
> And we carried it into every house in MAREA. Gift-wrapped.  
> …THIS ONE IS STRONG. BRING IT CLOSER.  
> OCTAVIAN: Do you hear? It wants to learn you, too.  
> Show us everything!  

*Single battle, 6 against 6, alone.* Octavian loses:

> OCTAVIAN: Why is it… so quiet?  
> OCTAVIAN: Where am I? How long have I been in here?  
> SYSTEM: Evolution at 99 percent.  
> OCTAVIAN: Ninety-nine… No. No!  
> The console! {PLAYER}, shut it down before it says a hundred!  

Second try:

> OCTAVIAN: Back again? Good. We were not done learning.  

## Scene 10. The switch
**Music:** Deoxys Encounter. The player stands at the console.

> A screen, and one big switch: SHUT DOWN ALL SYSTEMS.  
> You reach for it.  
> …WAIT.  
> WE KNOW WHOM YOU LOST.  
> WE KEPT ONE DROP.  

*White light. The lost Pokémon stands next to the player: its real sprite, its real cry.*

> The light takes a shape.  
> It is your {STR_VAR_1}.  
> The right size. The right voice. The wrong eyes.  
> …STAY. AND IT STAYS, TOO.  
> Your hand is on the switch. Shut it down?  

*No (as often as you like; it always comes back to the question):*

> It stands there. It waits for you to tell it what to do.  
> Your {STR_VAR_1} never waited. It just stood in front of you.  

*Yes: click.*

> SPEAKER: Shutdown accepted.  
> VECTOR: Thank you, number six.  
> …Correction. Thank you, {PLAYER}.  

*Everything goes black. Music off.*

> On every island, every shiny from HELIX closes its eyes.  
> When they open them again, nobody else is looking out.  

## Scene 11. Apex Deoxys
**Music:** silence, then Rayquaza Appears. The room shakes, the glass breaks, white flash. Tyler has pulled Octavian out. Kairi runs in from the entrance.

> …NO. WE ARE NOT FINISHED.  
> WE CAN NOT SEE. WE CAN NOT SEE!  

*Glass breaks.*

> The glass is gone. So are the bright colors.  
> What is left is black as volcano glass, with veins of gold.  
> …YOU. YOU DID THIS.  

*Kairi.*

> KAIRI: {PLAYER}! Get back!  
> TYLER is carrying OCTAVIAN out. My team can't touch that thing!  
> KAIRI: It learned from every shiny in MAREA. It knows all our moves.  
> But nobody ever sold it one of yours. It doesn't know YOU.  
> Quick, your team first.  

*She heals your team.*

> KAIRI: It changes its shape with every move it makes. Watch it!  

*The existing Apex Deoxys battle: 10 levels above the level cap, form changes with every move, no balls, no running. It faints, the Apex power fades, it joins as a regular shiny Deoxys (existing texts).*

> It is quiet. DEOXYS looks around the room.  
> For the first time, only with its own two eyes.  
> KAIRI: It wanted to be everything.  
> Maybe you can show it that being one thing is enough.  

*The mountain shakes.*

> KAIRI: …That was the mountain. It wants us out. RUN!  

Second try:

> KAIRI: You're back! It hasn't left the room. It's waiting for you.  

Party and PC full:

> You have no room for it anywhere.  
> PROF. ALMOND will look after it in the lab until you do.  

## Scene 12. Dawn (Magmaw pier)
**Stands:** player (32,54), Pike (31,54), Rookie (30,54), Kairi (33,54), Tyler (32,56). **Music:** Slow Pallet. Helix no longer owns the towns from here on.

> The sun comes up. MAGMAW smokes a little. Then it goes to sleep.  
> Eight leaders went in. Eight leaders came out.  
> PIKE: I brought five pairs of handcuffs. All five are empty.  
> They got out through an old drill tunnel. OCTAVIAN, too.  
> But HELIX is over. No tower, no money, nobody left who buys.  
> ROOKIE: My EEVEE slept all night!  
> Its color is still wrong. I don't care. It's MY wrong color.  
> KAIRI: Look at it. Everybody in MAREA is afraid of this mountain.  
> I don't want to lock it up. I want people to climb it.  
> KAIRI: Our old VICTORY ROAD is falling apart anyway.  
> A new road. A new LEAGUE. Right here. Give me one year.  
> TYLER: A year? I'll be CHAMPION by then.  
> KAIRI: Get in line behind {PLAYER}.  
> TYLER: …I hate that line.  

*Slow fade.*

> ONE YEAR LATER  

**The white stone** (optional, (41,58) on the south shore next to the pier, any time after Locus):

> A white stone above the sea. No name. Fresh flowers.  
> You take out an empty ball and put it down in the grass.  

*Pause.*

> …  
> Then you pick it up again.  
> {STR_VAR_1} goes where you go. It always did.  

Before Locus told you / every later visit:

> A white stone above the sea. No name. Somebody left flowers.  
> Fresh flowers. The wind smells of salt. You stay for a while.  

## Scene 13. One year later (home, Tidemark)
**Stands:** Mom (8,4), player (8,5). Tyler bursts in through the door to (8,7). **Music:** Rival Encounter.

> MOM: You're up early! Eat something first. There is a very loud boy in front of the…  

*BANG.*

> TYLER: LOSER! It opens TODAY!  
> MOM: …house.  
> TYLER: The new VICTORY ROAD! They built stairs into the volcano!  
> And at the top there are four ELITES, and then KAIRI.  
> TYLER: The ferry goes to MAGMAW now. With a snack bar.  
> I'm not waiting for you. …Five minutes. Then I'm not.  

*Tyler runs out.*

> MOM: I like that boy. Take a sandwich for him, too.  

## Scene 14. Victory Road opens (Magmaw)
The ferry has a sixth stop now. The Rookie, promoted, stands at the new entrance.

> OFFICER: Stop! Badge check! Eight badges, please!  
> …I'm kidding. Half of my report was about you.  
> OFFICER: Yes, OFFICER! Not rookie! Since spring!  
> They kept the cells, you know. No doors anymore. KAIRI wants people to see them on the way up.  
> OFFICER: VICTORY ROAD is open. Go get it, {PLAYER}!  

## Scene 15. Kairi (champion's hall)
The four Elite Four rooms come before this; their lines are not written yet. **Music:** Champion Encounter; fight: Champion theme.

> KAIRI: One year. Every day I looked at that staircase.  
> The night on MAGMAW, I stood behind you and held the POTIONS.  
> Best seat in the house. But I've wanted to be on THIS side of you ever since.  
> KAIRI: No mountain. No monster. Nobody to save.  
> Just the two of us, and the best battle MAREA has ever seen. Come on!  

*Battle.* Kairi loses:

> KAIRI: Ha! THERE it is!  
> KAIRI: HELIX told a whole region that a partner is something you buy.  
> You never paid for one of yours. And look at them. Look how they look at you.  
> KAIRI: MAREA! This is your new CHAMPION: {PLAYER}!  

*Hall of Fame, credits.*

## Scene 16. The old road (Lumara, the closed Victory Road)
**Stands:** the construction worker (12,12), already there today. Pike walks up from (13,16) to (13,14). Only after you are Champion.

> Whoa there, CHAMP! The new VICTORY ROAD is on MAGMAW!  
> This old one is a death trap. The bridges are gone. The floors are gone. My lunch is gone.  
> And at night, there are lights.  

*Pike.*

> PIKE: That's why I'm here.  
> Somebody in LUMARA buys lamp oil and lab glass. Always at night. Always enough for five people.  
> It all goes into this mountain.  
> PIKE: I could send ten officers. I'd get ten patients back.  
> Or I could ask the CHAMPION.  
> PIKE: No partners this time. Just you. Will you do it?  

*No / Yes:*

> PIKE: Take your time. They aren't going anywhere. That's the problem.  
> All right, all right! In you go.  
> If you find a lunch box, it's green.  

*The worker steps aside. Later:*

> Watch the bridges, CHAMP. The old ones are only half there.  

## Scene 17. The four old rooms (Old Victory Road 2F, NEW MAP, being built)
One admin in each old Elite Four room, in any order. Solo double battles with the post-game teams. **Music:** Rocket Encounter; Codon: Suspicious Encounter.

**Gene, first room:**

> GENE: No. No, no, no! How did you find us? We pay CASH!  
> GENE: I had a whole island, kid.  
> Yesterday I sold my coat for lamp oil. You owe me a COAT!  

*Battle.*

> GENE: I can't even AFFORD to lose!  
> GENE: Take my advice for once. It's free.  
> Don't go up there. What OCTAVIAN is building? Nobody ordered that.  

**Locus, second room** (first box depends on whether you visited the white stone):

> LOCUS: There were two bunches of flowers at the white stone.  
> One was mine. …Thank you, child.  
> LOCUS: You never went to the white stone, did you?  
> There is still time, child.  
> LOCUS: You ask why I am here. I follow the strand. I always have.  
> And I will not hold back. You would notice.  

*Battle.*

> LOCUS: …And here it ends.  
> LOCUS: I will sit here and wait for the police.  
> It is the first thing I decided myself in twenty years.  

**Vector, third room:**

> VECTOR: Start. Start. Backup found: one of one.  
> CODON restored me. I did not ask.  
> VECTOR: One folder is called MINE. There is one file in it.  
> It is about a POKéMON that did not run.  
> I will not run, either. Begin.  

*Battle.*

> VECTOR: Good… game. Is that the phrase?  
> VECTOR: Message for Dr. APOLLO.  
> The ruins on his island need a guard who never sleeps.  
> I would like to apply.  

**Codon, fourth room:**

> CODON: No tower. No money. No name on any door.  
> And every morning I still open the books.  
> CODON: I went through it a hundred times. HELIX should have won.  
> Every line is right except one. And that line is you.  

*Battle.*

> CODON: …Zero.  
> CODON: I asked you once which one you trust the most.  
> Last week I tried to answer that myself. The page is still empty.  

**The champion's door (3F):**

> Four old lamps hang over the door, one for each of the old ELITES.  
> It only opens when all four rooms have been won.  

## Scene 18. The old champion's room (NEW MAP, being built)
**Room:** from the entrance (X,Y) going up: Octavian (X,Y-6), a glass capsule with Genesect (X,Y-8). **Music:** the room's own, then Rocket Encounter; fight: Aqua/Magma Leader theme.

> OCTAVIAN: Do you hear it?  
> …No. Me neither. A whole year, and not one word.  

*Octavian turns around.*

> OCTAVIAN: They all said: poor OCTAVIAN. It was the star.  
> So I waited to feel sorry. I really did wait.  
> OCTAVIAN: But the star only ever said MORE.  
> The prices were mine. The tower was mine. The cells were mine.  
> OCTAVIAN: And this one is all mine. G-649, my GENESECT.  
> Old bones, new steel, and the last drop in the world.  
> No voice told me to. I wanted to. That's how I know who I am!  

*Solo double battle.* Octavian loses:

> OCTAVIAN: No voice. No star. Just me, then.  
> OCTAVIAN: G-649! Wake up! Protect me!  
> Behind the glass, two red eyes open.  
> GENESECT looks at the cannon on its back. It looks at OCTAVIAN.  
> It doesn't move.  
> OCTAVIAN: That was an ORDER!  

*Glass breaks, white flash.*

> The glass flies apart!  
> GENESECT aims at everybody. It doesn't want an order. It wants OUT!  

*Your team is healed. Boss fight: synthetic shiny Genesect, no balls, no running. It faints.*

> The cannon goes dark. GENESECT waits for the next order.  
> You don't give it one. You step aside. The door is open.  
> GENESECT looks at the door for a long time. Then it walks over and stands next to you.  
> GENESECT chose to go with {PLAYER}!  

Second try against Octavian / against Genesect:

> OCTAVIAN: Again? You always were my most stubborn worker.  
> OCTAVIAN sits on the floor.  
> OCTAVIAN: It won't listen to me. It won't listen to anybody.  

## Scene 19. Five pairs of handcuffs

> PIKE: OCTAVIAN VIREO. I've carried these handcuffs for a year.  
> One, two, three, four… and five. What do you know. They fit.  
> OCTAVIAN: Tell me one thing, number six.  
> Was I ever the boss?  
> PIKE: Funny. That's the first thing the judge will ask.  
> And the name is {PLAYER}. Remember it.  

*Fade. Alone in the room. The phone.*

> TYLER: Loser? PIKE told me. All five of them? ALONE?  
> …Not bad. Come to my gym. I want a rematch.  
> And bring one of those sandwiches.  

---

# Questions for the owner (each with my pick)
1. **Who fights beside you against Codon?** Pick: Tyler. The other choice is Royce (Codon's tower was in Royce's city), but Tyler broke you out and has never fought on your side before.
2. **Is the switch scene OK?** Deoxys shows you the Pokémon you lost, to stop you. Pick: yes, keep it. It is the saddest moment, but nothing violent is shown.
3. **3+3 against 6 in the partner fights?** Pick: yes. With full teams it would be 12 against 6, far too easy for hard mode.
4. **Does Octavian get a moment of being sorry?** Pick: yes at the raid (the voice is gone, he helps you), and then in the post-game he admits the greed was his own. That is why he can be fought again.
5. **Does Vector switch off with the system and come back as a backup?** Pick: yes.
6. **Boss levels.** You wanted them to match your highest level. Pick: the strongest Pokémon of the enemy gets your highest level, but never less than in the list; the others stay 1 to 2 below. Until that is coded, set the level cap to 66 during the raid.
7. **No capture in the raid: all five escape.** Pick: yes, or there is nobody left for the old Victory Road.

# Still needed
**Maps**
- The core behind the red door (Deoxys chamber in the middle, console, free floor (X-3,Y-8) to (X+4,Y)).
- New Victory Road, League with four rooms, champion's hall, hall of fame; Old Victory Road 1F to 3F and old champion's room. The map worker in wt/oldvr has these in the works; its 2F already has four old Elite Four rooms, which scene 17 uses.
- Gym 8 (wt/gym8). Its town is called NIGHTFALL there and NOXLIGHT in the quest book: needs one name. My text avoids it.
- Small: white stone at (41,58) on Magmaw, one more door tile event at (51,33) on Hideout B2F.

**Sprites**
- Walking: Vector, Gideon, Royce, Tobias, Venessa, Kairi, Pike, Rookie (approved designs, wt/walkers is making them).
- New: Apex Deoxys (standing, black and gold), Genesect in synthetic colors, a glass capsule.
- Battle, seen from behind: Marley, Gideon, Apollo, Tyler. The engine only has back pictures for the player characters and Steven; without them the game reports an error and shows an empty picture.
- Battle pictures from the front for Octavian and the four admins are still placeholders (Cooltrainer, Rocket grunt, Scientist, Engineer).

**Code** ("MISSING n" in the script)
1. A healing place at the Magmaw pier (the prison part needs the same one).
2. The core map (see above).
3. Boss levels that follow the player's highest level, for trainers and for Genesect.
4. Synthetic colors for a wild enemy and for a Pokémon that goes to the PC (today only for your own party).
- caps.c: new step `{FLAG_SH_RAID_DONE, 66}` between badge 8 and champion. Today the cap jumps to 74 after badge 8, so Apex Deoxys would be level 84 against teams of about 65, and the Deoxys you get would be level 74.
- battle_partner.h: Marley, Gideon, Apollo, Tyler as partners; `Multi Party: Half` on the four raid admins.
- pokemon.c GetBattleBGM: give Deoxys its own battle music (MUS_RG_VS_DEOXYS is in the game but nothing plays it).
- sh_ferry.inc: sixth stop, Magmaw (piece is in the script file).
- quests.h: two new main steps, "Tell Chief Pike" and "The Old Victory Road".
- Gym 8 door stays closed until scene 1 is done.
- Hideout B1F has a scientist trainer who is also called GIDEON: rename, or there are two Gideons in the raid.
- Lines for the four Elite Four members.

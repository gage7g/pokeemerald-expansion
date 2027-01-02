# Gen 4 map guide (read all of it first)
Goal: rebuild our region's outdoor maps in the Gen 4 look, **way more detailed, with real exploration** (think Pokemon Unbound).
Original designs only: never reproduce a real Kanto/Sevii/other-game map or a big piece of one. Single buildings/props are fine to reuse.

## Tools (run everything from YOUR worktree root)
- `dev_scripts/gen4/gen4map.py`: GMap, the drawing engine. Read its header. `dev_scripts/gen4/refs.py`: 83 reference maps by the tile artists.
- `dev_scripts/gen4/g4data.py`: apply() / new_map() / check() / picture() plus hidden(), item_ball(), cut_tree(), smash_rock(), boulder().
- `dev_scripts/maps/shmap.py`: script text helpers s_, npc_block, trainer_block, set_party, add_flag, set_encounters, obj, trainer, warp, sign...
  In s_ text: '/' = new line, '|' = new box. Lines max ~34 characters. In raw scripts copy the style of data/maps/*/scripts.inc.
- Look at references: `python3 -c "import sys; sys.path.insert(0,'dev_scripts/gen4'); import refs; refs.render(refs.blocks('PEWTER_CITY'),3,coords=True).save('/tmp/<you>/x.png')"`
  then Read the png. `ids=True` prints tile numbers. refs.names() lists maps and their building set; pass recolor=biomes.Snow etc.
  You may use primary tiles (< 0x280) from any reference; building tiles only from your map's own set (sec).
- Props to look for (stamp them): lamps, benches, fences, signs, mailboxes, flower beds, hedges, statues, wells, bridges, rocks in the sea
  (0x110/111 over 118/119 is a big one, 0x1cd/1ce over 1d5/1d6 a small one), boulders 0x39/0x38, round bush 0x32, cave mouth (see CERULEAN_CITY lower-left cliff), stairs in cliffs (ROUTE_3/ROUTE_22/PEWTER etc).
## Quality bar
- Tidy, readable, natural shapes: no big empty lawns, no perfect rectangles everywhere. Ragged coasts/forest edges, clusters, winding paths, multi-level cliffs,
  flower patches, light-lawn patches, fenced gardens, lamps along streets, rocks in the sea. Every screen (15x10 tiles) has something interesting.
- Bigger maps are welcome (town 45-60 wide, routes up to ~60x60). width*height must stay under 10000 blocks: (w+15)*(h+14) <= 10240.
- Exploration on EVERY map: at least one side path/secret clearing, 2+ hidden items, item balls, something gated behind Cut (badge 2), Strength (4), Surf (5) or
  Rock Smash (6) to come back to. Never block the main path with a gate the player can't have yet. Order: Tidemark, Gloamreach, Friskhold, Dune Scar, mainland, Magmaw.
- People need story/flavour lines and hints; add 1-2 small side quests per area (e.g. bring/find X -> reward with flag). No real-world or other-game names.
- Coordinates: doors = the door tile. Warps on door tiles are solid in the references: that is fine, check() allows it. Leave the tile below the door open.
- Map edges with a connection must line up: keep the opening row/columns consistent with the neighbour map (you own both sides unless told otherwise).
- Reaching an area only by Surf or a gate: check() treats Cut trees/rocks/boulders as passable but water as NOT passable; list such intended errors in your report.
- "bad pairs" from build(): fix every real one (overlaps, tree halves, path under tree). Then LOOK at the picture at scale 1 and 2, crop in, and fix what looks wrong:
  cut-off trees/buildings, props floating on paths, doors facing walls, stray edges. The owner has rejected maps for exactly these. Iterate until you would be proud of it.
## Rules
- Write ONE script: `dev_scripts/gen4/maps_<you>.py` that builds and applies all your maps when run from the repo root, safe to run twice. Do not edit any other file by hand
  (the script itself changes map.json, scripts.inc, layouts etc. through the helpers). If you must fix a bug in the shared tools, keep it tiny and tell me exactly what changed.
- Keep existing people, trainers, story scripts, warps and their order (old make_*_maps.py scripts made them; look at data/maps/<Name>/). You may add more.
- Flags: only from your own range (add_flag('FLAG_NAME', 'FLAG_UNUSED_0x...')). Hidden items: reuse the flags named in your task (their Kanto maps are unreachable in this game).
  Trainers you add: reuse FRLG trainer ids nobody uses in data/maps/{Tidemark,Duskmurk,Gloamreach,Hollowed,Glacia,Frostbite,Dune,Aegis,Lumara,Cloud,Drake,Magmaw,Pyro}*; only the prefix in your task.
- New small caves: dev_scripts/maps/cave.py (see build_canyon_tunnel.py; needs layout via shmap.add_layout + save_map + add_to_group + add_script_include).
- Work only inside your worktree and /tmp/<you>/. No git push, no commits, no installs, no network. Do not run make.
- Finish with: python3 your script twice (second run clean), final pictures with picture() saved as /tmp/<you>/final_<Map>.png.
- Report back SHORT: map sizes, connections/offsets, what is on each map to explore, any check() errors you left on purpose, shared-tool changes.
- Building sets/biomes available in the game are listed in import_tiles.py USED. You may use another (set, biome) pair: just name it in your report and it will be imported.

## Starters and Mega Stones
The three starters are one table at the top of starters.py (change it, run it, build). megas.py holds the list of Mega Stones, their places and the shop.

## Difficulty
balance.py has every wild level, trainer team, leader, shop list and the Exp. Share switch in tables at the top: change a number, run it, build.
Moves of ordinary trainers are picked by balance_moves.py. The leaders' levels belong together with the level caps in src/caps.c.

## Rebuild order (run from the repo root)
import_tiles, maps_tidemark, maps_gloam, maps_frisk, maps_dune, maps_lumara, maps_drake, caves_a, caves_b, ridge, rooms, lighthouse, tower, maps_gym8,
noxlight_rooms, gyms, victory, link_victory, victory (again), walkers `--place`, hook_scenes, quests, tide_quests, player_appearance/stylists, opening_crater, opening_lab,
battle_ground, playtest_a, play_fixes, starters, megas, story_capture, raid_art, core_room, story_raid, story_after (it only patches, run it again after any map merge), polish.
raid: scenes by hand in data/scripts/helix_raid.inc; story_raid only connects maps, people and gates.
Always the very last one: balance (wild levels, trainer teams, leaders, shops). Run it again after any of the scripts above.
Any script that is run again needs the ones after it to run again too.

region_map.py = the picture of the Town Map / FLY / Pokedex areas and the place of every name on it. New town: add it there and in SetVisitedTownFlag (src/region_map.c).
ridge = Ridge Hollow (two floors), lighthouse = tower on Tidemark Point + its three floors (own tile set 97), noxlight_rooms = houses, Mart, Center of the gym 8 town.

Before release: `link_victory.py --no-test` removes the test helper from Tidemark, and SH_TEST_ALWAYS_OBEY goes to FALSE.
The owner rejected the battle picture touch-ups (Dec 29, 2026): keep graphics/trainers/front_pics and the Almond intro picture as they are.

# Cave guide (GUIDE.md rules on quality, flags, checks, worktree and reporting apply too)
The owner says our caves are too plain: one flat floor with walls. Make them real dungeons.
- Outdoor maps use the Gen 4 pack (gen4map/g4data.py), caves do NOT: they use FRLG tile sets: primary gTileset_General_Frlg + one of
  Cave_Frlg (brown, tall walls), RockTunnel, CeruleanCave (green rim, grey floor, lakes), SeafoamIslands (ice, currents, waterfalls), MtEmber (volcano), DiglettsCave, NavelRock_Frlg.
  Recolours of a set: see ROOM_VARIANTS and room_variants() in dev_scripts/maps/make_biome_tilesets.py (they share tiles, own palettes); add variants there if needed.
- dev_scripts/maps/maptool.py renders any layout: render(L[id]), render_coords(...), metatile_sheet(...), read_blocks/write_blocks; dev_scripts/maps/validate.py learns legal neighbour pairs.
  Study the real caves that use your set (VICTORY_ROAD_*, MT_MOON_*, CERULEAN_CAVE_*, SEAFOAM_ISLANDS_*, MT_EMBER_*, FOUR_ISLAND_ICEFALL_CAVE_*, ROCK_TUNNEL_*). Learn the TILE RULES (walls, raised
  platforms, stairs, lakes, ladders, holes, waterfalls, rubble), never the floor plans: every floor plan must be our own.
- Write a small plan->tiles engine that learns from those maps (like gen4map.py does: neighbourhood counts + legal pairs), with floor heights, tall walls, water, props.
- Every cave needs: 2+ height levels with stairs, a landmark (underground lake, waterfall, crystal/ice field, lava pools, ruin hall, machine room...), rubble and rocks clustered along walls,
  loops and side rooms, a secret, 2+ hidden items and item balls, something behind Strength/Rock Smash/Surf/a ladder. Key caves should have 2-3 floors joined by ladders (new maps).
  Size ~35-55 x 25-45 for main floors. Elevations must be right: raised floor elevation 4, low floor 3, stairs 0, water 1 (copy the values the real maps use for each tile).
- Villain bases should look like a base inside a cave: crates, machines, barriers, desks if tiles allow, more guards, locked shortcut, notes to read (signs) with story hints.
- Keep existing entrance warps in the same ORDER (others point at them by number), plus existing people, trainers, story scripts and items; you may move them and add more. New floors: new maps in
  gMapGroup_IndoorTidemark, scripts included after the parent map, wild encounters via shmap.set_encounters.
- Write your own check: nobody on blocked tiles, everything reachable respecting elevation (3<->4 only through 0), gates listed on purpose, every tile pair legal. Look at the pictures at scale 2 and iterate.

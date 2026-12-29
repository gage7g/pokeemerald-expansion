# Floor plans, one function per building. Read by rooms.py. '.' is floor, a space is outside the room.
# The two wall rows on top are added by the kit, so the first plan row is y = 2. "Front" = the row with the doormat.


# ================================================================================================ island houses
def tidemark_house():
    """Seaside family kitchen."""
    r = Room('TIDEMARK_HOUSE', 'TidemarkTown_House', 'mint', ['.' * 13] * 6 + ['   .......   '])
    r.add('sink', 0, 1).add('cupboard', 2, 0).add('fridge', 5, 0).add('win2', 6, 0).add('win2', 7, 0).add('map', 8, 0).add('wallplant', 10, 0).add('bookcase', 11, 0)
    r.rug('navy', 2, 3, 6, 4, 'sea')
    r.add('checktable', 4, 4).add('chairL', 3, 4).add('chairL', 3, 5).add('chairR', 6, 4).add('chairR', 6, 5)
    r.add('labsofaR', 12, 3).add('palm', 0, 6).add('palm', 12, 6).add('tank', 10, 5)
    return house('TidemarkTown_House', r, 6, {0: (9, 4)})


def shell_house():
    """The shell collector: shelves of finds, Pyukumuku's tub."""
    r = Room('TIDEMARK_SHELL_HOUSE', 'TidemarkTown_ShellHouse', 'plank', ['.' * 12] * 6 + ['  .......   '], tint={'floor': 'pale', 'wall': 'sea'})
    r.add('shells', 0, 0).add('shells', 2, 0).add('win2', 4, 0).add('win2', 5, 0).add('bigpic', 6, 0).add('shells', 8, 0).add('sink', 10, 1)
    r.add('tub', 8, 4)
    r.rug('orange', 1, 4, 5, 4, 'sand')
    r.add('roundtable', 3, 5).add('stool2', 2, 5).add('stool2', 2, 6).add('palm', 0, 6).add('palm', 11, 6)
    return house('TidemarkTown_ShellHouse', r, 6, {0: (6, 4), 1: (9, 5)})


def duskmurk1():
    """The reed cutter's hut: bundles of reeds, crates, a small table."""
    r = Room('DUSKMURK_HOUSE1', 'DuskmurkTown_House1', 'parquet', ['.........   '] * 2 + ['............'] * 4 + ['  ......    '], tint={'wall': 'dusk', 'floor': 'dark'})
    r.add('drawers', 0, 0).add('curtain', 1, 0).add('cupboard', 3, 0).add('sink', 6, 1).add('win', 10, 2)
    r.add('reeds', 10, 4).add('reeds', 10, 6).add('cratestack', 0, 3).add('box', 1, 4)
    r.rug('green', 3, 4, 5, 4, 'moss')
    r.add('woodtable', 5, 5).add('ochairL', 4, 5).add('ochairL', 4, 6).add('bushpot', 0, 6)
    return house('DuskmurkTown_House1', r, 4, {0: (8, 4)})


def duskmurk2():
    """The herbalist: herbs drying on lines, pots everywhere, a wall of recipe books."""
    r = Room('DUSKMURK_HOUSE2', 'DuskmurkTown_House2', 'lodge', ['    ......... '] * 2 + ['..............'] * 5 + ['     .......  '])
    r.add('tree', 4, 0).add('herbs', 5, 0).add('safariclock', 8, 0).add('herbs', 10, 0).add('herbs', 0, 2)
    r.rug('mat', 0, 5, 4, 3, 'moss')
    for x, p in ((0, 'bushpot'), (1, 'plant'), (2, 'palm'), (3, 'bushpot')): r.add(p, x, 5)
    r.add('roundtable', 7, 4).add('stool2', 6, 4).add('stool2', 9, 5).add('box', 13, 4).add('box', 12, 4).add('palm', 13, 6).add('bushpot', 12, 6)
    return house('DuskmurkTown_House2', r, 8, {0: (8, 6)})


def glacia1():
    """The fire that never goes out."""
    r = Room('GLACIA_HOUSE1', 'GlaciaCity_House1', 'carpet', ['.' * 12] * 6 + ['    .....   '], tint={'wall': 'frost'})
    r.add('sink', 0, 1).add('drawers', 2, 0).add('curtain', 3, 0).add('fireplace', 5, 0).add('curtain', 8, 0).add('bookcase', 10, 0)
    r.rug('pink', 4, 3, 5, 4, 'red')
    r.add('armL', 4, 4).add('armR', 8, 4)
    r.add('checktable', 0, 5).add('stool2', 2, 5).add('stool2', 2, 6).add('plant', 11, 6).add('box', 11, 4)
    return house('GlaciaCity_House1', r, 6, {0: (6, 5)})


def glacia2():
    """The man who would not sell: a full study and a bed by the wall."""
    r = Room('GLACIA_HOUSE2', 'GlaciaCity_House2', 'plank', ['.' * 10] * 3 + ['.' * 13] * 4 + ['  .....      '], tint={'floor': 'frost', 'wall': 'frost'})
    r.add('bookcase', 0, 0).add('bookcase', 2, 0).add('curtain', 4, 0).add('deskpc', 6, 0).add('note', 8, 0).add('drawers', 9, 0).add('win', 11, 3)
    r.add('shipbed', 10, 6)
    r.rug('blue', 3, 4, 5, 4)
    r.add('woodtable', 5, 5).add('ochairL', 4, 5).add('ochairR', 7, 6).add('book', 6, 5, over=True).add('box', 0, 4).add('box', 0, 5).add('plant', 0, 7)
    return house('GlaciaCity_House2', r, 4, {0: (8, 4)})


def glacia3():
    """The old woman's silver bell stands in its own alcove."""
    r = Room('GLACIA_HOUSE3', 'GlaciaCity_House3', 'stripes', ['   .......   '] * 2 + ['.............'] * 5 + ['    .....    '], tint={'floor': 'pale'})
    r.add('greatwin', 3, 0).add('scroll', 5, 0).add('scroll', 7, 0).add('greatwin', 9, 0).add('palm', 3, 2).add('palm', 9, 2)
    r.add('bell', 6, 2)
    r.rug('blue', 4, 4, 5, 4, 'violet')
    r.add('clothtable', 5, 5).add('bluecushion', 7, 5).add('bluecushion', 7, 6)
    r.add('dresser', 0, 5).add('redbooks', 1, 6, over=True)
    r.add('drinks', 11, 2)
    r.add('plant', 12, 7)
    return house('GlaciaCity_House3', r, 6, {0: (9, 5)})


def dune1():
    """The old digger's private museum: fossils, shields, plans."""
    r = Room('DUNE_HOUSE1', 'DuneScar_House1', 'gallery', ['.' * 14] * 3 + ['   ...........'] * 3 + ['     .....    '], tint={'floor': 'sand', 'wall': 'sand'})
    r.add('shields', 0, 0).add('greatwin', 3, 0, 'sand').add('shields', 4, 0).add('greatwin', 7, 0, 'sand').add('shields', 8, 0).add('map', 11, 0)
    r.add('bigcase', 9, 3).add('cratestack', 0, 3).add('box', 1, 4).add('box', 2, 4).add('schooldesk', 4, 4).add('plans', 6, 5, solid=False).add('bushpot', 3, 6)
    return house('DuneScar_House1', r, 7, {0: (7, 4)})


def dune2():
    """Cool clay house with floor cushions and big urns."""
    r = Room('DUNE_HOUSE2', 'DuneScar_House2', 'daycare', ['.......    '] * 2 + ['...........'] * 5 + ['   .....   '], tint={'floor': 'sand', 'wall': 'clay'})
    r.add('sink', 0, 1).add('cupboard', 2, 0).add('win2', 5, 0).add('win2', 6, 0).add('pic', 9, 2)
    r.rug('orange', 2, 4, 6, 4, 'red')
    r.add('clothtable', 4, 5)
    for x, y in ((3, 5), (3, 6), (6, 5), (6, 6)): r.add('cushion', x, y, 'red')
    r.add('urn', 0, 4, 'clay').add('urn', 1, 4, 'clay').add('palm', 0, 7)
    r.add('palm', 10, 4).add('urn', 10, 7, 'clay')
    return house('DuneScar_House2', r, 5, {0: (8, 5)})


# ================================================================================================ mainland houses
def lumara1():
    """New money: mirrors, trophies, glass and a wine red carpet."""
    r = Room('LUMARA_HOUSE1', 'LumaraCity_House1', 'gallery', ['.' * 15] * 6 + ['  ...........  '] + ['     .....     '], tint={'floor': 'grey'})
    r.add('mirror', 0, 0).add('greatwin', 2, 0).add('trophies', 3, 0).add('mirror', 5, 0).add('bigpic', 6, 0).add('mirror', 9, 0).add('trophies', 10, 0).add('greatwin', 12, 0).add('mirror', 14, 0)
    r.rug('pink', 3, 3, 9, 5, 'wine')
    r.add('glasstable', 6, 5).add('armL', 4, 5).add('armR', 9, 5)
    r.add('bushpot', 0, 6).add('bushpot', 14, 6).add('statue', 1, 3) .add('statue', 13, 3)
    return house('LumaraCity_House1', r, 7, {0: (8, 4)})


def lumara2():
    """City flat: long sofa, big dining table, a phone that never rings."""
    r = Room('LUMARA_HOUSE2', 'LumaraCity_House2', 'condo', ['.' * 9] * 2 + ['.' * 14] * 6 + ['       .....  '])
    r.add('whitecase', 0, 0).add('win', 2, 0).add('longsofa', 3, 1).add('win', 6, 0).add('phone', 7, 0).add('tv', 8, 0)
    r.add('sink', 9, 3).add('cupboard', 11, 2).add('wallplant', 13, 2)
    r.add('octa4', 2, 4).add('stool', 1, 5).add('stool', 6, 6).add('stool', 3, 8).add('stool', 4, 8)
    r.add('sofaside', 13, 6).add('palm', 0, 8)
    return house('LumaraCity_House2', r, 9, {0: (9, 6)})


def cloud1():
    """Grandmother's parlour, with the letters she keeps waiting for."""
    r = Room('CLOUD_HOUSE1', 'CloudRidge_House1', 'club', ['...........  '] * 2 + ['.............'] * 5 + ['   .....     '], tint={'wall': 'lilac'})
    r.add('bookcase', 0, 0).add('win', 2, 0).add('pic', 3, 0).add('note', 4, 0).add('bigpic', 5, 0).add('win', 7, 0).add('cupboard', 8, 0)
    r.rug('pink', 3, 3, 6, 5, 'violet')
    r.add('sofa', 5, 3) .add('clubtable', 5, 5).add('armL', 4, 5).add('armR', 7, 5)
    r.add('tank', 0, 4).add('plant', 12, 4).add('plant', 0, 7).add('plant', 12, 7)
    return house('CloudRidge_House1', r, 5, {0: (9, 4)})


def cloud2():
    """The black belt trains here for round eleven."""
    r = Room('CLOUD_HOUSE2', 'CloudRidge_House2', 'dojo', ['.' * 13] * 7 + ['    .....    '])
    r.add('roundwin', 1, 0).add('dojoscroll', 3, 0).add('dojoscroll', 5, 0).add('dojoscroll', 7, 0).add('dojoscroll', 9, 0).add('roundwin', 11, 0)
    r.rug('mat', 3, 3, 7, 5)
    r.add('flower', 6, 1)
    r.add('robot', 1, 3).add('robot', 11, 3).add('barrel', 0, 7).add('barrel', 12, 7).add('barrel', 0, 6)
    return house('CloudRidge_House2', r, 6, {0: (6, 5)})


def drake1():
    """Hall of the dragon clan elder."""
    r = Room('DRAKE_HOUSE1', 'Drakeshire_House1', 'brown', ['   .........   '] * 2 + ['.' * 15] * 4 + ['   .........   '] * 2)
    r.add('banner', 3, 0).add('banner', 5, 0).add('banner', 9, 0).add('banner', 11, 0)
    r.rug('blue', 5, 2, 5, 7, 'wine')
    r.add('statue', 4, 3).add('statue', 10, 3)
    r.add('capchair', 7, 2)
    r.add('clothtable', 0, 5, 'red').add('cushion', 2, 5).add('cushion', 2, 6)
    r.add('clothtable', 13, 5, 'red').add('cushion', 12, 5).add('cushion', 12, 6)
    r.add('urn', 3, 8, 'gold').add('urn', 11, 8, 'gold')
    return house('Drakeshire_House1', r, 7, {0: (7, 5)})


# ================================================================================================ the player's house and the lab
def players_1f():
    """TV at (6, 1), Mom at (8, 4) with the healing spot below her, stairs at (10, 2): all where the scripts expect them.
    New: the sitting nook on the right, the longer entrance, table and rug."""
    r = Room('LAYOUT_PALLET_TOWN_PLAYERS_HOUSE_1F_FRLG', 'PlayersHouse1F', 'parquet', ['.............   '] * 4 + ['................'] * 4 + [' .......        '])
    r.add('sink', 0, 1).add('cupboard', 2, 0).add('fridge', 5, 0).add('tv', 6, 0).add('curtain', 7, 0).add('pic', 9, 0).add('stairsup', 11, 1).add('runnerup', 10, 2)
    r.rug('navy', 2, 3, 6, 4, 'sea')
    r.add('checktable', 4, 4).add('chairL', 3, 4).add('chairL', 3, 5).add('chairR', 6, 4).add('chairR', 6, 5)
    r.add('win2', 13, 4).add('bookcase', 14, 4).add('sofaside', 15, 7).add('woodtable', 13, 7).add('plant', 0, 8).add('plant', 9, 8).add('tank', 0, 4)
    r.mat(4, wide=True)
    put('PalletTown_PlayersHouse_1F_Frlg', r, tileset('PlayersHouse', 'players_house'), exits={0: (5, 10), 1: (4, 10), 3: (3, 10)}, keep_layout=True)


def players_2f():
    """PC at (1, 1), notice at (11, 1), stairs at (10, 2), TV and game at (6, 5), start on (6, 6): unchanged. The rest is new."""
    r = Room('LAYOUT_PALLET_TOWN_PLAYERS_HOUSE_2F_FRLG', 'PlayersHouse2F', 'parquet', ['.............  '] * 3 + ['...............'] * 4)
    r.add('bedpcdesk', 1, 0).add('drawers', 0, 0).add('bookcase', 3, 0).add('win2', 5, 0).add('win2', 6, 0).add('stairsdown', 8, 1).add('runner', 10, 2).add('note', 11, 0).add('win2', 13, 3)
    r.rug('orange', 4, 4, 5, 4, 'sea')
    r.add('nes', 6, 3)
    r.add('bed', 12, 5).add('plant', 0, 7).add('box', 0, 4).add('palm', 9, 7)
    for x in (12, 14):                                                     # beside the bed: FireRed's own heights, so you stand in front of it
        for y, h in ((6, 0), (7, 4), (8, 0)): r.cells[x, y].high = h
    put('PalletTown_PlayersHouse_2F_Frlg', r, tileset('PlayersRoom', 'players_room', stock='G1'), keep_layout=True)


def lab():
    """Almond's lab. The middle (starter table, desk, walking lanes, triggers in front of the shelves) is where the scenes need it.
    New: the machine wing on the right, the work table on the left, the waiting corner."""
    r = Room('LAYOUT_PALLET_TOWN_PROFESSOR_OAKS_LAB', 'AlmondsLab', 'labdiag', ['.' * 22] * 6 + ['.' * 13] * 5)
    r.add('labconsole', 0, 0).add('labpanel', 1, 0).add('labpc', 2, 0).add('labflat', 4, 1).add('scroll', 6, 0).add('scroll', 7, 0).add('labwin', 8, 0)
    r.add('whitecase', 9, 0).add('cabinet', 11, 0).add('computers', 13, 0).add('computers', 16, 0).add('machine', 19, 0)
    r.add('startable', 8, 4)
    r.add('bigtable', 0, 3).add('labbook', 1, 4, over=True).add('labstool', 3, 4)
    r.add('labdesk', 13, 4).add('labstool', 14, 6).add('scope', 17, 4).add('labstool', 18, 5).add('bigmachine', 20, 5)
    r.add('whitecase', 0, 7).add('cabinet', 2, 7).add('labconsole', 4, 7).add('labconsole', 8, 7).add('whitecase', 9, 7).add('cabinet', 11, 7)
    r.add('plant', 0, 11).add('labsofaR', 12, 10)
    r.mat(6, wide=True)
    put('PalletTown_ProfessorOaksLab_Frlg', r, tileset('AlmondsLab', 'almonds_lab'), exits={0: (6, 12), 1: (7, 12), 2: (5, 12)}, keep_layout=True)


# ================================================================================================ Pokemon Centers
def recolour(accent, floor):
    """Town colours of the Center: accent for the red and orange parts, floor for the cream parts."""
    go = hsv(lambda h, s, v: accent(h, s, v) if (h < 32 or h > 340) and s > .3 else floor(h, s, v) if 32 <= h <= 70 and s < .52 and v > .5 else (h, s, v))
    return lambda pk, cols: [go(*c) for c in cols] if pk[0] in ('PC', 'M') else cols


CENTER_LOOK = {
    'Tidemark': recolour(lambda h, s, v: (200, s * .8, v * .98), lambda h, s, v: (190, s * .35, v)),
    'Duskmurk': recolour(lambda h, s, v: (272, s * .55, v * .85), lambda h, s, v: (265, s * .4, v * .84)),
    'Glacia': recolour(lambda h, s, v: (218, s * .62, v), lambda h, s, v: (212, s * .25, v)),
    'DuneScar': recolour(lambda h, s, v: (24, s * .82, v * .95), lambda h, s, v: (36, s * 1.05, v * .97)),
    'Lumara': recolour(lambda h, s, v: (352, s * .95, v * .95), lambda h, s, v: (220, s * .12, v * .97)),
    'CloudRidge': recolour(lambda h, s, v: (160, s * .62, v * .88), lambda h, s, v: (95, s * .35, v * .97)),
    'Drakeshire': recolour(lambda h, s, v: (4, s * 1.05, v * .82), lambda h, s, v: (38, s * 1.1, v * .9))}


def center(town, rug, wing, left):
    r = Room('CENTER_' + town.upper(), town + 'Center', 'center', ['.............      '] * 3 + ['...................'] * 6 + ['    .......        '])
    r.add('cornerL', 0, 0).add('counter', 4, 0).add('pctop', 11, 0).add('cornerR', 12, 0).add('cornerR', 18, 3)
    r.fixed(11, 1, 0x62 | 0x400).add('pcbase', 11, 2)
    r.add('footL', 0, 10).add('footR', 18, 10).add('footL', 4, 11).add('footR', 10, 11)
    r.add('emblem', 6, 5)
    if rug: r.rug(*rug)
    for p in left + wing: r.add(*p[:3], **(p[3] if len(p) > 3 else {}))
    r.mat(7)
    return r


def centers():
    T = lambda t: dict(tint=t)
    rooms = {
        'Tidemark': (('navy', 13, 6, 6, 4, 'sea'), [('pcmap', 13, 3), ('longsofa', 15, 4), ('pcglass', 15, 7), ('seatB', 14, 7), ('seatB', 17, 7), ('palm', 12, 9)],
                     [('bookcase', 1, 0), ('tank', 0, 4), ('tank', 0, 6), ('palm', 3, 1), ('palm', 5, 10), ('palm', 9, 10)]),
        'Duskmurk': (('green', 13, 6, 6, 4, 'moss'), [('win', 13, 3), ('bookcase', 14, 3), ('win', 16, 3), ('woodtable', 15, 7), ('ochairL', 14, 7), ('ochairR', 17, 7), ('bushpot', 12, 9)],
                     [('bushpot', 1, 1), ('bookcase', 2, 0), ('bushpot', 0, 5), ('woodtable', 1, 6), ('ochairR', 3, 7), ('bushpot', 5, 10), ('bushpot', 9, 10)]),
        'Glacia': (('pink', 13, 6, 6, 4, 'red'), [('fireplace', 14, 3), ('win2', 13, 3), ('win2', 17, 3), ('armL', 13, 7), ('armR', 18, 7), ('clothtable', 15, 7)],
                   [('bookcase', 1, 0), ('plant', 3, 1), ('armL', 0, 5), ('clubtable', 1, 5), ('plant', 5, 10), ('plant', 9, 10), ('box', 0, 8)]),
        'DuneScar': (('orange', 13, 6, 6, 4, 'clay'), [('pic', 13, 3), ('win2', 14, 3), ('win2', 15, 3), ('bigpic', 16, 3), ('clothtable', 15, 7), ('cushion', 14, 7), ('cushion', 14, 8), ('cushion', 17, 7), ('cushion', 17, 8)],
                     [('bluecab', 1, 0), ('urn', 2, 2, T('clay')), ('urn', 3, 2, T('clay')), ('cratestack', 0, 4), ('box', 1, 5), ('palm', 0, 7), ('palm', 5, 10), ('palm', 9, 10)]),
        'Lumara': (('navy', 13, 6, 6, 4), [('vending', 13, 3), ('vending2', 14, 3), ('win', 15, 3), ('win', 16, 3), ('phone', 17, 3), ('pcglass', 15, 7), ('seatY', 14, 7), ('seatB', 14, 8), ('seatB', 17, 7), ('seatY', 17, 8)],
                   [('whitecase', 1, 0), ('bushpot', 3, 1), ('labsofaL', 0, 4), ('pcglass', 1, 7), ('seatB', 3, 7), ('seatY', 3, 8), ('bushpot', 5, 10), ('bushpot', 9, 10)]),
        'CloudRidge': (('pink', 13, 6, 6, 4, 'violet'), [('bookcase', 13, 3), ('bigpic', 15, 3), ('pic', 17, 3), ('clubtable', 15, 7), ('armL', 14, 7), ('armR', 17, 7), ('plant', 12, 9)],
                       [('drawers', 1, 0), ('wallplant', 2, 0), ('drawers', 3, 0), ('sofa', 0, 4), ('clubtable', 0, 6), ('flower', 5, 10), ('flower', 9, 10)]),
        'Drakeshire': (('blue', 13, 6, 6, 4, 'wine'), [('banner', 13, 3), ('banner', 17, 3), ('map', 15, 3), ('clothtable', 15, 7), ('capchair', 14, 7), ('capchair', 17, 7)],
                       [('banner', 1, 0), ('banner', 3, 0), ('drawers', 2, 0), ('statue', 0, 4), ('clothtable', 0, 7), ('stool', 2, 8), ('statue', 5, 10), ('statue', 9, 10)])}
    for town, (rug, wing, left) in rooms.items():
        r = center(town, rug, wing, left)
        ts = tileset('Center' + town, 'center_' + town.lower(), variants={'': CENTER_LOOK[town]}, pin_pals={8: ('PC', 8, None)}, pin_tiles={i: ('PC', i) for i in (33, 2, 49, 18)})
        folder = {'Tidemark': 'TidemarkTown', 'Duskmurk': 'DuskmurkTown', 'Glacia': 'GlaciaCity', 'Lumara': 'LumaraCity'}.get(town, town)
        put(folder + '_PokemonCenter_1F', r, ts, people={0: (7, 2)}, exits={0: (7, 11)})
        MAPS[folder + '_PokemonCenter_1F']['closed'] = {(x, 2) for x in range(4, 11)} | {(0, 10), (18, 10), (4, 11), (10, 11)}


# ================================================================================================ Marts
def shopcolours(floor, trim, wall):
    """Town colours of the Mart: the blue floor, the green trim, the yellow wall."""
    go = hsv(lambda h, s, v: floor(h, s, v) if 200 <= h <= 235 and s > .3 else trim(h, s, v) if 90 <= h <= 170 and s > .2 else wall(h, s, v) if 40 <= h <= 65 and s > .15 else (h, s, v))
    return lambda pk, cols: [go(*c) for c in cols] if pk[0] == 'M' else cols


SAME = lambda h, s, v: (h, s, v)
MART_LOOK = {
    'Tidemark': shopcolours(lambda h, s, v: (185, s * .7, v * .97), lambda h, s, v: (205, s, v), lambda h, s, v: (190, s * .3, v)),
    'Duskmurk': shopcolours(lambda h, s, v: (265, s * .55, v * .82), lambda h, s, v: (285, s * .7, v * .7), lambda h, s, v: (270, s * .45, v * .82)),
    'Glacia': shopcolours(lambda h, s, v: (208, s * .45, v), lambda h, s, v: (215, s * .9, v), lambda h, s, v: (212, s * .22, v)),
    'DuneScar': shopcolours(lambda h, s, v: (32, s * .75, v * .95), lambda h, s, v: (18, s * 1.2, v * .85), lambda h, s, v: (40, s * .9, v)),
    'Lumara': shopcolours(lambda h, s, v: (222, s * .22, v * .9), lambda h, s, v: (352, s * 1.4, v * .85), lambda h, s, v: (220, s * .1, v)),
    'CloudRidge': shopcolours(lambda h, s, v: (145, s * .5, v * .85), lambda h, s, v: (160, s, v * .85), lambda h, s, v: (95, s * .5, v)),
    'Drakeshire': shopcolours(lambda h, s, v: (14, s * .75, v * .72), lambda h, s, v: (4, s * 1.5, v * .72), lambda h, s, v: (36, s * 1.2, v * .92))}


def marts():
    """Clerk, till and counter keep FireRed's places (clerk (2, 3)); the hall behind them is new: long aisle, corner shop window, stock corner."""
    extra = {'Tidemark': [('palm', 4, 7), ('tank', 13, 6), ('cushion', 6, 2)][:2],
             'Duskmurk': [('bushpot', 4, 7), ('cratestack', 13, 6)],
             'Glacia': [('plant', 4, 7), ('box', 13, 6), ('box', 13, 7)],
             'DuneScar': [('urn', 4, 7, dict(tint='clay')), ('urn', 4, 8, dict(tint='clay')), ('cratestack', 13, 6)],
             'Lumara': [('bushpot', 4, 7), ('vending', 13, 5)],
             'CloudRidge': [('plant', 4, 7), ('flower', 13, 6)],
             'Drakeshire': [('statue', 4, 7), ('box', 13, 6), ('box', 13, 7)]}
    for town, more in extra.items():
        r = Room('MART_' + town.upper(), town + 'Mart', 'mart', ['..............'] * 4 + ['    ..........'] * 3)
        r.add('mcornerL', 0, 0).add('mcornerR', 13, 0).add('register', 0, 1).add('shopnote', 1, 0).add('shopwin', 4, 0).add('shopwin', 5, 0).add('shopwin', 6, 0)
        r.add('cooler', 7, 0).add('cooler', 10, 0)
        r.add('rack', 7, 3).add('rack', 10, 3)
        for m in more: r.add(*m[:3], **(m[3] if len(m) > 3 else {}))
        r.mat(9)
        ts = tileset('Mart' + town, 'mart_' + town.lower(), variants={'': MART_LOOK[town]})
        folder = {'Tidemark': 'TidemarkTown', 'Duskmurk': 'DuskmurkTown', 'Glacia': 'GlaciaCity', 'Lumara': 'LumaraCity'}.get(town, town)
        put(folder + '_Mart', r, ts, exits={0: (9, 8)})
        MAPS[folder + '_Mart']['closed'] = {(x, y) for x in range(4) for y in (2, 3)}


# ================================================================================================ harbors
def harbors():
    """Waiting terraces around a small basin. Door (8, 2), arrival spot (8, 5), sailor (8, 6), gangway (8, 7) and boat (8, 9) stay in place."""
    look = {'Tidemark': lambda h, s, v: (200, s * .8, v), 'Duskmurk': lambda h, s, v: (270, s * .5, v * .8), 'Glacia': lambda h, s, v: (212, s * .45, v), 'DuneScar': lambda h, s, v: (24, s * .9, v * .95)}
    grid = ['2c3 288 288 288 288 288 288 289 288 288 288 288 288 288 288 288 288 288 288 2c5',
            '2cb 292 290 292 290 292 291 2c0 2c1 2c2 290 292 290 292 290 292 290 292 290 2cd',
            '2c4 29a 298 29a 298 29a 299 2c8 2c9 2ca 298 29a 298 29a 298 29a 298 29a 298 2c6',
            '2cc 282 282 282 282 282 282 282 282 282 282 282 282 282 282 282 282 282 282 2ce',
            '281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281',
            '281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281 281',
            '281 281 281 28c 28d 28d 28d 295 281 29d 28d 28d 28d 28e 281 281 281 281 281 281',
            '281 281 281 294 120 123 123 2ac 2ad 2ae 123 123 121 296 281 281 281 281 281 281',
            '28d 28d 28d 297 12a 12b 12b 12b 12b 12b 12b 12b 12c 296 281 281 281 281 281 281',
            '123 123 123 123 131 12b 12b 12b 12b 12b 12b 12b 12c 28f 28d 28d 28d 28d 28d 28d',
            '12b 12b 12b 12b 12b 12b 12b 12b 12b 12b 12b 12b 130 123 123 123 123 123 123 123',
            ' '.join(['12b'] * 20), ' '.join(['2a5'] * 20)]
    extra = {'Tidemark': [('palm', 0, 5), ('palm', 12, 4), ('palm', 19, 7), ('bench', 1, 4), ('bench', 15, 5), ('bench', 15, 7), ('tank', 18, 4)],
             'Duskmurk': [('bushpot', 0, 5), ('bushpot', 12, 4), ('reeds', 18, 6), ('bench', 1, 4), ('bench', 15, 5), ('cratestack', 19, 3), ('box', 18, 4)],
             'Glacia': [('plant', 0, 5), ('plant', 12, 4), ('bench', 1, 4), ('bench', 15, 5), ('bench', 15, 7), ('box', 19, 4), ('box', 18, 4), ('box', 19, 5)],
             'DuneScar': [('palm', 0, 5), ('urn', 12, 4, dict(tint='clay')), ('urn', 12, 5, dict(tint='clay')), ('bench', 1, 4), ('clothtable', 16, 6), ('cushion', 15, 6), ('cushion', 18, 6), ('cratestack', 19, 3)]}
    for town, more in extra.items():
        r = Room.raw('HARBOR_' + town.upper(), town + 'Harbor', 'IH', grid)
        r.border = [0x280] * 4
        for m in more: r.add(*m[:3], **(m[3] if len(m) > 3 else {}))
        go = hsv(lambda h, s, v, f=look[town]: f(h, s, v) if (h < 20 or h > 340) and s > .3 else (h, s, v))
        ts = tileset('Harbor' + town, 'harbor_' + town.lower(), prim='GEN', variants={'': (lambda go: lambda pk, cols: [go(*c) for c in cols] if pk[0] == 'IH' else cols)(go)})
        folder = {'Tidemark': 'TidemarkTown', 'Duskmurk': 'DuskmurkTown', 'Glacia': 'GlaciaCity'}.get(town, town)
        put(folder + '_Harbor', r, ts, exits={0: (8, 2)})


# ================================================================================================
for f in (tidemark_house, shell_house, duskmurk1, duskmurk2, glacia1, glacia2, glacia3, dune1, dune2, lumara1, lumara2, cloud1, cloud2, drake1,
          players_1f, players_2f, lab, centers, marts, harbors): f()

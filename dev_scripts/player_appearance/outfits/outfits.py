"""The six outfits: colours, region maps and hand placed details."""

# role -> palette slot. The same for all six outfits, so one recolour table fits all of them.
SLOT = {'.': 0, 'a': 1, 'b': 2, 'c': 3, 'h': 4, 'i': 5, 'j': 6, 'm': 7, 'n': 8, 'o': 9,
        'x': 10, 'y': 11, 'w': 12, 'g': 13, 'k': 14, '#': 15}

BASE = {'c': 'c', '#': '#'}


def region(**kw):
    d = dict(BASE)
    d.update(kw)
    return d


ISLANDER = region(T='w', U='g', J='m', K='n', L='o', D='w', M='m', N='n', O='o', E='n', S='m', R='n',
                  F='a', G='b', C='m', H='a', I='b', W='x', V='y', P='x', Q='y', X='a', Y='b', Z='k', z='k', q='a')
EXPLORER = region(T='m', U='n', J='m', K='n', L='o', D='n', M='m', N='n', O='o', E='n', S='m', R='n',
                  F='n', G='o', C='o', H='w', I='g', W='o', V='o', P='k', Q='k', X='x', Y='y', Z='y', z='y', q='y')
EXPLORER['c'] = '#'
RUNNER = region(T='o', U='o', J='m', K='n', L='o', D='x', M='n', N='n', O='o', E='x', S='m', R='n',
                F='n', G='o', C='x', H='a', I='b', W='o', V='o', P='k', Q='k', X='k', Y='k', Z='w', z='g', q='w')
# female cuts: W V P Q are the skirt or the flared coat hem
ISLANDER_F = dict(ISLANDER)
EXPLORER_F = dict(EXPLORER, W='n', V='o', P='w', Q='g')
RUNNER_F = dict(RUNNER, W='k', V='#', P='x', Q='y')

# Details per outfit and view: (layer, first row, art). Layers: 'under' the body, 'body' over it (under the
# head), 'top' over the head. They follow the body of the pose.
SHIRT_FRONT = '''
......y....y......
.......yxxy.......
...w..........w...
............w.....
'''
BRAID_BACK = '''
.......jihj.......
.......jhij.......
.......jihj.......
.......jhij.......
.......jihj.......
.......yxxy.......
.......jhij.......
........jj........
'''
BRAID_FRONT = '''
.jihj.............
..jihj............
..jhij............
...jihj...........
...jhij...........
...jihj...........
...jyxy...........
....jhj...........
.....j............
'''
BRAID_SIDE = '''
............jhij..
............jihj..
............jhij..
............jihj..
............jhij..
............jihj..
............yxyj..
............jhj...
.............j....
'''
BRAID_RUN = '''
...........jhij...
............jihj..
............jhiij.
.............jihj.
.............jhiij
..............jyxy
..............jhij
...............jj.
'''
PACK_SIDE = '''
............####..
...........#xxxx#.
...........#yyyxx#
...........#xxyxx#
...........#xxyxx#
...........#yyyxy#
...........#yyyy#.
............####..
'''
# bounced up, so the swinging arm does not cut it into specks
PACK_RUN = '''
.............###..
............#xxx#.
............#xxyx#
............#yyxx#
............#yyyy#
............#yyyy#
'''
HOOD_SIDE = '''
..........ggwww#..
.....#wwwwwwwgw#..
.....#yxxxxxyg#...
......#yyyyy#.....
'''
PHONES_SIDE = '''
...........#x#....
.........##yx#....
........#xx#y#....
.......#xwyx#.....
.......#xyyx#.....
........#xx#......
'''
DETAILS = {
    'islander_m': {
        'front': [('body', 21, SHIRT_FRONT)],
        'back': [('body', 22, '''
.......w..........
...........w......
.....w............
.........w........
''')],
        'side': [('body', 21, '''
...........w......
..................
..................
.........w........
''')],
    },
    'islander_f': {
        'front': [('top', 18, BRAID_FRONT)],
        'back': [('body', 20, BRAID_BACK), ('body', 22, '''
.....w......w.....
''')],
        'side': [('under', 18, BRAID_SIDE)],
        'RW0': [('under', 18, BRAID_SIDE)],
        'RW1': [('under', 17, BRAID_RUN)],
        'RW2': [('under', 17, BRAID_RUN)],
    },
    'explorer_m': {
        'front': [('body', 19, '''
..#wwg......gww#..
..#wgwwwwwwwwgw#..
...#gyxxxxxxyg#...
....kyyxxxxyyk....
....k..#xyo..k....
....k..#xyo..k....
.......#yyo.......
........##........
''')],
        'back': [('body', 20, '''
..#wwwwwwwwwwww#..
...#gwwggggwwg#...
....#yyyyyyyy#....
....#xxxxxxxx#....
....#xyyyyyyx#....
....#xxxwgxxx#....
....#xyyyyyyx#....
....#yyyyyyyy#....
.....########.....
''')],
        'side': [('under', 21, PACK_SIDE), ('body', 19, HOOD_SIDE)],
        'RW1': [('under', 19, PACK_RUN), ('body', 19, HOOD_SIDE)],
    },
    'runner_m': {
        'front': [('body', 20, '''
...#x#......#x#...
..#xwx#....#xwx#..
...#yy#....#yy#...
''')],
        'back': [('body', 20, '''
...#xxxxxxxxxx#...
...#xy######yx#...
....##......##....
''')],
        'side': [('body', 18, PHONES_SIDE)],
    },
}
DETAILS['explorer_f'] = DETAILS['explorer_m']
DETAILS['runner_f'] = DETAILS['runner_m']

OUTFITS = {
    'islander_m': dict(sex='m', region=ISLANDER, title='Islander',
        colors=dict(a=(255, 214, 176), b=(228, 160, 120), c=(132, 72, 64), h=(224, 176, 104), i=(176, 120, 64), j=(96, 60, 40),
                    m=(72, 200, 192), n=(40, 152, 160), o=(24, 88, 112), x=(248, 176, 96), y=(200, 112, 64))),
    'islander_f': dict(sex='f', region=ISLANDER_F, title='Islander',
        colors=dict(a=(255, 214, 176), b=(228, 160, 120), c=(132, 72, 64), h=(152, 104, 80), i=(104, 64, 56), j=(56, 32, 40),
                    m=(255, 136, 120), n=(216, 80, 88), o=(136, 40, 64), x=(255, 208, 96), y=(216, 144, 56))),
    'explorer_m': dict(sex='m', region=EXPLORER, title='Explorer',
        colors=dict(a=(255, 214, 176), b=(228, 160, 120), c=(132, 72, 64), h=(216, 112, 72), i=(160, 64, 48), j=(80, 32, 40),
                    m=(96, 152, 208), n=(56, 104, 168), o=(32, 56, 104), x=(248, 184, 72), y=(200, 112, 48))),
    'explorer_f': dict(sex='f', region=EXPLORER_F, title='Explorer',
        colors=dict(a=(255, 214, 176), b=(228, 160, 120), c=(132, 72, 64), h=(236, 226, 200), i=(200, 180, 150), j=(120, 96, 96),
                    m=(96, 184, 144), n=(48, 128, 112), o=(24, 72, 80), x=(255, 144, 88), y=(200, 80, 64))),
    'runner_m': dict(sex='m', region=RUNNER, title='Night runner',
        colors=dict(a=(255, 214, 176), b=(228, 160, 120), c=(132, 72, 64), h=(112, 136, 200), i=(64, 80, 144), j=(32, 32, 72),
                    m=(120, 120, 152), n=(80, 80, 112), o=(48, 48, 72), x=(88, 240, 224), y=(32, 160, 176))),
    'runner_f': dict(sex='f', region=RUNNER_F, title='Night runner',
        colors=dict(a=(255, 214, 176), b=(228, 160, 120), c=(132, 72, 64), h=(224, 128, 176), i=(168, 72, 128), j=(80, 32, 72),
                    m=(136, 112, 160), n=(88, 72, 120), o=(52, 40, 80), x=(255, 224, 80), y=(216, 144, 40))),
}
COMMON = {'w': (248, 248, 248), 'g': (176, 184, 208), 'k': (72, 72, 96), '#': (24, 24, 32)}
for _o in OUTFITS.values():
    _o['colors'].update(COMMON)

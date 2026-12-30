"""Hand drawn heads, 18 wide. Letters are palette roles (see art.py).
view -> list of rows. Row 0 of every head lands on the same frame row, so baselines match."""

# Shared faces (drawn first; the hair is drawn over them).
FACE_FRONT = '''
..................
..................
..................
..................
..................
..................
..................
..................
....baaaaaaaab....
..ccaaaaaaaaaacc..
.cabaaaaaaaaaabac.
.cbbaw#aaaa#wabbc.
..ccaw#aaaa#wacc..
...cbaaaaaaaabc...
....cbaabbaabc....
.....ccbbbbcc.....
'''
FACE_SIDE = '''
..................
..................
..................
..................
..................
..................
..................
..................
....aaaaaaab......
...caaaaaaabb.....
...caaaaaaabb.....
...ca#waaabcab....
...ca#waaabcbb....
...caaaaaabbb.....
...cbaaaabbb......
....cccbbb........
'''

HEADS = {}

# 1. Islander (male): loose wavy mop with a side part.
HEADS['islander_m'] = dict(
front='''
......jjjj.jj.....
....jjihhijihjj...
...jihhhhiihhiij..
..jihhhiiihhiiiij.
..jhhiiiihhiiihij.
.jihiiiihiiiiihhij
.jhiiiiihiiijiiiij
jiiijiiiiiijijiiij
jiijbjiiijjabjiiij
jijjabjijbaaabjjij
.jj..ajjaaaa..jjj.
.j............jj..
..................
..................
..................
..................
''',
side='''
.....jjjjj.jj.....
...jjihhhijihjj...
..jihhhhiihhhiijj.
.jihhhiihhhiiiiij.
.jhhiihhhiiiiiiiij
jihiihhiiiiijiihij
jiijihiiiijiiiiiij
.jj.jiijiijiiihiij
....bjjbjiijiiiiij
....ab.bbjiiijiij.
........abjjiiiij.
..........cjjiijj.
...........bjiij..
...........jjjj...
..................
..................
''',
back='''
.....jj.jjjj......
...jjhijihhijj....
..jiihhiihhhhiij..
.jiiiihhiiihhhiij.
.jihiiihhiiiihhij.
jihhiiiiihiiiiihij
jiiiijiiiihiiiiihj
jiiijiiiiiiiijiiij
jihiiiiijiiiiijiij
jiiiijiiijiiiiiiij
.jjiijiiiiijiiijj.
.cjiiiijiiiijiijc.
.cbjjiiijiijiijbc.
..cjjjiijjiijjjc..
.....jjj##jjj.....
......#bbbb#......
''')

# 2. Islander (female): side part, flower, one long braid.
HEADS['islander_f'] = dict(
front='''
......jjjjjj......
....jjhhhhiijj....
...jihhhhiiiiij...
..jihhhhiiihjwwj..
.jiihhhiiihjwxywj.
.jihhhiiiihjwyxgj.
jiihhiiiihiijwgjij
jiihiiiihijbjjjjij
jiiiiiijjbaabjiiij
jiiijjbaaaaaabjiij
jiijbaaaaaaaaabjij
.jjj..........jjj.
.jij..........jj..
.jij..............
..................
..................
''',
side='''
......jjjjjj......
....jjihhhhijj....
...jihhhhhiiiij...
..jihhhhiiiiiiij..
..jhhhiiijwwjiiij.
.jihiiiijwxywjiij.
.jiiijiijwyxgjihij
.jiijiiiijwgjiiiij
..jjbjiiijjjiiiiij
....aabjiiijiiiiij
......abjiijiiiij.
........bjijiiijj.
.........jjiiijj..
..........jjjjj...
..................
..................
''',
back='''
......jjjjjj......
....jjiihhhhjj....
...jiiiihhhhhij...
..jwwjhiiihhhhij..
.jwxywjihiiihhhij.
.jwyxgjiihiiihhhij
jijwgjiiiihiiihhij
jiijjiihiiiihiihij
jiiihiiihiiiihiiij
jjiiihiiihiiiihijj
jjiiiiiiiiiiiiiijj
.jjjiiijiijiiijjj.
..jjjiijiijiijjj..
...cjjjiiiijjjc...
....cbjjhijjbc....
......#jihj#......
''')

# 3. Explorer (male): short sides, spikes brushed up and across.
HEADS['explorer_m'] = dict(
front='''
.......jj...jj....
..jj.jjhijjjhj....
..jhjjhhihhihijj..
...jhhhihhihhiihj.
.jjhhhihhihhiiij..
..jhhihhiihiiiiijj
.jihhihiiihiiihiij
..jiihiiijhiijiij.
.jiijijjijjijbjij.
.jiibjbbjbajbajij.
.jjb..........bjj.
..j............j..
..................
..................
..................
..................
''',
side='''
....jj..jj.jj.....
...jhj.jhjjhj.jj..
...jhijhhihhijhj..
..jhhihhihhiihij..
.jihhihhihhiihijj.
jjhhihhihiihiiiij.
.jjiihhihiiiiihij.
...jiijiijiiiiiijj
....jbjijiijiiiij.
....bajbjijjiiiij.
.........bjjjiijj.
..........cbjiij..
...........bjjj...
...........bjj....
..................
..................
''',
back='''
....jj...jj.......
....jhjjjihjj.jj..
..jjihihhihhjjhj..
.jhiihhihhihhhj...
..jiiihhihhihhhjj.
jjiiiiihiihhihhj..
jiihiiihiiihihhij.
.jiijiihiijiihiij.
.jiijiiiiijiijiij.
.jiiijiijiijiiiij.
.jjiiiijiiiiiiijj.
.cjjiijiiijijjjjc.
.cbjjjijijjijjjbc.
..cbjjjjjjjjjjbc..
....cbbjjjjbbc....
......#bbbb#......
''')

# 4. Explorer (female): chin-length bob, straight fringe, ear muffs.
HEADS['explorer_f'] = dict(
front='''
.....yyyyyyyy.....
....yxxxxxxxxy....
...yjhhhhhhiijy...
..jjhhhhhiiiiijj..
..jhhhhiiiihiiij..
.jihhhiiiihiiiiij.
.jhhhiihiihiiiiij.
.jihiiihiiihiihij.
yyiiiiihiiihiiiiyy
xxyiijiijiijiijyxx
wxxjjbjjbjjbjjbxxw
xxyi..........iyxx
yyii..........iiyy
.jiij........jiij.
.jjiij......jiijj.
...jjj......jjj...
''',
side='''
......yyyy........
....jjxxxxjjj.....
...jihhyxxiiijj...
..jihhhhyxxiiiij..
.jihhhhiyxxiiihij.
.jhhhiiiiyxxiiiij.
.jhhiihiiyxxiiihij
.jiiiihiiyxxiiiiij
.jiijiijyyyyyiiiij
..jjbjiyxxxxxyiiij
....abjyxwwxxyihij
......jyxwxxxyiiij
......jyxxxxxyiiij
......jiyyyyyiiij.
......jjiiiiiijj..
.......jjjjjjj....
''',
back='''
.....yyyyyyyy.....
....yxxxxxxxxy....
...yjiihhhhhhjy...
..jjiiiihhhhhhjj..
..jiiiihiihhhhij..
.jiiiiiihiiihhhij.
.jiihiiihiiihhhhj.
.jiihiiihiiihihij.
yyiiiiihiiiihiiiyy
xxyiiiihiiiihiiyxx
wxxjiiiiiiiiiijxxw
xxyiiijiiiiijiiyxx
yyiiiijiiiiijiiiyy
.jiiiiijiiijiiiij.
.jjiiijjiiijiiijj.
...jjjjjjjjjjjj...
''')

# 5. Night runner (male): undercut, long top swept over one side.
HEADS['runner_m'] = dict(
front='''
.....jjjjjjj......
...jjhhhhhhijj....
..jhhhhhhhhiiij...
.jhhhhiiihhhiiij..
.jhhiiiiiihhhiiij.
jihiiihiiiiihhiij.
jiiihhiiiiiiihiijj
jiihiiijjjiiiiijjj
jihiiijaaajjiijkkj
jiiijjaaaaaabjbkkj
.jiij..........kj.
.jjij..........j..
..jj..............
...j..............
..................
..................
''',
side='''
......jjjjjj......
...jjjhhhhhijj....
..jhhhhhhhiiiijj..
.jhhhhiiihhiiiiij.
jihhiiiiiihhiiiij.
jihiihhiiiihiiiiij
jiihhiiijjiiiiiiij
jihiiijjbkjjiiiij.
.jiijbbbkkkkjjijj.
.jijabaabkkkkkkjj.
..jj....bkjkkkkj..
........bcjkkkkj..
.........cbkkkj...
..........bjjj....
..................
..................
''',
back='''
......jjjjjjj.....
....jjihhhhhhjj...
...jiiihhhhhhhhj..
..jiiihhhiiihhhhj.
.jiiihhhiiiiiihhj.
.jiihhiiiiihiiihij
jjiihiiiiiihhiiiij
jjjiiiiihiiiihhiij
jkkjjiiihiiiiiihij
jkkkkjjiiiijjiiiij
.jkkkkkjjjjkkjiij.
.cjkkkkkkkkkkjijc.
.cbjkkkkkkkkkkjbc.
..cbjkkkkkkkkjbc..
....cjjkkkkjjc....
......#bbbb#......
''')

# 6. Night runner (female): two small buns, parted fringe, loose strands.
HEADS['runner_f'] = dict(
front='''
.jjj..........jjj.
jhhij.jjjjjj.jhhij
jhiijjhhhiiijjiiij
jiiijhhhhiiiijiiij
.jjjhhhhjiiiiijjj.
..jhhhhijhiiiiij..
..jhhhiijhhiiiij..
.jihhiiijihiiiiij.
.jiiiiijbajiiiiij.
.jiiiijaaabjiiiij.
.jiijbaaaaaabjiij.
.jij..........jij.
.jij..........jij.
..jj..........jj..
..jj..........jj..
...j..........j...
''',
side='''
.........jjjj.....
......jjjhhiij....
....jjhhjhiiij....
...jhhhhjiiiij....
..jhhhhhijjjjij...
.jihhhhiiihhiiij..
.jhhhiiihhiiiiij..
.jhhiiihhiiiiiiij.
.jiijiiiiiiihiiij.
..jjbjiiijiihiiij.
....aajiijiiiijij.
......jij.bjiiij..
......jij.bbjij...
......jij..bjj....
.......jj.........
.......j..........
''',
back='''
.jjj..........jjj.
jhhij.jjjjjj.jhhij
jhiijjihjhhijjiiij
jiiijiihjhhhijiiij
.jjjiiihjihhhijjj.
..jiiiihjihhhhij..
..jiiiiijiiihhij..
.jiiihiijiiihhhij.
.jiihiiijiiiiihij.
.jihiiiijiiihiiij.
.jiiiiijijiiihiij.
.jiiiijiiijiiiiij.
.jjiijiijiijiiijj.
.jjjjiijbbjiijjjj.
..jj.jjbbbbjj.jj..
...j..#bbbb#..j...
''')


def rows(s, w=18):
    r = s.strip('\n').split('\n')
    for i, l in enumerate(r):
        assert len(l) == w, (i, len(l), l)
    return r


for _k, _v in HEADS.items():
    for _d in ('front', 'side', 'back'):
        try:
            _v[_d] = rows(_v[_d])
            assert len(_v[_d]) == 16, len(_v[_d])
        except AssertionError as e:
            raise SystemExit(f'{_k} {_d}: {e}')
FACE_FRONT = rows(FACE_FRONT)
FACE_SIDE = rows(FACE_SIDE)

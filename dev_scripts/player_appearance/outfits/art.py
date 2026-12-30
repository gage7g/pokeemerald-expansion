"""Puts a frame together: body pose -> clothing map -> details -> head."""
import heads, bodies
from outfits import OUTFITS, SLOT, DETAILS

W = 32
X0 = 7          # the 18 wide art sits at columns 7..24, so the character is centred in the frame
BODY_Y, HEAD_Y = 20, 5


class Frame:
    def __init__(self):
        self.px = [['.'] * W for _ in range(32)]

    def put(self, x, y, ch):
        if ch != '.' and 0 <= x < W and 0 <= y < 32:
            self.px[y][x] = ch
        elif ch != '.':
            raise SystemExit(f'pixel cut off at {x},{y}')

    def art(self, rows, x, y, remap=None):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.':
                    self.put(x + i, y + j, ' ' if ch == ' ' else (remap[ch] if remap and ch in remap else ch))


    def finish(self):
        """Closes gaps in the outline and fills specks of background between two parts."""
        dark = {}
        for y in range(32):
            for x in range(W):
                if self.px[y][x] == '.':
                    n = [self.px[b][a] for a, b in ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)) if 0 <= a < W and 0 <= b < 32]
                    if any(c in 'mnowgxk' for c in n):
                        dark[x, y] = '#'
                    elif any(c in 'ab' for c in n):
                        dark[x, y] = 'c'
                    elif any(c in 'hi' for c in n):
                        dark[x, y] = 'j'
        for (x, y), c in dark.items():
            self.px[y][x] = c
        seen = set()
        for y in range(32):
            for x in range(W):
                if self.px[y][x] != '.' or (x, y) in seen:
                    continue
                todo, area = [(x, y)], []
                seen.add((x, y))
                while todo:
                    p = todo.pop()
                    area.append(p)
                    for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)):
                        if 0 <= q[0] < W and 0 <= q[1] < 32 and q not in seen and self.px[q[1]][q[0]] == '.':
                            seen.add(q)
                            todo.append(q)
                if len(area) <= 3 and not any(p[0] in (0, W - 1) or p[1] in (0, 31) for p in area):
                    near = {self.px[q][p + d] for p, q in area for d in (-1, 1)}
                    for p in area:
                        self.px[p[1]][p[0]] = 'j' if near & set('hij') else '#'


# pose -> (view, body, body dx, head dx, head dy)
POSES = {
    'S': ('front', 'front_stand', 0, 0, 0), 'N': ('back', 'back_stand', 0, 0, 0), 'W': ('side', 'side_stand', 0, 0, 0),
    'S1': ('front', 'front_step', 0, 0, -1), 'S2': ('front', 'front_stepb', 0, 0, -1),
    'N1': ('back', 'back_step', 0, 0, -1), 'N2': ('back', 'back_stepb', 0, 0, -1),
    'W1': ('side', 'side_step1', 0, 0, -1), 'W2': ('side', 'side_step2', 0, 0, -1),
    'RS0': ('front', 'front_run0', 0, 0, 0), 'RS1': ('front', 'front_run1', 0, 0, -1), 'RS2': ('front', 'front_run1b', 0, 0, -1),
    'RN0': ('back', 'back_run0', 0, 0, 0), 'RN1': ('back', 'back_run1', 0, 0, -1), 'RN2': ('back', 'back_run1b', 0, 0, -1),
    'RW0': ('side', 'side_run0', -1, -2, 0), 'RW1': ('side', 'side_run1', -1, -2, -1), 'RW2': ('side', 'side_run2', -1, -2, -1),
    # surf
    'SS': ('front', 'front_sit', 0, 0, 0), 'SN': ('back', 'back_sit', 0, 0, 0), 'SW': ('side', 'side_sit', 0, 0, 0),
    # field move: 0-4 with a ball, 5-8 with the VS Seeker
    'I0': ('front', 'front_hold', 0, 0, 0), 'I1': ('front', 'front_hold', 0, 0, 1), 'I2': ('front', 'front_hold', 0, 0, 0),
    'I3': ('front', 'front_holdr', 0, 0, 0), 'I4': ('front', 'front_raise', 0, 0, -1),
    'I5': ('front', 'front_hold', 0, 0, 0), 'I6': ('front', 'front_holdr', 0, 0, 0),
    'I7': ('front', 'front_raise', 0, 0, -1), 'I8': ('front', 'front_raise', 0, 0, -1),
    # fishing
    'F0': ('side', 'side_back', 0, 0, 0), 'F1': ('side', 'side_back', 0, 0, -1), 'F2': ('side', 'side_cast', 0, -1, -1),
    'F3': ('side', 'side_out', 0, 0, 0),
    'F4': ('back', 'back_out', 0, 0, 0), 'F5': ('back', 'back_out', 0, 0, 0), 'F6': ('back', 'back_out', 0, 0, -1),
    'F7': ('back', 'back_fwd', 0, 0, 0),
    'F8': ('front', 'front_raiseb', 0, 0, 0), 'F9': ('front', 'front_raiseb', 0, 0, -1), 'F10': ('front', 'front_hold', 0, 0, 0),
    'F11': ('front', 'front_hold', 0, 0, 0),
    # bike
    'BS0': ('front', 'bike_front0', 0, 0, 0), 'BN0': ('back', 'bike_back0', 0, 0, 0), 'BW0': ('side', 'bike_side0', 0, -1, 0),
    'BS1': ('front', 'bike_front1', 0, 0, 0), 'BS2': ('front', 'bike_front1b', 0, 0, 0),
    'BN1': ('back', 'bike_back1', 0, 0, 0), 'BN2': ('back', 'bike_back1b', 0, 0, 0),
    'BW1': ('side', 'bike_side1', 0, -1, 0), 'BW2': ('side', 'bike_side2', 0, -1, 0),
    # VS Seeker on the bike
    'V0': ('front', 'bike_hold', 0, 0, 0), 'V1': ('front', 'bike_hold', 0, 0, 1), 'V2': ('front', 'bike_hold', 0, 0, 0),
    'V3': ('front', 'bike_holdr', 0, 0, 0), 'V4': ('front', 'bike_raise', 0, 0, -1), 'V5': ('front', 'bike_raise', 0, 0, -1),
}
# the whole picture moves inside its frame (fishing needs room for the rod); the game code moves it back
SHIFT = {'F2': (7, 0), 'F3': (7, 0), 'F10': (0, -5), 'F11': (0, -5)}
SHIFT.update({p: (0, -1) for p in POSES if p[0] in 'BV'})
# rod: hand -> tip, in art columns / frame rows, and whether the body hides it
ROD = {'F0': ((15, 24), (23, 9), 1), 'F1': ((15, 24), (20, 2), 1), 'F2': ((1, 22), (-11, 8), 0), 'F3': ((1, 23), (-12, 19), 0),
       'F4': ((16, 21), (21, 31), 0), 'F5': ((16, 21), (23, 28), 0), 'F6': ((16, 20), (21, 4), 0), 'F7': ((12, 21), (19, 1), 1),
       'F8': ((0, 17), (-3, 1), 0), 'F9': ((0, 17), (-1, 1), 0), 'F10': ((8, 25), (1, 35), 0), 'F11': ((8, 25), (8, 35), 0)}
ITEM = {'I2': (bodies.BALL, 6, 19), 'I3': (bodies.BALL, 9, 20), 'I4': (bodies.BALL, 16, 10),
        'I5': (bodies.SEEKER_ON, 6, 19), 'I6': (bodies.SEEKER_ON, 9, 20), 'I7': (bodies.SEEKER_ON, 16, 10), 'I8': (bodies.SEEKER_OFF, 16, 10),
        'V2': (bodies.SEEKER_ON, 6, 19), 'V3': (bodies.SEEKER_ON, 9, 20), 'V4': (bodies.SEEKER_ON, 16, 10), 'V5': (bodies.SEEKER_OFF, 16, 10)}


def art_rows(s):
    r = s.strip('\n').split('\n')
    for l in r:
        assert len(l) == 18, (len(l), l)
    return r


def rod(f, a, b, dx, dy, behind):
    """Two pixel rod with an outline on its lower right side and an accent tip."""
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
    pts = [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]
    def put(x, y, ch):
        if not behind or f.px[y][x] == '.':
            f.put(x, y, ch)
    steep = abs(b[1] - a[1]) > abs(b[0] - a[0])
    for x, y in pts:
        put(X0 + x + dx + (1 if steep else 0), y + dy + (0 if steep else 1), '#')
    for i, (x, y) in enumerate(pts):
        put(X0 + x + dx, y + dy, 'x' if i > n - 2 else 'k' if i < n * .5 else 'g')


def draw(outfit, pose):
    o = OUTFITS[outfit]
    view, body, bx, hx, hy = POSES[pose]
    sx, sy = SHIFT.get(pose, (0, 0))
    f = Frame()
    head = heads.HEADS[outfit]
    det = DETAILS[outfit].get(pose, DETAILS[outfit][view])

    def details(layer):
        for lay, y, a in det:
            if lay == layer:
                f.art(art_rows(a), X0 + bx + sx, y + sy)
    r = ROD.get(pose)
    if pose[:2] == 'BW':
        wheel = bodies.WHEEL2 if pose != 'BW0' else bodies.WHEEL
        f.art(wheel, X0 - 2, 24)
        f.art(wheel, X0 + 11, 24)
        f.art(bodies.FRAME, X0 - 1, 21)
    details('under')
    f.art(bodies.B[('f_' if o['sex'] == 'f' else '') + body], X0 + sx, BODY_Y + sy, o['region'])
    if 'raise' in body:
        arm = bodies.ARM_UP
        if body.endswith('b'):
            f.art([l[::-1] for l in arm], X0 + sx - 3, 15 + sy, o['region'])
        else:
            f.art(arm, X0 + sx + 13, 15 + sy, o['region'])
    details('body')
    if view == 'front':
        f.art(heads.FACE_FRONT, X0 + hx + sx, HEAD_Y + hy + sy)
    elif view == 'side':
        f.art(heads.FACE_SIDE, X0 + hx + sx, HEAD_Y + hy + sy)
    f.art(head[view], X0 + hx + sx, HEAD_Y + hy + sy)
    details('top')
    if pose in ITEM:
        a, x, y = ITEM[pose]
        f.art(a, X0 + x + sx, y + sy)
    f.finish()
    if r:
        rod(f, r[0], r[1], sx, sy, r[2])
    return f

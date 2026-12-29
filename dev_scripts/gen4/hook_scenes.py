"""Point the admins' own scripts at the cutscenes in data/scripts/helix_admin_scenes.inc.
Run after the cave scripts (they may write the admins' map files again)."""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
for m, a in (('HollowedCanyon_DigSite', 'Gene'), ('FrostbiteCavern', 'Locus'), ('AegisRuins', 'Vector')):
    p = os.path.join(ROOT, 'data/maps', m, 'scripts.inc')
    s = open(p).read()
    lab = f'{m}_EventScript_{a}::\n'
    assert s.count(lab) == 1, (m, a)
    i = s.index(lab) + len(lab)
    j = re.compile(r'^\tend\n|^\n', re.M).search(s, i).end() if f'goto HelixScene_EventScript_{a}\n' not in s[i:i + 60] else None
    if j is None:
        continue
    s = s[:i] + f'\tgoto HelixScene_EventScript_{a}\n\n' + s[j:].lstrip('\n')
    open(p, 'w').write(s)
    print('connected', a)

#!/usr/bin/env python3
"""Shining Helix: the island ferry. One shared script asks the player, island by island, where to
sail (each island opens with a badge). Writes data/scripts/sh_ferry.inc. Safe to re-run."""
STOPS = [  # (island number, name shown, harbor map, badge needed)
    (1, 'TIDEMARK ISLE', 'MAP_TIDEMARK_TOWN_HARBOR', None),
    (2, 'GLOAMREACH', 'MAP_DUSKMURK_TOWN_HARBOR', 'FLAG_BADGE01_GET'),
    (3, 'FRISKHOLD', 'MAP_GLACIA_CITY_HARBOR', 'FLAG_BADGE02_GET'),
    (4, 'DUNE SCAR', 'MAP_DUNE_SCAR_HARBOR', 'FLAG_BADGE03_GET'),
    (5, 'LUMARA CITY', 'MAP_LUMARA_CITY', 'FLAG_BADGE04_GET'),
]
ARRIVE = {'MAP_LUMARA_CITY': (31, 42)}   # outdoor stops: where you step off (harbors: 8, 5)


def main():
    s = ['@ Shining Helix island ferry. Set VAR_0x8004 to the island you are on, then goto SH_EventScript_Ferry.',
         'SH_EventScript_Ferry::', '\tmsgbox SH_Text_FerryHello', '\tgoto SH_EventScript_FerryAsk1', '']
    for i, (n, name, harbor, badge) in enumerate(STOPS):
        nxt = 'SH_EventScript_FerryAsk%d' % STOPS[i + 1][0] if i + 1 < len(STOPS) else 'SH_EventScript_FerryNone'
        s += ['SH_EventScript_FerryAsk%d::' % n, '\tgoto_if_eq VAR_0x8004, %d, %s' % (n, nxt)]
        if badge:
            s.append('\tgoto_if_unset %s, %s' % (badge, nxt))
        s += ['\tmsgbox SH_Text_FerrySail%d, MSGBOX_YESNO' % n, '\tgoto_if_eq VAR_RESULT, NO, %s' % nxt,
              '\tmsgbox SH_Text_FerryAllAboard', '\tclosemessage', '\twarp %s, %d, %d' % ((harbor,) + ARRIVE.get(harbor, (8, 5))), '\twaitstate',
              '\trelease', '\tend', '']
    s += ['SH_EventScript_FerryNone::', '\tmsgbox SH_Text_FerryStay', '\trelease', '\tend', '',
          'SH_Text_FerryHello:', '\t.string "The ferry sails all over MAREA.\\n"', '\t.string "Where are you headed?$"', '',
          'SH_Text_FerryAllAboard:', '\t.string "All aboard! Hold on tight!$"', '',
          'SH_Text_FerryStay:', '\t.string "Come back anytime.$"', '']
    for n, name, harbor, badge in STOPS:
        s += ['SH_Text_FerrySail%d:' % n, '\t.string "Sail to %s?$"' % name, '']
    open('data/scripts/sh_ferry.inc', 'w').write('\n'.join(s))
    es = open('data/event_scripts.s').read()
    line = '\t.include "data/scripts/sh_ferry.inc"\n'
    if line not in es:
        anchor = '\t.include "data/maps/TidemarkTown/scripts.inc"\n'
        assert anchor in es
        es = es.replace(anchor, line + anchor)
        open('data/event_scripts.s', 'w').write(es)


if __name__ == '__main__':
    main()

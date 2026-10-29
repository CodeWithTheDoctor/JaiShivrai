"""Shared character palette (daylight, sun from upper right).
Each material has: light, mid, shadow, outline (the darkest shade of the same hue,
used for the selective outline in style B; style C uses black instead)."""

def hx(s):
    s = s.lstrip('#')
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

P = {
    '.': (0, 0, 0, 0),
    # skin (wheat-brown)
    'S': hx('c48a5c'), 's': hx('9e6842'), 'z': hx('74462c'), 'Z': hx('4a2a1a'),
    # hair / beard
    'h': hx('241a16'), 'H': hx('3e2e24'),
    'e': hx('120c0c'),           # eye
    # white cotton (jama, dhoti, churidar)
    'W': hx('f2ead6'), 'w': hx('d2c8b0'), 'v': hx('a39a86'), 'V': hx('6a6256'),
    # gold-ochre turban (Maharaj)
    'T': hx('eabc5a'), 't': hx('c48c30'), 'u': hx('8e5c1e'), 'U': hx('543414'),
    # pearls / jewel
    'p': hx('fff6e4'), 'j': hx('c8283a'),
    # black kalgi plume / dark sash
    'k': hx('16121c'), 'd': hx('34304a'), 'D': hx('1c1a26'),
    # gold trim / brass
    'G': hx('f0c860'), 'g': hx('c08e34'), 'b': hx('7c5418'),
    # deep red (scabbard, mojari, sash)
    'R': hx('b23a2a'), 'r': hx('7c2418'), 'q': hx('48140e'),
    # saffron (bhagwa) pheta
    'O': hx('f6923a'), 'o': hx('d0661e'), 'n': hx('94420e'), 'N': hx('5a2808'),
    # olive angarkha (scout)
    'A': hx('8a7a3a'), 'a': hx('665a26'), 'x': hx('453c16'), 'X': hx('2a240c'),
    # maroon nauvari
    'M': hx('b03a52'), 'm': hx('822438'), 'l': hx('561624'), 'L': hx('340c16'),
    # green choli / bangles
    'C': hx('4e9a50'), 'c': hx('2e6a3a'), 'y': hx('1c4226'),
    # steel
    'I': hx('d6dce4'), 'i': hx('8a94a2'),
    # leather (satchel, shield)
    'E': hx('8a5a34'), 'f': hx('5e3a20'), 'F': hx('3a2212'),
    # pure black (style C outline)
    '0': hx('0e0a0a'),
}

#!/usr/bin/env python3
"""The icon set (examples/icons/*.svg) as skin elements.

    python3 tools/skin_icons.py abs 900 120 40 "abs ? '#ffb000' : '#000000'"   # prints a group

or from a skin generator: `from skin_icons import icon`. Each SVG holds only <path> elements on a 48x48
grid, each filled (even-odd) or stroked with round caps: the same model as the `path` element.
"""
import json
import os
import sys
import xml.etree.ElementTree as ET

ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'examples', 'icons')


def paths(name):
    root = ET.parse(os.path.join(ICONS, name + '.svg')).getroot()
    return [p.attrib for p in root if p.tag.endswith('path')]


def icon(name, x, y, size, color, **common):
    """A group drawing icon `name` in the square [x, y, size, size], in `color` (a colour or an expression)."""
    els = []
    for a in paths(name):
        el = {'type': 'path', 'rect': [x, y, size, size], 'viewBox': [0, 0, 48, 48], 'd': a['d']}
        if a.get('fill', '#000') != 'none':
            el['fill'] = color
        if a.get('stroke', 'none') != 'none':
            el['stroke'] = {'color': color, 'width': float(a.get('stroke-width', 1)),
                            'cap': a.get('stroke-linecap', 'round'), 'join': a.get('stroke-linejoin', 'round')}
        els.append(el)
    return dict({'type': 'group', 'comment': 'icon ' + name, 'elements': els}, **common)


if __name__ == '__main__':
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    n, x, y, s, c = sys.argv[1:]
    print(json.dumps(icon(n, float(x), float(y), float(s), c), indent=1))

"""
netlist_to_svg.py - Convert a simple JSON netlist into an SVG 2D PCB-style drawing

Usage:
    python netlist_to_svg.py input.json output.svg

The JSON format expected is small and documented in the examples. Components
have ids, types, optional value, and a "pins" dict mapping pin names to net
names. Nets are inferred from pins. Layout places components on a grid and
connects pins with straight lines.
"""
import json
import sys
import svgwrite
import math
import os
from typing import Dict, Tuple

# simple footprint sizes (mm)
FOOTPRINT = {
    'resistor': (6, 2.5),
    'capacitor': (4, 3),
    'led': (3, 3),
    'ic': (10, 6),
    'connector': (8, 4),
}

GRID_SPACING = 20  # mm -> SVG units (we'll treat 1 unit = 1 mm)


def load_netlist(path: str) -> Dict:
    with open(path, 'r') as f:
        return json.load(f)


def place_components(components: Dict) -> Dict[str, Dict]:
    """Assign (x,y) positions to components on a simple grid."""
    placed = {}
    cols = math.ceil(math.sqrt(len(components)))
    i = 0
    for comp in components:
        r = i // cols
        c = i % cols
        x = (c + 1) * GRID_SPACING
        y = (r + 1) * GRID_SPACING
        placed[comp['id']] = {'x': x, 'y': y, 'type': comp['type'], 'value': comp.get('value', ''), 'pins': comp['pins']}
        i += 1
    return placed


def pin_coordinate(comp_xy: Tuple[float, float], comp_type: str, pin_name: str) -> Tuple[float, float]:
    x, y = comp_xy
    w, h = FOOTPRINT.get(comp_type, (6, 3))
    # simple mapping: if pin name contains '1' place left, '2' right, else top
    if '1' in pin_name:
        return (x - w/2, y)
    if '2' in pin_name:
        return (x + w/2, y)
    # otherwise place top
    return (x, y - h/2)


def draw_board(placed: Dict[str, Dict], out_svg: str):
    # compute canvas size
    xs = [v['x'] for v in placed.values()]
    ys = [v['y'] for v in placed.values()]
    w = (max(xs) + GRID_SPACING)
    h = (max(ys) + GRID_SPACING)
    # Create drawing with explicit size in mm; coordinates passed to shapes are numeric
    dwg = svgwrite.Drawing(out_svg, profile='tiny', size=(f"{w}mm", f"{h}mm"))

    # background (use numeric coords and sizes)
    dwg.add(dwg.rect(insert=(0, 0), size=(w, h), fill='#f8fff8'))

    # draw components
    for cid, info in placed.items():
        x = info['x']
        y = info['y']
        t = info['type']
        val = info.get('value', '')
        fw, fh = FOOTPRINT.get(t, (6, 3))
        # rectangle centered at x,y (numeric values)
        rect_insert = (x - fw/2, y - fh/2)
        dwg.add(dwg.rect(insert=rect_insert, size=(fw, fh), fill='#d0d0d0', stroke='black', stroke_width=0.5))
        dwg.add(dwg.text(cid, insert=(x - fw/2 + 1, y - fh/2 + 3), font_size='3px'))
        if val:
            dwg.add(dwg.text(val, insert=(x - fw/2 + 1, y + fh/2 + 3), font_size='3px'))
        # pins
        for pin_name, net in info['pins'].items():
            px, py = pin_coordinate((x, y), t, pin_name)
            dwg.add(dwg.circle(center=(px, py), r=0.8, fill='white', stroke='black', stroke_width=0.3))
            # small label
            dwg.add(dwg.text(pin_name, insert=(px + 1, py + 1), font_size='2px'))

    # draw nets (collect pin coords per net)
    nets = {}
    for cid, info in placed.items():
        x = info['x']
        y = info['y']
        t = info['type']
        for pin_name, net in info['pins'].items():
            coord = pin_coordinate((x, y), t, pin_name)
            nets.setdefault(net, []).append(coord)
    # draw straight lines connecting net points
    for net_name, points in nets.items():
        if len(points) < 2:
            continue
        # draw polyline using numeric point tuples
        pts = [(px, py) for (px, py) in points]
        dwg.add(dwg.polyline(points=pts, stroke='red', fill='none', stroke_width=0.5))
        # net label at first point
        fx, fy = points[0]
        dwg.add(dwg.text(net_name, insert=(fx + 1, fy - 1), font_size='2px', fill='red'))

    dwg.save()


def main():
    if len(sys.argv) < 3:
        print('Usage: python netlist_to_svg.py input.json output.svg')
        sys.exit(1)
    inp = sys.argv[1]
    out = sys.argv[2]
    netlist = load_netlist(inp)
    components = netlist.get('components', [])
    placed = place_components(components)
    draw_board(placed, out)
    print('Wrote', out)


if __name__ == '__main__':
    main()

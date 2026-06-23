#!/usr/bin/env python3
"""Generate an SVG rendering of the truss design."""
import json
import sys
import math

def render(design_path, template_path, output_path):
    with open(design_path) as f:
        design = json.load(f)
    with open(template_path) as f:
        template = json.load(f)

    nodes = template['nodes']
    members = template['members']

    xs = [n['x'] for n in nodes.values()]
    ys = [n['y'] for n in nodes.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    margin = 2.0
    width = 1280
    height = 720
    scale = min((width - 100) / (max_x - min_x + 2*margin),
                (height - 100) / (max_y - min_y + 2*margin))

    def tx(x):
        return 50 + (x - min_x + margin) * scale

    def ty(y):
        return height - 50 - (y - min_y + margin) * scale

    svg_parts = []
    svg_parts.append(f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">')
    svg_parts.append('<rect width="100%" height="100%" fill="white"/>')

    for mdef in members:
        mid = mdef['id']
        i, j = mdef['nodes']
        ni, nj = nodes[str(i)], nodes[str(j)]
        x1, y1 = tx(ni['x']), ty(ni['y'])
        x2, y2 = tx(nj['x']), ty(nj['y'])
        area = design[mid]
        if area > 0:
            stroke_width = max(2, area / 500)
            color = '#2e7d32' if area <= 1000 else '#1565c0' if area <= 2000 else '#c62828'
            svg_parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{stroke_width}"/>')
            mx, my = (x1+x2)/2, (y1+y2)/2
            svg_parts.append(f'<text x="{mx}" y="{my}" font-size="12" fill="#333" text-anchor="middle">{mid}:{area}</text>')
        else:
            svg_parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#ccc" stroke-width="1" stroke-dasharray="4,4"/>')

    for nid, n in nodes.items():
        cx, cy = tx(n['x']), ty(n['y'])
        constraint = n.get('constraint', 'free')
        if constraint == 'pin':
            color = '#d32f2f'
            label = 'P'
        elif constraint == 'roller':
            color = '#f57c00'
            label = 'R'
        else:
            color = '#1976d2'
            label = str(nid)
        svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{color}"/>')
        svg_parts.append(f'<text x="{cx}" y="{cy-10}" font-size="14" fill="#000" text-anchor="middle">{label}</text>')

    svg_parts.append('</svg>')

    with open(output_path, 'w') as f:
        f.write('\n'.join(svg_parts))

if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2], sys.argv[3])

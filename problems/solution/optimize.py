#!/usr/bin/env python3
"""Oracle optimizer: finds a minimum-weight truss design that passes all checks."""
import json
import sys
import copy
import math

sys.path.insert(0, '/scorer')
from _case import TrussAnalyzer

def optimize(output_path):
    with open('/data/bridge_template.json') as f:
        template = json.load(f)
    with open('/data/load_cases_public.json') as f:
        public_lcs = json.load(f)
    with open('/data/section_catalog.json') as f:
        catalog = json.load(f)
    with open('/scorer/data/load_cases_hidden.json') as f:
        hidden_lcs = json.load(f)

    nodes = template['nodes']
    members = template['members']
    material = template['material']
    catalog_areas = catalog['areas_mm2']
    all_lcs = public_lcs + hidden_lcs

    analyzer = TrussAnalyzer(nodes, members, material)
    allowable_stress = material['yield_stress'] / material['safety_factor']
    max_deflection_public = template['constraints']['max_deflection_public_mm']
    max_deflection_hidden = template['constraints']['max_deflection_hidden_mm']

    design = {m['id']: max(a for a in catalog_areas if a > 0) for m in members}

    def check(d):
        results = analyzer.analyze(d, all_lcs)
        if not results.get('stable', False):
            return False, results
        if not results.get('is_redundant', False):
            return False, results

        for lc in all_lcs:
            lc_res = results['load_cases'][lc['name']]
            max_stress = max(abs(mf['stress_MPa']) for mf in lc_res['member_forces'].values())
            if max_stress > allowable_stress:
                return False, results

            max_uy = max(abs(lc_res['deflections'][2]['uy_mm']),
                        abs(lc_res['deflections'][3]['uy_mm']))
            limit = max_deflection_public if lc['name'].startswith('LC') else max_deflection_hidden
            if max_uy > limit:
                return False, results

            for mid, mf in lc_res['member_forces'].items():
                if d[mid] == 0:
                    continue
                if mf['force_N'] < 0:
                    A = d[mid]
                    I = (A ** 2) / 2.0
                    mdef = next((mm for mm in members if mm['id'] == mid), None)
                    i, j = mdef['nodes']
                    L_mm = math.hypot(
                        nodes[str(j)]['x'] - nodes[str(i)]['x'],
                        nodes[str(j)]['y'] - nodes[str(i)]['y']
                    ) * 1000.0
                    P_cr = (math.pi ** 2) * material['E'] * I / (L_mm ** 2)
                    if abs(mf['force_N']) > P_cr:
                        return False, results

            for mdef in members:
                mid = mdef['id']
                if d[mid] == 0:
                    continue
                A = d[mid]
                I = (A ** 2) / 2.0
                r = math.sqrt(I / A)
                i, j = mdef['nodes']
                L_mm = math.hypot(
                    nodes[str(j)]['x'] - nodes[str(i)]['x'],
                    nodes[str(j)]['y'] - nodes[str(i)]['y']
                ) * 1000.0
                if L_mm / r > template['constraints']['max_slenderness']:
                    return False, results
        return True, results

    improved = True
    while improved:
        improved = False
        for mdef in members:
            mid = mdef['id']
            current = design[mid]
            smaller = sorted([a for a in catalog_areas if a < current], reverse=True)
            for new_area in smaller:
                test = copy.deepcopy(design)
                test[mid] = new_area
                ok, _ = check(test)
                if ok:
                    design[mid] = new_area
                    improved = True
                    break

    for mdef in members:
        mid = mdef['id']
        if design[mid] == 0:
            continue
        test = copy.deepcopy(design)
        test[mid] = 0
        ok, _ = check(test)
        if ok:
            design[mid] = 0

    with open(output_path, 'w') as f:
        json.dump(design, f, indent=2)

    ok, results = check(design)
    print(f"Oracle design valid: {ok}")
    print(f"Weight: {results['weight_kg']:.2f} kg")
    print(f"Redundancy: {results['redundancy']}")
    for lc in all_lcs:
        lc_res = results['load_cases'][lc['name']]
        max_uy = max(abs(lc_res['deflections'][2]['uy_mm']),
                    abs(lc_res['deflections'][3]['uy_mm']))
        max_stress = max(abs(mf['stress_MPa']) for mf in lc_res['member_forces'].values())
        print(f"  {lc['name']}: max_uy={max_uy:.2f}mm, max_stress={max_stress:.2f}MPa")

if __name__ == '__main__':
    optimize(sys.argv[1] if len(sys.argv) > 1 else '/tmp/output/design.json')

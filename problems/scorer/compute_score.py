#!/usr/bin/env python3
"""Deterministic grader for the truss bridge design task."""
import json
import sys
import os
import math
from _case import TrussAnalyzer

def compute_score(submission_path, scorer_data_dir):
    with open(submission_path) as f:
        design = json.load(f)

    with open('/data/bridge_template.json') as f:
        template = json.load(f)

    with open(os.path.join(scorer_data_dir, 'load_cases_hidden.json')) as f:
        hidden_lcs = json.load(f)

    with open('/data/load_cases_public.json') as f:
        public_lcs = json.load(f)

    analyzer = TrussAnalyzer(template['nodes'], template['members'], template['material'])
    all_lcs = public_lcs + hidden_lcs
    results = analyzer.analyze(design, all_lcs)

    scores = {}

    # 1. Valid JSON
    scores['valid_json'] = 1.0

    # 2. Valid schema
    required_members = {m['id'] for m in template['members']}
    if set(design.keys()) == required_members and all(isinstance(v, int) for v in design.values()):
        scores['valid_schema'] = 1.0
    else:
        scores['valid_schema'] = 0.0

    # 3. Structure stable
    scores['structure_stable'] = 1.0 if results.get('stable', False) else 0.0

    # 4. Redundancy
    scores['redundancy'] = 1.0 if results.get('is_redundant', False) else 0.0

    # Critical gate
    if scores['valid_schema'] == 0.0 or scores['structure_stable'] == 0.0:
        scores['total'] = 0.0
        return scores

    allowable_stress = template['material']['yield_stress'] / template['material']['safety_factor']
    max_deflection_public = template['constraints']['max_deflection_public_mm']
    max_deflection_hidden = template['constraints']['max_deflection_hidden_mm']

    # Public load cases
    for lc in public_lcs:
        lc_name = lc['name']
        lc_res = results['load_cases'][lc_name]

        stress_ok = all(abs(mf['stress_MPa']) <= allowable_stress for mf in lc_res['member_forces'].values())
        scores[f'{lc_name}_stress'] = 1.0 if stress_ok else 0.0

        max_uy = max(abs(lc_res['deflections'][2]['uy_mm']), abs(lc_res['deflections'][3]['uy_mm']))
        scores[f'{lc_name}_deflection'] = 1.0 if max_uy <= max_deflection_public else 0.0

    # Hidden load cases
    for lc in hidden_lcs:
        lc_name = lc['name']
        lc_res = results['load_cases'][lc_name]

        stress_ok = all(abs(mf['stress_MPa']) <= allowable_stress for mf in lc_res['member_forces'].values())
        max_uy = max(abs(lc_res['deflections'][2]['uy_mm']), abs(lc_res['deflections'][3]['uy_mm']))
        deflection_ok = max_uy <= max_deflection_hidden

        scores[f'{lc_name}_combined'] = 1.0 if (stress_ok and deflection_ok) else 0.0

    # Buckling check
    buckling_ok = True
    E = template['material']['E']
    for mdef in template['members']:
        mid = mdef['id']
        if design[mid] == 0:
            continue
        A = design[mid]
        I = (A ** 2) / 2.0
        i, j = mdef['nodes']
        L_mm = math.hypot(
            template['nodes'][str(j)]['x'] - template['nodes'][str(i)]['x'],
            template['nodes'][str(j)]['y'] - template['nodes'][str(i)]['y']
        ) * 1000.0
        P_cr = (math.pi ** 2) * E * I / (L_mm ** 2)

        for lc in all_lcs:
            lc_res = results['load_cases'][lc['name']]
            force = lc_res['member_forces'][mid]['force_N']
            if force < 0 and abs(force) > P_cr:
                buckling_ok = False
                break
        if not buckling_ok:
            break

    scores['buckling'] = 1.0 if buckling_ok else 0.0

    # Slenderness check
    slenderness_ok = True
    for mdef in template['members']:
        mid = mdef['id']
        if design[mid] == 0:
            continue
        A = design[mid]
        I = (A ** 2) / 2.0
        r = math.sqrt(I / A)
        i, j = mdef['nodes']
        L_mm = math.hypot(
            template['nodes'][str(j)]['x'] - template['nodes'][str(i)]['x'],
            template['nodes'][str(j)]['y'] - template['nodes'][str(i)]['y']
        ) * 1000.0
        if L_mm / r > template['constraints']['max_slenderness']:
            slenderness_ok = False
            break

    scores['slenderness'] = 1.0 if slenderness_ok else 0.0

    # Weight efficiency
    W = results['weight_kg']
    W_max = 3000.0
    W_oracle = 660.0
    scores['weight_efficiency'] = max(0.0, min(1.0, (W_max - W) / (W_max - W_oracle)))

    # Frequency check (simplified stiffness metric)
    lc0 = results['load_cases'][public_lcs[0]['name']]
    max_disp = max(abs(d['uy_mm']) for d in lc0['deflections'].values())
    freq_metric = math.sqrt(1000.0 / max(max_disp, 1.0))
    scores['frequency'] = 1.0 if freq_metric > template['constraints']['min_frequency_metric'] else 0.0

    # Total score
    criteria = [k for k in scores.keys() if k != 'total']
    scores['total'] = sum(scores[k] for k in criteria) / len(criteria)

    return scores

if __name__ == '__main__':
    submission = sys.argv[1] if len(sys.argv) > 1 else '/tmp/output/design.json'
    scorer_data = sys.argv[2] if len(sys.argv) > 2 else '/scorer/data'
    scores = compute_score(submission, scorer_data)
    print(json.dumps(scores, indent=2))

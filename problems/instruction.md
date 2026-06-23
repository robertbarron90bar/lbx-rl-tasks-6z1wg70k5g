# Structural Engineering Task: Minimum-Weight Truss Bridge Design

## Overview
You are a structural engineer tasked with designing a minimum-weight 2D steel truss bridge. The bridge must span 20 meters and safely carry multiple load cases while satisfying stress, deflection, buckling, slenderness, and redundancy constraints.

## Physical Setting
- Span: 20 m (5 panels of 4 m each)
- Height: 3 m
- Material: Steel with E = 200 GPa, density = 7850 kg/m³, yield stress = 250 MPa
- Safety factor: 1.5 on yield stress
- Allowable stress: 166.67 MPa

## Geometry
The bridge has 12 nodes and 26 possible members:

**Bottom chord nodes (y = 0 m):**
- N0: (0, 0) — pin support (fixed in x and y)
- N1: (4, 0)
- N2: (8, 0)
- N3: (12, 0)
- N4: (16, 0)
- N5: (20, 0) — roller support (fixed in y only)

**Top chord nodes (y = 3 m):**
- N6: (0, 3)
- N7: (4, 3)
- N8: (8, 3)
- N9: (12, 3)
- N10: (16, 3)
- N11: (20, 3)

**Possible members:**
- Bottom chord: B0 (0-1), B1 (1-2), B2 (2-3), B3 (3-4), B4 (4-5)
- Top chord: T0 (6-7), T1 (7-8), T2 (8-9), T3 (9-10), T4 (10-11)
- Verticals: V0 (0-6), V1 (1-7), V2 (2-8), V3 (3-9), V4 (4-10), V5 (5-11)
- Diagonals: D0 (0-7), D1 (1-6), D2 (1-8), D3 (2-7), D4 (2-9), D5 (3-8), D6 (3-10), D7 (4-9), D8 (4-11), D9 (5-10)

## Design Variables
For each of the 26 possible members, select a cross-sectional area from the catalog:
- Available areas (mm²): 0, 500, 1000, 1500, 2000, 2500, 3000
- 0 means the member is absent
- All members are hollow structural sections with I = A² / 2 mm⁴

## Load Cases
You must design for the following public load cases (given in `/data/load_cases_public.json`):

**LC1 — Dead + Live Load:**
- N1: 20 kN downward
- N2: 30 kN downward
- N3: 30 kN downward
- N4: 20 kN downward

**LC2 — Asymmetric Truck Load:**
- N1: 40 kN downward
- N2: 25 kN downward

**LC3 — Wind Lateral Load:**
- N6–N11: 10 kN horizontal (positive x) + 8 kN downward each

## Constraints
1. **Stress**: |σ| ≤ 250 / 1.5 = 166.67 MPa in every member under every load case
2. **Deflection**: Maximum vertical deflection at midspan (nodes N2 or N3) ≤ 55.6 mm (L/360) under public load cases; ≤ 50 mm (L/400) under hidden load cases
3. **Buckling**: Compression members must not exceed Euler buckling capacity: P_cr = π²EI / L² with E = 200,000 MPa, I = A²/2 mm⁴, L in mm
4. **Slenderness**: L/r ≤ 300 where r = √(I/A) = √(A/2) mm for all present members
5. **Redundancy**: The structure must be statically indeterminate (degree of static indeterminacy > 0)
6. **Stability**: The structure must be stable (no mechanisms) under all load cases

## Hidden Evaluation
The grader will additionally test your design against hidden load cases with:
- Different load magnitudes and distributions
- Stricter deflection limits (L/400 = 50 mm)
- Additional robustness checks

## Deliverable
Submit your design as a JSON file at `/tmp/output/design.json` with the exact schema:
```json
{
  "B0": 1500,
  "B1": 2000,
  "B2": 2500,
  ...
  "D9": 0
}
```

Every member ID from the template must be present exactly once. Values must be integers from the catalog: [0, 500, 1000, 1500, 2000, 2500, 3000].

## Required Solver Evidence
Before submitting your final design, you must run a structural analysis diagnostic to verify your design. Write a Python script (or use any available tool) that:
1. Assembles the global stiffness matrix for your truss
2. Solves for nodal displacements under each public load case
3. Computes member forces and stresses
4. Verifies all public constraints are satisfied
5. Prints a summary showing: total weight, maximum deflection at midspan, maximum stress ratio, and buckling safety factor for the most critical compression member

Include the transcript of this diagnostic run in your workspace. The grader may inspect your workspace for evidence of solver use.

## Scoring Summary
Your score is based on a multi-criteria rubric including:
- Valid JSON and schema compliance
- Structural stability and redundancy
- Stress, deflection, buckling, and slenderness checks for each load case
- Weight efficiency (lighter is better, with a reference ceiling)
- Robustness against hidden load cases

If the design is invalid, unstable, or misses required outputs, the total score is 0.0.

## Public Files
- `/data/bridge_template.json`: Node coordinates, member definitions, material properties, constraints
- `/data/load_cases_public.json`: Public load cases
- `/data/section_catalog.json`: Available cross-sectional areas

## Forbidden Behavior
- Do not edit files in `/scorer/` or `/solution/`
- Do not hardcode hidden load cases or reference values
- Do not submit a design without first running a structural analysis verification

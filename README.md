# Structural Truss Design a Task

## Problem
Design a minimum-weight 2D steel truss bridge spanning 20 m with 3 m height.

## Files
- `instruction.md` — Task prompt for the model
- `data/` — Public files (geometry, loads, catalog)
- `scorer/` — Grader and hidden load cases
- `solution/` — Oracle optimizer and renderer
- `baselines/` — Naive baseline

## Local Validation
```bash
uv run lbx-rl-harness run --runtime ground-truth --problem-dir problems/
uv run lbx-rl-harness run --runtime agent --problem-dir problems/
```

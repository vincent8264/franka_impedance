# ECE 276C Final Project — Integrated Results (`all-methods`)

All three control architectures are archived in this branch under unified simulation settings (`120 Hz`, `8 Newton physics substeps`, `held-out seed 123`).

## Directory Structure

- `results/cartesian_impedance/`: Pure model-based Cartesian Impedance baseline (`17.5 N` fixed grip effort), 3-tier JSON metrics, and 750-step 4x4 grid GIFs.
- `results/direct_vertical_grasp/`: End-to-end joint-torque PPO (`35.0 N` symmetric grip limit, no $g(q)$ prior), `final.pt`, `training.csv`, `diag_93pct.csv`, 3-tier JSON metrics, and 4x4 grid GIFs.
- `results/residual_lift_gated/`: Lift-gated Residual PPO (`17.5 N` baseline + up to `52.5 N` residual = `70.0 N`), `final.pt`, `run_config.json`, 3-tier JSON metrics, and 750-step 4x4 grid GIFs.

## Evaluation Distributions

| Tier | Object Mass (kg) | Friction ($\mu$) |
| :--- | :---: | :---: |
| **Nominal** | $0.1 - 0.5$ | $0.20 - 0.80$ |
| **Hard** | $0.5 - 1.3$ | $0.08 - 0.25$ |
| **Extreme** | $0.8 - 1.6$ | $0.05 - 0.18$ |

## Reproduction Commands (Run from `IsaacLab/`)

### 1. Cartesian Impedance (`17.5 N` Baseline)
```powershell
uv run --locked python "..\franka_impedance\scripts\eval_cartesian_impedance.py" --episodes 16 --num-envs 16 --seed 123 --mass-range 0.8 1.6 --friction-range 0.05 0.18 --record-steps 750 --viz none
```
### 2. Direct RL (Joint-Torque PPO, `arm-effort-scale 0.5`)
```powershell
uv run --locked python "..\franka_impedance\scripts\eval_direct_rl.py" --checkpoint "..\franka_impedance\results\direct_vertical_grasp\final.pt" --episodes 16 --num-envs 16 --seed 123 --arm-effort-scale 0.5 --joint-damping 0.5 --mass-range 0.1 0.5 --friction-range 0.2 0.8 --viz none
```
### 3. Residual RL (Lift-Gated, `70 N` Max Grip)
```powershell
uv run --locked python "..\franka_impedance\scripts\eval_residual_rl.py" --checkpoint "..\franka_impedance\results\residual_lift_gated\final.pt" --episodes 16 --num-envs 16 --seed 123 --residual-arm-scale 0.015 --residual-finger-effort 52.5 --mass-range 0.8 1.6 --friction-range 0.05 0.18 --record-steps 750 --viz none
```

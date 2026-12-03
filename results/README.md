# ECE 276C Final Project — Integrated Results (`all-methods`)

The final evaluations compare Classical Cartesian Impedance, Direct RL, and
Residual RL at 120 Hz with eight Newton physics substeps and seed 123. The
Extreme gripper force ablation compares two Classical closing-effort
settings with the trained Residual RL policy.

## Directory Structure

- `results/unified_evaluation/` contains the final Classical and Direct RL metrics for all three tiers and the final Residual RL Nominal metrics.
- `results/gripper_force_ablation/` contains the three matched Extreme evaluations.
- `results/cartesian_impedance/` contains archived standalone Cartesian Impedance metrics and 750-step 4x4 grid GIFs. See the historical comparison below for the uncertainty around the archived configuration.
- `results/direct_vertical_grasp/` contains direct joint-torque PPO with model gravity feedforward and joint-velocity damping, plus `final.pt`, `training.csv`, `diag_93pct.csv`, 3-tier JSON metrics, and 4x4 grid GIFs.
- `results/residual_lift_gated/` contains lift-gated Residual PPO (17.5 N nominal baseline closing effort plus up to 52.5 N residual for a nominal maximum of 70 N), `final.pt`, `run_config.json`, evaluation JSON, and 750-step 4x4 grid GIFs.

The current Direct RL training and evaluation entry points enable gravity
feedforward. The archived evaluation code and diagnostic torque trace
support gravity feedforward being enabled during evaluation. The archived
metrics omit the gravity flag, and neither the training CSV nor the checkpoint
records it, so the historical training setting cannot be fully verified.

The standalone Cartesian Impedance evaluator requests +20 N to open and
−35 N to close. Direct RL uses the same nominal efforts at full gripper
action. These values are the commands before finger joint-limit protection.
The protection can reduce the effort near the joint limits, and the final
actuator effort clamp also bounds the applied command.

## Evaluation Distributions

| Tier | Object Mass (kg) | Friction ($\mu$) |
| :--- | :---: | :---: |
| **Nominal** | $0.1 - 0.5$ | $0.20 - 0.80$ |
| **Hard** | $0.5 - 1.3$ | $0.08 - 0.25$ |
| **Extreme** | $0.8 - 1.6$ | $0.05 - 0.18$ |

Geometric success requires the lowest cube corner to remain at least 10 cm
above the tabletop for 0.5 s. Contact-verified success additionally requires
both fingers to register more than 0.5 N of normal cube contact throughout
that window. Episodes end on geometric success or at the 12 s timeout
(1,440 control steps). Mean episode steps include timeouts.

## Unified Evaluation

Each controller ran 32 episodes per tier across four parallel environments,
using seed 123. The saved mass and friction pairs match exactly across
controllers within each tier when joined by environment and episode index.
Direct RL used an arm effort scale of 0.5 and joint-velocity damping of 0.5.
Residual RL used an arm residual scale of 0.015, a finger correction limit of
52.5 N, and a residual cost of 0.002.

| Tier | Controller | Contact-verified success | Geometric success | Mean episode steps | Metrics |
| --- | --- | ---: | ---: | ---: | --- |
| Nominal | Classical Impedance, 35 N nominal | 32/32 (100%) | 32/32 (100%) | 662.625 | [JSON](unified_evaluation/cartesian_impedance_nominal.json) |
| Nominal | Direct RL | 31/32 (96.875%) | 32/32 (100%) | 211.125 | [JSON](unified_evaluation/direct_rl_nominal.json) |
| Nominal | Residual RL, up to 70 N nominal | 32/32 (100%) | 32/32 (100%) | 662.125 | [JSON](unified_evaluation/residual_rl_nominal.json) |
| Hard | Classical Impedance, 35 N nominal | 32/32 (100%) | 32/32 (100%) | 680.6875 | [JSON](unified_evaluation/cartesian_impedance_hard.json) |
| Hard | Direct RL | 4/32 (12.5%) | 4/32 (12.5%) | 1291.1875 | [JSON](unified_evaluation/direct_rl_hard.json) |
| Hard | Residual RL, up to 70 N nominal | 32/32 (100%) | 32/32 (100%) | 679.625 | [Archived JSON](residual_lift_gated/full70n_seed123_32ep.json) |
| Extreme | Classical Impedance, 35 N nominal | 32/32 (100%) | 32/32 (100%) | 688.5625 | [JSON](unified_evaluation/cartesian_impedance_extreme.json) |
| Extreme | Direct RL | 0/32 (0%) | 0/32 (0%) | 1440 | [JSON](unified_evaluation/direct_rl_extreme.json) |
| Extreme | Residual RL, up to 70 N nominal | 32/32 (100%) | 32/32 (100%) | 684 | [Archived JSON](residual_lift_gated/full70n_extreme_seed123_32ep.json) |

The archived Residual RL Hard and Extreme files use the same recorded
settings and episode properties as their unified counterparts. Both list
the same historical checkpoint path. The JSONs contain no checkpoint hash,
so the identity of those weights relative to the checkpoint used for the
newer Nominal and ablation runs remains unverified.

Direct RL finished Nominal episodes faster on average and missed contact
verification on one. Its contact-verified success fell to 12.5% on Hard
and 0% on Extreme. Classical Impedance and Residual RL both reached the
success ceiling on all three tiers.

## Gripper Force Ablation

The three runs used seed 123, 16 episodes across 16 parallel environments,
and the shared 120 Hz rate, eight Newton substeps, and 12 s timeout. The
Extreme mass range was 0.8–1.6 kg and the friction range was 0.05–0.18.
All three JSONs contain the same 16 mass and friction pairs, which also
match the older Classical Extreme archive. The Classical runs varied only
the nominal closing-effort setting. Both use the same opening effort,
impedance gains, trajectory, gravity feedforward, and finger-limit guard.
Residual RL used the saved policy with the same residual scales and cost
listed above.

| Controller | Contact-verified success | Geometric success | Mean episode steps | Finger action saturation | Metrics |
| --- | ---: | ---: | ---: | ---: | --- |
| Classical Impedance, 35 N nominal | 16/16 (100%) | 16/16 (100%) | 687.75 | 94.77% | [JSON](gripper_force_ablation/classical_35n_extreme.json) |
| Classical Impedance, 70 N nominal | 16/16 (100%) | 16/16 (100%) | 685.875 | 94.75% | [JSON](gripper_force_ablation/classical_70n_extreme.json) |
| Residual RL, up to 70 N nominal | 16/16 (100%) | 16/16 (100%) | 685.25 | 1.61% (residual action) | [JSON](gripper_force_ablation/residual_70n_extreme.json) |

The driven finger has a configured actuator effort limit of 70 N.
Joint-limit protection scales down the command based on the projected
travel of both fingers, and the final actuator clamp bounds the command
sent to the driven joint. The saved saturation values describe normalized
actions before those limits. Classical saturation refers to the full
gripper action in either direction, and Residual RL saturation refers
only to the learned correction. The JSONs contain no applied-effort
traces or contact-force magnitudes, so they cannot establish how often
the driven joint received 70 N or whether the two 70 N configurations
applied similar effort.

Classical 35 N was sufficient for every matched Extreme episode. The
100% ceiling leaves no measured success-rate gain from raising the nominal
closing effort or adding learned corrections. The three mean episode
lengths span only 2.5 control steps. These aggregate results cover one
seed and do not quantify run-to-run variation or establish a timing or
robustness advantage. Episode returns use different reward scales across
controller paths, so the comparison uses success and episode steps.

## Historical Classical Results

| Tier | Archived success (both metrics) | Unified success (both metrics) | Archived / unified mean steps |
| --- | ---: | ---: | ---: |
| Hard | [13/16 (81.25%)](cartesian_impedance/eval_hard_16ep.json) | 32/32 (100%) | 821.1875 / 680.6875 |
| Extreme | [10/16 (62.5%)](cartesian_impedance/eval_extreme_16ep.json) | 32/32 (100%) | 970.6875 / 688.5625 |

The archive used 16 parallel environments with one episode each. The
unified runs used four environments with eight episodes each. The sampler
keys each pair on the seed, environment index, and episode index, so only
the first episodes of environments 0–3 overlap in each tier. The matched
Extreme ablation recovered all 16 archived pairs and recorded 16/16 at
35 N, which rules out sample selection alone as an explanation for the
older 10/16.

The archived files record seed 123, the same tier ranges, and eight Newton
substeps. They omit the code revision, nominal closing effort, runtime
details, and per-episode outcomes. The archived and current Classical
returns also differ in scale, consistent with a reward implementation
difference. Repository history includes different standalone gripper
mappings, but the archive does not identify which mapping produced the
older outcomes. The exact cause of the success gap remains unresolved.

## Evaluation Command Examples (Run from `IsaacLab/`)

### 1. Cartesian Impedance (35 N nominal maximum closing effort)
```powershell
uv run --locked python "..\franka_impedance\scripts\eval_cartesian_impedance.py" --episodes 16 --num-envs 16 --seed 123 --mass-range 0.8 1.6 --friction-range 0.05 0.18 --record-steps 750 --viz none
```
### 2. Direct RL (Joint-Torque PPO, `arm-effort-scale 0.5`)
```powershell
uv run --locked python "..\franka_impedance\scripts\eval_direct_rl.py" --checkpoint "..\franka_impedance\results\direct_vertical_grasp\final.pt" --episodes 16 --num-envs 16 --seed 123 --arm-effort-scale 0.5 --joint-damping 0.5 --mass-range 0.1 0.5 --friction-range 0.2 0.8 --viz none
```
### 3. Residual RL (lift-gated, 70 N nominal maximum closing effort)
```powershell
uv run --locked python "..\franka_impedance\scripts\eval_residual_rl.py" --checkpoint "..\franka_impedance\results\residual_lift_gated\final.pt" --episodes 16 --num-envs 16 --seed 123 --residual-arm-scale 0.015 --residual-finger-effort 52.5 --mass-range 0.8 1.6 --friction-range 0.05 0.18 --record-steps 750 --viz none
```

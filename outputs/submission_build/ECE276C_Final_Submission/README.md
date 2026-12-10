# ECE 276C Final Project Submission: Franka Grasp-and-Lift Control

Controlled comparison of three torque-level grasp-and-lift controllers for a 7-DoF Franka Panda manipulator in Isaac Lab (Newton physics backend, 120 Hz control, 8 substeps):

1. **Classical Cartesian Impedance** (model Jacobian wrench-to-torque + gravity compensation + timed grasp schedule)
2. **Direct RL** (model-free joint-torque PPO)
3. **Residual RL** (PPO arm/finger effort corrections on top of the Cartesian impedance baseline)

---

## Directory Structure

```text
ECE276C_Final_Submission/
|-- README.md
|-- scripts/
|   |-- franka_impedance/               # Core environments, controllers, RL runner, protocol & diagnostics
|   |-- train_direct_rl.py              # Direct RL PPO training (supports --controlled-benchmark & horizon ablation)
|   |-- train_residual_rl.py            # Residual RL PPO training
|   |-- eval_controlled_benchmark.py    # Paired multi-seed benchmark evaluation suite
|   |-- eval_cartesian_impedance.py     # Standalone classical impedance evaluator
|   |-- eval_direct_rl.py               # Standalone Direct RL evaluator
|   |-- eval_residual_rl.py             # Standalone Residual RL evaluator
|   |-- export_benchmark_run.py         # Run archiver (training.csv + SHA-256 manifests)
|   |-- summarize_controlled_benchmark.py
|   `-- plot_controlled_benchmark_figures.py
|-- tests/                              # 28 simulator-free unit & regression tests
|-- configs/                            # Protocol manifest, runtime environment & ablation configs
|-- results/
|   |-- controlled_benchmark/           # Experiments A-D + 4s training horizon ablation (216 jobs, 6,912 episodes)
|   `-- training_distribution_ablation/ # Direct RL training distribution ablation (Original / Nominal / Challenge)
|-- checkpoints/
|   |-- residual_final.pt               # Controlled Benchmark Residual RL (1x, 300 updates)
|   |-- direct_controlled.pt            # Controlled Benchmark Direct RL (12s, 1x, 300 updates)
|   |-- direct_alternative.pt           # Direct RL distribution-ablation baseline (original policy)
|   `-- manifest.json                   # Exact sizes and SHA-256 verification hashes
`-- videos/
    |-- classical.gif                   # 16-environment grid rollout (extreme tier)
    |-- direct_rl.gif                   # 16-environment grid rollout (extreme tier)
    `-- residual_rl.gif                 # 16-environment grid rollout (extreme tier)
```

---

## Key Experimental Results

### 1. Controlled Benchmark (Experiments A-D & 4s Horizon Ablation)

All controllers share identical actuation limits (35 N nominal gripper / 50% total arm torque envelope), paired canonical object-property draws, and the canonical 12 s evaluation horizon (96 episodes per condition across seeds 123, 456, 789; contact-verified and geometric success counts matched identically). See [results/controlled_benchmark/README.md](results/controlled_benchmark/README.md), [summary_all_methods_20261207/summary.csv](results/controlled_benchmark/summary_all_methods_20261207/summary.csv), and [execution_status.json](results/controlled_benchmark/execution_status.json).

| Condition | Classical (35 N) | Residual OFF (1x) | Residual ON (1x) | Direct RL 12s (1x / 2x / 4x) | Direct RL 4s Ablation (1x) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nominal (ID) | 96/96 | 96/96 | 96/96 | 0/96 | 0/96 |
| Hard (ID) | 96/96 | 96/96 | 96/96 | 0/96 | 0/96 |
| Extreme (ID) | 77/96 | 77/96 | 64/96 | 0/96 | 0/96 |
| Friction shift (OOD friction) | 96/96 | 96/96 | 75/96 | 0/96 | 0/96 |
| Mass shift (OOD mass) | 0/96 | 0/96 | 0/96 | 0/96 | 0/96 |
| Held-out (OOD mass + friction) | 0/96 | 0/96 | 0/96 | 0/96 | 0/96 |

- **Classical vs. Residual (Experiments A-C):** Under equalized 35 N / 50% torque limits, learned residual corrections at the predeclared 300-update endpoint reduced success on Extreme (`77/96 -> 64/96`) and Friction shift (`96/96 -> 75/96`) relative to Classical and same-checkpoint Residual OFF. Heavy OOD payloads (`1.7-2.1 kg`) fail (`0/96`) across all controllers.
- **Direct RL 1x/2x/4x & 4s Horizon Ablation (Experiment D):** Direct RL achieves `0/96` across all budgets (`2.46M` / `4.92M` / `9.83M` transitions) and under the `4s` training horizon ablation (3x more resets). Diagnostics show positive (opening) mean finger effort across all variants, confirming a closure-and-lifting exploration bottleneck under the minimal shared reward; extending `12s` training to `4x` leads to critic divergence (`value_loss = 7.29`) and joint-2 torque saturation (`~40.5 Nm`).

### 2. Direct RL Training Distribution Ablation

Pooled contact-verified successes across three seeds (96 episodes per policy and tier) under the alternative shaped-reward setup. Full per-seed results are in [results/training_distribution_ablation/README.md](results/training_distribution_ablation/README.md).

| Policy | Nominal | Hard | Extreme |
| --- | ---: | ---: | ---: |
| Original (`checkpoints/direct_alternative.pt`) | 93/96 | 11/96 | 0/96 |
| Nominal Continued | 86/96 | 4/96 | 0/96 |
| Challenge Continued | 90/96 | 44/96 | 14/96 |

---

## Included Checkpoints & Videos

| File | Description | SHA-256 (prefix) |
| --- | --- | --- |
| `checkpoints/residual_final.pt` | Controlled Benchmark Residual RL (`training_20261205`, 300 updates / 2.46M transitions) | `8492f03346113d8b` |
| `checkpoints/direct_controlled.pt` | Controlled Benchmark Direct RL 12s (`training_1x_20261207`, 300 updates / 2.46M transitions) | `597f7587b8d178bb` |
| `checkpoints/direct_alternative.pt` | Direct RL training-distribution ablation baseline (`original`, iter 1099) | `61f57f2700e2a65a` |

Full hashes and sizes are recorded in [checkpoints/manifest.json](checkpoints/manifest.json). All three GIFs in `videos/` (`classical.gif`, `direct_rl.gif`, `residual_rl.gif`) show 16-environment parallel rollouts under the `extreme` tier.

---

## Verification & Reproduction

### 1. Run Simulator-Free Regression Tests (No Isaac Lab Required)

From the `ECE276C_Final_Submission/` root directory (Python 3.10+ with PyTorch):

```bash
python -m unittest discover -s tests -v
```

Expected output: `Ran 28 tests ... OK`.

### 2. Regenerate Report Figures (NumPy + Matplotlib Only)

```bash
python scripts/plot_controlled_benchmark_figures.py --dpi 300 --smooth-window 15
```

Outputs publication-ready PNG and vector PDF figures to `results/figures/controlled_benchmark/`.

### 3. Simulator Training & Evaluation (Isaac Lab + Newton)

Pinned runtime metadata and protocol definitions are provided in [configs/runtime_environment.json](configs/runtime_environment.json) and [configs/controlled_benchmark_config.json](configs/controlled_benchmark_config.json). Inside the pinned Isaac Lab environment (`rsl-rl` extra installed):

```bash
# Train Direct RL (12s canonical 1x) or 4s training-horizon ablation
python scripts/train_direct_rl.py --mode ppo --controlled-benchmark --viz none
python scripts/train_direct_rl.py --mode ppo --controlled-benchmark --benchmark-episode-horizon-s 4.0 --viz none

# Train Residual RL (12s canonical 1x)
python scripts/train_residual_rl.py --mode ppo --controlled-benchmark --viz none

# Evaluate checkpoints under the paired 12s Controlled Benchmark suite
python scripts/eval_controlled_benchmark.py --controllers classical residual_on residual_off --residual-checkpoint checkpoints/residual_final.pt --output outputs/eval_check
python scripts/eval_controlled_benchmark.py --controllers direct_rl --direct-checkpoint checkpoints/direct_controlled.pt --output outputs/eval_direct
```

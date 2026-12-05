# ECE 276C Controlled Benchmark

This directory is reserved for the planned comparison of Classical Impedance, Direct RL, and Residual RL. [config.json](config.json) records the proposal. A `null` value marks a pending decision. The [benchmark plan](../../docs/controlled_benchmark_plan.md) explains the code audit, experiment design, and implementation order.

| Directory | Intended outputs |
| --- | --- |
| `classical/` | Standalone Classical Impedance evaluations |
| `direct_rl/` | Fresh Direct RL training and matched-budget evaluations |
| `residual_rl/` | Fresh Residual RL training and matched-budget evaluations |
| `residual_on_off/` | Paired ON/OFF evaluations from the same Residual RL checkpoint |
| `extended_training/` | Continuation of the fresh Direct RL run through 2× and 4× the matched budget |

The directories currently contain only `.gitkeep` placeholders. Future runs should record the resolved configuration, code revision, checkpoint identity, cumulative environment transitions where applicable, and the episode IDs and sampled properties used for evaluation.

# Handoff status 

> **Handoff status (December 4, 2026): IMPLEMENTED IN PART; NOT YET RUNTIME-VALIDATED.**
> The shared actuation mode and matched PPO training path have been implemented, and existing simulator-free checks have passed. **No fresh Controlled Benchmark PPO training or A–D evaluation has been run.** The remaining validation and experiment orchestration are handed off to the team.

## 1. Goal and background

Compare **Classical Cartesian Impedance**, **Direct RL**, and **Residual RL** on the Franka Panda cube grasp-and-lift task under a documented and reproducible protocol. The previous experiments are valuable historical evidence but did not uniformly match controller command authority, PPO training budget, reward definitions, or training distributions. Do **not** combine archived success rates with new Controlled Benchmark results as if they were one controlled experiment.

The experiment manifest is [`config.json`](config.json); the detailed design and historical fairness audit are in [`docs/controlled_benchmark_plan.md`](../../docs/controlled_benchmark_plan.md). The manifest currently contains some unresolved (`null`) fields and an older `"status": "planned"` label: **the implementation is partial, not a completed benchmark**.

## 2. Implementation status

| Component | Current status | What has been done / what remains |
| --- | --- | --- |
| Phase 0 — Protocol scaffold | **Done** | Experiment plan, JSON manifest, and separated result folders created. |
| Phase 1 — Shared actuation | **Implemented; simulator-free tested** | Opt-in `--controlled-benchmark` added to all three evaluation entry points and both RL trainers; final arm/finger command limits and finger guard implemented. Physical-runtime validation is outstanding. |
| Phase 2 — Matched RL configuration | **Implemented; static checks passed** | Direct and Residual trainers use one manifest for PPO, task reward, environment properties, and budget. Fresh-run isolation, checkpoint milestones, and resume bookkeeping added. Real runner/checkpoint behavior is outstanding. |
| Phase 2.5 — Regression testing | **Incomplete** | Existing **14 simulator-free tests** and Python syntax checks passed in the last reported verification; additional reward-parity, lift-gate timing, and checkpoint/resume mock tests were planned but **not reported complete** after repeated Codex transport interruptions. |
| Phase 3 — Unified evaluation | **Incomplete** | Existing Classical/Direct/Residual evaluators accept the benchmark actuation flag, but new-checkpoint loading, matched evaluation automation, and summary exports require work. |
| Experiments A–D | **Not run** | Final training and controlled evaluations are for teammates to execute after validation. |

### Changes introduced so far

- `scripts/franka_impedance/controllers/effort_control.py`, `controllers/residual_effort.py`, `envs/direct_rl_env.py`, `envs/residual_rl_env.py`: shared final effort bounds, gripper protection, residual composition, and reward/gate timing fixes.
- `scripts/franka_impedance/cfg/benchmark_training.py` **(new)**: simulator-independent matched training configuration and budget selection.
- `scripts/franka_impedance/rl/benchmark.py` **(new)**: isolated benchmark run directories, checkpoint metadata, cumulative-update accounting, and 1×/2×/4× Direct RL continuation path.
- `scripts/franka_impedance/rl/ppo.py`: benchmark PPO model and algorithm parameters from the shared manifest.
- `scripts/franka_impedance/envs/grasp_rewards.py`: shared vertical-grasp reward coefficients.
- `scripts/train_direct_rl.py`, `scripts/train_residual_rl.py`: opt-in matched PPO training paths.
- `scripts/eval_cartesian_impedance.py`, `scripts/eval_direct_rl.py`, `scripts/eval_residual_rl.py`: benchmark actuation flag forwarding; **not yet a complete matched evaluation pipeline**.
- `tests/test_benchmark_effort_limits.py` **(new)**: focused mock-actuator unit tests.

**Backward compatibility:** without `--controlled-benchmark`, the legacy training/evaluation behavior is intended to remain unchanged. The same archived weights run with the new flag are **not** a reproduction of their historical actuator behavior.

## 3. Shared Controlled Benchmark settings

### Actuation, physics, and success

| Property | Benchmark specification |
| --- | --- |
| Gripper closing command | **−35 N maximum** (driven finger) |
| Gripper opening command | **+20 N maximum** |
| Arm joint torque command | **±50%** of each joint's effort limit, applied to the **total command after gravity compensation**; final physical actuator limits still apply |
| Additional environment joint damping | Disabled in benchmark mode; the damping intrinsic to Classical Impedance remains |
| Gripper joint-limit guard | Shared two-finger predictive guard, 2 mm margin and two control-step lookahead; active braking disabled |
| Simulation | Newton; 120 Hz control; 8 physics substeps per control step |
| Episode timeout | 12 seconds = 1,440 control steps |
| Geometric success | Cube's lowest corner clears the tabletop by ≥0.10 m continuously for ≥0.5 s |
| Primary success metric | Contact-verified geometric success with **both** fingers registering cube normal force >0.5 N throughout the hold interval |

**Important:** command effort, post-clipping applied effort, and contact-sensor normal force are different measurements. A 35 N command limit does not guarantee 35 N contact force.

### Fresh matched PPO training — Direct RL and Residual RL

| Parameter | Shared setting |
| --- | --- |
| Object | Cube; uniformly sampled mass **0.7–1.5 kg**, friction **0.06–0.22** |
| Training seed | **42** (pilot seed; not a multi-seed study) |
| Episode horizon | **12 s** |
| Parallel environments | **64** |
| Rollout length | **128 steps/env/update** |
| Matched budget | **300 updates × 64 × 128 = 2,457,600 environment transitions per method** |
| Actor/critic hidden layers | **[256, 128, 64]**, ELU; observation normalization enabled |
| Gaussian initial action std | **0.6** |
| PPO epochs / minibatches | **5 / 4** |
| Adam learning rate | **3e−4** (fixed schedule) |
| Gamma / GAE lambda | **0.9995 / 0.95** |
| Clip / entropy / value coefficients | **0.2 / 0.005 / 1.0** |
| Maximum gradient norm | **1.0** |
| Task reward | Shared vertical-grasp task-reward implementation and coefficients |
| Checkpoints | At each **50 cumulative updates**, including the matched endpoint |

Residual RL intentionally retains its Classical Impedance prior, 58-D observation representation, lift-gated learned corrections, zero-mean residual actor initialization, and separately logged active-residual penalty. Direct RL retains direct joint-effort actions. The methods therefore share a *training budget and task definition*, not identical policy inputs or control structures.

**Direct RL continuation (planned):** 300 → 600 → 1,200 **cumulative** updates, corresponding to **2,457,600 → 4,915,200 → 9,830,400 cumulative transitions**. Resumption must preserve actor, critic, optimizer, normalizers, and update count; this has **not** yet been proven with real checkpoint artifacts.

## 4. Prepared training entry points (NOT runtime-verified)

From the repository root, using the project-compatible Python/Isaac Lab environment:

```powershell
# Fresh matched-budget Direct RL
python scripts/train_direct_rl.py --mode ppo --controlled-benchmark --headless

# Fresh matched-budget Residual RL
python scripts/train_residual_rl.py --controlled-benchmark --headless
```

The controlled trainers are intended to read their actual environment count, distribution, PPO settings, and total budget from `config.json` instead of the legacy CLI defaults. **These commands are documentation of the implemented entry points, not commands that have passed an Isaac Lab smoke test. Do not launch a full 300-update run until the preflight checks below pass.**

For Direct RL continuation, the interface is `--benchmark-budget-multiplier 2` or `4` together with `--resume PATH_TO_PRECEDING_BUDGET_FINAL_CHECKPOINT` and `--controlled-benchmark --mode ppo`. The 2× resume source must be the completed 1× benchmark run; the 4× source must be the completed 2× run. Confirm actual checkpoint naming and optimizer/normalizer restoration with a short runtime test first.

The new training code intends to create unique run directories under:

- `results/controlled_benchmark/direct_rl/runs/<run_id>/`
- `results/controlled_benchmark/residual_rl/runs/<run_id>/`
- `results/controlled_benchmark/extended_training/runs/<run_id>/`

Each run should write a resolved `run_config.json`, `progress.json`, and periodic `transitions_*.pt` checkpoints with cumulative metadata. **These outputs have not been observed from a real benchmark run yet.**

## 5. Experiment matrix for teammates

| Experiment | Comparison / purpose | Remaining work |
| --- | --- | --- |
| **A — Matched controller comparison** | Classical Impedance vs freshly trained Direct RL vs freshly trained Residual RL across **Nominal, Hard, Extreme**; paired episode samples and primary contact-verified success rate | Implement/verifiably run one unified evaluation protocol, correct checkpoint loading, common episode sampling, and metric aggregation. |
| **B — Held-out robustness** | Novel mass and/or friction ranges not present in training; cube shape initially fixed | Choose and document non-overlapping ranges for each claimed held-out property, then add paired evaluation. Existing Nominal/Hard/Extreme ranges **overlap** the training support and should not all be called fully OOD. |
| **C — Residual ON/OFF** | One identical Residual checkpoint and impedance baseline; learned corrections enabled vs forced to zero on exactly paired episodes | Add an explicit reproducible ON/OFF switch and paired runner; report standalone Classical separately. |
| **D — Direct RL training budget** | Direct at 1×/2×/4× cumulative budgets; compare with Residual at matched 1× budget | Prove proper checkpoint resume, execute continuation, and evaluate all checkpoints using the same protocol. |

Previously defined evaluation tiers:

| Tier | Mass (kg) | Friction |
| --- | --- | --- |
| Nominal | 0.1–0.5 | 0.20–0.80 |
| Hard | 0.5–1.3 | 0.08–0.25 |
| Extreme | 0.8–1.6 | 0.05–0.18 |
| Held-out | **TBD** | **TBD** |

**Evaluation protocol decisions still open:** precise evaluation seeds/episode count/number of environments, truly held-out distributions, and the logged/aggregated applied-torque, gripper-effort, and contact-force statistics. Each method should use the **same sampled properties for every paired episode**, not only the same range labels.

## 6. Known blockers / important cautions

1. **New checkpoint loader compatibility:** the new benchmark PPO model uses **[256, 128, 64]**, while the existing `eval_residual_rl.py` calls `load_actor()` with the legacy **[64, 64]** default. Update evaluation to reconstruct the actor using the checkpoint/run metadata and check saved checkpoint schema. Review the Direct RL loader too.
2. **Live PPO/resume is unverified:** no simulator run has validated the installed RSL-RL configuration fields, the checkpoint writer, restoration of optimizer/normalizers, or transition counters after resume. The fact that Python compiled does not establish these properties.
3. **Residual ON/OFF and experiment automation:** a complete, explicit, paired A–D evaluation workflow and automatic summaries have not been implemented/verified.
4. **Reward/gate regression coverage:** existing simulator-free tests passed, but dedicated reward parity, lift-gate penalty timing, and resume tests were **not completed/reported** in the interrupted Phase 2.5 session.
5. **Actuator/contact-force runtime behavior:** final effort limits passed mocked actuator checks only; verify applied forces and contact measurements inside Newton.
6. **Provenance:** currently work is on the local `feat/controlled-benchmark` branch. **Commit and push all tracked changes and newly added files before teammates pull it.** Do not accidentally commit temporary review ZIPs, historical logs, or model files.

## 7. Recommended teammate checklist (before full training)

- [ ] Pull the handoff branch, confirm exact commit and the pinned Isaac Lab / Newton / RSL-RL runtime.
- [ ] Complete Phase 2.5 simulator-free regression tests for common reward, gate timing, and checkpoint accounting; run syntax/unit checks.
- [ ] Fix and test new-checkpoint evaluation loading for **both** RL methods.
- [ ] Choose OOD mass/friction distributions and a fixed paired evaluation seed/episode protocol; update `config.json`.
- [ ] Implement and test explicit Residual ON/OFF and A–D experiment orchestration/results export.
- [ ] Run small Newton smoke tests for all three controllers, arm/finger command caps, contact sensors, reset, and reward finiteness.
- [ ] Run a **minimal non-production PPO test** for fresh init → checkpoint save → reload → resume → deterministic evaluation. Check optimizer/normalizer recovery and cumulative progress.
- [ ] Only after successful preflight, launch separate fresh 300-update Direct and Residual runs; preserve all logs/checkpoints, then execute A–D.
- [ ] Report success counts (numerator/denominator), evaluation seed and paired episode properties, training transitions, checkpoint SHA-256, code commit, and simulation versions. Label results from just one training seed as preliminary.

## 8. Directory layout

| Directory | Intended outputs |
| --- | --- |
| `classical/` | Standalone Classical Impedance evaluations |
| `direct_rl/` | Fresh Direct RL runs and matched-budget evaluations |
| `residual_rl/` | Fresh Residual RL runs and matched-budget evaluations |
| `residual_on_off/` | Paired Residual correction ON/OFF evaluations |
| `extended_training/` | Direct RL continuation through cumulative 2× and 4× budgets |

The scaffold folders originally contained `.gitkeep` placeholders. Do not write over archived evaluation JSONs, previous logs, or existing `.pt` checkpoints. Add new run IDs and record the effective config, code revision, checkpoint identity, cumulative transitions, and paired per-episode properties for every result.


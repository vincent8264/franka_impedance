# ECE 276C Controlled Benchmark

Completed on December 5, 2026: the shared-authority implementation, 28 simulator-free regression tests, real Newton smoke tests, checkpoint/resume verification, fresh Residual PPO training and paired evaluations. Direct PPO training was excluded by the user. A full three-method A comparison and the actual Direct continuations in D therefore await new Direct benchmark weights.

The [runtime environment](runtime_environment.json), [protocol](config.json), [execution guide](../../docs/controlled_benchmark_execution.md), [execution status](execution_status.json), and [source hashes](implementation.json) describe the reproducible setup. Historical results elsewhere in `results/` are separate experiments.

## Final 300-update comparison

Each success measure has 96 episodes per condition (seeds 123/456/789, 32 environments and 32 episodes per seed). The table separates contact-verified and geometric success. All rows use paired canonical property draws and the common 35 N gripper / 50% total arm torque command envelope.

| Condition | Classical contact | Classical geometric | Residual ON contact | Residual ON geometric | Residual OFF contact | Residual OFF geometric |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nominal | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| Hard | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 | 96/96 |
| Extreme | 77/96 | 77/96 | 64/96 | 64/96 | 77/96 | 77/96 |
| Held-out (both) | 0/96 | 0/96 | 0/96 | 0/96 | 0/96 | 0/96 |
| Mass shift | 0/96 | 0/96 | 0/96 | 0/96 | 0/96 | 0/96 |
| Friction shift | 96/96 | 96/96 | 75/96 | 75/96 | 96/96 | 96/96 |

The final Residual checkpoint is fixed at the predeclared 300-update endpoint. On Extreme, learned corrections reduced contact-verified success from 77/96 (OFF and Classical) to 64/96 (ON); this run provides no Extreme success-rate benefit from the learned residual. One training seed limits claims about learning variability.

[Final comparison JSON](primary_summary_20261205/summary.json), [all-checkpoint JSON](summary_20261205/summary.json) and [CSV](summary_20261205/summary.csv) contain counts, checkpoint identities, cumulative transitions and per-channel effort/contact statistics. [Paired ON/OFF outcomes](summary_20261205/residual_ablation.json) count ON-only and OFF-only successes. [Source files](summary_20261205/sources.json) identify every per-job record.

## Sample efficiency and training archive

Fresh seed-42 Residual training completed 300 PPO updates and 2,457,600 environment transitions with 64 environments and 128 steps per rollout. Six finite checkpoints were saved at common 50-update intervals; no checkpoint was selected using evaluation success. All six checkpoints ran the same six conditions and three evaluation seeds.

| Updates | Transitions | Nominal | Hard | Extreme | Held-out | Mass shift | Friction shift |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 409,600 | 96/96 | 96/96 | 70/96 | 0/96 | 0/96 | 83/96 |
| 100 | 819,200 | 96/96 | 96/96 | 66/96 | 0/96 | 0/96 | 80/96 |
| 150 | 1,228,800 | 96/96 | 88/96 | 50/96 | 0/96 | 0/96 | 62/96 |
| 200 | 1,638,400 | 96/96 | 96/96 | 65/96 | 0/96 | 0/96 | 75/96 |
| 250 | 2,048,000 | 96/96 | 96/96 | 75/96 | 0/96 | 0/96 | 90/96 |
| 300 | 2,457,600 | 96/96 | 96/96 | 64/96 | 0/96 | 0/96 | 75/96 |

[Training configuration](residual_rl/training_20261205/run_config.json), [curve](residual_rl/training_20261205/training.csv), [progress](residual_rl/training_20261205/progress.json), and [checkpoint SHA-256 manifest](residual_rl/training_20261205/checkpoints.json) are archived. Model files remain in the local ignored `residual_rl/runs/` tree and must be copied separately when sharing weights.

There are 144 formal evaluation jobs and 4,608 episodes in total: 1,728 episodes in the final Classical/ON/OFF comparison plus 2,880 intermediate-checkpoint episodes. Small preflight runs are excluded from these totals.

## Verification and limits

- Before cleanup, all 28 unit/regression tests, compilation and focused static checks passed. Three control paths passed 1,500-step Newton smoke tests with resets, property readback, finite observations/rewards and final command caps. The cube/table/no-contact sensor fixtures passed. The added smoke-test script, detailed smoke outputs and temporary preflight checkpoints were subsequently removed; formal experiment records are retained.
- Real Residual resume advanced from 8,192 to 16,384 cumulative transitions. Actor, critic, optimizer and observation normalizers restored exactly, and deterministic inference matched. A completed evaluation suite also resumed without rerunning cached jobs.
- Both ON and OFF loaded the identical final checkpoint. Every recorded pre-reset OFF correction is zero; ON has nonzero correction steps. Active control-step sampling counts match the sum of episode lengths, including terminal steps, and inactive environments do not contribute.
- Command statistics describe post-clip actuator targets, not measured joint torques. Per-finger normal cube contact forces are reported separately. Statistics are weighted by active control steps.
- The held-out mass/friction supports are both disjoint from training. Separate single-property shifts are labeled explicitly. Nominal/Hard/Extreme are not jointly held-out.
- The existing randomizer retains the authored inertia tensor while varying mass and friction; results apply to that shared simulator parameterization. Other object shapes and physical hardware remain outside this experiment.
- Direct training and its 2x/4x continuations were not executed. The matching training/resume and multi-checkpoint evaluation commands are ready in the execution guide. No archived Direct success rate was substituted into these controlled results.

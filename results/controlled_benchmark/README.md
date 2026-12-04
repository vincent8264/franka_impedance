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

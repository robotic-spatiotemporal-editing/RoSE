<h1 align="center">RoSE · Robotic Spatiotemporal Editing</h1>

<p align="center">
  <strong>A Unified Interface for Controllable Action Generation via Masked Action Reconstruction</strong>
</p>

<p align="center">
  Yanbang Li<sup>*</sup>, Bu He<sup>*</sup>, Yi Tian, Yu-Chiao Huang, Chenyu Zhang, Ruoqu Chen,<br>
  Yuanzhe Liu, Yuxiang Gao, Mengdi Xu<sup>†</sup><br>
  <sub><sup>*</sup> Equal contribution &nbsp; · &nbsp; <sup>†</sup> Corresponding author</sub>
</p>

<p align="center">
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/"><strong>Project page</strong></a> ·
  <a href="https://arxiv.org/abs/2610.23002">arXiv</a> ·
  <a href="rose6.pdf">Paper PDF</a> ·
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/#demos">Robot videos</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#citation">Citation</a>
</p>

**RoSE lets you specify part of a robot motion and have a policy fill in the rest.** For example, you can choose where a gripper should place a cup, or how far a tube should tilt while pouring. The same policy interface accepts a single waypoint, a path, an orientation, or a combination of these references at different stages of the task.

[![RoSE converts partial motion references into a masked action sequence and reconstructs the missing actions.](https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/images/overview-system.webp)](https://robotic-spatiotemporal-editing.github.io/rose.github.io/#method)

## How RoSE works

1. **Represent the edit.** Masked Action Space (MAP) pairs a `T × 7` Cartesian action array with a Boolean mask. Each row contains position `(x, y, z)`, orientation `(θx, θy, θz)`, and gripper state. A 3D waypoint makes three entries visible in one row. A 2D path makes `x` and `y` visible across several rows.
2. **Align the edit with execution.** A progress estimator uses the current observation to locate the corresponding stage of the reference trajectory. The policy sees a local window around that stage, so it can follow the reference even when execution speed varies.
3. **Complete the action.** The Inpainting Policy (IP) learns to reconstruct action chunks from observations and partially visible demonstrations. Training with multiple mask types supports new combinations at test time. The training-free **IP-RePaint** variant applies to a pretrained diffusion policy. It reinserts the supplied values at the matching noise level during each denoising step.

## Quick start

The core package requires **Python 3.10+**. The tests and example below run on CPU without a simulator, demonstrations, or model weights. Run these commands in Bash.

```bash
git clone https://github.com/robotic-spatiotemporal-editing/RoSE.git
cd RoSE
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q tests
```

### Edit a trajectory in NumPy

Set a 3D waypoint halfway through a motion and a gripper value of zero at the end. Only the mask determines which entries are fixed, so zero is a valid command. This example uses a synthetic proposal to show the final RePaint update in isolation.

```python
import numpy as np

from rose.models.repaint import repaint_step
from rose.progress.window import build_map_window, build_progress

progress = build_progress(5)  # 0, 0.25, 0.5, 0.75, 1
values = np.zeros((5, 7), dtype=np.float32)
known = np.zeros_like(values, dtype=bool)

values[2, :3] = [0.35, 0.10, 0.20]
known[2, :3] = True
known[4, 6] = True  # Keep the zero gripper value at the final step.

window = build_map_window(
    values, known, progress, current_progress=0.5, backward=0, forward=3
)
proposal = np.ones_like(window.values)
edited = repaint_step(proposal, window.values, window.mask)

print(edited)
```

The window covers 50%, 75%, and 100% progress. The middle row stays unchanged.

```text
[[0.35 0.1  0.2  1.   1.   1.   1.  ]
 [1.   1.   1.   1.   1.   1.   1.  ]
 [1.   1.   1.   1.   1.   1.   0.  ]]
```

To generate references from a demonstration, use [`build_mask` or `compose_masks`](src/rose/data/masks.py). The held-out `mix0` pattern combines a dense 2D path, one full 7D keypose, and three 3D waypoints.

## Results from the paper

[Table 1](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=8) reports success rate (SR) and control error (CE) across reference types. CE averages the distance from each reference to the closest trajectory point in the specified dimensions. On ManiSkill, IP uses a separate diffusion transformer for each task (LiftPegUpright, PickCube, PokeCube). On LIBERO-10, it uses a shared language-conditioned U-Net for all ten tasks.

| Method | ManiSkill SR ↑ | ManiSkill CE ↓ | LIBERO-10 SR ↑ | LIBERO-10 CE ↓ |
|:--|--:|--:|--:|--:|
| Diffusion Policy (DP) | 75.11% | — | 60.00% | — |
| DiT Policy | 91.67% | — | 59.67% | — |
| Spatiotemporal Conditioning (STC) | 76.67% | 0.041 | 50.67% | 0.060 |
| **IP** | **92.67%** | 0.023 | **64.67%** | 0.045 |
| **IP-RePaint** | 80.04% | **0.014** | 51.33% | **0.026** |

IP achieved the highest task success on both benchmarks. IP-RePaint followed the references more closely, with lower task success. In the [Franka R3 experiments](https://robotic-spatiotemporal-editing.github.io/rose.github.io/#demos), the mean cup placement error was **44.3 mm** and the mean tube tilt error was **7.8°**.

## Reproducing the experiments

The [reproduction log (中文)](BASELINE_REPRODUCTION.md) compares subsequent runs with the paper, documents the data splits, and lists outstanding experiments. The [run index](outputs/rose-paper-dec10/results.json) stores success rates as fractions. Averaging the three best success rates per task and then weighting the tasks equally gives **95.67%** for the ManiSkill IP rerun. The paper reports **92.67%**.

| Paper section | Implementation and experiment files |
|:--|:--|
| §3.1–3.2 · References and alignment | [Action conversions](src/rose/data/action_spaces/), [mask construction](src/rose/data/masks.py), [progress windows](src/rose/progress/window.py) |
| §3.3–3.5 · Action inpainting | [IP loss and denoiser interface](src/rose/models/ip.py), [RePaint updates](src/rose/models/repaint.py) |
| §4.1–4.2 · ManiSkill | [Mask experiments](scripts/maniskill_paper_suite_20261102/), [joint training](ops/joint.py), [Table 1 aggregation](ops/table1_ms.py) |
| §4.2 · LIBERO-10 | [Data preparation and evaluation](scripts/libero_paper_suite_20261104/), [two-stage training](ops/policy.py) |
| §4.3 · Franka R3 | [Configuration](configs/real/franka.yaml), [data adapter](src/rose/data/adapters/franka.py), [inference launcher](scripts/infer_ip_franka.sh) |

### Platform setup

The [command-line tools](src/rose/integrations/commands.py) launch external training and evaluation code. Full runs require the matching backend, task demonstrations, and a configured simulator or robot environment. Supply the relevant checkpoints for evaluation. This repository includes experiment records but no pretrained policy weights or demonstration datasets.

The [platform configs](configs/) inherit from [`base.yaml`](configs/base.yaml). Set the environment variables for your platform to **absolute paths**. The listed files or modules must exist in the corresponding checkout.

| Platform | Environment variable | Expected entry points |
|:--|:--|:--|
| [ManiSkill](configs/sim/maniskill.yaml) | `ROSE_MANISKILL_ROOT` | `run_mam.sh` and `run_eval_inpaint.sh` under `examples/baselines/diffusion_policy_debug/` |
| [LIBERO-10](configs/sim/libero.yaml) | `ROSE_LEROBOT_ROOT` | [LeRobot fork](https://github.com/hebu24/lerobot_mam) with `lerobot.scripts.lerobot_train_mam` and `lerobot.scripts.lerobot_eval` |
| [Franka](configs/real/franka.yaml) | `ROSE_MASKED_ACTION_ROOT` | `franka_train/preprocess_franka_umi.py` and `franka_train/run_train_mam_franka.sh` |
| Franka inference | `ROSE_FRANKA_INFER_ROOT` | Directory containing `run_infer.sh`. Defaults to `$ROSE_MASKED_ACTION_ROOT/mam-realworld-infer`. |

To preview LIBERO-10 training and evaluation, run the following from the RoSE root with the virtual environment active. Skip the clone if the fork is already in `../lerobot_mam`.

```bash
git clone --depth 1 https://github.com/hebu24/lerobot_mam.git ../lerobot_mam
export ROSE_LEROBOT_ROOT="$(cd ../lerobot_mam && pwd)"
rose-train --config configs/sim/libero.yaml --dry-run
rose-eval --config configs/sim/libero.yaml --dry-run
```

`--dry-run` prints the command without starting the backend. It does not validate the dataset, weights, or simulator.

<details>
<summary>ManiSkill and Franka command previews</summary>

Set the paths above before running these commands. Replace the two demonstration paths with the matching HDF5 trajectory and JSON metadata files.

```bash
rose-preprocess --config configs/sim/maniskill.yaml --dry-run \
    --set data.raw_demo_h5=/path/to/trajectory.h5 \
    --set data.raw_demo_json=/path/to/trajectory.json
rose-train --config configs/sim/maniskill.yaml --dry-run
rose-eval --config configs/sim/maniskill.yaml --dry-run

rose-preprocess --config configs/real/franka.yaml --dry-run
rose-train --config configs/real/franka.yaml --dry-run
rose-infer --config configs/real/franka.yaml --dry-run
```

</details>

For simulation, [`bash scripts/setup_env.sh --profile sim`](scripts/setup_env.sh) uses `uv` and Python 3.12. The scripts in [`ops/`](ops/) use cluster-specific paths and Slurm settings. Adapt those paths and settings before running the paper protocols.

## Citation

```bibtex
@article{rose2026,
  title   = {Robotic Spatiotemporal Editing: A Unified Interface for Controllable Action Generation via Masked Action Reconstruction},
  author  = {Li, Yanbang and He, Bu and Tian, Yi and Huang, Yu-Chiao and Zhang, Chenyu and Chen, Ruoqu and Liu, Yuanzhe and Gao, Yuxiang and Xu, Mengdi},
  journal = {arXiv preprint arXiv:2610.23002},
  year    = {2026},
  url     = {https://arxiv.org/abs/2610.23002}
}
```

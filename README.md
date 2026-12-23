<h1 align="center">RoSE</h1>

<p align="center">
  Code for <strong>Robotic Spatiotemporal Editing: A Unified Interface for Controllable Action Generation via Masked Action Reconstruction</strong>
</p>

<p align="center">
  <a href="https://github.com/robotic-spatiotemporal-editing/RoSE"><img src="https://img.shields.io/badge/Code-RoSE-0969da.svg" alt="Code repository"></a>
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/"><img src="https://img.shields.io/badge/Project-Website-2ea44f.svg" alt="Project website"></a>
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf"><img src="https://img.shields.io/badge/Paper-PDF-1f6feb.svg" alt="Paper PDF"></a>
  <a href="https://arxiv.org/abs/2610.23002"><img src="https://img.shields.io/badge/arXiv-2610.23002-b31b1b.svg" alt="arXiv"></a>
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/mam-demo.html"><img src="https://img.shields.io/badge/Demo-Interactive_3D-7856be.svg" alt="Interactive 3D demo"></a>
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/#demos"><img src="https://img.shields.io/badge/Videos-Franka-ca4f38.svg" alt="Franka videos"></a>
  <a href="https://github.com/robotic-spatiotemporal-editing/RoSE/tree/main"><img src="https://img.shields.io/badge/Branch-main-blue.svg" alt="main branch"></a>
</p>

<p align="center">
  <a href="https://yanbangli.github.io/">Yanbang Li</a><sup>1,2,*</sup>,
  Bu He<sup>1,*</sup>,
  Yi Tian<sup>1</sup>,
  Yu-Chiao Huang<sup>1</sup>,
  <a href="https://chenyuzhangx.github.io/">Chenyu Zhang</a><sup>1,3</sup>,
  <a href="https://ruoqu.cc/">Ruoqu Chen</a><sup>1,3</sup>,<br>
  Yuanzhe Liu<sup>4</sup>,
  Yuxiang Gao<sup>2</sup>,
  <a href="https://www.mengdixu.me/">Mengdi Xu</a><sup>1,†</sup><br/>
  <sup>1</sup> Tsinghua University &nbsp; <sup>2</sup> CocoMatrix &nbsp; <sup>3</sup> Shanghai Qizhi Institute &nbsp; <sup>4</sup> UIUC<br>
  <sub>* Equal contribution &nbsp; · &nbsp; † Corresponding author</sub>
</p>

<p align="center">
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/">
    <img src="assets/readme/overview.webp" width="100%" alt="RoSE represents points, paths, orientations, and keyposes as partial action sequences. The policy fills in the missing coordinates.">
  </a>
</p>

<p align="center"><em>
RoSE lets you specify where a robot should go, how its gripper should turn, and when each edit matters. The Inpainting Policy completes the motion from these partial references and the robot’s observations.
</em></p>

<a id="citation"></a>
If you use RoSE in your research, please cite [our paper](rose6.pdf).

```bibtex
@article{rose2026,
  title   = {Robotic Spatiotemporal Editing: A Unified Interface for Controllable Action Generation via Masked Action Reconstruction},
  author  = {Li, Yanbang and He, Bu and Tian, Yi and Huang, Yu-Chiao and Zhang, Chenyu and Chen, Ruoqu and Liu, Yuanzhe and Gao, Yuxiang and Xu, Mengdi},
  journal = {arXiv preprint arXiv:2610.23002},
  year    = {2026},
  url     = {https://arxiv.org/abs/2610.23002}
}
```

<a id="table-of-contents"></a>
## 🗂️ Table of Contents

- [Important Notes](#important-notes)
- [Setup](#setup)
- [Datasets And Checkpoints](#datasets-and-checkpoints)
- [Training](#training)
- [Evaluation](#evaluation)
- [Visualization](#visualization)
- [Known Limitations](#known-limitations)
- [Acknowledgements](#acknowledgements)
- [Contributing](#contributing)

<a id="important-notes"></a>
## 📌 Important Notes

- **Try RoSE in a browser.** Choose a recorded reference in the [interactive 3D demo](https://robotic-spatiotemporal-editing.github.io/rose.github.io/mam-demo.html) or [compare the real robot videos](#visualization).
- **Run locally on CPU.** The [example below](#quick-start) builds a masked trajectory and selects the references visible to the policy. It needs no simulator or model weights.
- **Run the experiments.** The `main` branch includes the core package, platform launchers and experiment records. Training requires the [platform backend](#backends) and demonstrations. Evaluation also needs a trained checkpoint.

<a id="setup"></a>
## 🛠️ Setup

### Environment

Use **Python 3.10+** for the core package or **Python 3.12** for the simulation setup. In Bash, create a virtual environment and run the tests.

```bash
git clone https://github.com/robotic-spatiotemporal-editing/RoSE.git
cd RoSE
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q tests
```

<a id="quick-start"></a>
### Build a motion reference on CPU

A waypoint, a path, and a grasp pose each specify different entries in the same trajectory. **Masked Action Space (MAP)** stores that trajectory as a `T × 7` array of end-effector positions, orientations, and gripper states. A Boolean mask marks exactly which entries the user supplies.

Define a five-point path in the horizontal plane. At 50% progress, add a height constraint. The policy can still choose the wrist orientation and gripper state throughout the motion.

```python
import numpy as np
from rose.data import MaskSpec, build_mask
from rose.progress import build_map_window, build_progress

path = np.zeros((5, 7), dtype=np.float32)
path[:, 0] = np.linspace(0.20, 0.40, 5)
path[:, 1] = 0.10
values, known = build_mask(path, MaskSpec("flow_2d"))

values[2, 2] = 0.25  # Set z at the midpoint.
known[2, 2] = True

window = build_map_window(
    values, known, build_progress(5), current_progress=0.5, backward=1, forward=2
)
print(window.mask.astype(int))
```

Each `1` marks a coordinate you supplied. Read the three rows at 25%, 50%, and 75% progress from top to bottom.

```text
[[1 1 0 0 0 0 0]
 [1 1 1 0 0 0 0]
 [1 1 0 0 0 0 0]]
```

Try `MaskSpec("flow_3d")` instead. All three rows now fix the height, including the zeros. See [the mask definitions](src/rose/data/masks.py) for keyposes, orientations, gripper commands, and mixed references.

<a id="backends"></a>
### Third-party dependencies

Set the paths for the platform you plan to use. Each [launcher](src/rose/integrations/commands.py) runs code from the corresponding checkout.

| Platform | Environment variable | Expected files or modules |
|:--|:--|:--|
| ManiSkill | `ROSE_MANISKILL_ROOT` | `run_mam.sh` and `run_eval_inpaint.sh` under `examples/baselines/diffusion_policy_debug/` |
| LIBERO-10 | `ROSE_LEROBOT_ROOT` | [LeRobot fork](https://github.com/hebu24/lerobot_mam) with `lerobot.scripts.lerobot_train_mam` and `lerobot.scripts.lerobot_eval` |
| Franka R3 | `ROSE_MASKED_ACTION_ROOT` | `franka_train/preprocess_franka_umi.py` and `franka_train/run_train_mam_franka.sh` |
| Franka inference | `ROSE_FRANKA_INFER_ROOT` | Directory containing `run_infer.sh` |

From the RoSE root, set only the variables for your platform. Replace each example path with the absolute path to your checkout.

```bash
export ROSE_MANISKILL_ROOT=/path/to/ManiSkill

# Skip the clone if you already have this LeRobot fork.
git clone --depth 1 https://github.com/hebu24/lerobot_mam.git ../lerobot_mam
export ROSE_LEROBOT_ROOT="$(cd ../lerobot_mam && pwd)"

export ROSE_MASKED_ACTION_ROOT=/path/to/Masked-Action-Model
export ROSE_FRANKA_INFER_ROOT="$ROSE_MASKED_ACTION_ROOT/mam-realworld-infer"
```

For simulation, install `uv` and run the [setup script](scripts/setup_env.sh) after setting the checkout paths. The script installs the simulation dependencies and detects local ManiSkill and LeRobot packages.

```bash
bash scripts/setup_env.sh --profile sim
```

<a id="datasets-and-checkpoints"></a>
## 📦 Datasets And Checkpoints

The repository includes [experiment records](outputs/rose-paper-dec10/results.json) and [reproduction instructions](BASELINE_REPRODUCTION.md). **Demonstrations and pretrained policy weights are not bundled.** The platform configurations inherit from [`configs/base.yaml`](configs/base.yaml).

| Platform | Input data | Default prepared directory |
|:--|:--|:--|
| [ManiSkill](configs/sim/maniskill.yaml) | RGB demonstrations in HDF5 with matching JSON metadata | `outputs/datasets/maniskill` |
| [LIBERO-10](configs/sim/libero.yaml) | LeRobot dataset at `data/libero` with language instructions | `outputs/datasets/libero` |
| [Franka R3](configs/real/franka.yaml) | Recorded HDF5 demonstrations with absolute end-effector actions | `outputs/datasets/franka` |

### Preview preprocessing

Replace the example paths with your files. The commands below use `--dry-run` to print the external command without launching it. Some launchers check for the external scripts even in this mode.

```bash
rose-preprocess --config configs/sim/maniskill.yaml --dry-run \
    --set data.raw_demo_h5=/path/to/trajectory.h5 \
    --set data.raw_demo_json=/path/to/trajectory.json

rose-preprocess --config configs/real/franka.yaml --dry-run \
    --set data.raw_demo_h5=/path/to/franka.h5
```

<a id="training"></a>
## 🏋️ Training

### Inpainting Policy

[![RoSE estimates task progress, selects a local reference window, and reconstructs action chunks from different masks during training.](assets/readme/method.webp)](https://robotic-spatiotemporal-editing.github.io/rose.github.io/#method)

1. **Align by task progress.** The robot may reach the cup at different times on different runs. A [progress estimator](src/rose/progress/stpm.py) identifies the current stage from images and robot state. That estimate selects a [window of nearby references](src/rose/progress/window.py).
2. **Learn to fill in the motion.** The [Inpainting Policy (IP)](src/rose/models/ip.py) trains on multiple masks of each demonstration. The same trajectory can teach the policy to follow a path, meet a waypoint, or satisfy a combination of constraints.

### ManiSkill

We train a separate diffusion transformer on 500 demonstrations for each of three tasks, **LiftPegUpright**, **PickCube**, and **PokeCube**. The [mask study](scripts/maniskill_paper_suite_20261102/) uses 100 demonstrations per task. See the [joint training script](ops/joint.py) for the full experiment protocol.

```bash
rose-train --config configs/sim/maniskill.yaml --dry-run
```

### LIBERO-10

One language-conditioned U-Net policy handles all ten tasks. The [two-stage training script](ops/policy.py) first applies random masks, then continues training with a mixture of structured references.

```bash
rose-train --config configs/sim/libero.yaml --dry-run
```

### Franka R3

The cup-placement and liquid-pouring tasks use separate policies. The [Franka configuration](configs/real/franka.yaml) specifies absolute end-effector commands at 15 Hz.

```bash
rose-train --config configs/real/franka.yaml --dry-run
```

Each command previews the selected backend. Configure that backend’s dataset, task, and output paths before removing `--dry-run` to start training.

<a id="evaluation"></a>
## 📊 Evaluation

### Simulation and robot inference

Set the checkpoint and evaluation parameters in the external backend. The [ManiSkill metrics script](ops/table1_ms.py) and [LIBERO evaluation suite](scripts/libero_paper_suite_20261104/) document how the benchmark runs are scored.

```bash
rose-eval --config configs/sim/maniskill.yaml --dry-run
rose-eval --config configs/sim/libero.yaml --dry-run
rose-infer --config configs/real/franka.yaml --dry-run
```

[IP-RePaint](src/rose/models/repaint.py) applies edits to a pretrained diffusion policy at inference time. At each denoising step it restores the supplied entries at the current noise level. This variant requires no additional policy training.

<a id="results"></a>
### Results reported in the paper

[Table 1 of the paper](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=8) evaluates three task-specific policies on ManiSkill and one shared policy on LIBERO-10. **Success rate (SR)** measures task completion. **Control error (CE)** measures how close the trajectory comes to each reference in the specified dimensions.

| Method | ManiSkill SR ↑ | ManiSkill CE ↓ | LIBERO-10 SR ↑ | LIBERO-10 CE ↓ |
|:--|--:|--:|--:|--:|
| Diffusion Policy | 75.11% | — | 60.00% | — |
| DiT Policy | 91.67% | — | 59.67% | — |
| Spatiotemporal Conditioning | 76.67% | 0.041 | 50.67% | 0.060 |
| **IP** | **92.67%** | 0.023 | **64.67%** | 0.045 |
| **IP-RePaint** | 80.04% | **0.014** | 51.33% | **0.026** |

**IP** had the highest success rate on both benchmarks. **IP-RePaint** followed the references more closely but completed fewer tasks.

In the [Franka experiments](https://robotic-spatiotemporal-editing.github.io/rose.github.io/#demos), the mean distance from the cup to its target was **44.3 mm**. The mean tube tilt error was **7.8°**.

<details>
<summary><strong>What happens when the policy sees a new combination of references?</strong></summary>

The paper held out the `mix0` mask during training. It combines a dense 2D path with three 3D waypoints and one full 7D keypose. IP achieved **80.56%** success on this combination in [Figure 5](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=8). You can construct this mask with `build_mask(actions, MaskSpec("mix0"))` on a trajectory of at least four rows.

</details>

### Reproduction results

In a [separate ManiSkill run](BASELINE_REPRODUCTION.md), IP reached **95.67% SR** and **0.0704 CE**. Success was 3.00 percentage points higher than in the paper, and control error was about three times as large. The [evaluation script](ops/table1_ms.py) selects the three best checkpoints per task for each metric independently. The reproduction log lists the 500-demonstration LIBERO-10 rerun and Franka replication as pending.

<details>
<summary><strong>Verify the ManiSkill success rate from the saved runs</strong></summary>

Run this from the repository root. The [run index](outputs/rose-paper-dec10/results.json) stores success rates as fractions.

```python
import json
from pathlib import Path
from statistics import mean

runs = json.loads(Path("outputs/rose-paper-dec10/results.json").read_text())["runs"]
tasks = ["LiftPegUpright-v1", "PickCube-v1", "PokeCube-v1"]
scores = [runs[f"joint/{task}/runs/ip"]["top3_sr"] for task in tasks]
print(f"{mean(scores):.2%}")  # 95.67%
```

</details>

<a id="visualization"></a>
## 🎞️ Visualization

In the [interactive 3D viewer](https://robotic-spatiotemporal-editing.github.io/rose.github.io/mam-demo.html), choose a reference, watch the recorded motion, then inspect the rollout in 3D.

In the first pair below, the yellow point marks the cup’s destination. In the second pair, the dashed lines show the tube orientation and the requested tilt.

<table>
  <tr>
    <td align="center" width="50%"><a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/videos/cup-left-pure.mp4"><img src="assets/readme/cup-left.webp" width="100%" alt="Franka places the blue cup on the yellow target at the left of the plate"></a><br><strong>Position</strong> · Left target</td>
    <td align="center" width="50%"><a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/videos/cup-right-pure.mp4"><img src="assets/readme/cup-right.webp" width="100%" alt="Franka places the blue cup on the yellow target at the right of the plate"></a><br><strong>Position</strong> · Right target</td>
  </tr>
  <tr>
    <td align="center"><a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/videos/water-theta-1-pure.mp4"><img src="assets/readme/pour-1.webp" width="100%" alt="The gripper rotates the tube toward the first reference angle above a beaker"></a><br><strong>Orientation</strong> · Tilt θ₁</td>
    <td align="center"><a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/videos/water-theta-3-pure.mp4"><img src="assets/readme/pour-3.webp" width="100%" alt="The gripper rotates the tube toward a steeper reference angle"></a><br><strong>Orientation</strong> · Tilt θ₃</td>
  </tr>
</table>
<p align="center"><sub>Franka R3 experiments at 2× speed. Select a clip for the original recording or <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/#demos">watch all seven demonstrations</a>.</sub></p>

<a id="known-limitations"></a>
## ⚠️ Known Limitations

- **Late references.** In the [cup-placement experiment](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=10), success fell below 30% when the only reference came at the end of the motion.
- **Timing.** Control error uses the closest point in the trajectory. A low error alone cannot establish that the robot reached a reference at the requested time.
- **Portability.** Scripts in [`ops/`](ops/) use machine-specific paths and Slurm settings. Adapt them to your environment. A successful dry run does not validate the dataset, weights, simulator, or hardware.

<a id="acknowledgements"></a>
## 🙏 Acknowledgements

We thank the teams behind [ManiSkill](https://github.com/haosulab/ManiSkill) and [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO) for the simulation benchmarks, and [LeRobot](https://github.com/huggingface/lerobot) for the robotics data and policy tools. RoSE builds on [Diffusion Policy](https://github.com/real-stanford/diffusion_policy) for action generation and adapts the inpainting strategy from [RePaint](https://github.com/andreas128/RePaint).

<a id="contributing"></a>
## 🤝 Contributing

To report a reproducibility issue, [open an issue](https://github.com/robotic-spatiotemporal-editing/RoSE/issues) with the commit, platform, task, dataset split, mask settings, and command you ran. For changes to the core package, run `python -m pytest -q tests` and describe what you verified in the pull request.

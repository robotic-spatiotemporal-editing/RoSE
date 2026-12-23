<h1 align="center">RoSE · Robotic Spatiotemporal Editing</h1>
<p align="center"><strong>A Unified Interface for Controllable Action Generation via Masked Action Reconstruction</strong></p>

<p align="center">
  <a href="https://yanbangli.github.io/">Yanbang Li</a><sup>1,2,*</sup>,
  Bu He<sup>1,*</sup>,
  Yi Tian<sup>1</sup>,
  Yu-Chiao Huang<sup>1</sup>,
  <a href="https://chenyuzhangx.github.io/">Chenyu Zhang</a><sup>1,3</sup>,
  <a href="https://ruoqu.cc/">Ruoqu Chen</a><sup>1,3</sup>,<br>
  Yuanzhe Liu<sup>4</sup>,
  Yuxiang Gao<sup>2</sup>,
  <a href="https://www.mengdixu.me/">Mengdi Xu</a><sup>1,†</sup>
</p>
<p align="center">
  <sup>1</sup> Tsinghua University &nbsp; <sup>2</sup> CocoMatrix &nbsp; <sup>3</sup> Shanghai Qizhi Institute &nbsp; <sup>4</sup> UIUC<br>
  <sub>* Equal contribution &nbsp; · &nbsp; † Corresponding author</sub>
</p>
<p align="center">
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/"><strong>Project page</strong></a> &nbsp;·&nbsp;
  <a href="https://arxiv.org/abs/2610.23002">arXiv</a> &nbsp;·&nbsp;
  <a href="rose6.pdf">PDF</a> &nbsp;·&nbsp;
  <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/mam-demo.html"><strong>Interactive 3D demo</strong></a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
  <a href="#results">Results</a> &nbsp;·&nbsp;
  <a href="#citation">Citation</a>
</p>

**RoSE treats robot motion editing as action inpainting.** A point on the plate tells the robot where to put the cup. A tilt angle tells it how far to rotate the tube. You specify the reference and when it matters. The policy completes the motion.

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

## How RoSE works

A waypoint, a path, and a grasp pose each specify different entries in the same trajectory. **Masked Action Space (MAP)** stores that trajectory as a `T × 7` array of end-effector positions, orientations, and gripper states. A Boolean mask marks exactly which entries the user supplies.

[![Camera observations and robot state guide a local MAP window. The diffusion model completes the action chunk using the visible entries.](assets/readme/method.webp)](https://robotic-spatiotemporal-editing.github.io/rose.github.io/#method)

1. **Align by task progress.** The robot may reach the cup at different times on different runs. A [progress estimator](src/rose/progress/stpm.py) identifies the current stage from images and robot state. That estimate selects a [window of nearby references](src/rose/progress/window.py).
2. **Learn to fill in the motion.** The [Inpainting Policy (IP)](src/rose/models/ip.py) trains on multiple masks of each demonstration. The same trajectory can teach the policy to follow a path, meet a waypoint, or satisfy a combination of constraints.
3. **Apply edits during sampling.** [IP-RePaint](src/rose/models/repaint.py) offers a training-free alternative for a pretrained diffusion policy. At each denoising step it restores the specified entries at the current noise level.

## Quick start

Use **Python 3.10+**. The tests and the example run on CPU without a simulator, dataset, or trained weights. Run the setup commands in Bash.

```bash
git clone https://github.com/robotic-spatiotemporal-editing/RoSE.git
cd RoSE
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q tests
```

### Follow a path and set the height halfway through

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

## Results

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

## Reproducing the experiments

The [reproduction log (中文)](BASELINE_REPRODUCTION.md) reports a separate ManiSkill run. IP achieved **95.67% SR** and **0.0704 CE**. Success was higher than in the paper, while control error was about three times as large. The [evaluation script](ops/table1_ms.py) selects the three best checkpoints per task for each metric independently. The log lists the 500-demonstration LIBERO-10 rerun and Franka replication as pending.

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

### Training and evaluation

The launchers connect to external platform code. You’ll need to supply the matching backend and demonstrations for training, plus trained weights for evaluation. Datasets and checkpoints are not bundled.

| Platform | Experiment code | Configuration |
|:--|:--|:--|
| ManiSkill | [Mask study](scripts/maniskill_paper_suite_20261102/) · [Joint training](ops/joint.py) · [Metrics](ops/table1_ms.py) | [maniskill.yaml](configs/sim/maniskill.yaml) |
| LIBERO-10 | [Data and evaluation](scripts/libero_paper_suite_20261104/) · [Two-stage training](ops/policy.py) | [libero.yaml](configs/sim/libero.yaml) |
| Franka R3 | [Data adapter](src/rose/data/adapters/franka.py) · [Inference](scripts/infer_ip_franka.sh) | [franka.yaml](configs/real/franka.yaml) |

<details>
<summary><strong>Set up a backend and preview the launch commands</strong></summary>

The [launchers](src/rose/integrations/commands.py) resolve external checkouts through environment variables. Use absolute paths. The [simulation setup script](scripts/setup_env.sh) supports `bash scripts/setup_env.sh --profile sim` with `uv` and Python 3.12. The [cluster scripts](ops/) contain deployment-specific paths and Slurm settings.

**LIBERO-10** uses the [LeRobot fork](https://github.com/hebu24/lerobot_mam). From the RoSE root, with the virtual environment active, run the following in Bash. Skip the clone if you already have the fork.

```bash
git clone --depth 1 https://github.com/hebu24/lerobot_mam.git ../lerobot_mam
export ROSE_LEROBOT_ROOT="$(cd ../lerobot_mam && pwd)"
rose-train --config configs/sim/libero.yaml --dry-run
rose-eval --config configs/sim/libero.yaml --dry-run
```

**ManiSkill** requires a checkout containing `run_mam.sh` and `run_eval_inpaint.sh` under `examples/baselines/diffusion_policy_debug/`.

```bash
export ROSE_MANISKILL_ROOT=/path/to/ManiSkill
rose-preprocess --config configs/sim/maniskill.yaml --dry-run \
    --set data.raw_demo_h5=/path/to/trajectory.h5 \
    --set data.raw_demo_json=/path/to/trajectory.json
rose-train --config configs/sim/maniskill.yaml --dry-run
rose-eval --config configs/sim/maniskill.yaml --dry-run
```

**Franka** requires the preprocessing and training scripts under `franka_train/` and a separate inference directory containing `run_infer.sh`.

```bash
export ROSE_MASKED_ACTION_ROOT=/path/to/Masked-Action-Model
export ROSE_FRANKA_INFER_ROOT="$ROSE_MASKED_ACTION_ROOT/mam-realworld-infer"
rose-preprocess --config configs/real/franka.yaml --dry-run
rose-train --config configs/real/franka.yaml --dry-run
rose-infer --config configs/real/franka.yaml --dry-run
```

`--dry-run` prints the selected command. It skips execution and does not check the data, model weights, or hardware.

</details>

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

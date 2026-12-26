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
  <a href="https://www.linkedin.com/in/bu-he-50a35444b/">Bu He</a><sup>1,*</sup>,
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
    <img src="assets/readme/overview.webp" width="100%" alt="Unified spatiotemporal control via action inpainting. Masked Action Space represents model-generated and human-provided references as partial specifications of temporal Cartesian actions.">
  </a>
</p>

<p align="center"><em>
We study how to add control signals to action generation for robotic manipulation so that robot behavior can be constrained and controlled in both space and time.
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

- [Setup](#setup)
- [Datasets And Checkpoints](#datasets-and-checkpoints)
- [Training](#training)
- [Evaluation](#evaluation)
- [Visualization](#visualization)
- [Known Limitations](#known-limitations)
- [Acknowledgements](#acknowledgements)
- [Contributing](#contributing)

<a id="setup"></a>
## 🛠️ Setup

### Environment

Use **Python 3.10+** for the core package or **Python 3.12** for the simulation setup. From the cloned repository, create the core environment and run its tests.

```bash
bash scripts/reproduce/setup.sh
```

<a id="quick-start"></a>
### Masked Action Space (MAP)

We use normalized task progress `p′ ∈ [0, 1]` as the temporal coordinate. At each reference location, the action vector is `(x, y, z, θx, θy, θz, d)`. The first six dimensions describe the gripper pose and `d` denotes the gripper state. Each scalar action entry is a spatiotemporal action token. A [binary mask](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=4) specifies which tokens are supplied.

The following CPU example combines **2D flow** with a **3D keypoint**. The flow specifies Cartesian `(x, y)` coordinates along the reference trajectory. At `p′ = 0.5`, the keypoint additionally specifies `z`.

```bash
.venv/bin/python scripts/reproduce/map_example.py
```

The local MAP window contains three reference locations at normalized task progress `0.25`, `0.50`, and `0.75`. A mask entry of `1` indicates a supplied value and `0` indicates an unspecified entry.

```text
[[1 1 0 0 0 0 0]
 [1 1 1 0 0 0 0]
 [1 1 0 0 0 0 0]]
```

With `MaskSpec("flow_3d")`, all three position coordinates are visible along the trajectory. The [structured mask types](src/rose/data/masks.py) also include 2D and 3D keypoints, keyposes, orientations, and gripper states. Image-space references must first be mapped into the action coordinate system.

<a id="backends"></a>
### Third-party dependencies

- **[SARM](https://github.com/xdofai/opensarm)** · We adapt SARM ([Chen et al., 2026a](https://arxiv.org/abs/2509.25358)) to estimate task progress from frozen CLIP image and text features and proprioceptive states. We refer to this progress module as `STPM` in the [configurations](configs/base.yaml).
- **[Polymetis](https://github.com/facebookresearch/fairo/tree/main/polymetis)** · For real-world experiments, we use Meta’s Polymetis to interface with the Franka R3 arm and its two-finger gripper.

The simulation sections below list the platform-specific training dependencies. Franka training and hardware deployment require access to the external Franka backend and the task recordings.

<a id="datasets-and-checkpoints"></a>
## 📦 Datasets And Checkpoints

For the [simulation experiments](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=6), we construct action references by masking demonstration trajectories, without collecting additional reference annotations. Pairing each demonstration with multiple mask configurations provides diverse reference conditions while preserving its observations and target actions.

### Demonstrations

| Experiment | Data source and split | Default prepared directory |
|:--|:--|:--|
| [ManiSkill](configs/sim/maniskill.yaml) | LiftPegUpright, PickCube and PokeCube use task-specific trajectories and RGB replays. The [upstream task archives](https://huggingface.co/datasets/haosulab/ManiSkill_Demonstrations/tree/d674485bbffdd533914e52d272fdda34c0515608/demos) provide reference demonstrations. [Released trajectories, replays and available prepared splits](https://huggingface.co/datasets/hebu2024/RoSE/tree/main/datasets/maniskill) are organized by task. Some generated splits survive only as manifests. | `outputs/datasets/maniskill` |
| [LIBERO-10](configs/sim/libero.yaml), 500 demonstrations | [Training source](https://huggingface.co/datasets/hebu2024/RoSE/tree/main/datasets/libero/libero10_500_train) and [official evaluation source](https://huggingface.co/datasets/hebu2024/RoSE/tree/main/datasets/libero/libero10_100_eval_official). The reproduction uses 50 held-out episodes, reference-mask variants and alignment corrections to 15 training demonstrations. The corrected training set has no public release link yet. | `outputs/datasets/libero` |
| LIBERO-10, 1,000-demonstration comparison | [Training source](https://huggingface.co/datasets/DanTim05/mam-libero/tree/46598f4b6131aad61ed9e39259929f977c15b8c7) and [evaluation source](https://huggingface.co/datasets/DanTim05/mam-libero-eval/tree/61c26978986b685cab980d73618b7944290d7825). | Separate comparison split |
| [Franka R3](configs/real/franka.yaml) | The [Franka dataset](https://huggingface.co/datasets/hebu2024/RoSE/tree/main/datasets/franka) includes a raw HDF5 recording set for 50 front-grasp demonstrations and processed LeRobot directories. A dataset release covering both cup arrangement and pouring in Figure 6 has not been verified. | `outputs/datasets/franka` |

### Policy checkpoints

Download the available reproduction weights from the [RoSE checkpoint directory](https://huggingface.co/datasets/hebu2024/RoSE/tree/main/checkpoints). For ManiSkill, the archive contains task-specific DiT, STC and IP policies for LiftPegUpright, PickCube and PokeCube, plus selected Figure 4 checkpoints. For LIBERO-10, each policy is shared across the ten tasks.

| LIBERO-10, 500 demonstrations | Best checkpoint (step) | Final checkpoint (step) |
|:--|--:|--:|
| DP | 135,000 | 200,000 |
| DiT | 180,000 | 200,000 |
| STC | 174,000 | 300,000 |
| IP, random-mask pretraining | 80,000 | 90,000 |
| IP, structured-reference fine-tuning | 150,000 | 180,000 |

IP step counts are cumulative. Use the fine-tuned stage for the final IP policy. RePaint reuses the selected policy weights at inference. The separate 1,000-demonstration DP and DiT runs each have a 180,000-step final checkpoint. Franka policy downloads are pending verification.

<a id="training"></a>
## 🏋️ Training

### Inpainting Policy

[![Inpainting Policy. A progress network anchors a local MAP window and masked action chunk. The base model predicts the missing action tokens.](assets/readme/method.webp)](https://robotic-spatiotemporal-editing.github.io/rose.github.io/#method)

**Progress-guided sliding window of MAP.** We use normalized task progress to align references with policy execution because execution speed can vary across rollouts. Given camera observations and proprioceptive information, a [progress network](src/rose/progress/stpm.py) predicts the current task progress. The progress estimate selects a [local MAP window](src/rose/progress/window.py) that provides nearby reference context for action generation.

**Masked action reconstruction.** The [Inpainting Policy](src/rose/models/ip.py) generates complete Cartesian action chunks conditioned on visual observations, robot state, and the local MAP window. A 2D convolutional encoder maps the window to a 128-dimensional feature vector. We concatenate this vector with visual and proprioceptive features to condition the denoising network.

**Multimodal joint training.** We train the Inpainting Policy with [three complementary mask patterns](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=5). The α-pattern consists of structured spatiotemporal control signals. The β-pattern provides no action reference. The γ-pattern introduces random token-level masks.

### ManiSkill joint training and mask ablations

In a CUDA-enabled PyTorch environment, set `ROSE_MANISKILL_ROOT` to your ManiSkill 3.0.0b22 checkout. One run prepares the trajectories, trains STPM and the IP, DiT, STC and DP policies for all three tasks, evaluates RePaint, and runs the Figure 4 mask ablations and Figure 5 reports.

```bash
bash scripts/reproduce/maniskill.sh
```

Each task directory under `outputs/maniskill_paper_suite_20261102/` contains the individual run logs and a `report/` directory. The [experiment catalog](scripts/maniskill_paper_suite_20261102/catalog.json) lists every Figure 4 mask and ratio. The reproduction reconstructs its prepared HDF5 splits from the released RGB trajectories and JSON metadata.

### LIBERO-10 multi-task joint training

Use a separate Python 3.12 environment with CUDA PyTorch. From the RoSE checkout, install the MAM backend and apply the training patch to the pinned revision. It supports the two-stage schedule and gradient accumulation used by the training worker.

```bash
bash scripts/reproduce/prepare_libero.sh
```

Train the ten task-specific progress estimators once. Run each baseline with the same references, then run both stages of IP in order. The random-mask stage stops at 90,000 steps. The mixed-mask stage restores that checkpoint, including optimizer state, and continues to 180,000 cumulative steps. The workers write their commands, logs and checkpoints under `outputs/libero_paper_suite_20261104/`.

```bash
bash scripts/reproduce/libero_joint.sh
```

These commands prepare the released LIBERO-500 source with the repository's mask generator. The archived training run also applied alignment corrections to 15 demonstrations. The corrected training inputs are required for an exact replay of that run.

### LIBERO-10 dataset-size comparison

For the separate 1,000-demonstration comparison, run the two reference-free baselines in the same prepared LIBERO environment. Four processes each use a batch of 24, giving a global batch of 96. Evaluate the final checkpoint on the pinned set of held-out initial states. To reproduce the checkpoint-selection sweep, run the same evaluator on each retained step directory.

```bash
bash scripts/reproduce/libero_1000.sh
```

### Franka R3 cup arrangement and liquid pouring

Run the following once for each task in the Franka backend environment. Set `RAW_DEMO_H5` to its HDF5 recording with absolute end-effector actions, `TASK_NAME` to a distinct run name and `TASK_DESCRIPTION` to the instruction used for that task. Set `ROSE_MASKED_ACTION_ROOT` to the training checkout. Export `CAMERA_NAMES`, `MASK_TYPE_LIST` and `MASK_RATIO_LIST` for the recording and reference condition. The paper uses frozen DINOv2 ViT-S/14 features from both cameras and a U-Net with widths 256, 512 and 1024. DP and IP train separately. IP also uses the task-specific STPM checkpoint.

```bash
bash scripts/reproduce/franka.sh
```

Both policy launchers run their own preprocessing. Exact Figure 6 rollouts require the original task recordings, calibrated cameras, robot controller and deployment configuration. The public Franka collection includes front-grasp demonstrations. Coverage of both original task sessions has yet to be verified.

<a id="evaluation"></a>
## 📊 Evaluation

### Paired evaluation and RePaint

**ManiSkill.** Evaluate a retained DiT checkpoint twice with identical reference trajectories and seeds. The example uses PickCube. Pass a task name as the first argument and an optional fresh output directory as the second. Each mode evaluates 20 source episodes across five reference masks. The per-mode `metrics.json` contains the overall and per-mask scores, including Mix0.

```bash
bash scripts/reproduce/maniskill_repaint.sh PickCube-v1
```

**LIBERO-10.** In the prepared LIBERO environment, run the fixed-reference evaluator on a complete policy checkpoint. For DP and DiT the command evaluates both ordinary sampling and RePaint, writing the second set of results under `paired_repaint`. For STC it evaluates ordinary sampling. RePaint uses the trained weights directly.

```bash
bash scripts/reproduce/libero_eval.sh
```

**Franka.** Set `ROSE_FRANKA_INFER_ROOT` to the deployment checkout and configure the trained policy, reference sequence, cameras and controller there. Run the hardware launcher for each reference condition in the cup-arrangement and pouring experiments.

```bash
bash scripts/reproduce/franka_infer.sh
```

<a id="results"></a>
### Published results for joint training

[Table 1](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=8) reports success rate and control error across reference types, averaged over the top three checkpoints for each metric. ManiSkill uses a separate policy for each task, whereas LIBERO-10 uses a shared multitask policy.

We report **task success rate (SR)** to evaluate task completion. **Control error (CE)** quantifies how closely the generated trajectory follows the prescribed control signals. We define CE as the average L2 distance from each control signal to its closest matching trajectory point in the specified action dimensions.

| Method | ManiSkill SR ↑ | ManiSkill CE(all) ↓ | LIBERO-10 SR ↑ | LIBERO-10 CE(all) ↓ |
|:--|--:|--:|--:|--:|
| Diffusion Policy (DP) | 75.11% | — | 60.00% | — |
| DiT Policy | 91.67% | — | 59.67% | — |
| Spatiotemporal Conditioning (STC) | 76.67% | 0.041 | 50.67% | 0.060 |
| **IP** | **92.67%** | 0.023 | **64.67%** | 0.045 |
| **IP-RePaint** | 80.04% | **0.014** | 51.33% | **0.026** |

The Inpainting Policy achieves the highest average success rates of **92.67%** on ManiSkill and **64.67%** on LIBERO-10. The training-free RePaint variant further reduces CE by **39.1%** and **42.2%**, respectively, demonstrating a trade-off between control accuracy and task completion.

In the [real-world experiments](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=9), the cup-to-reference-point distance ranges from 18.2 to 63.7 mm, with an average of **44.3 mm**. In the liquid-pouring task, the tube-tilt error remains below 8°, with a mean of **7.8°**.

<details>
<summary><strong>Mask-type breakdown and generalization to the unseen Mix0 mask</strong></summary>

[Figure 5](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=8) reports a success rate of **80.56%** for the Inpainting Policy on **Mix0**, a composition excluded from joint training. Mix0 combines dense 2D flow, one 7D pose, and three 3D points. We evaluate the trained policy without additional fine-tuning.

Use `build_mask(actions, MaskSpec("mix0"))` with at least four reference locations.

</details>

<a id="visualization"></a>
## 🎞️ Visualization

**Human-in-the-loop control.** The Robotic Spatiotemporal Editing system accepts a variable number of user-provided references, each associated with a reference type and a progress value that specifies when the constraint should be applied. The system converts all references into a unified Masked Action Space for policy inference.

The [interactive 3D viewer](https://robotic-spatiotemporal-editing.github.io/rose.github.io/mam-demo.html) shows how the selected reference guides policy execution.

In the **cup-arrangement task**, the references determine how the cup is grasped and where it is placed on the plate. In the **liquid-pouring task**, orientation references specify the tube’s tilt angle and thereby regulate the dispensed volume.

<table>
  <tr>
    <td align="center" width="50%"><a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/videos/cup-left-pure.mp4"><img src="assets/readme/cup-left.webp" width="100%" alt="Franka places the blue cup on the yellow target at the left of the plate"></a><br><strong>Cup arrangement</strong> · Left target</td>
    <td align="center" width="50%"><a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/videos/cup-right-pure.mp4"><img src="assets/readme/cup-right.webp" width="100%" alt="Franka places the blue cup on the yellow target at the right of the plate"></a><br><strong>Cup arrangement</strong> · Right target</td>
  </tr>
  <tr>
    <td align="center"><a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/videos/water-theta-1-pure.mp4"><img src="assets/readme/pour-1.webp" width="100%" alt="The gripper rotates the tube toward the first reference angle above a beaker"></a><br><strong>Liquid pouring</strong> · Tilt θ₁</td>
    <td align="center"><a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/assets/videos/water-theta-3-pure.mp4"><img src="assets/readme/pour-3.webp" width="100%" alt="The gripper rotates the tube toward a steeper reference angle"></a><br><strong>Liquid pouring</strong> · Tilt θ₃</td>
  </tr>
</table>
<p align="center"><sub>Franka R3 experiments at 2× speed. Select a clip for the original recording or <a href="https://robotic-spatiotemporal-editing.github.io/rose.github.io/#demos">watch all seven demonstrations</a>.</sub></p>

<a id="known-limitations"></a>
## ⚠️ Known Limitations

- **Sparse late-stage supervision.** With three or more reference points, the policy achieves success rates above 93% in the [cup-arrangement task](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=9). When only a single reference is provided at the final progress point, the task completion rate falls below 30%.
- **Control error.** Each signal is matched to its closest trajectory point. The [metric](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=18) measures reference proximity and does not assess alignment to a prescribed timestep.
- **Inpainting strategy.** Alternatives such as classifier-free guidance and ControlNet-style conditioning [remain unexplored](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=10).

<a id="acknowledgements"></a>
## 🙏 Acknowledgements

We thank the teams behind [ManiSkill](https://github.com/haosulab/ManiSkill) and [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO) for the simulation benchmarks, and [LeRobot](https://github.com/huggingface/lerobot) for the robotics data and policy tools. RoSE builds on [Diffusion Policy](https://github.com/real-stanford/diffusion_policy) for action generation and adapts the inpainting strategy from [RePaint](https://github.com/andreas128/RePaint).

<a id="contributing"></a>
## 🤝 Contributing

To report a reproducibility issue, [open an issue](https://github.com/robotic-spatiotemporal-editing/RoSE/issues) with the commit, platform, task, dataset split, mask settings, and command you ran. For changes to the core package, run `python -m pytest -q tests` and describe what you verified in the pull request.

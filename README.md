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
### Masked Action Space (MAP)

We use normalized task progress `p′ ∈ [0, 1]` as the temporal coordinate. At each reference location, the action vector is `(x, y, z, θx, θy, θz, d)`. The first six dimensions describe the gripper pose and `d` denotes the gripper state. Each scalar action entry is a spatiotemporal action token. A [binary mask](https://robotic-spatiotemporal-editing.github.io/rose.github.io/paper/rose6.pdf#page=4) specifies which tokens are supplied.

The following CPU example combines **2D flow** with a **3D keypoint**. The flow specifies Cartesian `(x, y)` coordinates along the reference trajectory. At `p′ = 0.5`, the keypoint additionally specifies `z`.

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

Run the following in Bash from a fresh checkout, with a CUDA-enabled PyTorch installation and ManiSkill 3.0.0b22. Each task has a separate policy. The first command in the loop builds the 500/100 split, prepares the reference masks, trains STPM and trains joint IP for 300,000 updates. The second trains the DiT and STC baselines on the same source episodes. The third runs the DP baseline, paired RePaint evaluation, and the Figure 4 catalog (14 masked policies and one unconditional DiT per task, 100 training demonstrations, 80 evaluation episodes and 100,000 updates per policy). It also writes the per-task mask and training-curve reports for Figure 5.

```bash
set -e
export ROSE_ROOT="$PWD"
export ROSE_MANISKILL_ROOT="${ROSE_MANISKILL_ROOT:?Set this to your ManiSkill checkout}"
python -m pip install -e "$ROSE_MANISKILL_ROOT"
python -m pip install tyro==1.0.16 diffusers==0.35.2 transformers==5.20.1 omegaconf wandb tensorboard einops matplotlib huggingface_hub
hf download openai/clip-vit-base-patch32 --local-dir "$ROSE_MANISKILL_ROOT/pretrained/clip-vit-base-patch32"
hf download hebu2024/RoSE --repo-type dataset --include 'datasets/maniskill/*/replay-*/*' --include 'datasets/maniskill/LiftPegUpright-v1/joint_original_order/trajectory.rgb*' --local-dir data/rose-release

ms_data="$ROSE_ROOT/data/rose-release/datasets/maniskill"
for task in LiftPegUpright-v1 PickCube-v1 PokeCube-v1; do
    case "$task" in
        LiftPegUpright-v1) replay=joint_original_order ;;
        PickCube-v1) replay=replay-4240025-0 ;;
        PokeCube-v1) replay=replay-4240084-0 ;;
    esac
    rgb="$ms_data/$task/$replay/trajectory.rgb.pd_ee_pose.physx_cpu.h5"
    test -s "$rgb" && test -s "${rgb%.h5}.json" || exit 1
    mam="$ROSE_ROOT/outputs/mam_lift_poke_20261101/$task"
    args=(--task "$task" --gpu 0 --maniskill "$ROSE_MANISKILL_ROOT")
    python scripts/mam_lift_poke_20261101/pipeline.py "${args[@]}" --source "$rgb"
    python scripts/dit_stc_20261102/pipeline.py "${args[@]}" --mam-work "$mam"
    python scripts/maniskill_paper_suite_20261102/worker.py "${args[@]}" --mam-work "$mam"
done
```

Each task directory under `outputs/maniskill_paper_suite_20261102/` contains the individual run logs and a `report/` directory. The [experiment catalog](scripts/maniskill_paper_suite_20261102/catalog.json) lists every Figure 4 mask and ratio. The reproduction reconstructs its prepared HDF5 splits from the released RGB trajectories and JSON metadata.

### LIBERO-10 multi-task joint training

Use a separate Python 3.12 environment with CUDA PyTorch. From the RoSE checkout, install the MAM backend and apply the training patch to the pinned revision. It supports the two-stage schedule and gradient accumulation used by the training worker.

```bash
set -e
export ROSE_ROOT="$PWD"
export ROSE_LEROBOT_ROOT="$PWD/.backends/lerobot_mam"
git clone https://github.com/hebu24/lerobot_mam.git "$ROSE_LEROBOT_ROOT"
git -C "$ROSE_LEROBOT_ROOT" checkout ff2520b34e260791f8098234b4aa37e2096193ee
git -C "$ROSE_LEROBOT_ROOT" apply "$PWD/scripts/libero_paper_suite_20261104/runtime.patch"
python -m pip install -e "$ROSE_LEROBOT_ROOT[mam]"
export ROSE_CLIP_ROOT="$ROSE_ROOT/data/clip-vit-base-patch32"
hf download openai/clip-vit-base-patch32 --local-dir "$ROSE_CLIP_ROOT"

suite=scripts/libero_paper_suite_20261104
data="$ROSE_ROOT/data/libero_paper_20261104"
export LIBERO_ASSETS_PATH="$data/assets"
export LIBERO_CONFIG_PATH="$data/libero_config"
hf download hebu2024/RoSE --repo-type dataset --include 'datasets/libero/libero10_500_train/*' --include 'datasets/libero/libero10_100_eval_official/*' --local-dir data/rose-release
mkdir -p "$data" "$LIBERO_CONFIG_PATH"
ln -s "$ROSE_ROOT/data/rose-release/datasets/libero" "$data/source"
hf download lerobot/libero-assets --repo-type dataset --revision 0b3ea86be5fe169d0fd036ae63d1070ec09e90f6 --local-dir "$LIBERO_ASSETS_PATH"
python "$suite/prepare_data.py" --data "$data"
python - <<'PY'
import json, os
from importlib.util import find_spec
from pathlib import Path
root = Path(next(iter(find_spec("libero").submodule_search_locations))) / "libero"
config = dict(benchmark_root=str(root), bddl_files=str(root/"bddl_files"),
              init_states=str(root/"init_files"), assets=os.environ["LIBERO_ASSETS_PATH"],
              datasets=str(Path(os.environ["LIBERO_CONFIG_PATH"]).parent))
(Path(os.environ["LIBERO_CONFIG_PATH"])/"config.yaml").write_text(json.dumps(config))
PY
```

Train the ten task-specific progress estimators once. Run each baseline with the same references, then run both stages of IP in order. The random-mask stage stops at 90,000 steps. The mixed-mask stage restores that checkpoint, including optimizer state, and continues to 180,000 cumulative steps. The workers write their commands, logs and checkpoints under `outputs/libero_paper_suite_20261104/`.

```bash
set -e
for experiment in stpm dp dit stc ip_random ip_refmix; do
    python scripts/libero_paper_suite_20261104/worker.py --gpu 0 --experiment "$experiment"
done
```

These commands prepare the released LIBERO-500 source with the repository's mask generator. The archived training run also applied alignment corrections to 15 demonstrations. The corrected training inputs are required for an exact replay of that run.

### LIBERO-10 dataset-size comparison

For the separate 1,000-demonstration comparison, run the two reference-free baselines in the same prepared LIBERO environment. Four processes each use a batch of 24, giving a global batch of 96. Evaluate the final checkpoint on the pinned set of held-out initial states. To reproduce the checkpoint-selection sweep, run the same evaluator on each retained step directory.

```bash
set -e
hf download DanTim05/mam-libero --repo-type dataset --revision 46598f4b6131aad61ed9e39259929f977c15b8c7 --local-dir data/libero1000/train
hf download DanTim05/mam-libero-eval --repo-type dataset --revision 61c26978986b685cab980d73618b7944290d7825 --local-dir data/libero1000/eval
export MUJOCO_GL=egl PYOPENGL_PLATFORM=egl
suite=scripts/libero_paper_suite_20261104
for method in dp dit; do
    accelerate launch --multi_gpu --num_processes 4 --mixed_precision bf16 \
        -m lerobot.scripts.lerobot_train --config_path="$suite/configs/${method}_1000.json"
    for episodes in 50 100; do
        python "$suite/evaluate_1000.py" --episodes "$episodes" \
            --checkpoint "outputs/libero1000/$method/checkpoints/180000/pretrained_model" \
            --output "outputs/evaluation/libero1000/${method}_${episodes}.json"
    done
done
```

### Franka R3 cup arrangement and liquid pouring

Run the following once for each task in the Franka backend environment. Set `RAW_DEMO_H5` to its HDF5 recording with absolute end-effector actions, `TASK_NAME` to a distinct run name and `TASK_DESCRIPTION` to the instruction used for that task. Set the camera and state fields in the backend to match the recording. Supply the task reference types and ratios as JSON arrays in the environment. The paper uses frozen DINOv2 ViT-S/14 features from both cameras and a U-Net with widths 256, 512 and 1024. DP and IP train separately. IP also uses the task-specific STPM checkpoint.

```bash
set -e
: "${ROSE_MASKED_ACTION_ROOT:?Set the absolute path to the Franka training checkout}"
: "${RAW_DEMO_H5:?Set the absolute path to the task recording}"
: "${TASK_NAME:?Set the task name}" "${TASK_DESCRIPTION:?Set the task instruction}"
out="$PWD/outputs/franka/$TASK_NAME"
export RAW_DEMO_H5 TASK_NAME TASK_DESCRIPTION
export PYTHON_BIN="$(command -v python)"
export NOISE_MODEL=Unet UNET_DIMS="256 512 1024" VISION_ENCODER=dino2
export DINO_MODEL_PATH="$PWD/data/dinov2-small"
export VISION_CKPT="$PWD/data/clip-vit-base-patch32"
hf download facebook/dinov2-small --local-dir "$DINO_MODEL_PATH"
hf download openai/clip-vit-base-patch32 --local-dir "$VISION_CKPT"
: "${MASK_TYPE_LIST:?Set the reference types for the task}" "${MASK_RATIO_LIST:?Set their retain ratios}"
export MASK_TYPE_LIST MASK_RATIO_LIST
: "${CAMERA_NAMES:?Set the two camera names as a list matching the HDF5 observations}"
export CAMERA_NAMES
backend="$ROSE_MASKED_ACTION_ROOT/franka_train"
PREPROCESSED_DATA_DIR="$out/dp-data" EXP_NAME="${TASK_NAME}_dp" bash "$backend/run_train_baseline_franka.sh"
DATASET_PATH="$RAW_DEMO_H5" OUTPUT_DIR="$out/stpm" bash "$backend/run_train_stpm_franka.sh"
STPM_CONFIG_PATH="$out/stpm/config.yaml" STPM_CKPT_PATH="$out/stpm/checkpoints/reward_best.pt" PREPROCESSED_ROOT_DIR="$out/ip-data" EXP_NAME="${TASK_NAME}_ip" bash "$backend/run_train_mam_franka.sh"
```

Both policy launchers run their own preprocessing. Exact Figure 6 rollouts require the original task recordings, calibrated cameras, robot controller and deployment configuration. The public Franka collection includes front-grasp demonstrations. Coverage of both original task sessions has yet to be verified.

<a id="evaluation"></a>
## 📊 Evaluation

### Paired evaluation and RePaint

**ManiSkill.** Evaluate a retained DiT checkpoint twice with identical reference trajectories and seeds. The example uses PickCube. Set `task` to any of the three trained tasks and use a new output directory for each evaluation. Each mode evaluates 20 source episodes across five reference masks. The per-mode `metrics.json` contains the overall and per-mask scores, including Mix0.

```bash
set -e
task=PickCube-v1
suite="$PWD/scripts/maniskill_paper_suite_20261102"
dit="$PWD/scripts/dit_stc_20261102"
run="$PWD/outputs/dit_stc_20261102/$task/runs/dit_500_md300k"
mam="$PWD/outputs/mam_lift_poke_20261101/$task"
export PYTHONPATH="$suite/source:$dit/source:$suite/dependencies:$suite:$dit:$ROSE_MANISKILL_ROOT${PYTHONPATH:+:$PYTHONPATH}"
for mode in plain repaint; do
    flags=()
    if [ "$mode" = plain ]; then flags+=(--plain); fi
    python "$suite/repaint_eval.py" --checkpoint "$run/checkpoints/latest.pt" \
        --dit-run "$run" --mam-work "$mam" --sources 20 \
        --output "$PWD/outputs/evaluation/$task/$mode" "${flags[@]}"
done
```

**LIBERO-10.** In the prepared LIBERO environment, run the fixed-reference evaluator on a complete policy checkpoint. For DP and DiT the command evaluates both ordinary sampling and RePaint, writing the second set of results under `paired_repaint`. For STC it evaluates ordinary sampling. RePaint uses the trained weights directly.

```bash
set -e
export MUJOCO_GL=egl PYOPENGL_PLATFORM=egl
for method in dp dit stc ip_refmix; do
    python scripts/libero_paper_suite_20261104/evaluate.py \
        --checkpoint "outputs/libero_paper_suite_20261104/$method/checkpoints/last/pretrained_model" \
        --episodes 50 --output "outputs/evaluation/libero/${method}_50.json"
done
```

**Franka.** Configure the trained policy, reference sequence, cameras and controller in the deployment checkout. Run the hardware launcher for each reference condition in the cup-arrangement and pouring experiments.

```bash
export ROSE_FRANKA_INFER_ROOT="${ROSE_FRANKA_INFER_ROOT:?Set the deployment directory containing run_infer.sh}"
rose-infer --config configs/real/franka.yaml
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

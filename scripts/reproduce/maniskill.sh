#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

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

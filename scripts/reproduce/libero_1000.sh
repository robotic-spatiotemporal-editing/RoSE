#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

export ROSE_CLIP_ROOT="$PWD/data/clip-vit-base-patch32"
export LIBERO_ASSETS_PATH="$PWD/data/libero_paper_20261104/assets"
export LIBERO_CONFIG_PATH="$PWD/data/libero_paper_20261104/libero_config"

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

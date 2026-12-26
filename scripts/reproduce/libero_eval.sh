#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

export ROSE_CLIP_ROOT="$PWD/data/clip-vit-base-patch32"
export LIBERO_ASSETS_PATH="$PWD/data/libero_paper_20261104/assets"
export LIBERO_CONFIG_PATH="$PWD/data/libero_paper_20261104/libero_config"

export MUJOCO_GL=egl PYOPENGL_PLATFORM=egl
for method in dp dit stc ip_refmix; do
    python scripts/libero_paper_suite_20261104/evaluate.py \
        --checkpoint "outputs/libero_paper_suite_20261104/$method/checkpoints/last/pretrained_model" \
        --episodes 50 --output "outputs/evaluation/libero/${method}_50.json"
done

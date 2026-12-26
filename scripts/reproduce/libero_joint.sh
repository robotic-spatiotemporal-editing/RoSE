#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

export ROSE_CLIP_ROOT="$PWD/data/clip-vit-base-patch32"
export LIBERO_ASSETS_PATH="$PWD/data/libero_paper_20261104/assets"
export LIBERO_CONFIG_PATH="$PWD/data/libero_paper_20261104/libero_config"

for experiment in stpm dp dit stc ip_random ip_refmix; do
    python scripts/libero_paper_suite_20261104/worker.py --gpu 0 --experiment "$experiment"
done

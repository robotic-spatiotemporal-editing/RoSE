#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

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

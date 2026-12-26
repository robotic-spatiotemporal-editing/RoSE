#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

export ROSE_FRANKA_INFER_ROOT="${ROSE_FRANKA_INFER_ROOT:?Set the deployment directory containing run_infer.sh}"
rose-infer --config configs/real/franka.yaml

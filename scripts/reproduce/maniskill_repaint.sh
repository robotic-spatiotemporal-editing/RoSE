#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

task="${1:-PickCube-v1}"
out="${2:-$PWD/outputs/evaluation/$task}"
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
        --output "$out/$mode" "${flags[@]}"
done

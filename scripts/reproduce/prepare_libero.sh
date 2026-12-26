#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

export ROSE_ROOT="$PWD"
export ROSE_LEROBOT_ROOT="$PWD/.backends/lerobot_mam"
revision=ff2520b34e260791f8098234b4aa37e2096193ee
if [[ ! -e "$ROSE_LEROBOT_ROOT" ]]; then
    git clone https://github.com/hebu24/lerobot_mam.git "$ROSE_LEROBOT_ROOT"
    git -C "$ROSE_LEROBOT_ROOT" checkout "$revision"
fi
if [[ "$(git -C "$ROSE_LEROBOT_ROOT" rev-parse HEAD)" != "$revision" ]]; then
    echo "Expected LeRobot revision $revision in $ROSE_LEROBOT_ROOT" >&2
    exit 1
fi
patch="$PWD/scripts/libero_paper_suite_20261104/runtime.patch"
if ! git -C "$ROSE_LEROBOT_ROOT" apply --reverse --check "$patch" 2>/dev/null; then
    git -C "$ROSE_LEROBOT_ROOT" apply "$patch"
fi
python -m pip install -e "$ROSE_LEROBOT_ROOT[mam]"
export ROSE_CLIP_ROOT="$ROSE_ROOT/data/clip-vit-base-patch32"
hf download openai/clip-vit-base-patch32 --local-dir "$ROSE_CLIP_ROOT"

suite=scripts/libero_paper_suite_20261104
data="$ROSE_ROOT/data/libero_paper_20261104"
export LIBERO_ASSETS_PATH="$data/assets"
export LIBERO_CONFIG_PATH="$data/libero_config"
hf download hebu2024/RoSE --repo-type dataset --include 'datasets/libero/libero10_500_train/*' --include 'datasets/libero/libero10_100_eval_official/*' --local-dir data/rose-release
mkdir -p "$data" "$LIBERO_CONFIG_PATH"
if [[ ! -e "$data/source" ]]; then
    ln -sT "$ROSE_ROOT/data/rose-release/datasets/libero" "$data/source"
fi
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

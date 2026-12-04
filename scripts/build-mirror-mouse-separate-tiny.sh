#!/usr/bin/env bash
set -euo pipefail
source "${HOME}/miniforge3/etc/profile.d/conda.sh"
conda run --no-capture-output -n poseapp python3 "$(cd "$(dirname "$0")/.." && pwd)/scripts/build_mirror_mouse_separate_tiny.py"
du -sh "$(cd "$(dirname "$0")/.." && pwd)/LPProjects/mirror-mouse-separate-tiny"

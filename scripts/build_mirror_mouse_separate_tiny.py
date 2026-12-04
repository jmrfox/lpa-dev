#!/usr/bin/env python3
"""Download a small mirror-mouse-separate subset into LPProjects/mirror-mouse-separate-tiny.

Same InD sessions as mirror-mouse-fused-tiny, both views (top, bot), plus one
OOD session. Then fits a test calibration.toml with fit_mirror_mouse_calibration.py.

Usage (poseapp env): bash scripts/build-mirror-mouse-separate-tiny.sh
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
from huggingface_hub import HfApi

REPO = "paninski-lab/mirror-mouse-separate"
SESSIONS_IND = ["180605_000", "180605_001", "180609_001"]
SESSION_OOD = "180609_000"
VIEWS = ("top", "bot")


def hf_download(dest: Path, paths: list[str]) -> None:
    paths = sorted(set(paths))
    if not paths:
        return
    hf = Path(sys.executable).with_name("hf")
    subprocess.run(
        [str(hf), "download", REPO, "--repo-type", "dataset", "--local-dir", str(dest), *paths],
        check=True,
    )


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    dest = root / "LPProjects" / "mirror-mouse-separate-tiny"

    all_files = HfApi().list_repo_files(REPO, repo_type="dataset")

    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)

    paths = ["README.md", "project.yaml", "config_mirror-mouse-separate.yaml"]
    paths += [
        f for f in all_files
        if f.startswith("videos/") and any(f"/{s}_" in f for s in SESSIONS_IND)
    ]
    paths += [f for f in all_files if f.startswith("videos_test/") and f"/{SESSION_OOD}_" in f]
    for view in VIEWS:
        paths += [f"CollectedData_{view}.csv", f"CollectedData_{view}_test.csv"]
    hf_download(dest, paths)

    img_paths: list[str] = []

    def filter_csv(name: str, sessions: list[str]) -> None:
        p = dest / name
        df = pd.read_csv(p, header=[0, 1, 2], index_col=0)
        mask = [any(f"/{s}_" in str(idx) for s in sessions) for idx in df.index]
        sub = df.loc[mask]
        sub.to_csv(p)
        img_paths.extend(str(i) for i in sub.index)

    for view in VIEWS:
        filter_csv(f"CollectedData_{view}.csv", SESSIONS_IND)
        filter_csv(f"CollectedData_{view}_test.csv", [SESSION_OOD])

    labeled = sorted({p for p in img_paths if p.startswith("labeled-data/")})
    # Every frame in the kept sessions' folders: the labeled ones plus their +-2 context frames.
    session_dirs = {p.rsplit("/", 1)[0] + "/" for p in labeled}
    frames = sorted(f for f in all_files if any(f.startswith(d) for d in session_dirs))
    for i in range(0, len(frames), 100):
        hf_download(dest, frames[i : i + 100])

    config = dest / "config_mirror-mouse-separate-tiny.yaml"
    config.write_text(
        (dest / "config_mirror-mouse-separate.yaml").read_text().replace(
            "data_dir: ${LP_ROOT_PATH:}/data/mirror-mouse-separate",
            f"data_dir: {dest}",
        )
    )

    videos = [p for p in paths if p.endswith(".mp4")]
    (dest / "SUBSET.md").write_text(
        f"""# mirror-mouse-separate-tiny (local subset)

From [{REPO}](https://huggingface.co/datasets/{REPO}) for Lightning Pose / LPA smoke tests.

| Split | Sessions |
|-------|----------|
| InD (`videos/`, `CollectedData_{{top,bot}}.csv`) | {", ".join(SESSIONS_IND)} |
| OOD (`videos_test/`, `CollectedData_{{top,bot}}_test.csv`) | {SESSION_OOD} |

- **{len(labeled)}** labeled PNGs (rows kept in the filtered CSVs), **{len(frames)}** PNGs with +-2 context frames
- **{len(videos)}** session videos (2 views x {len(SESSIONS_IND) + 1} sessions)
- `calibration.toml` is fitted to the labels by `scripts/fit_mirror_mouse_calibration.py`; it is
  for testing nonlinear EKS, not a real calibration.

Rebuild: `bash scripts/build-mirror-mouse-separate-tiny.sh`

Train: `litpose train {config}`
"""
    )
    cache = dest / ".cache"
    if cache.exists():
        shutil.rmtree(cache)

    subprocess.run(
        [sys.executable, str(Path(__file__).resolve().parent / "fit_mirror_mouse_calibration.py"), str(dest)],
        check=True,
    )
    print(dest)


if __name__ == "__main__":
    main()

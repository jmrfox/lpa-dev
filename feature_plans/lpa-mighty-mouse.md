# Mighty Mouse (LP's ready-made mouse model) in LPA

Status: option A built on `feat/mighty-mouse` (LPA 2.5.0.1.dev0), PR paninski-lab/lightning-pose-app#249 open, not merged. Plan approved by Jordan (Session question Q-36); the plan page is in the Session's `plans/mighty-mouse.html`. Windows/macOS checks: paninski-lab/lightning-pose-app#248. LP issues filed with approval: paninski-lab/lightning-pose#544 (default predict batch too large for 12 GB cards), #545 (record which published model made the predictions). LP-3 (`model.checkpoint` takes a published name; fine-tuning user guide) and LP-4 (model info, is-cached, download progress) remain drafts.

LP reference: tag `v2.5.0` (`d61571f`): `lightning_pose/models/hub.py`, `api/model.py` (`Model.from_pretrained`), `cli/commands/predict.py` (`litpose predict <published name> --output-dir`), `docs/source/mighty_mouse.rst`.

## What LP offers

- `mightymouse-v14-base` (345 MB) and `mightymouse-v14-small` (87 MB) on Hugging Face (`paninski-lab/`), not gated, CC BY-NC 4.0 (non-commercial) plus the DINOv3 licence.
- 42 keypoints (face, ears, whisker pad, tongue, wrists, digit tips), single view, 384×384 input, best on head-fixed mice from the side or front.
- `mightymouse` / `mightymouse-base` / `mightymouse-small` are moving aliases; LPA never uses them.
- Fine-tuning works only with Mighty Mouse's own 42 keypoint names, and LP's user guide for it is "coming soon".

## What LPA does (option A)

- Models page **Ready-made models** card: base (default) or small, the licence line, **Download (N MB) and add** / **Add to project**.
- Licence confirmed once per computer, stored in `~/.lightning-pose/accepted_licenses.json` (`{"cc-by-nc-4.0": {"accepted_at": ...}}`). Add and download refuse (409) until it is confirmed; inference skips a ready-made model, with a reason, on a computer where it isn't.
- The project gets `models/<fixed name>/pretrained.yaml` (`model: mightymouse-v14-base`), nothing else. Weights stay in the shared Hugging Face cache. Predictions land in the folder's `video_preds/` with `--output-dir`.
- LP is asked through `utils/lp_hub.py` in a separate process (importing `lightning_pose.models.hub` loads torch, ~7 s), once at server start. "Is it downloaded" is checked in the HF cache with `try_to_load_from_cache` on LP's `HF_ORG` and file names, until LP-4.
- Inference: `litpose predict <name> <videos> --skip_viz --output-dir <folder>` through the existing wrapper and GPU lock, run from inside the model's folder (LP prefers an existing folder over a published name). Rebased on #247: a published name's backbone comes from LP's own `config.yaml` in the HF cache (`try_to_load_from_cache`; the wrapper fetches it if missing), so Mighty Mouse starts at 32 on the GPU; batch-size cache key `gpu:published:<name>`. Names outside the app's catalog are skipped.
- Viewer: keypoint list is the union over one predictions file per model; each model draws only the keypoints in its own file.
- LP < 2.5.0 (no `hub`): the card says to update Lightning Pose.

## Measured (WSL2, RTX 4070 12 GB, 994-frame 396×406 video; total time per run)

| Run | Time |
| --- | --- |
| Download base | 20 s |
| base, batch 64 (LP default) | 12 min 38 s (GPU memory spills to system RAM; no OOM) |
| base, batch 32 / 16 | 22 s / 25 s |
| small, batch 64 / 16 | 4 min 18 s / 16 s |
| In the app, base, batch 32, on `test_vid.mp4` (4 s clip, another video) | about 20 s |

## Later

- Option B: Labeler pre-fill from Mighty Mouse (keypoint-name matching in project settings; LP already predicts on a label CSV).
- Option C: fine-tuning from Create Model, once LP documents it (LP-3).

# Setup

Everything in this repo is plain SVG + Markdown + one GitHub Action. No external image services.

## 1 · Publish it
1. Create a **public** repository named exactly `Devengoyal885` (your username).
2. Upload **all** files from this folder, including the hidden `.github` folder.
   Easiest: `git init && git add -A && git commit -m "profile" && git branch -M main && git remote add origin https://github.com/Devengoyal885/Devengoyal885.git && git push -u origin main`

## 2 · Switch on the workflow (once)
1. **Settings → Actions → General → Workflow permissions → Read and write permissions** → Save.
2. **Actions** tab → **Update profile** → **Run workflow**.
3. After ~1 minute it commits fresh graphs to `assets/live/` (streak, stats, activity, languages and the contribution snake).
   It then re-runs automatically every 6 hours.

## 3 · Customise
* Text, links, people → `scripts/build_assets.py`, `scripts/gen_*.py`
* Colours → `scripts/theme.py`
* Portrait → replace `scripts/source/portrait-source.png` (any head-and-shoulders photo on a plain dark or light background works)
* Rebuild: `pip install -r scripts/requirements.txt && python scripts/build_assets.py`

Light / dark: every image has a `dark` and `light` variant and the README uses `<picture>`, so GitHub shows the one matching the viewer's theme.

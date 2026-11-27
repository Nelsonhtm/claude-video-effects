# What this copy changes

Based on github.com/Vibha-Ramprakash/claude-video-effects at commit 60840ac (12 Nov 2026), MIT. All 51 effects are hers; these are the changes.

- **2.5D look.** `scripts/solid3d.py` adds a brushed-metal material (bevel, extrusion, contact shadow, a slow travelling reflection). 32 effects use it by default; `solid=0` on any effect gives the original flat version.
- **Brand setting.** `brand.json` sets the accent colour used by every effect and the handle shown in comment-box's reply. With no file, the accent is deep teal #0D9488 and no handle is shown.
- **No original-author defaults.** Effects that drew the original author's name, handle, "V" avatar letter or "22 effects" labels by default now draw your brand handle or nothing.
- **Safety.** The original `fx.py` ran any `fx_private.py` file placed next to it (an add-on hook); that line is removed. `requirements.txt` is pinned, and `words.py` never installs packages while it runs.
- **Head cut-out.** A second cut-out pass on a crop around the head, so words behind the head stop smudging onto the scalp.
- **Layout fixes** found in testing: fan-build and scribble no longer run off the frame edge, small labels are 28 px or more, and some effects gain a `y` option to place them.

## 27 Nov 2026

- Fixed crashes: a colour name or short hex in `color`, one label in over-the-shoulder-zoom, fewer `ticks` than items in todo, a plan step without `start`/`end` (now the whole clip), several stills to a non-PNG name.
- A `null` handle or name in `brand.json` no longer shows as "None"; reel-frame uses your brand handle.
- `fx.py` stops with an error if ffmpeg fails, and only reads a local file.
- `words.py` keeps its speech model in `models/whisper/`; Claude asks before the first download.
- `setup.sh` checks faster-whisper and Python's venv module, and gives Linux/WSL install hints.
- Full licence texts for Anton, Montserrat, YuNet and the Selfie Segmenter.

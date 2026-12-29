# 51 video effects for Claude Code

Type `/effects orbit` in Claude Code and your reels circle your head. Type `/effects scribble` and marker doodles draw themselves around you. 51 face-tracked effects for a talking-head clip, rendered on your own computer, in your brand colour.

![11 of the effects, and the same lineup in a custom brand colour (last tile)](assets/preview.jpg)

All 51, with what each one does and its options: [the effects table in SKILL.md](SKILL.md#the-51-effects).

## Install

Paste this into the Terminal (or ask Claude Code to do it for you):

```bash
git clone https://github.com/Nelsonhtm/claude-video-effects ~/.claude/skills/effects
```

Restart Claude Code. The first time you use it, Claude asks before it sets up: about 535 MB of Python packages into the skill folder, a few minutes.

You need:
- Claude Code on a Mac or Linux (it runs with your Claude plan; the setup is a bash script, so on Windows run it inside WSL),
- Python 3.10 or newer and ffmpeg (Claude tells you if either is missing),
- a video with one person facing the camera. Vertical phone video works best.

## Your brand

On the first run Claude asks for your brand colour and handle. Give it a hex colour (`#E11D48`), or point it to a brand file and it takes the colour from there. It saves them in `brand.json` in the skill folder:

```json
{"accent": "#E11D48", "handle": "yourhandle", "name": "Your Name"}
```

Skip it and everything renders in deep teal (#0D9488) with no handle shown. Change the file any time.

## Use it

Drag your video into Claude Code and type what you want:

```
/effects orbit from 3 to 6 seconds
/effects scribble with the label ONE COMMAND
/effects comment-box at the end, typing FX
/effects lineup with DRAFT, CHECK, RENDER
```

Claude saves a few check frames first, moves anything that covers your face, then renders `yourvideo_effects.mp4` next to your original. Your audio stays as it was. To land an effect on a spoken word, Claude first asks to download a speech model (about 145 MB, once, into the skill folder). Watch it before you post.

## How it works

1. A face detector (YuNet) finds your face on every frame, and a segmenter (MediaPipe Selfie Segmenter) cuts you out from the background.
2. Each effect is drawn in layers, behind you or around your face, never over it.
3. ffmpeg writes the new video and keeps your audio.

Nothing is uploaded. It all runs on your computer.

## Good to know

- The 3D look is shading on flat images (bevel, depth, light and shadow), not 3D models.
- It tracks one person. With no face in frame it falls back to a fixed point, so effects land in the wrong place.
- Short windows look best: 1.5 to 4 seconds per effect.
- Card effects (orbit, noise, carousel-spin, phone-fan, fan-build) look best with your own screenshots: "use the images in this folder".

## More guides

Free setup guides for other Claude Code tools: [nelson.gm-ai.net](https://nelson.gm-ai.net/guides/topic/claude-code/)

## Credits

The 51 effects are by [Vibha Ramprakash](https://github.com/Vibha-Ramprakash/claude-video-effects) (MIT). This copy adds the 2.5D look, the brand setting and fixes: see [CHANGES.md](CHANGES.md).

Face tracking: [OpenCV YuNet](https://github.com/opencv/opencv_zoo) (MIT). Person cut-out: [MediaPipe Selfie Segmenter](https://ai.google.dev/edge/mediapipe/solutions/vision/image_segmenter) (Apache 2.0). Fonts: Archivo Black, Instrument Serif, Space Mono, Inter, Anton, Montserrat and Playfair Display (SIL OFL) and Permanent Marker (Apache 2.0); licences are in `fonts/`. Word timing: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT) with OpenAI Whisper base (MIT), downloaded on first use. The glass look follows [liquid-glass-js](https://github.com/dashersw/liquid-glass-js) (MIT) and React Bits' GlassSurface. Model licences are in `models/`. Everything else: MIT, see [LICENSE](LICENSE).

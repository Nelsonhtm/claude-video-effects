#!/usr/bin/env python3
"""Find when each word is said, so effects can land on the right word.

usage: python words.py input.mp4            -> prints "12.34  word" lines and saves input.words.json
Uses faster-whisper (installed into the skill's .venv by setup). Its speech model (Whisper base, about 145 MB) downloads once,
into models/whisper/ inside the skill folder. If mlx-whisper is installed in the venv, that is used instead (its model is larger).
"""
import json, os, sys

src = sys.argv[1]
out = os.path.splitext(src)[0] + '.words.json'
words = []
try:
    import mlx_whisper
    r = mlx_whisper.transcribe(src, path_or_hf_repo='mlx-community/whisper-large-v3-turbo', word_timestamps=True)
    words = [{'w': w['word'].strip(), 's': round(w['start'], 2), 'e': round(w['end'], 2)} for seg in r['segments'] for w in seg.get('words', [])]
except ImportError:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit('NEED_WHISPER: faster-whisper is not in the venv (it is pinned in requirements.txt); rerun scripts/setup.sh. No runtime install.')
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models', 'whisper')
    model = WhisperModel(os.environ.get('WHISPER_MODEL', 'base'), device='cpu', compute_type='int8', download_root=root)
    segs, _ = model.transcribe(src, word_timestamps=True, vad_filter=True)
    words = [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)} for s in segs for w in (s.words or [])]

json.dump(words, open(out, 'w'), indent=0)
for w in words: print(f"{w['s']:7.2f}  {w['w']}")
print(f'\nSaved {len(words)} words to {out}')

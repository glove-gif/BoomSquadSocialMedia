#!/usr/bin/env python3
"""vox_check.py - does this audio/video have SUNG LYRICS? (Boom Squad Rule 1, Dec 20 2026)

Only the DistroKid album songs (music/christmas-classics-vol-1/, music/album-power-power-up/,
Lullaby Songs Vol. 1) may have lyrics in a Boom Squad reel. Everything else must be
instrumental. This transcribes the file with Whisper and reports the words it hears.

Setup (Whisper is not on PyPI/HF from the cloud; the model comes from npm):
  mkdir -p /tmp/m && cd /tmp/m && for i in 0 1 2 3; do npm pack --silent @skillninja/shortmovie-telop-model-p$i; done
  for t in *.tgz; do tar xzf $t; done; cd package && cat model.bin.part0 model.bin.part1 model.bin.part2 model.bin.part3 > model.bin
  pip install --break-system-packages faster-whisper

Usage: python3 vox_check.py FILE [FILE ...] [--model /tmp/m/package] [--from 0 --dur 0]
Prints one JSON line per file: {"file": ..., "words": N, "sample": "..."}.
words >= 6 means sung/spoken words are present. Character voice lines also count as
words, so for a finished reel compare the sample with the reel's voice-line script.
"""
import json
import subprocess
import sys

import numpy as np


def load(f, start=0.0, dur=0.0):
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", str(start)]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main(argv):
    model = argv[argv.index("--model") + 1] if "--model" in argv else "/tmp/m/package"
    start = float(argv[argv.index("--from") + 1]) if "--from" in argv else 0.0
    dur = float(argv[argv.index("--dur") + 1]) if "--dur" in argv else 0.0
    skip = {model, str(start), str(dur)}
    files = [a for a in argv if not a.startswith("--") and a not in skip]
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device="cpu", compute_type="int8")
    for f in files:
        segs, _ = m.transcribe(load(f, start, dur), language="en", beam_size=1,
                               condition_on_previous_text=False)
        txt = []
        for s in segs:
            t = s.text.strip()
            if s.no_speech_prob < 0.6 and s.avg_logprob > -1.0 and t and not set(t) <= set("♪♫ .!-"):
                txt.append(t)
        words = " ".join(txt).split()
        print(json.dumps({"file": f, "words": len(words), "sample": " ".join(txt)[:200]}), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])

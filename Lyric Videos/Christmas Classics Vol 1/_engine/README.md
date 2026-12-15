# Christmas Classics, Vol. 1 lyric video engine (2026-12-15)

- render.py: 1920x1080 30 fps renderer (PIL + ffmpeg). Scenes: snow (night, hills, trees), lights (red with bokeh), tree (green, decorated trees), star (Bethlehem star + stable/manger). String lights, snow, cover top-right, karaoke word highlight, next-line preview, characters pop in on choruses (plan.json "chars"). 2 s title card + song + 5 s end card. Audio: two-pass loudnorm -14 LUFS, TP -1.5.
  `python3 render.py render 01 out/01.mp4`, `python3 render.py snap 01 10,20 qa/`
- ly/NN.txt: curated lyric lines (what is sung). align.py maps them onto ElevenLabs Scribe word timestamps (tr/NN.json) -> ly/NN.json.
- geomqa.py: every 0.5 s checks lyrics stay in the safe area and never overlap characters or the cover. syncqa.py: compares line starts with vocal-band onsets.
- thumb.py: 1280x720 thumbnails. plan_md.py: writes UPLOAD-PLAN.md.
- Sprites used (Drive "BSB Sprites" direct children, hands checked at 3x, no stray specks): dance-scout-bsb-0, dance-blastcaptain-bsb-0, dance-gavel-bsb-1, dance-buster-bsb-2, dance-ratchet-bsb-3.
  Rejected: dance-baboom-bsb-0 (stray black speck between the feet), dance-bebot-bsb-1/2 (motion lines, dust cloud, sparkles), dance-buster-bsb-1 and dance-ratchet-bsb-0 (a fist that could not be confirmed as 1 thumb + 3 fingers), dance-baboom-bsb-1 and dance-bebot-bsb-0 (hands unclear at 3x).
- Transcription: whisper/demucs model downloads are blocked by the cloud sandbox network (openaipublic.azureedge.net, huggingface.co), so ElevenLabs Scribe was used, plus two re-checks of unclear spots on vocal-band and slowed excerpts.

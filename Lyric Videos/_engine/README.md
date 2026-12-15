# Lyric video engine (Boom Squad)

PIL + ffmpeg renderer used for the weekly "Power Power Up" lyric videos (first used 2026-12-14).

- `engine.py`: backgrounds (rays/halftone), kinetic word-by-word lyrics with karaoke highlight, sprite pop-ins.
- `render01.py`: song plan for 01 Power Power Up (sections, palettes, sprite events, end card). Copy and adapt per song.
  `python3 render01.py wide 0 190.03 8 <frame_from> <frame_to> out.mp4` (full 16:9 + 8 s end card)
  `python3 render01.py tall <t0> <t1> 3.5 0 <frames> out.mp4 "HOOK TEXT"` (vertical clip + end card)
- Fonts: Luckiest Guy, Fredoka 700 (npm @fontsource), converted to TTF into /tmp/claude-0/fonts.
- Beats: librosa beat_track saved to npy. Lyrics: music/album-power-power-up/lyrics/<song>.json.
- Transcription in the cloud: openai-whisper/demucs model downloads are blocked by the sandbox network; ElevenLabs Scribe (creative_transcribe_audio) was used instead, with vocal-band re-checks of unclear sections.
- Sprites only from bsb-sprite-refs/clean/. Avoid dance-bebot-bsb-3 (small stray emoji icon in the art).

## Character rules learned
- BABOOM NEVER HAS A CAPE (Aaron, 2026-12-14). The non-hero flying frames `air-baboom-bsb-0/1/2/3*.png` in bsb-sprite-refs/clean all show a green cape: never use them. For a flying hero use Buster, Gavel, Scout, Ratchet, Blast Captain or BeBot air frames (check each at 3x first).
- `block-baboom-hero-bsb-1_FIXED-2026-11-22.png` actually shows Scout, not Baboom (mislabeled file).

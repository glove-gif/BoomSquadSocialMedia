# Boom Squad music: lyric-approved vs instrumental-only (Dec 20 2026)

Aaron, Dec 20 2026: "only the BOOM SQUAD album songs that we've got from that are on distro kid are allowed to have lyrics in them. The other ones that I've uploaded previously before the distro kid albums those all need to be instrumentals only."

Every track below was checked on Dec 20 2026 by separating the vocal stem (UVR MDX Kim_Vocal_2) and measuring how loud it is against the mix (about -55 to -61 dB = no voice; -12 dB or louder = singing/rap). Full rules: `BOOM-SQUAD-RULES.md`.

## LYRICS OK (DistroKid albums only)

| Folder | Songs |
|---|---|
| `music/christmas-classics-vol-1/` | Joy to the World, Go Tell It on the Mountain, Deck the Halls, Hark the Herald Angels Sing, Jingle Bells, Angels We Have Heard on High, O Come All Ye Faithful, Silent Night |
| `music/album-power-power-up/` | Power Power Up, Hero Bounce, Squad Groove, Island Heroes, Rock the Squad, Power Drop, Hero Spark, Campfire Heroes |
| Lullaby Songs Vol. 1 | not in the repo yet; lyric-approved once its DistroKid files are added |

Use the album files themselves (not the Suno "Vocal" demos of the same songs).

## INSTRUMENTAL ONLY: safe to use (this folder)

| File | Vocal check (dB vs mix) | Feel |
|---|---|---|
| aaron-boss-fight.mp3 | -60.9 | boss-fight energy, ~3:00 |
| aaron-game1.mp3 | -56.5 | game style, ~3:00 |
| dirty-boss-fight.mp3 | -56.5 | heavy boss fight, ~3:00 |
| go-nobots.mp3 | -56.7 | No-Bots theme, ~3:00 |
| pixel-dash.mp3 | -55.7 | chiptune, fast, 1:02 |
| pixel-blaster.mp3 | -41.8 | chiptune, 1:27 (tiny voice-like blips only) |
| music-boss.mp3 | -60.7 | game boss loop |
| music-calm.mp3 | -53.6 | calm bed (good for bedtime / lesson moments) |
| music-level.mp3 | -60.0 | level theme |
| music-map.mp3 | -60.9 | map theme |
| hero-bounce-instrumental.mp3 | -56.8 | Hero Bounce instrumental (Suno), 2:48 |
| hero-spark-instrumental.mp3 | -56.3 (in a reel) | Hero Spark instrumental (Suno), 2:39 |
| squad-power-up-instrumental.mp3 | -55 (in a reel) | Squad Power Up instrumental (Suno), 3:00 |

## NOT ALLOWED in any reel (has singing/rap, or not a DistroKid master): `music/_vocal-not-allowed/`

| File | Why |
|---|---|
| boomsquad.mp3 (theme song) | sung lyrics (-11.3 dB) |
| nobots-rap.mp3, nobots-rap-sick.mp3 | rap vocals (-12 to -19 dB); used in the Dec 20 "Christmas countdown" reel Aaron flagged |
| go-nobots2.mp3 | voice in parts (-25.6 dB) |
| Boom_Squad_Buddies_-_Campfire_Heroes (both copies) | voice in parts; not the album master |
| *_Vocal_* Suno demos (Hero Bounce x3, Hero Spark, Power Drop, Power Power Up, Rock the Squad, Squad Groove) | Suno demos with vocals: use the DistroKid album file of the same song instead |

If a song you need only exists with vocals and is not on an album: make an instrumental (ElevenLabs stem separation if the workspace offers it, estimate first, max 1,500 credits; as of Dec 20 2026 it offers only Voice Isolator) or the local UVR MDX instrumental stem (`pip install "audio-separator[cpu]" audioread`; model `Kim_Vocal_2.onnx` from github.com/TRvlvr/model_repo releases), check it with `bsb-sprite-refs/tools/vox_check.py`, add it here, and update this table.

# Boom Squad rules (read before making ANY Boom Squad reel, video, short, post or pin)

Every scheduled task and every engine in this repo follows these rules. They sit on top of `STYLE-NOTES.md` (art rules) and `SCHEDULE.md` (posting plan). If a task prompt, playbook or older note disagrees, these rules win.

## Rule 1: music with sung lyrics (Aaron, Dec 20 2026)

> "only the BOOM SQUAD album songs that we've got from that are on distro kid are allowed to have lyrics in them. The other ones that I've uploaded previously before the distro kid albums those all need to be instrumentals only"

- Music WITH SUNG LYRICS is allowed ONLY from the DistroKid albums:
  - Christmas Classics Vol. 1: `music/christmas-classics-vol-1/`
  - Power Power Up: `music/album-power-power-up/`
  - Lullaby Songs Vol. 1 (when its files are in the repo)
- Every other Boom Squad track must be INSTRUMENTAL ONLY: the older uploads made before the DistroKid albums (theme songs, rap tracks, Suno demos and alternate takes, background beds, anything else). If a track has singing or rap, it is not used, even for 2 seconds.
- Approved instrumentals live in `music/instrumentals/`. `music/instrumentals/README.md` lists every track as LYRICS OK (album) or INSTRUMENTAL ONLY, and which files are safe to use as they are.
- If only a vocal version of a non-album song exists, make an instrumental (ElevenLabs stem separation when the workspace offers it; check `creative_get_flow_node_types` and estimate first, max 1,500 credits) or use a different instrumental track. As of Dec 20 2026 the ElevenLabs workspace offers only Voice Isolator (keeps the voice), not instrumental stems; the free local option is the UVR MDX instrumental stem (see `music/instrumentals/README.md`), or simply use a track from `music/instrumentals/`. Never use anything in `music/_vocal-not-allowed/`.
- Character voice lines (the official ElevenLabs Boom Squad voices in `STYLE-NOTES.md`) are fine: this rule is about sung music.
- Check before scheduling: `python3 bsb-sprite-refs/tools/vox_check.py FILE` on the final mix. Whisper misses rap under a busy mix, so the source track must also be on the instrumental list; any singing from a non-album track = rebuild with an instrumental.

## Rule 2: clean outlines (Aaron, Dec 20 2026)

> "the black stroke around scout is really sketchy and messy" and "for some reason there's an outline around the blue things that blast captain is shielding up in front of him"

- Every sprite has ONE smooth, solid, clean black outline. No sketchy, broken, jagged, doubled or speckled strokes.
- Never add a stroke, outline, glow halo or drop-shadow ring around effects or props (energy shields, glows, bursts, sparks, beams, smoke, rocket fire). Outlines come only from the sprite art itself; effects get none.
- Never add your own stroke/dilate/"sticker" pass to any layer. Load and place art only through `bsb-sprite-refs/tools/sprite_layer.py` (PIL engines: `load_character`, `load_effect`, `place`; canvas/HTML engines: run `python3 bsb-sprite-refs/tools/sprite_layer.py prep IN OUT` first and draw with `drawImage` only: no `shadowBlur`, strokes, glow passes or CSS `drop-shadow` on sprites or effects).
- Use the original hi-res sprites from Drive "BSB Sprites" (id `1wxgzf_E02G6j_l9qsnkiYZTEtLh6oKFi`; never `_old-versions` or `_not-in-icloud`). Never upscale a small sprite more than 10% (`sprite_layer` refuses); resize with premultiplied alpha (no dark fringe).
- `clean_sprite.py` now rebuilds a broken black outline as one uniform stroke, removes any outline hugging an effect and keeps effects' soft alpha. Its checker FAILS sketchy strokes (`dark_stroke`) and jagged silhouettes (`rough_outline`).
- QA before scheduling: `python3 bsb-sprite-refs/tools/qa_zoom.py FILE OUT_DIR` (frames every 0.5 s, 3x zooms of every outline-heavy area). Look at `summary.png` and the zoom sheets. Any messy outline or outlined effect = fix and re-render. A sketch score above about 2.0 on a frame usually means speckled outlines; look at it.

## Why (cause found Dec 20 2026)

The Dec 9 "Vylex broke the Christmas countdown" reel (posted Dec 20) was built by a one-off in-session engine. Its sprites came from small game frames that were blown up, scaled with plain (not premultiplied) RGBA resampling, and given an extra black stroke on every layer, so Scout's outline turned lumpy and speckled and the hex shield and rocket bursts got outlines. The art cleaner only rebuilt white strokes, so the source art's broken black strokes passed. All of that is fixed in the shared tools above; engines made in a session must use them.

## Reels withdrawn Dec 20 2026

Files in `Hero Reel/_withdrawn/` broke Rule 1 or Rule 2 and were pulled from the schedule. Never re-book them, never use them in an episode. See `FIXES-2026-12-20.md`.

## Not covered here

Heroes of the Bible book posts still need Aaron's approval before scheduling (STYLE-NOTES.md).

## Rule 3: Sprites move to the beat (Aaron, Dec 21 2026)
In song/lyric reels and lyric videos, never hold one still sprite for a whole section. Cycle through several frames of the SAME character (e.g. dance-bebot-0/1/2/3, base, atk, air) and swap pose on the beat (every beat or every 2 beats at the song's BPM), with a small bounce/squash on each beat, so the heroes look like they are dancing with the music. Same outline/height rules apply to every frame.

## Rule 4: Voices (Aaron, Dec 22 2026)
Aaron likes the ElevenLabs character voices (see Samples/voiced-sample-2026-12-20.mp4). Add character voices to Boom Squad reels going forward. Characters can talk throughout the reel, not just a line or two. Keep lines kid-friendly, never invent Scripture, and keep music under the voices (Rule 1 still applies to any sung lyrics).

## Rule 5: YouTube growth reset (Aaron, Dec 23 2026)
Data on Dec 23: 84 videos, 3 subscribers, 1,573 total views. Since the Shorts were marked Made for Kids (Nov 29), the 21-second rescue Shorts get 0-1 views each (before: 10-29). Lyric videos are the only thing working (Joy to the World 163, Power Power Up 67, Hark 45). Average view is 16 s on 21 s Shorts.
- Keep cartoons Made for Kids. They are made for children, and the law (COPPA) requires the label. Never mark kids content "not for kids" to get reach.
- YouTube focus = music: one lyric video or sing-along a day, and long compilations (10-30 min "Christmas Songs for Kids", "Power Power Up full album", "Lullabies for bedtime") made from the songs we have. Long, replayable music is how kids channels grow (Listener Kids model).
- Rescue cartoon Shorts on YouTube: at most 3 a week (they still post daily on IG/FB/TikTok). Make them 30-45 s with character voices, a new beat in every 2-3 s, a 2-part or 3-part series when possible, and a different length each time (not the same 21 s template).
- Every long video gets a custom thumbnail: one hero face big, 2-4 words, bright colors.
- Put every new video into the right existing playlist (Boom Squad Christmas, Boom Squad Music, Songs (Lyric Videos), Full Episodes, Vylex Attacks).
- Variety on all Boom Squad channels: one carousel a week for parents (devotional prompt, "3 questions to ask your kids", coloring page), a "Which hero are you?" or "Sing the next line" interactive post weekly, and a "Send this to a parent who..." line on one post a day.

## Rule 6: No hard-edged effects (Aaron, Dec 26 2026)
Impacts, explosions and glows must never be cut off by a straight, square edge. Seen in reels: Gavel's hammer-impact burst cut off flat on one side (Christmas Tree reel), and the green glow around Baboom ending in a hard rectangle (He Is Born reel).
- Draw every effect on a canvas padded at least 25% larger than the effect (glow radius x3 for blurs) before compositing, so the blur or burst can fade out fully.
- An impact burst must be a complete shape with all its spikes; never crop it to the sprite box or a layer edge.
- Glows fade to fully transparent on all sides; feather any mask edges.
- Before rendering, check preview stills of every effect frame for straight cut lines. If one shows, fix it and re-check.

## Rule 7: Much more voice work (Aaron, Dec 29 2026)
ElevenLabs credits reset (~124,000). Aaron wants to hear the characters talk and speak much more than they have been.
- Every Boom Squad story/rescue reel gets voices, with several characters talking: at least 5-8 spoken lines in a 20-45 s reel (banter, reactions, a call to action, a closing line that points to Jesus or the Bible lesson). Talking throughout is good.
- Give each hero a personality in how they talk (Scout bold, Ratchet joking, Gavel steady leader, BeBot "beep boop" cheerful, Blast Captain heroic). Use audio tags like [excited], [laughs], [whispering].
- Add voices to other formats too: "Meet the hero" posts (the hero introduces themself), "Which hero are you?" posts (each hero says one line), parent posts (a hero says the question), and lyric-video intros/outros (never over the singing).
- Spoken lines show as on-screen captions or clean speech bubbles. Villains and Jesus still don't speak (see STYLE-NOTES).
- Still send any new reel type to Aaron for approval before scheduling.

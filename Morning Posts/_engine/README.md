# Morning post engine (7:30 AM CT slot)

PIL + OpenCV + ffmpeg scripts used by the Boom Squad morning-post task.
- Sprites: downloaded fresh from Drive "BSB Sprites" (id 1wxgzf_E02G6j_l9qsnkiYZTEtLh6oKFi) into a local `sp/` folder; never committed.
- Fonts: Luckiest Guy and Fredoka from npm @fontsource (woff2 -> ttf with fontTools + brotli) in /tmp/fnt.
- `lib.py`: helpers. `clean_sprite(..., strip_border=True)` removes the white sticker border and stray specks (needed for sing-buster-bsb-0).
- `lineart.py`: turns a sprite into clean coloring-page line art.

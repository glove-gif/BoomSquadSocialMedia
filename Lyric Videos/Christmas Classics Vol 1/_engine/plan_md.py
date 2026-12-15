import json
P = json.load(open('plan.json'))
LY = '/home/claude/repo/music/christmas-classics-vol-1/lyrics/'
NAMES = {"01": "01-Joy-to-the-World", "02": "02-Go-Tell-It-on-the-Mountain", "03": "03-Deck-the-Halls", "04": "04-Hark-The-Herald-Angels-Sing",
         "05": "05-Jingle-Bells", "06": "06-Angels-We-Have-Heard-on-High", "07": "07-O-Come-All-Ye-Faithful", "08": "08-Silent-Night"}
SLUG = {"01": "JoyToTheWorld", "02": "GoTellItOnTheMountain", "03": "DeckTheHalls", "04": "HarkTheHeraldAngelsSing", "05": "JingleBells",
        "06": "AngelsWeHaveHeardOnHigh", "07": "OComeAllYeFaithful", "08": "SilentNight"}
ABOUT = {
 "01": ["Isaac Watts wrote \"Joy to the World\" in 1719 from Psalm 98, celebrating Jesus as the King who has come.",
        "The Boom Squad turns it into a high-energy sing-along: Jesus is here, and He is the greatest hero ever, born in a manger for real."],
 "02": ["\"Go Tell It on the Mountain\" is an African American spiritual from the 1800s, first collected in print by John Wesley Work Jr.",
        "The Boom Squad races across town on hoverboards to share the best news ever: Jesus Christ is born, and the good news is for everyone."],
 "03": ["\"Deck the Halls\" pairs a centuries-old Welsh melody with English words first published in 1862.",
        "The Boom Squad decks the treehouse with lights to remember that Jesus is the reason and the Light of the World is here right now."],
 "04": ["Charles Wesley wrote \"Hark! The Herald Angels Sing\" in 1739, and it is usually sung to a melody by Felix Mendelssohn.",
        "The Boom Squad lines up to salute the King, because every hero bows before Jesus, the newborn King."],
 "05": ["James Lord Pierpont published \"Jingle Bells\" in 1857, and it has been a favorite winter song ever since.",
        "In this Boom Squad version the hoverboard sleigh is racing to the manger, because Jesus is the real reason all the bells ring."],
 "06": ["\"Angels We Have Heard on High\" comes from a traditional French carol, with its famous \"Gloria in excelsis Deo\" chorus.",
        "The Boom Squad counts down to Gloria and sings along with the angels: glory to God in the highest!"],
 "07": ["\"O Come, All Ye Faithful\" began as the Latin hymn \"Adeste Fideles\" in the 1700s and was translated into English by Frederick Oakeley.",
        "The whole Boom Squad comes to adore Christ the Lord, because every hero comes to bow before the King."],
 "08": ["\"Silent Night\" was first sung on Christmas Eve 1818 in Oberndorf, Austria, with words by Joseph Mohr and music by Franz Xaver Gruber.",
        "The Boom Squad slows down by the campfire under the stars to sing quietly about the night Jesus was born."],
}
TAGS = {
 "01": ["joy to the world", "joy to the world for kids", "joy to the world lyrics"],
 "02": ["go tell it on the mountain", "go tell it on the mountain for kids", "go tell it on the mountain lyrics"],
 "03": ["deck the halls", "deck the halls for kids", "deck the halls lyrics", "fa la la la la"],
 "04": ["hark the herald angels sing", "hark the herald angels sing for kids", "hark the herald angels sing lyrics"],
 "05": ["jingle bells", "jingle bells for kids", "jingle bells lyrics", "jingle bells song"],
 "06": ["angels we have heard on high", "gloria in excelsis deo", "angels we have heard on high for kids", "angels we have heard on high lyrics"],
 "07": ["o come all ye faithful", "o come let us adore him", "o come all ye faithful for kids", "o come all ye faithful lyrics"],
 "08": ["silent night", "silent night for kids", "silent night lyrics", "christmas lullaby"],
}
COMMON = ["the boom squad", "boom squad buddies", "christmas songs for kids", "christmas carols for kids", "kids christmas music",
          "christian kids songs", "sing along", "lyric video", "christmas classics vol 1", "jesus is born"]
LINKS = [l.strip() for l in open('/home/claude/repo/music/christmas-classics-vol-1/LINKS.md') if l.strip()]
DATES = ["Wed Dec 16", "Thu Dec 17", "Fri Dec 18", "Sat Dec 19", "Sun Dec 20", "Mon Dec 21", "Tue Dec 22", "Wed Dec 23"]
RAW = "https://raw.githubusercontent.com/glove-gif/boomsquadsocialmedia/main/Lyric%20Videos/Christmas%20Classics%20Vol%201/"


UNC = """## Lyric lines to confirm (Aaron, please check these)

Times are in the song; add 2 seconds for the video (title card).

1. Go Tell It on the Mountain, 0:52: sung line sounds like "Be-Be-Bop beeps it in 100 languages" (two transcription passes heard "Be-Be-Bop" / "Beep, be-bop"). Shown as "BeBot beeps it in 100 languages!" on the assumption it is BeBot's name.
2. O Come, All Ye Faithful, 1:12: roll call sounds like "Ratchet and Be-Bop". Shown as "Ratchet and BeBot".
3. Go Tell It on the Mountain, 0:04 to 0:07: between "Rev it up!" and "Let's go tell it!" there is a word that could be "rev, rev, rev" or "hey". Left off screen.
4. Deck the Halls, 0:03 to 0:17: the spoken/sung opening is unclear (heard three different ways: "Lights are light", "Lights on line", "Lights, all the lights") plus la-la vocals. Left off screen; lyrics start at "Deck the halls".
5. Hark! The Herald Angels Sing, 0:01 to 0:06: the first call ("Squad, line...") is unclear. Lyrics start at "Squad! Squad! Line up! Salute the King!"
6. Angels We Have Heard on High, 0:45 to 1:01: wordless or unclear vocals, no words could be confirmed. No lyrics on screen for that stretch.
7. Deck the Halls: every "Fa-la-la-la-la, la-la-la-la" is shown with the traditional count (the transcriber wrote five "la" in the second group).
8. Small judgment calls: "Baboom on the rooftop, Gavel on the drum" and "Scout's got the message" use the character names; "Hail the Sun of Righteousness" uses the traditional spelling "Sun" (sounds the same as "Son"); "angels sang good will" is written as two words.

Ad-libs ("oh", "yeah", "hey" fills) are not shown on screen unless they are part of a clear lyric line.
"""

out = []
out.append("# Christmas Classics, Vol. 1: full-length lyric videos (UPLOAD PLAN, awaiting Aaron's approval)\n")
out.append("Status: NOT uploaded and NOT scheduled. Nothing posts until Aaron approves in Claude.\n")
out.append("Channel: The Boom Squad YouTube. Format: 16:9, 1920x1080, 30 fps, H.264 + AAC 48 kHz, loudness -14 LUFS integrated, true peak under -1 dBFS. Each video = 2 s title card + full song + 5 s end card.\n")
out.append("Settings for every video: Audience = Made for Kids (madeForKids: true). Category: Music. Playlist: \"Boom Squad Songs (Lyric Videos)\". Custom thumbnail = the matching 1280x720 JPG in this folder. Visibility: scheduled public at the time below.\n")
out.append(UNC)
out.append("## Proposed schedule (one per day, 4:00 PM CT, all before Dec 24)\n")
out.append("Day 1 is the day after Aaron approves. If he approves on Tue Dec 15, the dates are as listed. If approval comes later, the remaining videos double up (10:00 AM CT and 4:00 PM CT) so all 8 are live by Wed Dec 23.\n")
out.append("| Day | Date if approved Dec 15 | Time | Song |\n|---|---|---|---|")
for i, k in enumerate(sorted(P)):
    out.append(f"| {i+1} | {DATES[i]} | 4:00 PM CT | {P[k]['title']} |")
out.append("")
for k in sorted(P):
    t = P[k]['title']
    L = json.load(open(LY + NAMES[k] + '.json'))['lines']
    lyr = "\n".join(l['text'] for l in L)
    vid = f"TheBoomSquad-{SLUG[k]}-LyricVideo-YouTube-16x9_2026-12-15.mp4"
    th = f"TheBoomSquad-{SLUG[k]}-LyricVideo-Thumbnail-1280x720_2026-12-15.jpg"
    out.append(f"---\n\n## {int(k)}. {t}\n")
    out.append(f"- Video: `{vid}` ({RAW}{vid.replace(' ', '%20')})")
    out.append(f"- Thumbnail: `{th}` ({RAW}{th.replace(' ', '%20')})")
    out.append(f"- Proposed post: Day {int(k)}, 4:00 PM CT")
    out.append(f"- madeForKids: true")
    out.append(f"- Playlist: Boom Squad Songs (Lyric Videos)\n")
    out.append(f"**Title**\n\n```\n{t} (Lyric Video) | The Boom Squad | Christmas Songs for Kids\n```\n")
    desc = "\n".join(ABOUT[k]) + "\n\nStream Christmas Classics, Vol. 1:\n" + "\n".join(LINKS) + "\n\nLyrics:\n" + lyr + "\n\nStart here: theboomsquad.com/start"
    out.append(f"**Description**\n\n```\n{desc}\n```\n")
    tags = TAGS[k] + COMMON
    out.append(f"**Tags**\n\n```\n{', '.join(tags)}\n```\n")
md = "\n".join(out) + "\n"
assert "—" not in md and "–" not in md
open('/home/claude/repo/Lyric Videos/Christmas Classics Vol 1/UPLOAD-PLAN.md', 'w').write(md)
print(len(md))
for k in sorted(P):
    L = json.load(open(LY + NAMES[k] + '.json'))['lines']
    d = "\n".join(ABOUT[k]) + "\n\nStream Christmas Classics, Vol. 1:\n" + "\n".join(LINKS) + "\n\nLyrics:\n" + "\n".join(l['text'] for l in L) + "\n\nStart here: theboomsquad.com/start"
    print(k, 'desc chars', len(d), 'tags chars', len(', '.join(TAGS[k] + COMMON)))

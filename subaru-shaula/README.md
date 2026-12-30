# Subaru x Shaula

A 27.6 s edit, 1920x1080, 60 pictures a second, told along the user's song, line by line.
All footage and art come from the clip and picture packs the user supplied; they are not in this folder.

- Re:ZERO official stills and poster, light novel art by Shinichirou Otsuka
- moving clips from an edit by @gullijayo (only the parts without text), with in-between pictures made with RIFE 4.7

Song: "limerence" (khaos, ketchum, fenix, kaisani). The edit follows the voice line by line. The words on screen are our own, not the lyrics.
The story: Shaula has waited 400 years for her master.

| time | what the line is about | picture |
|---|---|---|
| 0.0 | before the voice | the star Shaula in Scorpius |
| 1.5 | not letting go | she holds on to him |
| 3.8 | belonging together | she points at him |
| 5.2 | claiming him | the two side by side, opening like a sun |
| 6.5 | giving the heart, then everything | a heart of light crosses over (7.44), then she turns to stardust and follows (8.1) |
| 9.5 | what more could he want | he is mirrored in her eye |
| 11.1 | nothing left to give | she reaches out and her colours fade |
| 12.4 | not knowing what he feels | Subaru without a face |
| 14.0 | the door is still open | two doors swing open on that word (14.4 to 15.4) |
| 15.5 | he leaves things behind | pictures of him drift down, one per word |
| 17.0 | chasing something false | she reaches for him and he blows away as sand |
| 19.6 | no more pretending | he cries |
| 21.0 | | face to face |
| 22.5 | she already knows | she smiles |
| 24.5 | the music stops; one last hit at 25.52 | two star signs, joined on the hit, and the pair below |

`edit.py` holds the 14 scenes (`CUT`, `SHOT`), the words (`SAY`: first word, last word, gone), the soft changes (`TRANS`) and one camera that drifts slowly and never cuts (`pose`).
Fast parts are exposed several times (`FAST`), so the blur fits the speed. The animation kit (`fx.py`, `kit.py`) is in `../starsign`.

`look.py` turns the still pictures into shots:

- `lids`, `eyes`: blinks. Only the upper lid moves; it falls faster and faster and opens softly. The lid takes its colour from the skin around the eye.
- `deep`, `lit`, `fig`: light. A depth picture gives every figure a shaded side and a bright edge on the side of the light.
- `Rig3.near`, `focus`: depth. Near parts follow the camera more, and only one distance is sharp.
- `grade`, `haze`: each scene has its own colours (`LOOK` in `edit.py`), and they flow into each other.
- `Leaves`, `bokeh`: petals close to the lens and lights far behind.

What the techniques follow (guides for edits from still pictures, "seishiga MAD"): blinks, drawn shadows and camera finishing from zuariya.com;
layers in depth, camera, focus and a light glow over everything from sanze-echo.com (lessons 008, 011, 012, 106); splitting a picture into parts from creator-blog.jp.

`AS=PICTURES FD=FONTS python edit.py OUT 0 1655 1` (`U=.5` for a half-size preview).
